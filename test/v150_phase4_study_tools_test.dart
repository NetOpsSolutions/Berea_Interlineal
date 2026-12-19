import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:berea_interlineal/core/theme.dart';
import 'package:berea_interlineal/core/tour/tour_steps_factory.dart';
import 'package:berea_interlineal/data/models.dart';
import 'package:berea_interlineal/data/study_service.dart';
import 'package:berea_interlineal/features/authors/author_detail_screen.dart';
import 'package:berea_interlineal/features/bible/parallel_compare_sheet.dart';
import 'package:berea_interlineal/features/bible/quick_verse_modal_sheet.dart';
import 'package:berea_interlineal/features/dictionary/strong_detail_screen.dart';
import 'package:berea_interlineal/features/summaries/book_summary_sheet.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('v1.5.0 Fase 4 — Modelos TSK y Traducciones Paralelas', () {
    test('CrossReferenceItem formatea versículos individuales y rangos correctamente', () {
      final single = CrossReferenceItem.fromMap({
        'id': 1,
        'from_verse_id': 26046,
        'to_book_id': 'Gn',
        'to_chapter': 1,
        'to_verse_start': 1,
        'to_verse_end': 1,
        'votes': 120,
        'relation_scope': 'at_nt',
        'preview_text': 'En el principio creó Dios los cielos y la tierra.',
        'to_testament': 1,
      });

      expect(single.formattedRef, equals('Génesis 1:1'));
      expect(single.isRange, isFalse);
      expect(single.isCrossTestament, isTrue);
      expect(single.scopeLabel, equals('AT ↔ NT'));

      final range = CrossReferenceItem.fromMap({
        'id': 2,
        'from_verse_id': 100,
        'to_book_id': 'Is',
        'to_chapter': 53,
        'to_verse_start': 4,
        'to_verse_end': 6,
        'votes': 85,
        'relation_scope': 'at_nt',
      });

      expect(range.formattedRef, equals('Isaías 53:4-6'));
      expect(range.isRange, isTrue);
      expect(range.toMap()['to_verse_end'], equals(6));
    });

    test('BibleTranslation.defaultCatalog contiene exactamente las 9 capas esperadas', () {
      const catalog = BibleTranslation.defaultCatalog;
      expect(catalog.length, equals(9));

      final codes = catalog.map((t) => t.code).toList();
      expect(
        codes,
        equals([
          'rv60',
          'literal',
          'original',
          'ssee1569',
          'rv1602',
          'rv1909',
          'vbl',
          'lxx',
          'kjv',
        ]),
      );

      final lxx = BibleTranslation.byCode('lxx');
      expect(lxx.isOtOnly, isTrue);
      expect(lxx.isGreekScript, isTrue);
      expect(lxx.shortName, equals('LXX'));

      final oso = BibleTranslation.byCode('ssee1569');
      expect(oso.shortName, equals('OSO 1569'));
      expect(oso.isSpanish, isTrue);
    });

    test('ParallelVerseBundle construye capas virtuales (rv60, literal, original) y lee físicas', () {
      const verse = Verse(
        id: 1,
        bookId: 'Jn',
        chapter: 1,
        verse: 1,
        translation: 'En el principio era el Verbo, y el Verbo era con Dios, y el Verbo era Dios.',
        words: [
          WordToken(
            id: 1,
            verseId: 1,
            position: 1,
            strongCode: 1722,
            language: 'greek',
            lemma: 'ἐν',
            surface: 'Ἐν',
            parsing: 'PREP',
            translation: 'En',
          ),
          WordToken(
            id: 2,
            verseId: 1,
            position: 2,
            strongCode: 746,
            language: 'greek',
            lemma: 'ἀρχή',
            surface: 'ἀρχῇ',
            parsing: 'N-DSF',
            translation: 'principio',
          ),
          WordToken(
            id: 3,
            verseId: 1,
            position: 3,
            strongCode: 3056,
            language: 'greek',
            lemma: 'λόγος',
            surface: 'λόγος',
            parsing: 'N-NSM',
            translation: 'Verbo',
          ),
        ],
      );

      const bundle = ParallelVerseBundle(
        baseVerse: verse,
        texts: {
          'kjv': 'In the beginning was the Word, and the Word was with God, and the Word was God.',
        },
      );

      expect(bundle.textFor('rv60'), contains('En el principio era el Verbo'));
      expect(bundle.textFor('literal'), equals('En principio Verbo'));
      expect(bundle.textFor('original'), equals('Ἐν ἀρχῇ λόγος'));
      expect(bundle.textFor('kjv'), startsWith('In the beginning was the Word'));
      expect(bundle.textFor('vbl'), isNull);
    });
  });

  group('v1.5.0 Fase 4 — StudyService Preferencias Paralelas y Tour', () {
    test('StudyService gestiona estado paralelo, intercambio y filtro de comparador', () async {
      SharedPreferences.setMockInitialValues({});
      await StudyService.instance.initialize();

      await StudyService.instance.setParallelModeEnabled(true);
      expect(StudyService.instance.parallelModeEnabled, isTrue);

      await StudyService.instance.setParallelPrimaryCode('rv60');
      await StudyService.instance.setParallelSecondaryCode('ssee1569');
      expect(StudyService.instance.parallelPrimaryCode, equals('rv60'));
      expect(StudyService.instance.parallelSecondaryCode, equals('ssee1569'));

      await StudyService.instance.swapParallelTranslations();
      expect(StudyService.instance.parallelPrimaryCode, equals('ssee1569'));
      expect(StudyService.instance.parallelSecondaryCode, equals('rv60'));

      // Desactivar y reactivar una traducción del comparador
      await StudyService.instance.toggleCompareTranslationCode('kjv');
      expect(StudyService.instance.compareSelectedCodes.contains('kjv'), isFalse);
      await StudyService.instance.toggleCompareTranslationCode('kjv');
      expect(StudyService.instance.compareSelectedCodes.contains('kjv'), isTrue);

      // Nunca debe permitir dejar 0 traducciones seleccionadas
      await StudyService.instance.setCompareSelectedCodes(['rv60']);
      await StudyService.instance.toggleCompareTranslationCode('rv60');
      expect(StudyService.instance.compareSelectedCodes, equals(['rv60']));

      // Restaurar estado limpio
      await StudyService.instance.setParallelModeEnabled(false);
      await StudyService.instance.setParallelPrimaryCode('rv60');
      await StudyService.instance.setParallelSecondaryCode('vbl');
      await StudyService.instance.setCompareSelectedCodes(StudyService.defaultCompareCodes);
    });

    test('TourStepsFactory v1.5.0 destaca Vista Paralela y Referencias Cruzadas TSK', () {
      final kBible = GlobalKey();
      final kSearch = GlobalKey();
      final kDict = GlobalKey();
      final kStudy = GlobalKey();
      final kSettings = GlobalKey();
      final kParallel = GlobalKey();
      final kXref = GlobalKey();

      final steps = TourStepsFactory.getStepsForVersion(
        version: '1.5.0',
        bibleKey: kBible,
        searchBarKey: kSearch,
        dictionaryControlsKey: kDict,
        studyTabsKey: kStudy,
        settingsKey: kSettings,
        tourParallelButtonKey: kParallel,
        tourCrossRefChipKey: kXref,
      );

      expect(steps.length, equals(8));
      expect(steps[0].badge, equals('NOVEDAD v1.5.0'));
      expect(steps[0].title, contains('Vista Paralela'));
      expect(steps[0].targetKeyResolver(), equals(kParallel));

      expect(steps[1].badge, equals('NOVEDAD v1.5.0'));
      expect(steps[1].title, contains('Referencias Cruzadas'));
      expect(steps[1].targetKeyResolver(), equals(kXref));

      // Verificar que NO existe ningún paso ni mención de Audio/TTS (Módulo 4.3 en standby)
      for (final step in steps) {
        expect(step.title.toLowerCase(), isNot(contains('audio')));
        expect(step.title.toLowerCase(), isNot(contains('tts')));
      }
    });
  });

  group('v1.5.0 Fase 4 — Pruebas de Widgets UI', () {
    testWidgets('TranslationPickerSheet agrupa las 9 traducciones y retorna la elegida',
        (tester) async {
      String? picked;
      await tester.pumpWidget(
        MaterialApp(
          theme: buildTheme(Brightness.light),
          home: Scaffold(
            body: Builder(
              builder: (context) => Center(
                child: ElevatedButton(
                  onPressed: () async {
                    picked = await TranslationPickerSheet.show(
                      context,
                      title: 'Seleccionar versión',
                      selectedCode: 'rv60',
                      isNewTestament: true,
                      catalog: BibleTranslation.defaultCatalog,
                    );
                  },
                  child: const Text('Abrir selector'),
                ),
              ),
            ),
          ),
        ),
      );

      await tester.tap(find.text('Abrir selector'));
      await tester.pumpAndSettle();

      expect(find.text('ESPAÑOL'), findsOneWidget);
      expect(find.text('Biblia del Oso (1569)'), findsOneWidget);
      expect(find.text('Reina-Valera 1602 (del Cántaro)'), findsOneWidget);

      await tester.tap(find.text('Biblia del Oso (1569)'));
      await tester.pumpAndSettle();

      expect(picked, equals('ssee1569'));
    });

    testWidgets('ParallelCompareSheet muestra comparativa y filtra LXX en Nuevo Testamento',
        (tester) async {
      SharedPreferences.setMockInitialValues({});
      await StudyService.instance.initialize();
      await StudyService.instance.setCompareSelectedCodes(StudyService.defaultCompareCodes);

      const ntVerse = Verse(
        id: 26046,
        bookId: 'Jn',
        chapter: 1,
        verse: 1,
        translation: 'En el principio era el Verbo.',
        words: [
          WordToken(
            id: 1,
            verseId: 26046,
            position: 1,
            strongCode: 3056,
            language: 'greek',
            lemma: 'λόγος',
            surface: 'λόγος',
            parsing: 'N-NSM',
            translation: 'Verbo',
          ),
        ],
      );

      await tester.pumpWidget(
        MaterialApp(
          theme: buildTheme(Brightness.light),
          home: const Scaffold(
            body: ParallelCompareSheet(verse: ntVerse),
          ),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.text('Comparativa — Juan 1:1'), findsOneWidget);
      expect(find.text('RV60 • Reina-Valera 1960'), findsOneWidget);
      expect(find.text('En el principio era el Verbo.'), findsOneWidget);
      // En Nuevo Testamento, LXX (solo AT) se oculta automáticamente de las tarjetas
      expect(find.text('LXX • Septuaginta (LXX)'), findsNothing);
    });

    testWidgets('QuickVerseCrumb modela historial encadenado correctamente', (tester) async {
      const crumb = QuickVerseCrumb(
        bookId: 'Jn',
        chapter: 1,
        verse: 1,
        label: 'Juan 1:1',
      );
      expect(crumb.label, equals('Juan 1:1'));
      expect(crumb.bookId, equals('Jn'));
    });

    test('StudyService impide seleccionar la misma versión en ambos lados e intercambia inteligentemente',
        () async {
      SharedPreferences.setMockInitialValues({});
      await StudyService.instance.initialize();

      await StudyService.instance.setParallelPrimaryCode('rv60');
      await StudyService.instance.setParallelSecondaryCode('vbl');
      expect(StudyService.instance.parallelPrimaryCode, equals('rv60'));
      expect(StudyService.instance.parallelSecondaryCode, equals('vbl'));

      // Si intentamos poner 'rv60' también en B, debe intercambiar y mantener dos versiones distintas
      await StudyService.instance.setParallelSecondaryCode('rv60');
      expect(StudyService.instance.parallelSecondaryCode, equals('rv60'));
      expect(StudyService.instance.parallelPrimaryCode, equals('vbl'));
      expect(
        StudyService.instance.parallelPrimaryCode,
        isNot(equals(StudyService.instance.parallelSecondaryCode)),
      );

      // Restaurar valores predeterminados
      await StudyService.instance.setParallelPrimaryCode('rv60');
      await StudyService.instance.setParallelSecondaryCode('vbl');
    });

    test('StudyService guarda y recuerda la última posición de lectura (Libro, Capítulo y Versículo)',
        () async {
      SharedPreferences.setMockInitialValues({});
      await StudyService.instance.initialize();

      await StudyService.instance.saveLastReadingPosition(
        bookId: 'Ro',
        chapter: 8,
        verse: 28,
      );
      expect(StudyService.instance.hasSavedReadingPosition, isTrue);
      expect(StudyService.instance.lastBookId, equals('Ro'));
      expect(StudyService.instance.lastChapter, equals(8));
      expect(StudyService.instance.lastVerse, equals(28));

      // Restaurar posición por defecto para no afectar otras pruebas
      await StudyService.instance.saveLastReadingPosition(
        bookId: 'Gn',
        chapter: 1,
        verse: 1,
      );
    });

    testWidgets('TranslationPickerSheet bloquea la versión activa en el otro lado',
        (tester) async {
      String? picked;
      await tester.pumpWidget(
        MaterialApp(
          theme: buildTheme(Brightness.light),
          home: Scaffold(
            body: Builder(
              builder: (context) => Center(
                child: ElevatedButton(
                  onPressed: () async {
                    picked = await TranslationPickerSheet.show(
                      context,
                      title: 'Versión Paralela (B)',
                      selectedCode: 'vbl',
                      disabledCode: 'rv60',
                      disabledLabel: 'Activa en A',
                      isNewTestament: false,
                      catalog: BibleTranslation.defaultCatalog,
                    );
                  },
                  child: const Text('Abrir B'),
                ),
              ),
            ),
          ),
        ),
      );

      await tester.tap(find.text('Abrir B'));
      await tester.pumpAndSettle();

      expect(find.text('Activa en A'), findsOneWidget);

      // Tocar Reina-Valera 1960 (deshabilitada) NO debe cerrar ni devolver 'rv60'
      await tester.tap(find.text('Reina-Valera 1960'));
      await tester.pumpAndSettle();
      expect(picked, isNull);
      expect(find.text('Versión Paralela (B)'), findsOneWidget);

      // Tocar una versión distinta visible (Biblia del Oso 1569) sí debe seleccionarla
      await tester.tap(find.text('Biblia del Oso (1569)'));
      await tester.pumpAndSettle();
      expect(picked, equals('ssee1569'));
    });

    test('Formateadores de copiado incluyen referencias completas para resúmenes, biografías y Strong',
        () {
      const summary = BookSummary(
        bookId: 45,
        bookCode: 'Ro',
        bookName: 'Romanos',
        testament: 'NT',
        category: 'Epístolas Paulinas',
        authorId: 32,
        authorName: 'Pablo',
        recipients: 'Iglesia en Roma',
        dateWritten: 'c. 57 d.C.',
        historicalContext: 'Escrita desde Corinto.',
        keyThemes: 'Justificación por la fe.',
        keyVerseRef: 'Romanos 1:16-17',
        practicalApplication: 'Vivir por fe.',
      );
      final sumText = BookSummarySheet.formatSummaryForCopy(summary);
      expect(sumText, contains('*📜 Resumen Bíblico: Romanos*'));
      expect(sumText, contains('*👤 Autor:* Pablo'));
      expect(sumText, contains('*📖 Versículo Clave:* Romanos 1:16-17'));
      expect(sumText, contains('*_— Berea Interlineal (Hechos 17:11)_*'));

      const author = BiblicalAuthor(
        authorId: 32,
        nameEs: 'Pablo',
        nameOriginal: 'Παῦλος',
        strongCode: 'G3972',
        era: 'Siglo I d.C.',
        occupation: 'Apóstol',
        callingVerse: 'Hechos 9:1-16',
        biography: '◆ Conversión y llamamiento\nSaulo de Tarso transformado camino a Damasco.',
      );
      final authText = AuthorDetailScreen.formatAuthorForCopy(author, const [summary]);
      expect(authText, contains('*👤 Biografía Bíblica: Pablo*'));
      expect(authText, contains('*◆ Conversión y llamamiento*'));
      expect(authText, contains('G3972'));
      expect(authText, contains('*📖 Versículo clave:* Hechos 9:1-16'));
      expect(authText, contains('*_— Berea Interlineal (Hechos 17:11)_*'));

      const entry = StrongEntry(
        language: 'greek',
        code: 3056,
        lemma: 'λόγος',
        pronunciation: 'lógos',
        derivation: 'de G3004',
        definition: 'palabra, expresión, razón divina',
        rvDefinition: 'palabra, verbo, discurso',
        stepbible: 'Palabra hablada o el Verbo eterno.',
      );
      const occ = [
        Occurrence(
          language: 'greek',
          strongCode: 3056,
          bookId: 'Jn',
          verses: 36,
          occurrences: 40,
        ),
      ];
      final strongText = StrongDetailScreen.formatStrongEntryForCopy(entry, occ);
      expect(strongText, contains('*🔤 Diccionario Strong (Griego #G3056)*'));
      expect(strongText, contains('*Lema:* λόγος'));
      expect(strongText, contains('Juan (40)'));
      expect(strongText, contains('*_— Berea Interlineal (Hechos 17:11)_*'));
    });
  });
}
