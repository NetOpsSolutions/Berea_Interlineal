import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:berea_interlineal/core/theme.dart';
import 'package:berea_interlineal/core/tour/tour_steps_factory.dart';
import 'package:berea_interlineal/data/book_catalog.dart';
import 'package:berea_interlineal/data/database_service.dart';
import 'package:berea_interlineal/data/reading_plan_models.dart';
import 'package:berea_interlineal/data/reading_plan_service.dart';
import 'package:berea_interlineal/data/study_service.dart';
import 'package:berea_interlineal/features/reading_plan/annual_reading_plan_screen.dart';
import 'package:berea_interlineal/features/reading_plan/daily_comprehension_sheet.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('v1.6.0 Plan Anual — Cobertura Matemática, Fechas, Bisiesto y Racha', () {
    test('El catálogo de días cubre exactamente 365 días, 66 libros y 1.189 capítulos sin duplicados',
        () async {
      final days = await DatabaseService.instance.getReadingPlanDays('canonical_365');
      expect(days.length, equals(365));

      final seenKeys = <String>{};
      final seenBooks = <String>{};
      int totalChapters = 0;

      for (int i = 0; i < days.length; i++) {
        expect(days[i].dayNumber, equals(i + 1));
        for (final target in days[i].chapterTargets) {
          expect(seenKeys.add(target.key), isTrue, reason: 'Duplicado: ${target.key}');
          seenBooks.add(target.bookId);
          totalChapters++;
        }
      }

      expect(seenBooks.length, equals(BookCatalog.all.length));
      expect(totalChapters, equals(1189));
      expect(seenKeys.length, equals(1189));
    });

    test('Modo Año Calendario maneja años normales y bisiestos (29 feb = Día de Gracia)', () {
      // Año no bisiesto (2026)
      expect(
        ReadingPlanService.calculateDateInfo(
          date: DateTime(2026, 1, 1),
          startDateSetting: ReadingPlanService.calendarYearMode,
        ).dayNumber,
        equals(1),
      );
      expect(
        ReadingPlanService.calculateDateInfo(
          date: DateTime(2026, 12, 31),
          startDateSetting: ReadingPlanService.calendarYearMode,
        ).dayNumber,
        equals(365),
      );

      // Año bisiesto (2028)
      final feb28 = ReadingPlanService.calculateDateInfo(
        date: DateTime(2028, 2, 28),
        startDateSetting: ReadingPlanService.calendarYearMode,
      );
      expect(feb28.dayNumber, equals(59));
      expect(feb28.isLeapGraceDay, isFalse);

      final feb29 = ReadingPlanService.calculateDateInfo(
        date: DateTime(2028, 2, 29),
        startDateSetting: ReadingPlanService.calendarYearMode,
      );
      expect(feb29.isLeapGraceDay, isTrue);

      final mar1 = ReadingPlanService.calculateDateInfo(
        date: DateTime(2028, 3, 1),
        startDateSetting: ReadingPlanService.calendarYearMode,
      );
      expect(mar1.dayNumber, equals(60));
      expect(mar1.isLeapGraceDay, isFalse);

      final dec31Leap = ReadingPlanService.calculateDateInfo(
        date: DateTime(2028, 12, 31),
        startDateSetting: ReadingPlanService.calendarYearMode,
      );
      expect(dec31Leap.dayNumber, equals(365));
    });

    test('Inicio Personalizado preserva 365 días sin desplazar al cruzar el 29 de febrero', () {
      const start = '2028-02-27';
      expect(
        ReadingPlanService.calculateDateInfo(
          date: DateTime(2028, 2, 27),
          startDateSetting: start,
        ).dayNumber,
        equals(1),
      );
      expect(
        ReadingPlanService.calculateDateInfo(
          date: DateTime(2028, 2, 28),
          startDateSetting: start,
        ).dayNumber,
        equals(2),
      );
      expect(
        ReadingPlanService.calculateDateInfo(
          date: DateTime(2028, 2, 29),
          startDateSetting: start,
        ).isLeapGraceDay,
        isTrue,
      );
      expect(
        ReadingPlanService.calculateDateInfo(
          date: DateTime(2028, 3, 1),
          startDateSetting: start,
        ).dayNumber,
        equals(3),
      );
    });

    test('Cálculo de racha (streak) y reajuste sin culpa «Ponerme al día»', () {
      expect(ReadingPlanService.calculateStreak({}, 10), equals(0));
      expect(ReadingPlanService.calculateStreak({1, 2, 3, 4}, 4), equals(4));
      // Si hoy (Día 5) aún no se lee, la racha activa hasta ayer (Día 4) se conserva
      expect(ReadingPlanService.calculateStreak({1, 2, 3, 4}, 5), equals(4));
      // Si hubo un hueco en el Día 4, la racha vuelve a 0 hasta retomar
      expect(ReadingPlanService.calculateStreak({1, 2, 3}, 5), equals(0));

      // Reajuste sin culpa: si el próximo día pendiente es Día 15 en 2026-06-20
      final newStart = ReadingPlanService.calculateCatchUpStartDate(
        nextPendingDay: 15,
        today: DateTime(2026, 6, 20),
      );
      final recalculated = ReadingPlanService.calculateDateInfo(
        date: DateTime(2026, 6, 20),
        startDateSetting: newStart,
      );
      expect(recalculated.dayNumber, equals(15));
    });
  });

  group('v1.6.0 Plan Anual — ReadingPlanService, Cambio de Plan y Tour', () {
    setUp(() async {
      SharedPreferences.setMockInitialValues({});
      ReadingPlanService.instance.resetForTesting();
      await StudyService.instance.initialize();
      await ReadingPlanService.instance.initialize();
    });

    test('Preserva capítulos completados al cambiar entre plan Canónico y Equilibrado', () async {
      final rp = ReadingPlanService.instance;
      final day1 = rp.getDay(1)!;
      final firstKey = day1.chapterKeys.first;

      await rp.toggleChapterCompleted(
        dayNumber: 1,
        chapterKey: firstKey,
        forceValue: true,
      );
      expect(rp.isChapterCompleted(1, firstKey), isTrue);
      expect(rp.completedChaptersCount, greaterThanOrEqualTo(1));

      // Cambiar a plan Equilibrado: el capítulo ya leído sigue registrado
      await rp.selectPlan(ReadingPlanService.planBlended);
      expect(rp.activePlanId, equals(ReadingPlanService.planBlended));
      expect(rp.completedChaptersCount, greaterThanOrEqualTo(1));
    });

    test('Configuración editable de recordatorio diario y nocturno', () async {
      final rp = ReadingPlanService.instance;
      expect(ReadingPlanService.formatTime12h(7, 0), equals('7:00 AM'));
      expect(ReadingPlanService.formatTime12h(20, 30), equals('8:30 PM'));

      await rp.updateNotificationSettings(
        enabled: true,
        hour: 6,
        minute: 45,
        eveningEnabled: true,
        eveningHour: 21,
        eveningMinute: 15,
      );

      expect(rp.notifEnabled, isTrue);
      expect(rp.notifHour, equals(6));
      expect(rp.notifMinute, equals(45));
      expect(rp.eveningReminderEnabled, isTrue);
      expect(rp.eveningHour, equals(21));
      expect(rp.eveningMinute, equals(15));
    });

    test('TourStepsFactory v1.6.0 y v1.5.0 apuntan a módulos exactos del Drawer y botón Reflexiones en Mi Estudio', () {
      final kBible = GlobalKey();
      final kSearch = GlobalKey();
      final kDict = GlobalKey();
      final kStudy = GlobalKey();
      final kSettings = GlobalKey();
      final kDrawer = GlobalKey();
      final kDrawerReadingPlan = GlobalKey();
      final kDrawerEncyclopedia = GlobalKey();
      final kDrawerSearch = GlobalKey();
      final kDrawerTheological = GlobalKey();
      final kDrawerSettings = GlobalKey();
      final kDrawerGuide = GlobalKey();
      final kStudyReflections = GlobalKey();

      final steps160 = TourStepsFactory.getStepsForVersion(
        version: '1.6.0',
        bibleKey: kBible,
        searchBarKey: kSearch,
        dictionaryControlsKey: kDict,
        studyTabsKey: kStudy,
        settingsKey: kSettings,
        tourDrawerButtonKey: kDrawer,
        tourDrawerReadingPlanKey: kDrawerReadingPlan,
        tourDrawerEncyclopediaKey: kDrawerEncyclopedia,
        tourDrawerTheologicalKey: kDrawerTheological,
        tourDrawerSettingsKey: kDrawerSettings,
        tourDrawerGuideKey: kDrawerGuide,
        tourStudyReflectionsKey: kStudyReflections,
      );

      expect(steps160.length, equals(8));
      expect(steps160[0].badge, equals('NOVEDAD v1.6.0'));
      expect(steps160[0].title, contains('Lectura Anual'));
      expect(steps160[0].targetKeyResolver(), equals(kDrawerReadingPlan));
      expect(steps160[1].title, contains('Pantalla Bloqueada'));
      expect(steps160[1].targetKeyResolver(), equals(kDrawerSettings));
      expect(steps160[2].title, contains('¿Qué entendiste?'));
      expect(steps160[2].tabIndex, equals(2));
      expect(steps160[2].targetKeyResolver(), equals(kStudyReflections));
      expect(steps160[4].targetKeyResolver(), equals(kDrawerEncyclopedia));
      expect(steps160[7].targetKeyResolver(), equals(kDrawerGuide));

      final steps150 = TourStepsFactory.getStepsForVersion(
        version: '1.5.0',
        bibleKey: kBible,
        searchBarKey: kSearch,
        dictionaryControlsKey: kDict,
        studyTabsKey: kStudy,
        settingsKey: kSettings,
        tourDrawerButtonKey: kDrawer,
        tourDrawerEncyclopediaKey: kDrawerEncyclopedia,
        tourDrawerSearchKey: kDrawerSearch,
        tourDrawerTheologicalKey: kDrawerTheological,
        tourDrawerGuideKey: kDrawerGuide,
      );

      expect(steps150.length, equals(8));
      expect(steps150[2].targetKeyResolver(), equals(kDrawerEncyclopedia));
      expect(steps150[3].targetKeyResolver(), equals(kDrawerSearch));
      expect(steps150[6].targetKeyResolver(), equals(kDrawerTheological));
      expect(steps150[7].targetKeyResolver(), equals(kDrawerGuide));
    });
  });

  group('v1.6.0 Plan Anual — Pruebas de Widgets UI', () {
    setUp(() async {
      SharedPreferences.setMockInitialValues({});
      ReadingPlanService.instance.resetForTesting();
      await StudyService.instance.initialize();
      await ReadingPlanService.instance.initialize();
    });

    testWidgets('DailyComprehensionSheet permite responder preguntas y guardar reflexión en Diario',
        (tester) async {
      final rp = ReadingPlanService.instance;
      final day1 = rp.getDay(1)!;
      final sampleQuestions = [
        const ComprehensionQuestion(
          id: 1,
          planId: 'canonical_365',
          dayNumber: 1,
          questionOrder: 1,
          questionText:
              '¿En qué día de la creación formó Dios al hombre y a la mujer?',
          options: ['Día cuarto', 'Día quinto', 'Día sexto', 'Día séptimo'],
          correctIndex: 2,
          explanation: 'En Génesis 1:26-31 Dios crea al ser humano en el sexto día.',
          verseRef: 'Gn 1:27',
        ),
      ];

      await tester.pumpWidget(
        MaterialApp(
          theme: buildTheme(Brightness.light),
          home: Scaffold(
            body: Builder(
              builder: (context) => Center(
                child: ElevatedButton(
                  onPressed: () {
                    DailyComprehensionSheet.show(
                      context,
                      day: day1,
                      initialQuestions: sampleQuestions,
                    );
                  },
                  child: const Text('Abrir Comprensión'),
                ),
              ),
            ),
          ),
        ),
      );

      await tester.tap(find.text('Abrir Comprensión'));
      await tester.pumpAndSettle();

      expect(find.text('¿Qué entendiste hoy?'), findsOneWidget);
      expect(find.text('Día sexto'), findsOneWidget);

      // Responder correctamente y verificar explicación + chip de cita clickeable
      await tester.tap(find.text('Día sexto'));
      await tester.pumpAndSettle();
      expect(find.textContaining('¡Correcto!'), findsOneWidget);
      expect(find.text('Ver Gn 1:27 en interlineal'), findsOneWidget);

      // Pasar a la pestaña 2: Mi Reflexión
      await tester.tap(find.text('2. Mi Reflexión'));
      await tester.pumpAndSettle();

      final fields = find.byType(TextField);
      expect(fields, findsWidgets);
      await tester.enterText(fields.first, 'Dios creó todo con propósito y nos hizo a su imagen.');
      await tester.pump();

      final saveBtn = find.text('Guardar mi reflexión y completar Día 1');
      final reflList = find.byKey(const ValueKey('reflection_list_view'));
      await tester.drag(reflList, const Offset(0, -500));
      await tester.pumpAndSettle();
      await tester.drag(reflList, const Offset(0, -500));
      await tester.pumpAndSettle();
      await tester.tap(saveBtn);
      await tester.pumpAndSettle();

      expect(rp.isDayCompleted(1), isTrue);
      final savedRefl = rp.getReflectionForDay(1);
      expect(savedRefl, isNotNull);
      expect(savedRefl!.summaryAnswer, contains('propósito'));
      expect(rp.getProgressForDay(1)?.quizScore, equals(1));
    });

    testWidgets('AnnualReadingPlanScreen muestra las 3 pestañas y reflexiones guardadas',
        (tester) async {
      final rp = ReadingPlanService.instance;
      await rp.saveReflection(
        dayNumber: 1,
        passagesLabel: 'Génesis 1–3',
        summaryAnswer: 'La creación manifiesta el poder y amor de Dios.',
        godCharacterAnswer: 'Dios es Creador fiel y soberano.',
        applicationAnswer: 'Dar gracias a Dios al comenzar cada jornada.',
        dailyPromptAnswer: 'Valorar mi dignidad como imagen de Dios.',
        quizScore: 3,
        quizTotal: 3,
      );

      await tester.pumpWidget(
        MaterialApp(
          theme: buildTheme(Brightness.light),
          home: AnnualReadingPlanScreen(
            focusDayNumber: 1,
            onOpenVerse: (_, __, ___) {},
            onOpenPlanChapter: (_, __) {},
          ),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.text('Lectura Anual'), findsOneWidget);
      expect(find.text('Hoy'), findsOneWidget);
      expect(find.text('365 Días'), findsOneWidget);
      expect(find.text('Reflexiones (1)'), findsOneWidget);

      // Ir a la pestaña 365 Días
      await tester.tap(find.text('365 Días'));
      await tester.pumpAndSettle();
      expect(find.text('Pendientes'), findsOneWidget);
      expect(find.text('Completados'), findsOneWidget);

      // Ir a la pestaña Mis Reflexiones y verificar la entrada persistida
      await tester.tap(find.text('Reflexiones (1)'));
      await tester.pumpAndSettle();
      expect(
        find.text('La creación manifiesta el poder y amor de Dios.'),
        findsOneWidget,
      );
    });
  });
}
