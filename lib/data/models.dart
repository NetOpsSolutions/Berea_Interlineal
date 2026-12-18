import 'book_catalog.dart';

class Book {
  final String id;
  final String name;
  final int testament;
  final int chapters;
  const Book({required this.id, required this.name, required this.testament, required this.chapters});
  factory Book.fromMap(Map<String, Object?> m) => Book(
        id: (m['id'] as String?) ?? '',
        name: (m['name'] as String?) ?? '',
        testament: (m['testament'] as int?) ?? 0,
        chapters: (m['chapters'] as int?) ?? 0,
      );
  Map<String, Object?> toMap() => {'id': id, 'name': name, 'testament': testament, 'chapters': chapters};
}

class Verse {
  final int id;
  final String bookId;
  final int chapter;
  final int verse;
  final String translation;
  final List<WordToken> words;
  const Verse({required this.id, required this.bookId, required this.chapter, required this.verse,
      required this.translation, required this.words});
}

class WordToken {
  final int id;
  final int verseId;
  final int position;
  final int? strongCode;
  final String language;
  final String lemma;
  final String surface;
  final String parsing;
  final String translation;
  const WordToken({required this.id, required this.verseId, required this.position, required this.strongCode,
      required this.language, required this.lemma, required this.surface, required this.parsing,
      required this.translation});
  factory WordToken.fromMap(Map<String, Object?> m) => WordToken(
        id: (m['id'] as int?) ?? 0,
        verseId: (m['verse_id'] as int?) ?? 0,
        position: (m['position'] as int?) ?? 0,
        strongCode: m['strong_code'] as int?,
        language: (m['language'] as String?) ?? '',
        lemma: (m['lemma'] as String?) ?? '',
        surface: (m['surface'] as String?) ?? '',
        parsing: (m['parsing'] as String?) ?? '',
        translation: (m['translation'] as String?) ?? '',
      );
}

class StrongEntry {
  final String language;
  final int code;
  final String lemma;
  final String pronunciation;
  final String derivation;
  final String definition;
  final String rvDefinition;
  final String stepbible;
  final String similarities;
  final String compareCodes;
  final String derivedCodes;

  const StrongEntry({
    required this.language,
    required this.code,
    required this.lemma,
    required this.pronunciation,
    required this.derivation,
    required this.definition,
    required this.rvDefinition,
    required this.stepbible,
    this.similarities = '',
    this.compareCodes = '',
    this.derivedCodes = '',
  });

  factory StrongEntry.fromMap(Map<String, Object?> m) => StrongEntry(
        language: (m['language'] as String?) ?? '',
        code: (m['code'] as int?) ?? 0,
        lemma: (m['lemma'] as String?) ?? '',
        pronunciation: (m['pronunciation'] as String?) ?? '',
        derivation: (m['derivation'] as String?) ?? '',
        definition: (m['definition'] as String?) ?? '',
        rvDefinition: (m['rv_definition'] as String?) ?? '',
        stepbible: (m['stepbible'] as String?) ?? '',
        similarities: (m['similarities'] as String?) ?? '',
        compareCodes: (m['compare_codes'] as String?) ?? '',
        derivedCodes: (m['derived_codes'] as String?) ?? '',
      );

  Map<String, Object?> toMap() => {
        'language': language,
        'code': code,
        'lemma': lemma,
        'pronunciation': pronunciation,
        'derivation': derivation,
        'definition': definition,
        'rv_definition': rvDefinition,
        'stepbible': stepbible,
        'similarities': similarities,
        'compare_codes': compareCodes,
        'derived_codes': derivedCodes,
      };
}

class StrongRelationItem {
  final String language;
  final int code;
  final String lemma;
  final String pronunciation;
  final String relationType; // 'derives_from', 'parent_of', 'compares_with', 'synonym'

  const StrongRelationItem({
    required this.language,
    required this.code,
    required this.lemma,
    required this.pronunciation,
    required this.relationType,
  });

  factory StrongRelationItem.fromMap(Map<String, Object?> m) => StrongRelationItem(
        language: (m['language'] as String?) ?? '',
        code: (m['code'] as int?) ?? 0,
        lemma: (m['lemma'] as String?) ?? '',
        pronunciation: (m['pronunciation'] as String?) ?? '',
        relationType: (m['relation_type'] as String?) ?? '',
      );
}

class Occurrence {
  final String language;
  final int strongCode;
  final String bookId;
  final int verses;
  final int occurrences;
  const Occurrence({required this.language, required this.strongCode, required this.bookId,
      required this.verses, required this.occurrences});
  factory Occurrence.fromMap(Map<String, Object?> m) => Occurrence(
        language: (m['language'] as String?) ?? '',
        strongCode: (m['strong_code'] as int?) ?? 0,
        bookId: (m['book_id'] as String?) ?? '',
        verses: (m['verses'] as int?) ?? 0,
        occurrences: (m['occurrences'] as int?) ?? 0,
      );
}

