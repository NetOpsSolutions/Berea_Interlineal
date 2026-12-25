import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:path/path.dart';
import 'package:sqflite/sqflite.dart';

import 'book_catalog.dart';
import 'models.dart';
import 'reading_plan_models.dart';

class DatabaseService {
  static final DatabaseService instance = DatabaseService._();
  DatabaseService._();

  Database? _db;
  bool _initialized = false;
  bool _memoryMode = false;

  // Completer para evitar doble inicialización concurrente
  Completer<void>? _initCompleter;

  static const List<String> _strongAssets = [
    'assets/data/strong_greek.json',
    'assets/data/strong_hebrew.json',
  ];
  static const List<String> _interlinearAssets = [
    'assets/data/interlinear_at.json',
    'assets/data/interlinear_nt.json',
  ];
  static const String _occAsset = 'assets/data/occurrences.json';

  // Modo memoria (web/Chrome).
  final List<Verse> _memVerses = [];
  final Map<String, Verse> _verseIndex = {};
  final Map<String, int> _maxVerseIndex = {};
  final List<StrongEntry> _memStrong = [];
  final Map<String, StrongEntry> _strongIndex = {};
  final List<Occurrence> _memOcc = [];
  final Map<String, List<Occurrence>> _occIndex = {};
  int _nextVerseId = 1;
  int _nextWordId = 1;

  /// Deduce el idioma a partir del nombre del asset (fallback cuando el JSON
  /// no trae 'language' por palabra). at/hebrew -> hebreo; nt/greek -> griego.
  static String _langFromAsset(String asset) {
    final a = asset.toLowerCase();
    if (a.contains('hebrew') || a.contains('_at')) return 'hebrew';
    if (a.contains('greek') || a.contains('_nt')) return 'greek';
    return '';
  }

  Future<void> initialize() async {
    if (_initialized) return;
    // Si ya hay una inicialización en curso, esperar a que termine
    if (_initCompleter != null) {
      return _initCompleter!.future;
    }
    _initCompleter = Completer<void>();
    try {
      if (kIsWeb) {
        _memoryMode = true;
        await _initMemory();
      } else {
        try {
          _db = await _initSqlite();
        } catch (e) {
          // Fallback a modo memoria si sqflite no está disponible (ej. entorno de pruebas host)
          _memoryMode = true;
          await _initMemory();
        }
      }
      _initialized = true;
      _initCompleter!.complete();
    } catch (e) {
      final c = _initCompleter!;
      _initCompleter = null;
      c.completeError(e);
      rethrow;
    }
  }

  Future<Database> get database async {
    await initialize();
    if (_memoryMode) {
      throw UnsupportedError('SQLite no disponible en web; usa los metodos de alto nivel.');
    }
    return _db!;
  }

  // -------------------------------------------------------------------------
  // SQLITE (Android / iOS / desktop)
  // -------------------------------------------------------------------------
  /// Asset path de la BD pre-construida empaquetada con la app.
  static const String _prebuiltDbAsset = 'assets/data/logos_k_logos.db';

  Future<Database> _initSqlite() async {
    final dbPath = join(await getDatabasesPath(), 'logos_k_logos.db');

    // Comprobar si existe y si coincide en tamaño con el asset empaquetado
    final exists = await databaseExists(dbPath);
    final data = await rootBundle.load(_prebuiltDbAsset);
    final assetBytes = data.lengthInBytes;
    bool needsCopy = !exists;

    if (exists) {
      final file = File(dbPath);
      final currentLength = await file.length();
      if (currentLength != assetBytes) {
        needsCopy = true;
      }
    }

    if (needsCopy) {
      if (kDebugMode) debugPrint('DB: copiando desde asset ($assetBytes bytes)...');
      final bytes = data.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes);
      await Directory(dirname(dbPath)).create(recursive: true);
      await File(dbPath).writeAsBytes(bytes, flush: true);
      if (kDebugMode) debugPrint('DB: copiada.');
    }