class VerseSearchResult {
  final String bookId;
  final String bookName;
  final int chapter;
  final int verse;
  final String translation;

  const VerseSearchResult({
    required this.bookId,
    required this.bookName,
    required this.chapter,
    required this.verse,
    required this.translation,
  });

  String get reference => '$bookName $chapter:$verse';
}

class GlobalSearchResult {
  final String query;
  final VerseSearchResult? directReference;
  final List<VerseSearchResult> verses;
  final List<StrongEntry> greekEntries;
  final List<StrongEntry> hebrewEntries;

  const GlobalSearchResult({
    required this.query,
    this.directReference,
    required this.verses,
    required this.greekEntries,
    required this.hebrewEntries,
  });

  int get totalCount =>
      (directReference != null ? 1 : 0) +
      verses.length +
      greekEntries.length +
      hebrewEntries.length;

  bool get isEmpty => totalCount == 0;
}

class BiblicalAuthor {
  final int authorId;
  final String nameEs;
  final String nameOriginal;
  final String? strongCode;
  final String era;
  final String occupation;
  final String callingVerse;
  final String biography;

  const BiblicalAuthor({
    required this.authorId,
    required this.nameEs,
    required this.nameOriginal,
    this.strongCode,
    required this.era,
    required this.occupation,
    required this.callingVerse,
    required this.biography,
  });

  factory BiblicalAuthor.fromMap(Map<String, Object?> m) => BiblicalAuthor(
        authorId: (m['author_id'] as int?) ?? 0,
        nameEs: (m['name_es'] as String?) ?? '',
        nameOriginal: (m['name_original'] as String?) ?? '',
        strongCode: m['strong_code'] as String?,
        era: (m['era'] as String?) ?? '',
        occupation: (m['occupation'] as String?) ?? '',
        callingVerse: (m['calling_verse'] as String?) ?? '',
        biography: (m['biography'] as String?) ?? '',
      );

  Map<String, Object?> toMap() => {
        'author_id': authorId,
        'name_es': nameEs,
        'name_original': nameOriginal,
        'strong_code': strongCode,
        'era': era,
        'occupation': occupation,
        'calling_verse': callingVerse,
        'biography': biography,
      };
}

class BookSummary {
  final int bookId;
  final String bookCode;
  final String bookName;
  final String testament;
  final String category;
  final int authorId;
  final String authorName;
  final String? authorStrongCode;
  final String recipients;
  final String dateWritten;
  final String historicalContext;
  final String keyThemes;
  final String keyVerseRef;
  final String practicalApplication;

  const BookSummary({
    required this.bookId,
    required this.bookCode,
    required this.bookName,
    required this.testament,
    required this.category,
    required this.authorId,
    required this.authorName,
    this.authorStrongCode,
    required this.recipients,
    required this.dateWritten,
    required this.historicalContext,
    required this.keyThemes,
    required this.keyVerseRef,
    required this.practicalApplication,
  });

  factory BookSummary.fromMap(Map<String, Object?> m) => BookSummary(
        bookId: (m['book_id'] as int?) ?? 0,
        bookCode: (m['book_code'] as String?) ?? '',
        bookName: (m['book_name'] as String?) ?? (m['name'] as String?) ?? '',
        testament: (m['testament'] as String?) ?? '',
        category: (m['category'] as String?) ?? '',
        authorId: (m['author_id'] as int?) ?? 0,
        authorName: (m['author_name'] as String?) ?? (m['name_es'] as String?) ?? '',
        authorStrongCode: m['strong_code'] as String?,
        recipients: (m['recipients'] as String?) ?? '',
        dateWritten: (m['date_written'] as String?) ?? '',
        historicalContext: (m['historical_context'] as String?) ?? '',
        keyThemes: (m['key_themes'] as String?) ?? '',
        keyVerseRef: (m['key_verse_ref'] as String?) ?? '',
        practicalApplication: (m['practical_application'] as String?) ?? '',
      );

  Map<String, Object?> toMap() => {
        'book_id': bookId,
        'book_code': bookCode,
        'book_name': bookName,
        'testament': testament,
        'category': category,
        'author_id': authorId,
        'author_name': authorName,
        'author_strong_code': authorStrongCode,
        'recipients': recipients,
        'date_written': dateWritten,
        'historical_context': historicalContext,
        'key_themes': keyThemes,
        'key_verse_ref': keyVerseRef,
        'practical_application': practicalApplication,
      };
}

// ---------------------------------------------------------------------------
// FASE 4 (v1.4.5): Referencias Cruzadas (TSK) y Vistas Paralelas
// ---------------------------------------------------------------------------

class CrossReferenceItem {
  final int id;
  final int fromVerseId;
  final String toBookId;
  final int toChapter;
  final int toVerseStart;
  final int toVerseEnd;
  final int votes;
  final String relationScope; // 'at_nt', 'sinoptico', 'mismo_libro', 'general'
  final String? previewText;
  final int? toTestament;

  const CrossReferenceItem({
    required this.id,
    required this.fromVerseId,
    required this.toBookId,
    required this.toChapter,
    required this.toVerseStart,
    required this.toVerseEnd,
    required this.votes,
    required this.relationScope,
    this.previewText,
    this.toTestament,
  });

  bool get isRange => toVerseEnd > toVerseStart;
  bool get isCrossTestament => relationScope == 'at_nt';

  String get toBookName => BookCatalog.nameById(toBookId);

  String get formattedRef {
    if (isRange) {
      return '$toBookName $toChapter:$toVerseStart-$toVerseEnd';
    }
    return '$toBookName $toChapter:$toVerseStart';
  }

  String get scopeLabel {
    switch (relationScope) {
      case 'at_nt':
        return 'AT ↔ NT';
      case 'sinoptico':
        return 'Sinóptico';
      case 'mismo_libro':
        return 'Mismo libro';
      default:
        return 'Paralelo';
    }
  }

  factory CrossReferenceItem.fromMap(Map<String, Object?> m) {
    final start = (m['to_verse_start'] as num?)?.toInt() ?? 1;
    final end = (m['to_verse_end'] as num?)?.toInt() ?? start;
    return CrossReferenceItem(
      id: (m['id'] as num?)?.toInt() ?? 0,
      fromVerseId: (m['from_verse_id'] as num?)?.toInt() ?? 0,
      toBookId: (m['to_book_id'] as String?) ?? '',
      toChapter: (m['to_chapter'] as num?)?.toInt() ?? 1,
      toVerseStart: start,
      toVerseEnd: end < start ? start : end,
      votes: (m['votes'] as num?)?.toInt() ?? 0,
      relationScope: (m['relation_scope'] as String?) ?? 'general',
      previewText: m['preview_text'] as String?,
      toTestament: (m['to_testament'] as num?)?.toInt(),
    );
  }

  Map<String, Object?> toMap() => {
        'id': id,
        'from_verse_id': fromVerseId,
        'to_book_id': toBookId,
        'to_chapter': toChapter,
        'to_verse_start': toVerseStart,
        'to_verse_end': toVerseEnd,
        'votes': votes,
        'relation_scope': relationScope,
        'preview_text': previewText,
        'to_testament': toTestament,
      };
}

class BibleTranslation {
  final String code;
  final String name;
  final String shortName;
  final String language; // 'es', 'en', 'gr', 'he_gr'
  final String scope; // 'all' | 'ot'
  final bool isVirtual;
  final String license;
  final String description;
  final int sortOrder;

  const BibleTranslation({
    required this.code,
    required this.name,
    required this.shortName,
    required this.language,
    this.scope = 'all',
    this.isVirtual = false,
    this.license = '',
    this.description = '',
    this.sortOrder = 0,
  });

  bool get isOtOnly => scope == 'ot';
  bool get isGreekScript => language == 'gr';
  bool get isOriginalScript => language == 'he_gr';
  bool get isSpanish => language == 'es';
  bool get isEnglish => language == 'en';

  String get groupLabel {
    if (language == 'es') return 'Español';
    if (language == 'he_gr' || language == 'gr') return 'Lenguas Originales / LXX';
    return 'Inglés';
  }

  factory BibleTranslation.fromMap(Map<String, Object?> m) => BibleTranslation(
        code: (m['code'] as String?) ?? '',
        name: (m['name'] as String?) ?? '',
        shortName: (m['short_name'] as String?) ?? '',
        language: (m['language'] as String?) ?? 'es',
        scope: (m['scope'] as String?) ?? 'all',
        isVirtual: ((m['is_virtual'] as num?)?.toInt() ?? 0) == 1,
        license: (m['license'] as String?) ?? '',
        description: (m['description'] as String?) ?? '',
        sortOrder: (m['sort_order'] as num?)?.toInt() ?? 0,
      );

  Map<String, Object?> toMap() => {
        'code': code,
        'name': name,
        'short_name': shortName,
        'language': language,
        'scope': scope,
        'is_virtual': isVirtual ? 1 : 0,
        'license': license,
        'description': description,
        'sort_order': sortOrder,
      };