    final db = await openDatabase(
      dbPath,
      version: 1,
      onConfigure: (d) async {
        await d.execute('PRAGMA foreign_keys = ON');
        await d.execute('PRAGMA temp_store = MEMORY');
        await d.execute('PRAGMA synchronous = NORMAL');
        try {
          await d.rawQuery('PRAGMA cache_size = -8000');
          await d.rawQuery('PRAGMA mmap_size = 268435456');
        } catch (e) {
          if (kDebugMode) debugPrint('Ignored pragma error: $e');
        }
      },
    );
    return db;
  }

  Future<String?> _loadAsset(String asset) async {
    try {
      return await rootBundle.loadString(asset);
    } catch (_) {
      return null;
    }
  }

  // -------------------------------------------------------------------------
  // MEMORIA (web)
  // -------------------------------------------------------------------------
  Future<void> _initMemory() async {
    // Strong
    for (final asset in _strongAssets) {
      try {
        final raw = await _loadAsset(asset);
        if (raw == null) continue;
        final data = jsonDecode(raw) as Map<String, dynamic>;
        final language = (data['language'] as String?) ?? _langFromAsset(asset);
        final entries = (data['entries'] as List?) ?? [];
        for (final item in entries) {
          final m = Map<String, Object?>.from(item as Map);
          final code = (m['code'] as int?) ?? 0;
          final entry = StrongEntry(
            language: language,
            code: code,
            lemma: (m['lemma'] as String?) ?? '',
            pronunciation: (m['pronunciation'] as String?) ?? '',
            derivation: (m['derivation'] as String?) ?? '',
            definition: (m['definition'] as String?) ?? '',
            rvDefinition: (m['rv_definition'] as String?) ?? '',
            stepbible: (m['stepbible'] as String?) ?? '',
          );
          _memStrong.add(entry);
          _strongIndex['$language:$code'] = entry;
        }
      } catch (e) {
        if (kDebugMode) debugPrint('WARN strong $asset: $e');
      }
    }
    _memStrong.sort((a, b) => a.code.compareTo(b.code));

    // Interlineal
    for (final asset in _interlinearAssets) {
      try {
        final raw = await _loadAsset(asset);
        if (raw == null) continue;
        final data = jsonDecode(raw) as Map<String, dynamic>;
        final assetLang = _langFromAsset(asset);
        final verses = (data['verses'] as List?) ?? [];
        for (final verseItem in verses) {
          final v = Map<String, Object?>.from(verseItem as Map);
          final vLang = (v['language'] as String?) ?? assetLang;
          final wordsJson = (v['words'] as List?) ?? [];
          final verseId = _nextVerseId++;
          final words = <WordToken>[];
          var idx = 0;
          for (final wordItem in wordsJson) {
            idx++;
            final w = Map<String, Object?>.from(wordItem as Map);
            words.add(WordToken(
              id: _nextWordId++,
              verseId: verseId,
              position: (w['position'] as int?) ?? idx,
              strongCode: w['strong_code'] as int?,
              language: (w['language'] as String?) ?? vLang,
              lemma: (w['lemma'] as String?) ?? '',
              surface: (w['surface'] as String?) ?? '',
              parsing: (w['parsing'] as String?) ?? '',
              translation: (w['translation'] as String?) ?? '',
            ));
          }
          final verse = Verse(
            id: verseId,
            bookId: (v['book'] as String?) ?? '',
            chapter: (v['chapter'] as int?) ?? 0,
            verse: (v['verse'] as int?) ?? 0,
            translation: (v['translation'] as String?) ?? '',
            words: words,
          );
          _memVerses.add(verse);
          _verseIndex['${verse.bookId}:${verse.chapter}:${verse.verse}'] = verse;
          final maxKey = '${verse.bookId}:${verse.chapter}';
          final cur = _maxVerseIndex[maxKey] ?? 0;
          if (verse.verse > cur) _maxVerseIndex[maxKey] = verse.verse;
        }
      } catch (e) {
        if (kDebugMode) debugPrint('WARN interlinear $asset: $e');
      }
    }

    // Occurrences
    try {
      final raw = await _loadAsset(_occAsset);
      if (raw != null) {
        final data = jsonDecode(raw) as Map<String, dynamic>;
        final occ = (data['occurrences'] as List?) ?? [];
        for (final item in occ) {
          final m = Map<String, Object?>.from(item as Map);
          final o = Occurrence(
            language: (m['language'] as String?) ?? '',
            strongCode: (m['strong_code'] as int?) ?? 0,
            bookId: (m['book_id'] as String?) ?? '',
            verses: (m['verses'] as int?) ?? 0,
            occurrences: (m['occurrences'] as int?) ?? 0,
          );
          _memOcc.add(o);
          final key = '${o.language}:${o.strongCode}';
          _occIndex.putIfAbsent(key, () => <Occurrence>[]).add(o);
        }
      }
    } catch (e) {
      if (kDebugMode) debugPrint('WARN occurrences: $e');
    }

    // Fallback ligero con sample.json si no se cargaron Strong ni versos (modo prueba/web ligero)
    if (_memStrong.isEmpty && _memVerses.isEmpty) {
      try {
        final raw = await _loadAsset('assets/data/sample.json');
        if (raw != null) {
          final data = jsonDecode(raw) as Map<String, dynamic>;
          final strongList = (data['strong'] as List?) ?? [];
          for (final item in strongList) {
            final m = Map<String, Object?>.from(item as Map);
            final language = (m['language'] as String?) ?? 'hebrew';
            final code = (m['code'] as int?) ?? 0;
            final entry = StrongEntry(
              language: language,
              code: code,
              lemma: (m['lemma'] as String?) ?? '',
              pronunciation: (m['pronunciation'] as String?) ?? '',
              derivation: (m['derivation'] as String?) ?? '',
              definition: (m['definition'] as String?) ?? '',
              rvDefinition: (m['rv_definition'] as String?) ?? '',
              stepbible: (m['stepbible'] as String?) ?? '',
            );
            _memStrong.add(entry);
            _strongIndex['$language:$code'] = entry;
          }
          final versesList = (data['verses'] as List?) ?? [];
          for (final verseItem in versesList) {
            final v = Map<String, Object?>.from(verseItem as Map);
            final vLang = (v['language'] as String?) ?? 'hebrew';
            final wordsJson = (v['words'] as List?) ?? [];
            final verseId = _nextVerseId++;
            final words = <WordToken>[];
            var idx = 0;
            for (final wordItem in wordsJson) {
              idx++;
              final w = Map<String, Object?>.from(wordItem as Map);
              words.add(WordToken(
                id: _nextWordId++,
                verseId: verseId,
                position: (w['position'] as int?) ?? idx,
                strongCode: w['strong_code'] as int?,
                language: (w['language'] as String?) ?? vLang,
                lemma: (w['lemma'] as String?) ?? '',
                surface: (w['surface'] as String?) ?? '',
                parsing: (w['parsing'] as String?) ?? '',
                translation: (w['translation'] as String?) ?? '',
              ));
            }
            final verse = Verse(
              id: verseId,
              bookId: (v['book'] as String?) ?? '',
              chapter: (v['chapter'] as int?) ?? 0,
              verse: (v['verse'] as int?) ?? 0,
              translation: (v['translation'] as String?) ?? '',
              words: words,
            );
            _memVerses.add(verse);
            _verseIndex['${verse.bookId}:${verse.chapter}:${verse.verse}'] = verse;
            final maxKey = '${verse.bookId}:${verse.chapter}';
            final cur = _maxVerseIndex[maxKey] ?? 0;
            if (verse.verse > cur) _maxVerseIndex[maxKey] = verse.verse;
          }
        }
      } catch (e) {
        if (kDebugMode) debugPrint('WARN sample.json fallback: $e');
      }
    }
  }

  // -------------------------------------------------------------------------
  // API de alto nivel (igual en memoria y SQLite)
  // -------------------------------------------------------------------------
  Future<int> getMaxVerse(String bookId, int chapter) async {
    await initialize();
    if (_memoryMode) return _maxVerseIndex['$bookId:$chapter'] ?? 1;
    final db = _db!;
    final r = await db.rawQuery(
      'SELECT MAX(verse) AS m FROM verses WHERE book_id = ? AND chapter = ?',
      [bookId, chapter],
    );
    final v = r.first['m'];
    return v == null ? 1 : v as int;
  }

  Future<Verse?> getVerse(String bookId, int chapter, int verse) async {
    await initialize();
    if (_memoryMode) return _verseIndex['$bookId:$chapter:$verse'];
    final db = _db!;
    final vr = await db.query('verses',
        where: 'book_id = ? AND chapter = ? AND verse = ?',
        whereArgs: [bookId, chapter, verse], limit: 1);
    if (vr.isEmpty) return null;
    final vm = vr.first;
    final vid = vm['id'] as int;
    final wr = await db.query('words', where: 'verse_id = ?',
        whereArgs: [vid], orderBy: 'position ASC');
    return Verse(
      id: vid,
      bookId: (vm['book_id'] as String?) ?? '',
      chapter: (vm['chapter'] as int?) ?? 0,
      verse: (vm['verse'] as int?) ?? 0,
      translation: (vm['translation'] as String?) ?? '',
      words: wr.map((w) => WordToken.fromMap(w)).toList(),
    );
  }

  /// Carga todos los versículos y tokens léxicos de un capítulo completo en bloque
  /// utilizando consultas indexadas (~6 ms incluso en Salmos 119).
  Future<List<Verse>> getChapterVerses(String bookId, int chapter) async {
    await initialize();
    if (_memoryMode) {
      final list = _memVerses
          .where((v) => v.bookId == bookId && v.chapter == chapter)
          .toList()
        ..sort((a, b) => a.verse.compareTo(b.verse));
      return list;
    }

    final db = _db!;
    final vRows = await db.query(
      'verses',
      where: 'book_id = ? AND chapter = ?',
      whereArgs: [bookId, chapter],
      orderBy: 'verse ASC',
    );
    if (vRows.isEmpty) return [];

    final verseIds = vRows.map((r) => r['id'] as int).toList();
    final placeholders = List.filled(verseIds.length, '?').join(',');
    final wRows = await db.rawQuery(
      'SELECT id, verse_id, position, strong_code, language, lemma, surface, parsing, translation '
      'FROM words WHERE verse_id IN ($placeholders) ORDER BY verse_id ASC, position ASC',
      verseIds,
    );

    final Map<int, List<WordToken>> wordsByVerse = {};
    for (final w in wRows) {
      final token = WordToken.fromMap(w);
      wordsByVerse.putIfAbsent(token.verseId, () => <WordToken>[]).add(token);
    }

    return vRows.map((vm) {
      final vid = vm['id'] as int;
      return Verse(
        id: vid,
        bookId: (vm['book_id'] as String?) ?? '',
        chapter: (vm['chapter'] as int?) ?? 0,
        verse: (vm['verse'] as int?) ?? 0,
        translation: (vm['translation'] as String?) ?? '',
        words: wordsByVerse[vid] ?? const <WordToken>[],
      );
    }).toList();
  }

  Future<List<StrongEntry>> searchStrong(String language, String query) async {
    await initialize();
    final q = query.trim();
    if (_memoryMode) {
      if (q.isEmpty) {
        final out = <StrongEntry>[];
        for (final e in _memStrong) {
          if (e.language == language) {
            out.add(e);
            if (out.length >= 100) break;
          }
        }
        return out;
      }
      final lower = q.toLowerCase();
      final numeric = int.tryParse(q.replaceAll(RegExp(r'[^0-9]'), ''));
      final out = <StrongEntry>[];
      for (final e in _memStrong) {
        if (e.language != language) continue;
        bool match = false;
        if (numeric != null && e.code == numeric) match = true;
        if (!match && e.lemma.toLowerCase().contains(lower)) match = true;
        if (!match && e.pronunciation.toLowerCase().contains(lower)) match = true;
        if (!match && e.definition.toLowerCase().contains(lower)) match = true;
        if (!match && e.rvDefinition.toLowerCase().contains(lower)) match = true;
        if (!match && e.stepbible.toLowerCase().contains(lower)) match = true;
        if (match) {
          out.add(e);
          if (out.length >= 100) break;
        }
      }
      return out;
    }
    final db = _db!;
    if (q.isEmpty) {
      final r = await db.query('strong_entries', where: 'language = ?',
          whereArgs: [language], orderBy: 'code ASC', limit: 100);
      return r.map((e) => StrongEntry.fromMap(e)).toList();
    }
    final numericCode = int.tryParse(q.replaceAll(RegExp(r'[^0-9]'), ''));
    final like = '%$q%';
    List<Map<String, Object?>> r;
    if (numericCode != null) {
      r = await db.rawQuery('''
        SELECT * FROM strong_entries WHERE language = ? AND (
          code = ? OR lemma LIKE ? OR pronunciation LIKE ? OR definition LIKE ?
          OR rv_definition LIKE ? OR stepbible LIKE ?)
        ORDER BY code ASC LIMIT 100
      ''', [language, numericCode, like, like, like, like, like]);
    } else {
      r = await db.rawQuery('''
        SELECT * FROM strong_entries WHERE language = ? AND (
          lemma LIKE ? OR pronunciation LIKE ? OR definition LIKE ?
          OR rv_definition LIKE ? OR stepbible LIKE ?)
        ORDER BY code ASC LIMIT 100
      ''', [language, like, like, like, like, like]);
    }
    return r.map((e) => StrongEntry.fromMap(e)).toList();
  }

  Future<StrongEntry?> getStrong(String language, int code) async {
    await initialize();
    if (_memoryMode) return _strongIndex['$language:$code'];
    final db = _db!;
    final r = await db.query('strong_entries',
        where: 'language = ? AND code = ?', whereArgs: [language, code], limit: 1);
    return r.isEmpty ? null : StrongEntry.fromMap(r.first);
  }

  /// Obtiene relaciones de una palabra Strong (palabras que derivan de ella, de las que proviene, o comparaciones)
  Future<List<StrongRelationItem>> getStrongRelations(String language, int code) async {
    await initialize();
    if (_memoryMode) return [];
    final db = _db!;
    try {
      final rows = await db.rawQuery('''
        SELECT r.relation_type, s.language, s.code, s.lemma, s.pronunciation
        FROM strong_relations r
        JOIN strong_entries s ON s.language = r.source_language AND s.code = r.target_code
        WHERE r.source_language = ? AND r.source_code = ?
        ORDER BY r.relation_type ASC, s.code ASC
      ''', [language, code]);
      return rows.map((r) => StrongRelationItem.fromMap(r)).toList();
    } catch (_) {
      return [];
    }
  }

  /// Obtiene entradas Strong por lista de códigos
  Future<List<StrongEntry>> getStrongsByCodes(String language, List<int> codes) async {
    await initialize();
    if (codes.isEmpty) return [];
    final db = _db!;
    try {
      final placeholders = List.filled(codes.length, '?').join(',');
      final rows = await db.rawQuery('''
        SELECT * FROM strong_entries 
        WHERE language = ? AND code IN ($placeholders)
        ORDER BY code ASC
      ''', [language, ...codes]);
      return rows.map((r) => StrongEntry.fromMap(r)).toList();
    } catch (_) {
      return [];
    }
  }

  Future<List<Occurrence>> getOccurrences(String language, int code) async {
    await initialize();
    if (_memoryMode) return _occIndex['$language:$code'] ?? [];
    final db = _db!;
    final r = await db.query('occurrences',
        where: 'language = ? AND strong_code = ?',
        whereArgs: [language, code], orderBy: 'book_id ASC');
    return r.map((e) => Occurrence.fromMap(e)).toList();
  }

  Future<List<Verse>> getVersesForStrong(String language, int code, {String? bookId}) async {
    await initialize();
    if (_memoryMode) {
      final results = <Verse>[];
      for (final v in _memVerses) {
        if (bookId != null && bookId.isNotEmpty && v.bookId != bookId) {
          continue;
        }
        final matches = v.words.any((w) => w.language == language && w.strongCode == code);
        if (matches) {
          results.add(v);
        }
      }
      return results;
    }

    final db = _db!;
    String query = '''
      SELECT DISTINCT v.id, v.book_id, v.chapter, v.verse, v.translation
      FROM verses v
      JOIN words w ON w.verse_id = v.id
      WHERE w.language = ? AND w.strong_code = ?
    ''';
    final List<Object?> args = [language, code];
    if (bookId != null && bookId.isNotEmpty) {
      query += ' AND v.book_id = ?';
      args.add(bookId);
    }
    query += ' ORDER BY v.chapter ASC, v.verse ASC';

    final rows = await db.rawQuery(query, args);
    final results = <Verse>[];
    for (final r in rows) {
      final vid = r['id'] as int;
      final wr = await db.query(
        'words',
        where: 'verse_id = ?',
        whereArgs: [vid],
        orderBy: 'position ASC',
      );
      results.add(Verse(
        id: vid,
        bookId: (r['book_id'] as String?) ?? '',
        chapter: (r['chapter'] as int?) ?? 1,
        verse: (r['verse'] as int?) ?? 1,
        translation: (r['translation'] as String?) ?? '',
        words: wr.map((w) => WordToken.fromMap(w)).toList(),
      ));
    }
    return results;
  }

  // -------------------------------------------------------------------------
  // BÚSQUEDA GLOBAL (Biblia + Strong)
  // -------------------------------------------------------------------------
  Future<VerseSearchResult?> parseDirectReference(String query) async {
    await initialize();
    final q = query.trim();
    if (q.isEmpty) return null;

    final reg = RegExp(
      r'^(\d?\s*[a-zA-ZáéíóúÁÉÍÓÚñÑ]+)\s+(\d+)(?:[:,\.\s]+(\d+))?$',
    );
    final match = reg.firstMatch(q);
    if (match != null) {
      final bookStr = match.group(1)!.trim();
      final chapStr = match.group(2)!;
      final verseStr = match.group(3);

      final book = BookCatalog.findByNameOrId(bookStr);
      if (book != null) {
        final chapter = int.tryParse(chapStr) ?? 1;
        final verseNum = verseStr != null ? (int.tryParse(verseStr) ?? 1) : 1;
        final v = await getVerse(book.id, chapter, verseNum);
        if (v != null) {
          return VerseSearchResult(
            bookId: v.bookId,
            bookName: book.name,
            chapter: v.chapter,
            verse: v.verse,
            translation: v.translation,
          );
        }
      }
    }
    return null;
  }

  Future<List<VerseSearchResult>> searchVerses(String query, {int limit = 50}) async {
    await initialize();
    final q = query.trim();
    if (q.isEmpty) return [];

    if (_memoryMode) {
      final lower = q.toLowerCase();
      final results = <VerseSearchResult>[];
      for (final v in _memVerses) {
        if (v.translation.toLowerCase().contains(lower)) {
          final bName = BookCatalog.nameById(v.bookId);
          results.add(VerseSearchResult(
            bookId: v.bookId,
            bookName: bName,
            chapter: v.chapter,
            verse: v.verse,
            translation: v.translation,
          ));
          if (results.length >= limit) break;
        }
      }
      return results;
    }

    final db = _db!;
    final r = await db.query(
      'verses',
      columns: ['book_id', 'chapter', 'verse', 'translation'],
      where: 'translation LIKE ?',
      whereArgs: ['%$q%'],
      limit: limit,
      orderBy: 'book_id ASC, chapter ASC, verse ASC',
    );
    return r.map((m) {
      final bId = (m['book_id'] as String?) ?? '';
      return VerseSearchResult(
        bookId: bId,
        bookName: BookCatalog.nameById(bId),
        chapter: (m['chapter'] as int?) ?? 1,
        verse: (m['verse'] as int?) ?? 1,
        translation: (m['translation'] as String?) ?? '',
      );
    }).toList();
  }

  Future<GlobalSearchResult> globalSearch(String query, {int verseLimit = 40, int strongLimit = 20}) async {
    await initialize();
    final q = query.trim();
    if (q.isEmpty) {
      return const GlobalSearchResult(
        query: '',
        verses: [],
        greekEntries: [],
        hebrewEntries: [],
      );
    }

    final directRef = await parseDirectReference(q);

    String? forcedLang;
    int? forcedCode;
    final strongMatch = RegExp(r'^([GgHh])?\s*#?\s*(\d+)$').firstMatch(q);
    if (strongMatch != null) {
      final prefix = strongMatch.group(1)?.toUpperCase();
      forcedCode = int.tryParse(strongMatch.group(2) ?? '');
      if (prefix == 'G') forcedLang = 'greek';
      if (prefix == 'H') forcedLang = 'hebrew';
    }

    List<StrongEntry> greek = [];
    List<StrongEntry> hebrew = [];

    if (forcedLang == 'greek' && forcedCode != null) {
      final e = await getStrong('greek', forcedCode);
      if (e != null) greek = [e];
    } else if (forcedLang == 'hebrew' && forcedCode != null) {
      final e = await getStrong('hebrew', forcedCode);
      if (e != null) hebrew = [e];
    } else {
      final gFuture = searchStrong('greek', q);
      final hFuture = searchStrong('hebrew', q);
      final strongResults = await Future.wait([gFuture, hFuture]);
      greek = strongResults[0].take(strongLimit).toList();
      hebrew = strongResults[1].take(strongLimit).toList();
    }

    final verses = await searchVerses(q, limit: verseLimit);

    return GlobalSearchResult(
      query: q,
      directReference: directRef,
      verses: verses,
      greekEntries: greek,
      hebrewEntries: hebrew,
    );
  }

  // -------------------------------------------------------------------------
  // RESÚMENES BÍBLICOS Y BIOGRAFÍAS (v1.4.0)
  // -------------------------------------------------------------------------

  Future<List<BookSummary>> getAllBookSummaries() async {
    await initialize();
    if (_memoryMode) return [];
    final rows = await _db!.rawQuery('''
      SELECT 
        s.book_id,
        s.book_code,
        b.name AS book_name,
        s.testament,
        s.category,
        s.author_id,
        a.name_es AS author_name,
        a.strong_code,
        s.recipients,
        s.date_written,
        s.historical_context,
        s.key_themes,
        s.key_verse_ref,
        s.practical_application
      FROM book_summaries s
      LEFT JOIN books b ON b.rowid = s.book_id
      LEFT JOIN biblical_authors a ON a.author_id = s.author_id
      ORDER BY s.book_id ASC
    ''');
    return rows.map((r) => BookSummary.fromMap(r)).toList();
  }

  Future<BookSummary?> getBookSummaryByCode(String bookCode) async {
    await initialize();
    if (_memoryMode) return null;
    final rows = await _db!.rawQuery('''
      SELECT 
        s.book_id,
        s.book_code,
        b.name AS book_name,
        s.testament,
        s.category,
        s.author_id,
        a.name_es AS author_name,
        a.strong_code,
        s.recipients,
        s.date_written,
        s.historical_context,
        s.key_themes,
        s.key_verse_ref,
        s.practical_application
      FROM book_summaries s
      LEFT JOIN books b ON b.rowid = s.book_id
      LEFT JOIN biblical_authors a ON a.author_id = s.author_id
      WHERE s.book_code = ? OR b.id = ?
      LIMIT 1
    ''', [bookCode, bookCode]);
    if (rows.isEmpty) return null;
    return BookSummary.fromMap(rows.first);
  }

  Future<BookSummary?> getBookSummaryById(int bookId) async {
    await initialize();
    if (_memoryMode) return null;
    final rows = await _db!.rawQuery('''
      SELECT 
        s.book_id,
        s.book_code,
        b.name AS book_name,
        s.testament,
        s.category,
        s.author_id,
        a.name_es AS author_name,
        a.strong_code,
        s.recipients,
        s.date_written,
        s.historical_context,
        s.key_themes,
        s.key_verse_ref,
        s.practical_application
      FROM book_summaries s
      LEFT JOIN books b ON b.rowid = s.book_id
      LEFT JOIN biblical_authors a ON a.author_id = s.author_id
      WHERE s.book_id = ?
      LIMIT 1
    ''', [bookId]);
    if (rows.isEmpty) return null;
    return BookSummary.fromMap(rows.first);
  }

  Future<List<BiblicalAuthor>> getAllBiblicalAuthors() async {
    await initialize();
    if (_memoryMode) return [];
    final rows = await _db!.query('biblical_authors', orderBy: 'author_id ASC');
    return rows.map((r) => BiblicalAuthor.fromMap(r)).toList();
  }

  Future<BiblicalAuthor?> getBiblicalAuthorById(int authorId) async {
    await initialize();
    if (_memoryMode) return null;
    final rows = await _db!.query(
      'biblical_authors',
      where: 'author_id = ?',
      whereArgs: [authorId],
      limit: 1,
    );
    if (rows.isEmpty) return null;
    return BiblicalAuthor.fromMap(rows.first);
  }

  Future<List<BookSummary>> getBooksByAuthorId(int authorId) async {
    await initialize();
    if (_memoryMode) return [];
    final rows = await _db!.rawQuery('''
      SELECT 
        s.book_id,
        s.book_code,
        b.name AS book_name,
        s.testament,
        s.category,
        s.author_id,
        a.name_es AS author_name,
        a.strong_code,
        s.recipients,
        s.date_written,
        s.historical_context,
        s.key_themes,
        s.key_verse_ref,
        s.practical_application
      FROM book_summaries s
      LEFT JOIN books b ON b.rowid = s.book_id
      LEFT JOIN biblical_authors a ON a.author_id = s.author_id
      WHERE s.author_id = ?
      ORDER BY s.book_id ASC
    ''', [authorId]);
    return rows.map((r) => BookSummary.fromMap(r)).toList();
  }

  // -------------------------------------------------------------------------
  // FASE 4 (v1.5.0): REFERENCIAS CRUZADAS (TSK) Y VISTAS PARALELAS
  // -------------------------------------------------------------------------

  List<BibleTranslation>? _cachedTranslations;

  /// Consulta las referencias cruzadas TSK de un versículo ordenadas por relevancia (`votes DESC`),
  /// hidratadas con la vista previa RV1960 del versículo destino mediante LEFT JOIN indexado.
  Future<List<CrossReferenceItem>> getCrossReferencesForVerse(
    int verseId, {
    int limit = 40,
    String? testamentFilter, // null/'all', 'ot', 'nt', 'at_nt'
    bool onlyHighRelevance = false,
  }) async {
    await initialize();
    if (_memoryMode) return const [];
    final db = _db!;
    try {
      final whereClauses = <String>['cr.from_verse_id = ?'];
      final args = <Object?>[verseId];

      if (testamentFilter == 'ot') {
        whereClauses.add('tb.testament = 1');
      } else if (testamentFilter == 'nt') {
        whereClauses.add('tb.testament = 2');
      } else if (testamentFilter == 'at_nt') {
        whereClauses.add("cr.relation_scope = 'at_nt'");
      }

      if (onlyHighRelevance) {
        whereClauses.add('cr.votes >= 5');
      }

      args.add(limit);

      final rows = await db.rawQuery('''
        SELECT
          cr.id,
          cr.from_verse_id,
          cr.to_book_id,
          cr.to_chapter,
          cr.to_verse_start,
          cr.to_verse_end,
          cr.votes,
          cr.relation_scope,
          tv.translation AS preview_text,
          tb.testament AS to_testament
        FROM cross_references cr
        LEFT JOIN verses tv
          ON tv.book_id = cr.to_book_id
         AND tv.chapter = cr.to_chapter
         AND tv.verse = cr.to_verse_start
        LEFT JOIN books tb
          ON tb.id = cr.to_book_id
        WHERE ${whereClauses.join(' AND ')}
        ORDER BY cr.votes DESC, cr.id ASC
        LIMIT ?
      ''', args);

      return rows.map((r) => CrossReferenceItem.fromMap(r)).toList();
    } catch (e) {
      if (kDebugMode) debugPrint('[DatabaseService] Error getCrossReferencesForVerse: $e');
      return const [];
    }
  }

  /// Retorna en un solo GROUP BY cuántas referencias cruzadas tiene cada versículo del capítulo (< 3 ms).
  Future<Map<int, int>> getCrossReferenceCountsForChapter(String bookId, int chapter) async {
    await initialize();
    if (_memoryMode) return const {};
    final db = _db!;
    try {
      final rows = await db.rawQuery('''
        SELECT v.verse AS verse_num, COUNT(cr.id) AS cnt
        FROM verses v
        JOIN cross_references cr ON cr.from_verse_id = v.id
        WHERE v.book_id = ? AND v.chapter = ?
        GROUP BY v.verse
      ''', [bookId, chapter]);

      final map = <int, int>{};
      for (final r in rows) {
        final vNum = (r['verse_num'] as num?)?.toInt();
        final cnt = (r['cnt'] as num?)?.toInt() ?? 0;
        if (vNum != null && cnt > 0) {
          map[vNum] = cnt;
        }
      }
      return map;
    } catch (e) {
      if (kDebugMode) debugPrint('[DatabaseService] Error getCrossReferenceCountsForChapter: $e');
      return const {};
    }
  }

  /// Carga un rango continuo de versículos (`startVerse..endVerse`) con todos sus tokens interlineales.
  Future<List<Verse>> getVerseRange(
    String bookId,
    int chapter,
    int startVerse,
    int endVerse,
  ) async {
    await initialize();
    final safeEnd = endVerse < startVerse ? startVerse : endVerse;
    if (_memoryMode) {
      final list = _memVerses
          .where((v) =>
              v.bookId == bookId &&
              v.chapter == chapter &&
              v.verse >= startVerse &&
              v.verse <= safeEnd)
          .toList()
        ..sort((a, b) => a.verse.compareTo(b.verse));
      return list;
    }

    final db = _db!;
    final vRows = await db.query(
      'verses',
      where: 'book_id = ? AND chapter = ? AND verse >= ? AND verse <= ?',
      whereArgs: [bookId, chapter, startVerse, safeEnd],
      orderBy: 'verse ASC',
    );
    if (vRows.isEmpty) return const [];

    final verseIds = vRows.map((r) => r['id'] as int).toList();
    final placeholders = List.filled(verseIds.length, '?').join(',');
    final wRows = await db.rawQuery(
      'SELECT id, verse_id, position, strong_code, language, lemma, surface, parsing, translation '
      'FROM words WHERE verse_id IN ($placeholders) ORDER BY verse_id ASC, position ASC',
      verseIds,
    );

    final Map<int, List<WordToken>> wordsByVerse = {};
    for (final w in wRows) {
      final token = WordToken.fromMap(w);
      wordsByVerse.putIfAbsent(token.verseId, () => <WordToken>[]).add(token);
    }

    return vRows.map((vm) {
      final vid = vm['id'] as int;
      return Verse(
        id: vid,
        bookId: (vm['book_id'] as String?) ?? '',
        chapter: (vm['chapter'] as int?) ?? 0,
        verse: (vm['verse'] as int?) ?? 0,
        translation: (vm['translation'] as String?) ?? '',
        words: wordsByVerse[vid] ?? const <WordToken>[],
      );
    }).toList();
  }

  /// Retorna el catálogo completo de traducciones disponibles (9 capas ordenadas).
  Future<List<BibleTranslation>> getAvailableTranslations() async {
    if (_cachedTranslations != null) return _cachedTranslations!;
    await initialize();
    if (_memoryMode) {
      _cachedTranslations = BibleTranslation.defaultCatalog;
      return _cachedTranslations!;
    }
    final db = _db!;
    try {
      final rows = await db.query('translations', orderBy: 'sort_order ASC');
      if (rows.isEmpty) {
        _cachedTranslations = BibleTranslation.defaultCatalog;
      } else {
        _cachedTranslations = rows.map((r) => BibleTranslation.fromMap(r)).toList();
      }
      return _cachedTranslations!;
    } catch (_) {
      _cachedTranslations = BibleTranslation.defaultCatalog;
      return _cachedTranslations!;
    }
  }

  /// Carga en bloque los textos de una traducción física para todo un capítulo (`verseNumber -> text`).
  /// Si `translationCode` es virtual (`rv60`, `literal`, `original`), retorna mapa vacío porque se construyen desde `Verse`.
  Future<Map<int, String>> getChapterTranslationTexts(
    String bookId,
    int chapter,
    String translationCode,
  ) async {
    if (translationCode == 'rv60' ||
        translationCode == 'literal' ||
        translationCode == 'original') {
      return const {};
    }
    await initialize();
    if (_memoryMode) return const {};
    final db = _db!;
    try {
      final rows = await db.rawQuery('''
        SELECT v.verse AS verse_num, vt.text AS trans_text
        FROM verses v
        JOIN verse_translations vt ON vt.verse_id = v.id
        WHERE v.book_id = ? AND v.chapter = ? AND vt.translation_code = ?
        ORDER BY v.verse ASC
      ''', [bookId, chapter, translationCode]);

      final result = <int, String>{};
      for (final r in rows) {
        final vNum = (r['verse_num'] as num?)?.toInt();
        final txt = (r['trans_text'] as String?) ?? '';
        if (vNum != null && txt.isNotEmpty) {
          result[vNum] = txt;
        }
      }
      return result;
    } catch (e) {
      if (kDebugMode) debugPrint('[DatabaseService] Error getChapterTranslationTexts: $e');
      return const {};
    }
  }

  /// Carga todas las traducciones disponibles para un versículo individual (para `ParallelCompareSheet`).
  Future<ParallelVerseBundle> getParallelVerseBundle(Verse verse) async {
    await initialize();
    final texts = <String, String>{
      'rv60': verse.translation,
      'literal': ParallelVerseBundle.buildLiteralText(verse),
      'original': ParallelVerseBundle.buildOriginalText(verse),
    };
    if (_memoryMode) {
      return ParallelVerseBundle(baseVerse: verse, texts: texts);
    }
    final db = _db!;
    try {
      final rows = await db.query(
        'verse_translations',
        columns: ['translation_code', 'text'],
        where: 'verse_id = ?',
        whereArgs: [verse.id],
      );
      for (final r in rows) {
        final code = (r['translation_code'] as String?) ?? '';
        final txt = (r['text'] as String?) ?? '';
        if (code.isNotEmpty && txt.isNotEmpty) {
          texts[code] = txt;
        }
      }
    } catch (e) {
      if (kDebugMode) debugPrint('[DatabaseService] Error getParallelVerseBundle: $e');
    }
    return ParallelVerseBundle(baseVerse: verse, texts: texts);
  }

  // -------------------------------------------------------------------------
  // PLAN DE LECTURA ANUAL (v1.6.0): 365 DÍAS Y PREGUNTAS '¿QUÉ ENTENDISTE?'
  // -------------------------------------------------------------------------

  List<ReadingPlan>? _cachedReadingPlans;
  final Map<String, List<ReadingPlanDay>> _cachedPlanDays = {};

  Future<List<ReadingPlan>> getReadingPlans() async {
    if (_cachedReadingPlans != null) return _cachedReadingPlans!;
    await initialize();
    if (_memoryMode) {
      _cachedReadingPlans = ReadingPlan.defaultCatalog;
      return _cachedReadingPlans!;
    }
    final db = _db!;
    try {
      final rows = await db.query('reading_plans', orderBy: 'plan_id DESC');
      if (rows.isEmpty) {
        _cachedReadingPlans = ReadingPlan.defaultCatalog;
      } else {
        final list = rows.map((r) => ReadingPlan.fromMap(r)).toList();
        // Garantizar canonical_365 primero por defecto
        list.sort((a, b) {
          if (a.planId == 'canonical_365') return -1;
          if (b.planId == 'canonical_365') return 1;
          return a.planId.compareTo(b.planId);
        });
        _cachedReadingPlans = list;
      }
      return _cachedReadingPlans!;
    } catch (e) {
      if (kDebugMode) debugPrint('[DatabaseService] Error getReadingPlans: $e');
      _cachedReadingPlans = ReadingPlan.defaultCatalog;
      return _cachedReadingPlans!;
    }
  }

  Future<List<ReadingPlanDay>> getReadingPlanDays(String planId) async {
    if (_cachedPlanDays.containsKey(planId)) {
      return _cachedPlanDays[planId]!;
    }
    await initialize();
    if (_memoryMode) {
      final fallback = _buildMemoryFallbackDays(planId);
      _cachedPlanDays[planId] = fallback;
      return fallback;
    }
    final db = _db!;
    try {
      final rows = await db.query(
        'reading_plan_days',
        where: 'plan_id = ?',
        whereArgs: [planId],
        orderBy: 'day_number ASC',
      );
      final list = rows.map((r) => ReadingPlanDay.fromMap(r)).toList();
      if (list.isNotEmpty) {
        _cachedPlanDays[planId] = list;
        return list;
      }
      return _buildMemoryFallbackDays(planId);
    } catch (e) {
      if (kDebugMode) debugPrint('[DatabaseService] Error getReadingPlanDays: $e');
      return _buildMemoryFallbackDays(planId);
    }
  }

  Future<ReadingPlanDay?> getReadingPlanDay(String planId, int dayNumber) async {
    final days = await getReadingPlanDays(planId);
    for (final d in days) {
      if (d.dayNumber == dayNumber) return d;
    }
    return null;
  }

  Future<List<ComprehensionQuestion>> getReadingPlanQuestions(
    String planId,
    int dayNumber,
  ) async {
    await initialize();
    if (_memoryMode) {
      return _buildMemoryFallbackQuestions(planId, dayNumber);
    }
    final db = _db!;
    try {
      final rows = await db.query(
        'reading_plan_questions',
        where: 'plan_id = ? AND day_number = ?',
        whereArgs: [planId, dayNumber],
        orderBy: 'question_order ASC',
      );
      if (rows.isEmpty) {
        return _buildMemoryFallbackQuestions(planId, dayNumber);
      }
      return rows.map((r) => ComprehensionQuestion.fromMap(r)).toList();
    } catch (e) {
      if (kDebugMode) {
        debugPrint('[DatabaseService] Error getReadingPlanQuestions: $e');
      }
      return _buildMemoryFallbackQuestions(planId, dayNumber);
    }
  }

  /// Respaldo determinístico de 365 días / 1.189 capítulos exactos para modo memoria/pruebas host.
  List<ReadingPlanDay> _buildMemoryFallbackDays(String planId) {
    final allChapters = <MapEntry<String, int>>[];
    for (final b in BookCatalog.all) {
      for (int ch = 1; ch <= b.chapters; ch++) {
        allChapters.add(MapEntry(b.id, ch));
      }
    }
    // 271 días de 3 capítulos + 94 días de 4 capítulos = 1.189 capítulos exactos
    final days = <ReadingPlanDay>[];
    int cursor = 0;
    for (int d = 1; d <= 365; d++) {
      final count = d <= 94 ? 4 : 3;
      final slice = allChapters.sublist(cursor, cursor + count);
      cursor += count;
      final grouped = <ReadingPassageRef>[];
      for (final entry in slice) {
        if (grouped.isNotEmpty && grouped.last.bookId == entry.key) {
          grouped[grouped.length - 1] = ReadingPassageRef(
            bookId: entry.key,
            chapters: [...grouped.last.chapters, entry.value],
          );
        } else {
          grouped.add(ReadingPassageRef(
            bookId: entry.key,
            chapters: [entry.value],
          ));
        }
      }
      final label = grouped.map((g) => g.formattedLabel).join('; ');
      final firstBook = BookCatalog.nameById(slice.first.key);
      days.add(ReadingPlanDay(
        id: d,
        planId: planId,
        dayNumber: d,
        title: '$firstBook — Lectura del Día $d',
        passagesLabel: label,
        passages: grouped,
        estimatedMinutes: 11,
        reflectionPrompt:
            '¿Qué verdad práctica de $label deseas aplicar hoy a tu vida?',
        keyVerseRef: '${slice.first.key} ${slice.first.value}:1',
      ));
    }
    return days;
  }

  List<ComprehensionQuestion> _buildMemoryFallbackQuestions(
    String planId,
    int dayNumber,
  ) {
    return [
      ComprehensionQuestion(
        id: dayNumber * 10 + 1,
        planId: planId,
        dayNumber: dayNumber,
        questionOrder: 1,
        questionText:
            '¿En qué día de la creación formó Dios al hombre y a la mujer a su imagen y semejanza?',
        options: const ['Día cuarto', 'Día quinto', 'Día sexto', 'Día séptimo'],
        correctIndex: 2,
        explanation:
            'En Génesis 1:26-31 Dios crea al ser humano a su imagen en el sexto día y ve que todo era bueno en gran manera.',
        verseRef: 'Gn 1:27',
      ),
      ComprehensionQuestion(
        id: dayNumber * 10 + 2,
        planId: planId,
        dayNumber: dayNumber,
        questionOrder: 2,
        questionText:
            '¿Cuál fue la primera promesa de redención (protoevangelio) declarada por Dios tras la caída en Génesis 3?',
        options: const [
          'El arco iris en las nubes',
          'La simiente de la mujer herirá la cabeza de la serpiente',
          'El pacto con Abraham',
          'El arca de Noé',
        ],
        correctIndex: 1,
        explanation:
            'Génesis 3:15 anuncia que la simiente de la mujer herirá la cabeza de la serpiente.',
        verseRef: 'Gn 3:15',
      ),
    ];
  }
}