  static const List<BibleTranslation> defaultCatalog = [
    BibleTranslation(
      code: 'rv60',
      name: 'Reina-Valera 1960',
      shortName: 'RV60',
      language: 'es',
      scope: 'all',
      isVirtual: true,
      license: 'Base de Berea Interlineal',
      description: 'Texto clásico de referencia en español de la familia Reina-Valera.',
      sortOrder: 1,
    ),
    BibleTranslation(
      code: 'literal',
      name: 'Literal Interlineal',
      shortName: 'LITERAL',
      language: 'es',
      scope: 'all',
      isVirtual: true,
      license: 'Generado desde léxico interlineal',
      description: 'Traducción directa palabra por palabra desde el texto hebreo (BHS) y griego koiné.',
      sortOrder: 2,
    ),
    BibleTranslation(
      code: 'original',
      name: 'Texto Original (BHS / Koiné)',
      shortName: 'ORIGINAL',
      language: 'he_gr',
      scope: 'all',
      isVirtual: true,
      license: 'Dominio Público',
      description: 'Lectura limpia del manuscrito original en Hebreo Bíblico (AT, RTL) y Griego Koiné (NT, LTR).',
      sortOrder: 3,
    ),
    BibleTranslation(
      code: 'ssee1569',
      name: 'Biblia del Oso (1569)',
      shortName: 'OSO 1569',
      language: 'es',
      scope: 'all',
      isVirtual: false,
      license: 'Dominio Público',
      description: 'Primera traducción completa de la Biblia al castellano desde lenguas originales por Casiodoro de Reina (1569).',
      sortOrder: 4,
    ),
    BibleTranslation(
      code: 'rv1602',
      name: 'Reina-Valera 1602 (del Cántaro)',
      shortName: 'RV1602',
      language: 'es',
      scope: 'all',
      isVirtual: false,
      license: 'Dominio Público',
      description: 'Primera revisión clásica de la Biblia del Oso realizada por Cipriano de Valera en Ámsterdam (1602).',
      sortOrder: 5,
    ),
    BibleTranslation(
      code: 'rv1909',
      name: 'Reina-Valera 1909',
      shortName: 'RV1909',
      language: 'es',
      scope: 'all',
      isVirtual: false,
      license: 'Dominio Público',
      description: 'Revisión clásica de 1909 de la tradición Reina-Valera para contraste histórico con RV1960.',
      sortOrder: 6,
    ),
    BibleTranslation(
      code: 'vbl',
      name: 'Versión Biblia Libre (VBL)',
      shortName: 'VBL',
      language: 'es',
      scope: 'all',
      isVirtual: false,
      license: 'CC BY-SA 4.0',
      description: 'Traducción contemporánea, clara y libre en español actual para contrastar pasajes complejos.',
      sortOrder: 7,
    ),
    BibleTranslation(
      code: 'lxx',
      name: 'Septuaginta (LXX)',
      shortName: 'LXX',
      language: 'gr',
      scope: 'ot',
      isVirtual: false,
      license: 'Dominio Público',
      description: 'Antiguo Testamento en griego koiné (Los Setenta) usado en el siglo I; vital para citas del AT en el NT.',
      sortOrder: 8,
    ),
    BibleTranslation(
      code: 'kjv',
      name: 'King James Version (KJV)',
      shortName: 'KJV',
      language: 'en',
      scope: 'all',
      isVirtual: false,
      license: 'Dominio Público (1769)',
      description: 'Traducción inglesa clásica de 1769; puente directo con las definiciones originales de James Strong (1890).',
      sortOrder: 9,
    ),
  ];

  static BibleTranslation byCode(String code, {List<BibleTranslation>? catalog}) {
    final list = catalog ?? defaultCatalog;
    for (final t in list) {
      if (t.code == code) return t;
    }
    return defaultCatalog.first;
  }
}

class ParallelVerseBundle {
  final Verse baseVerse;
  final Map<String, String> texts;

  const ParallelVerseBundle({
    required this.baseVerse,
    required this.texts,
  });

  static String buildLiteralText(Verse verse) {
    final parts = verse.words
        .map((w) => w.translation.trim())
        .where((s) => s.isNotEmpty)
        .toList();
    return parts.join(' ');
  }

  static String buildOriginalText(Verse verse) {
    final parts = verse.words
        .map((w) => w.surface.trim())
        .where((s) => s.isNotEmpty)
        .toList();
    return parts.join(' ');
  }

  String? textFor(String code) {
    if (code == 'rv60') return baseVerse.translation;
    if (code == 'literal') {
      final lit = buildLiteralText(baseVerse);
      return lit.isNotEmpty ? lit : baseVerse.translation;
    }
    if (code == 'original') {
      final orig = buildOriginalText(baseVerse);
      return orig.isNotEmpty ? orig : null;
    }
    return texts[code];
  }
}

