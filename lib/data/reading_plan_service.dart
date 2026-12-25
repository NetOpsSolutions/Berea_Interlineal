import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:sqflite/sqflite.dart';

import 'database_service.dart';
import 'reading_plan_models.dart';
import 'study_service.dart';

/// Motor integral del Plan de Lectura Anual (v1.6.0):
/// • Gestiona los 2 planes oficiales (`canonical_365` y `blended_365`) de 365 días / 1.189 capítulos.
/// • Calcula el día correspondiente según modo Año Calendario o Inicio Personalizado,
///   respetando el 29 de febrero como «Día de Gracia y Repaso» sin desplazar los 365 días.
/// • Persiste progreso y reflexiones «¿Qué entendiste?» en `logos_user_data.db` v3 (SQLite ACID).
/// • Preserva los capítulos completados al cambiar entre `canonical_365` y `blended_365`.
/// • Sincroniza el calendario móvil nativo (Android AlarmManager + Pantalla Bloqueada / iOS UNUserNotificationCenter).
class ReadingPlanService extends ChangeNotifier {
  static final ReadingPlanService instance = ReadingPlanService._();
  ReadingPlanService._();

  static const String channelName =
      'com.netopssolutions.berea_interlineal/reading_plan';
  static const MethodChannel _channel = MethodChannel(channelName);

  // Claves en `user_settings` (logos_user_data.db + SharedPreferences)
  static const String keyActivePlanId = 'reading_plan_active_id';
  static const String keyStartDate = 'reading_plan_start_date';
  static const String keyHasConfigured = 'reading_plan_has_configured';
  static const String keyNotifEnabled = 'reading_plan_notif_enabled';
  static const String keyNotifHour = 'reading_plan_notif_hour';
  static const String keyNotifMinute = 'reading_plan_notif_minute';
  static const String keyEveningReminder = 'reading_plan_evening_reminder';
  static const String keyEveningHour = 'reading_plan_evening_hour';
  static const String keyEveningMinute = 'reading_plan_evening_minute';

  static const String planCanonical = 'canonical_365';
  static const String planBlended = 'blended_365';
  static const String calendarYearMode = 'calendar_year';

  bool _initialized = false;
  Completer<void>? _initCompleter;
  bool _bridgeInitialized = false;

  // Catálogo y días cargados
  List<ReadingPlan> _plans = ReadingPlan.defaultCatalog;
  final Map<String, List<ReadingPlanDay>> _daysByPlan = {};

  // Configuración del usuario
  String _activePlanId = planCanonical;
  String _startDateSetting = calendarYearMode;
  bool _hasConfiguredPlan = false;
  bool _notifEnabled = true;
  int _notifHour = 7;
  int _notifMinute = 0;
  bool _eveningReminderEnabled = false;
  int _eveningHour = 20;
  int _eveningMinute = 30;

  // Progreso y reflexiones en caché reactivo
  final Map<String, UserReadingProgress> _progressById = {};
  final Map<String, UserReadingReflection> _reflectionsById = {};
  final Set<String> _globalCompletedChapters = {};

  // Sesión activa cuando el usuario lee desde el Plan Anual dentro de BibleScreen
  final ValueNotifier<ActiveReadingSession?> activeSessionNotifier =
      ValueNotifier<ActiveReadingSession?>(null);

  // Deep link desde notificación en pantalla bloqueada / bandeja
  final StreamController<Map<String, dynamic>> _notifTapController =
      StreamController<Map<String, dynamic>>.broadcast();
  Stream<Map<String, dynamic>> get onNotificationTappedStream =>
      _notifTapController.stream;

  // ── Getters públicos ───────────────────────────────────────────────────────
  bool get isInitialized => _initialized;
  List<ReadingPlan> get plans => List.unmodifiable(_plans);
  String get activePlanId => _activePlanId;
  ReadingPlan get activePlan => _plans.firstWhere(
        (p) => p.planId == _activePlanId,
        orElse: () => ReadingPlan.defaultCatalog.first,
      );
  String get startDateSetting => _startDateSetting;
  bool get isCalendarYearMode => _startDateSetting == calendarYearMode;
  bool get hasConfiguredPlan => _hasConfiguredPlan;
  bool get notifEnabled => _notifEnabled;
  int get notifHour => _notifHour;
  int get notifMinute => _notifMinute;
  bool get eveningReminderEnabled => _eveningReminderEnabled;
  int get eveningHour => _eveningHour;
  int get eveningMinute => _eveningMinute;

  List<ReadingPlanDay> get activePlanDays =>
      _daysByPlan[_activePlanId] ?? const [];

  ActiveReadingSession? get activeSession => activeSessionNotifier.value;

  void setActiveSession(ActiveReadingSession? session) {
    activeSessionNotifier.value = session;
  }

  void clearActiveSession() {
    if (activeSessionNotifier.value != null) {
      activeSessionNotifier.value = null;
    }
  }

  // ── Inicialización ─────────────────────────────────────────────────────────
  Future<void> initialize() async {
    if (_initialized) return;
    if (_initCompleter != null) return _initCompleter!.future;
    _initCompleter = Completer<void>();

    try {
      await StudyService.instance.initialize();
      await _loadSettings();
      _plans = await DatabaseService.instance.getReadingPlans();
      await _ensurePlanDaysLoaded(_activePlanId);
      await _loadUserProgressAndReflections();
      _reconcileActivePlanWithGlobalChapters();
      _initialized = true;
      if (!_initCompleter!.isCompleted) _initCompleter!.complete();
      notifyListeners();

      // Sincronizar con el programador nativo en segundo plano (sin bloquear UI ni tests)
      if (!_isRunningInTest) {
        unawaited(syncNativeSchedule());
      }
    } catch (e) {
      if (kDebugMode) debugPrint('[ReadingPlanService] Error initialize: $e');
      _initialized = true;
      if (_initCompleter != null && !_initCompleter!.isCompleted) {
        _initCompleter!.complete();
      }
      notifyListeners();
    }
  }

  bool get _isRunningInTest =>
      !kIsWeb && Platform.environment.containsKey('FLUTTER_TEST');

  Future<void> _loadSettings() async {
    final study = StudyService.instance;
    final pId = await study.getUserSetting(keyActivePlanId);
    if (pId == planCanonical || pId == planBlended) {
      _activePlanId = pId!;
    }
    final sd = await study.getUserSetting(keyStartDate);
    if (sd != null && sd.trim().isNotEmpty) {
      _startDateSetting = sd.trim();
    }
    final configured = await study.getUserSetting(keyHasConfigured);
    _hasConfiguredPlan = configured == 'true';

    final nEn = await study.getUserSetting(keyNotifEnabled);
    if (nEn != null) _notifEnabled = nEn == 'true';

    final nH = int.tryParse(await study.getUserSetting(keyNotifHour) ?? '');
    if (nH != null) _notifHour = nH.clamp(0, 23);

    final nM = int.tryParse(await study.getUserSetting(keyNotifMinute) ?? '');
    if (nM != null) _notifMinute = nM.clamp(0, 59);

    final evEn = await study.getUserSetting(keyEveningReminder);
    if (evEn != null) _eveningReminderEnabled = evEn == 'true';

    final evH = int.tryParse(await study.getUserSetting(keyEveningHour) ?? '');
    if (evH != null) _eveningHour = evH.clamp(0, 23);

    final evM =
        int.tryParse(await study.getUserSetting(keyEveningMinute) ?? '');
    if (evM != null) _eveningMinute = evM.clamp(0, 59);
  }

  Future<void> _ensurePlanDaysLoaded(String planId) async {
    if (_daysByPlan.containsKey(planId) && _daysByPlan[planId]!.isNotEmpty) {
      return;
    }
    final days = await DatabaseService.instance.getReadingPlanDays(planId);
    _daysByPlan[planId] = days;
  }

  Future<void> _loadUserProgressAndReflections() async {
    final db = await StudyService.instance.getUserDatabase();
    if (db == null) return;

    try {
      _progressById.clear();
      _globalCompletedChapters.clear();
      final pRows = await db.query('user_reading_progress');
      for (final r in pRows) {
        final item = UserReadingProgress.fromMap(r);
        if (item.id.isNotEmpty) {
          _progressById[item.id] = item;
          _globalCompletedChapters.addAll(item.completedChapters);
        }
      }
    } catch (e) {
      if (kDebugMode) {
        debugPrint('[ReadingPlanService] Error cargando progreso: $e');
      }
    }

    try {
      _reflectionsById.clear();
      final rRows = await db.query(
        'user_reading_reflections',
        orderBy: 'updated_at DESC',
      );
      for (final r in rRows) {
        final item = UserReadingReflection.fromMap(r);
        if (item.id.isNotEmpty) {
          _reflectionsById[item.id] = item;
        }
      }
    } catch (e) {
      if (kDebugMode) {
        debugPrint('[ReadingPlanService] Error cargando reflexiones: $e');
      }
    }
  }

  /// Sincroniza el plan activo con los capítulos ya leídos globalmente
  /// (permite cambiar entre Canónico y Equilibrado sin perder ningún capítulo completado).
  void _reconcileActivePlanWithGlobalChapters() {
    if (_globalCompletedChapters.isEmpty) return;
    final days = _daysByPlan[_activePlanId];
    if (days == null || days.isEmpty) return;

    final nowMs = DateTime.now().millisecondsSinceEpoch;
    for (final day in days) {
      final expectedKeys = day.chapterKeys;
      final matched = expectedKeys
          .where((k) => _globalCompletedChapters.contains(k))
          .toList();
      if (matched.isEmpty) continue;

      final id = _progressKey(_activePlanId, day.dayNumber);
      final existing = _progressById[id];
      final merged = <String>{
        ...?existing?.completedChapters,
        ...matched,
      }.where((k) => expectedKeys.contains(k)).toList();

      final allDone =
          expectedKeys.isNotEmpty && merged.length >= expectedKeys.length;
      if (existing == null ||
          merged.length != existing.completedChapters.length ||
          allDone != existing.isDayCompleted) {
        _progressById[id] = UserReadingProgress(
          id: id,
          planId: _activePlanId,
          dayNumber: day.dayNumber,
          completedChapters: merged,
          isDayCompleted: allDone,
          quizScore: existing?.quizScore,
          quizTotal: existing?.quizTotal,
          completedAt:
              allDone ? (existing?.completedAt ?? nowMs) : existing?.completedAt,
          updatedAt: existing?.updatedAt ?? nowMs,
        );
      }
    }
  }

  static String _progressKey(String planId, int dayNumber) =>
      '${planId}_$dayNumber';

  // ── Cálculos puros de calendario, bisiestos y racha (100% testeables) ─────

  static bool isLeapYear(int year) =>
      (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);

  /// Formatea fecha local como ISO `YYYY-MM-DD`.
  static String formatIsoDate(DateTime d) {
    final y = d.year.toString().padLeft(4, '0');
    final m = d.month.toString().padLeft(2, '0');
    final day = d.day.toString().padLeft(2, '0');
    return '$y-$m-$day';
  }

  static DateTime? parseIsoDate(String raw) {
    final m = RegExp(r'^(\d{4})-(\d{2})-(\d{2})$').firstMatch(raw.trim());
    if (m == null) return null;
    final y = int.tryParse(m.group(1)!);
    final mo = int.tryParse(m.group(2)!);
    final da = int.tryParse(m.group(3)!);
    if (y == null || mo == null || da == null) return null;
    return DateTime(y, mo, da);
  }

  /// Calcula el día del plan (1..365) y si hoy es el 29 de febrero («Día de Gracia y Repaso»).
  static AnnualPlanDateInfo calculateDateInfo({
    required DateTime date,
    required String startDateSetting,
  }) {
    final today = DateTime(date.year, date.month, date.day);
    final isFeb29 = today.month == 2 && today.day == 29;

    if (startDateSetting == calendarYearMode) {
      if (isFeb29) {
        return const AnnualPlanDateInfo(
          dayNumber: 59, // Feb 28 fue Día 59; Mar 1 será Día 60 sin desplazamiento
          isLeapGraceDay: true,
          isCalendarYearMode: true,
        );
      }
      final jan1 = DateTime(today.year, 1, 1);
      int dayOfYear = today.difference(jan1).inDays + 1;
      if (isLeapYear(today.year) && today.month >= 3) {
        dayOfYear -= 1; // Excluir el 29 de febrero para mantener exactitud 1..365
      }
      return AnnualPlanDateInfo(
        dayNumber: dayOfYear.clamp(1, 365),
        isLeapGraceDay: false,
        isCalendarYearMode: true,
      );
    }

    final parsedStart = parseIsoDate(startDateSetting);
    if (parsedStart == null) {
      return calculateDateInfo(
        date: today,
        startDateSetting: calendarYearMode,
      );
    }

    if (isFeb29) {
      // Calcular el día inmediatamente anterior (28 feb) para mostrarlo como referencia
      final prev = calculateDateInfo(
        date: DateTime(today.year, 2, 28),
        startDateSetting: startDateSetting,
      );
      return AnnualPlanDateInfo(
        dayNumber: prev.dayNumber,
        isLeapGraceDay: true,
        isCalendarYearMode: false,
      );
    }

    if (today.isBefore(parsedStart)) {
      return const AnnualPlanDateInfo(
        dayNumber: 1,
        isLeapGraceDay: false,
        isCalendarYearMode: false,
      );
    }

    // Contar días transcurridos excluyendo cualquier 29 de febrero intermedio
    int rawDiff = today.difference(parsedStart).inDays;
    int leapDaysBetween = 0;
    for (int y = parsedStart.year; y <= today.year; y++) {
      if (!isLeapYear(y)) continue;
      final feb29 = DateTime(y, 2, 29);
      if (!feb29.isBefore(parsedStart) && feb29.isBefore(today)) {
        leapDaysBetween++;
      }
    }
    final dayNum = (rawDiff - leapDaysBetween) + 1;
    return AnnualPlanDateInfo(
      dayNumber: dayNum.clamp(1, 365),
      isLeapGraceDay: false,
      isCalendarYearMode: false,
    );
  }

  /// Calcula la fecha calendario estimada correspondiente a `dayNumber` (1..365).
  static DateTime dateForDayNumber({
    required int dayNumber,
    required String startDateSetting,
    DateTime? referenceDate,
  }) {
    final clamped = dayNumber.clamp(1, 365);
    final ref = referenceDate ?? DateTime.now();

    if (startDateSetting == calendarYearMode) {
      // Construir en año no bisiesto de referencia para mapear mes/día exacto,
      // luego trasladar al año actual (Feb 28 = Día 59, Mar 1 = Día 60)
      final virtualDate = DateTime(2025, 1, 1).add(Duration(days: clamped - 1));
      return DateTime(ref.year, virtualDate.month, virtualDate.day);
    }

    final start = parseIsoDate(startDateSetting) ?? DateTime(ref.year, 1, 1);
    DateTime cursor = start;
    int counted = 1;
    while (counted < clamped) {
      cursor = cursor.add(const Duration(days: 1));
      if (cursor.month == 2 && cursor.day == 29) {
        continue; // Saltar Día de Gracia sin consumir día del plan
      }
      counted++;
    }
    return cursor;
  }

  /// Calcula la racha de días consecutivos completados tomando como referencia `todayDayNumber`.
  /// Si el día actual aún no está completado, conserva la racha hasta ayer (`todayDayNumber - 1`)
  /// para no penalizar al usuario antes de que realice su lectura del día.
  static int calculateStreak(Set<int> completedDays, int todayDayNumber) {
    if (completedDays.isEmpty) return 0;
    int start = todayDayNumber.clamp(1, 365);
    if (!completedDays.contains(start)) {
      start = start - 1;
    }
    int streak = 0;
    while (start >= 1 && completedDays.contains(start)) {
      streak++;
      start--;
    }
    return streak;
  }

  /// Calcula la nueva fecha de inicio para el botón «Ponerme al día» sin culpa,
  /// de modo que `nextPendingDay` pase a corresponder exactamente a `today`.
  static String calculateCatchUpStartDate({
    required int nextPendingDay,
    required DateTime today,
  }) {
    final targetDay = nextPendingDay.clamp(1, 365);
    DateTime cursor = DateTime(today.year, today.month, today.day);
    int stepsBack = targetDay - 1;
    while (stepsBack > 0) {
      cursor = cursor.subtract(const Duration(days: 1));
      if (cursor.month == 2 && cursor.day == 29) {
        continue;
      }
      stepsBack--;
    }
    return formatIsoDate(cursor);
  }

  // ── Consultas de estado del usuario en el plan activo ──────────────────────

  AnnualPlanDateInfo getTodayInfo({DateTime? now}) {
    return calculateDateInfo(
      date: now ?? DateTime.now(),
      startDateSetting: _startDateSetting,
    );
  }

  int getTodayDayNumber({DateTime? now}) => getTodayInfo(now: now).dayNumber;

  ReadingPlanDay? getDay(int dayNumber, {String? planId}) {
    final list = _daysByPlan[planId ?? _activePlanId];
    if (list == null || list.isEmpty) return null;
    final idx = dayNumber - 1;
    if (idx >= 0 && idx < list.length && list[idx].dayNumber == dayNumber) {
      return list[idx];
    }
    for (final d in list) {
      if (d.dayNumber == dayNumber) return d;
    }
    return null;
  }

  UserReadingProgress? getProgressForDay(int dayNumber, {String? planId}) {
    return _progressById[_progressKey(planId ?? _activePlanId, dayNumber)];
  }

  bool isChapterCompleted(int dayNumber, String chapterKey, {String? planId}) {
    final p = getProgressForDay(dayNumber, planId: planId);
    if (p != null && p.completedChapters.contains(chapterKey)) return true;
    return _globalCompletedChapters.contains(chapterKey);
  }

  bool isDayCompleted(int dayNumber, {String? planId}) {
    final targetPlan = planId ?? _activePlanId;
    final p = getProgressForDay(dayNumber, planId: targetPlan);
    if (p != null && p.isDayCompleted) return true;
    final day = getDay(dayNumber, planId: targetPlan);
    if (day == null || day.chapterKeys.isEmpty) return false;
    return day.chapterKeys.every(_globalCompletedChapters.contains);
  }

  Set<int> get completedDayNumbers {
    final set = <int>{};
    for (final d in activePlanDays) {
      if (isDayCompleted(d.dayNumber)) {
        set.add(d.dayNumber);
      }
    }
    return set;
  }

  int get completedDaysCount => completedDayNumbers.length;

  int get completedChaptersCount {
    if (_globalCompletedChapters.isEmpty) return 0;
    return _globalCompletedChapters.length.clamp(0, 1189);
  }

  double get completionPercentage =>
      (completedChaptersCount / 1189.0 * 100.0).clamp(0.0, 100.0);

  int getCurrentStreak({DateTime? now}) {
    return calculateStreak(completedDayNumbers, getTodayDayNumber(now: now));
  }

  int getNextPendingDay({DateTime? now}) {
    for (int d = 1; d <= 365; d++) {
      if (!isDayCompleted(d)) return d;
    }
    return getTodayDayNumber(now: now);
  }

  /// Cantidad de días anteriores a hoy que aún siguen pendientes.
  int getBehindDaysCount({DateTime? now}) {
    final todayNum = getTodayDayNumber(now: now);
    int behind = 0;
    for (int d = 1; d < todayNum; d++) {
      if (!isDayCompleted(d)) behind++;
    }
    return behind;
  }

  UserReadingReflection? getReflectionForDay(int dayNumber, {String? planId}) {
    return _reflectionsById[_progressKey(planId ?? _activePlanId, dayNumber)];
  }

  List<UserReadingReflection> get allReflections {
    final list = _reflectionsById.values.where((r) => r.hasAnyAnswer).toList();
    list.sort((a, b) => b.updatedAt.compareTo(a.updatedAt));
    return list;
  }

  /// Resumen compacto para el subtítulo dinámico de `BereaDrawer`.
  String getDrawerSubtitle({DateTime? now}) {
    if (!_hasConfiguredPlan && completedChaptersCount == 0) {
      return 'Lee toda la Biblia en un año con metas diarias';
    }
    final dayNum = getTodayDayNumber(now: now);
    final pct = completionPercentage.toStringAsFixed(0);
    return 'Plan de la Biblia en 365 días • Día $dayNum ($pct%)';
  }

  // ── Mutaciones de progreso y configuración (SQLite ACID + Sync Nativo) ────

  Future<void> selectPlan(
    String planId, {
    String? startDateSetting,
    bool markConfigured = true,
  }) async {
    if (planId != planCanonical && planId != planBlended) return;
    _activePlanId = planId;
    if (startDateSetting != null && startDateSetting.trim().isNotEmpty) {
      _startDateSetting = startDateSetting.trim();
      await StudyService.instance.setUserSetting(keyStartDate, _startDateSetting);
    }
    if (markConfigured) {
      _hasConfiguredPlan = true;
      await StudyService.instance.setUserSetting(keyHasConfigured, 'true');
    }
    await StudyService.instance.setUserSetting(keyActivePlanId, planId);
    await _ensurePlanDaysLoaded(planId);
    _reconcileActivePlanWithGlobalChapters();
    notifyListeners();
    if (!_isRunningInTest) {
      unawaited(syncNativeSchedule());
    }
  }

  Future<void> setStartDateSetting(String setting) async {
    _startDateSetting = setting.trim().isEmpty ? calendarYearMode : setting.trim();
    _hasConfiguredPlan = true;
    await StudyService.instance.setUserSetting(keyStartDate, _startDateSetting);
    await StudyService.instance.setUserSetting(keyHasConfigured, 'true');
    notifyListeners();
    if (!_isRunningInTest) {
      unawaited(syncNativeSchedule());
    }
  }

  /// Botón «Ponerme al día» sin culpa: ajusta la fecha de inicio para que
  /// el primer día pendiente pase a ser «Hoy».
  Future<int> catchUpToNextPending({DateTime? now}) async {
    final nextPending = getNextPendingDay(now: now);
    final newStart = calculateCatchUpStartDate(
      nextPendingDay: nextPending,
      today: now ?? DateTime.now(),
    );
    await setStartDateSetting(newStart);
    return nextPending;
  }

  /// Marca o desmarca un capítulo específico de un día.
  /// Retorna `true` si con esta acción se completó TODO el día por primera vez.
  Future<bool> toggleChapterCompleted({
    required int dayNumber,
    required String chapterKey,
    bool? forceValue,
  }) async {
    final day = getDay(dayNumber);
    if (day == null) return false;

    final id = _progressKey(_activePlanId, dayNumber);
    final existing = _progressById[id];
    final wasDayComplete = isDayCompleted(dayNumber);

    final currentSet = <String>{
      ...?existing?.completedChapters,
      ...day.chapterKeys.where(_globalCompletedChapters.contains),
    };

    final targetVal = forceValue ?? !currentSet.contains(chapterKey);
    if (targetVal) {
      currentSet.add(chapterKey);
      _globalCompletedChapters.add(chapterKey);
    } else {
      currentSet.remove(chapterKey);
      _globalCompletedChapters.remove(chapterKey);
    }

    final ordered =
        day.chapterKeys.where((k) => currentSet.contains(k)).toList();
    final isNowComplete =
        day.chapterKeys.isNotEmpty && ordered.length >= day.chapterKeys.length;
    final nowMs = DateTime.now().millisecondsSinceEpoch;

    final updated = UserReadingProgress(
      id: id,
      planId: _activePlanId,
      dayNumber: dayNumber,
      completedChapters: ordered,
      isDayCompleted: isNowComplete,
      quizScore: existing?.quizScore,
      quizTotal: existing?.quizTotal,
      completedAt:
          isNowComplete ? (existing?.completedAt ?? nowMs) : null,
      updatedAt: nowMs,
    );

    _progressById[id] = updated;
    if (!_hasConfiguredPlan) {
      _hasConfiguredPlan = true;
      await StudyService.instance.setUserSetting(keyHasConfigured, 'true');
    }
    notifyListeners();
    await _upsertProgress(updated);

    if (!_isRunningInTest) {
      unawaited(syncNativeSchedule());
    }

    return !wasDayComplete && isNowComplete;
  }

  /// Marca todos los capítulos del día como completados en un solo paso.
  Future<void> markDayCompleted(int dayNumber) async {
    final day = getDay(dayNumber);
    if (day == null) return;

    final id = _progressKey(_activePlanId, dayNumber);
    final existing = _progressById[id];
    final nowMs = DateTime.now().millisecondsSinceEpoch;

    _globalCompletedChapters.addAll(day.chapterKeys);
    final updated = UserReadingProgress(
      id: id,
      planId: _activePlanId,
      dayNumber: dayNumber,
      completedChapters: List<String>.from(day.chapterKeys),
      isDayCompleted: true,
      quizScore: existing?.quizScore,
      quizTotal: existing?.quizTotal,
      completedAt: existing?.completedAt ?? nowMs,
      updatedAt: nowMs,
    );

    _progressById[id] = updated;
    if (!_hasConfiguredPlan) {
      _hasConfiguredPlan = true;
      await StudyService.instance.setUserSetting(keyHasConfigured, 'true');
    }
    notifyListeners();
    await _upsertProgress(updated);

    if (!_isRunningInTest) {
      unawaited(syncNativeSchedule());
    }
  }

  /// Registra el puntaje de la Comprobación Rápida («¿Qué entendiste?»).
  Future<void> saveQuizScore({
    required int dayNumber,
    required int score,
    required int total,
  }) async {
    final day = getDay(dayNumber);
    final id = _progressKey(_activePlanId, dayNumber);
    final existing = _progressById[id];
    final nowMs = DateTime.now().millisecondsSinceEpoch;

    final updated = UserReadingProgress(
      id: id,
      planId: _activePlanId,
      dayNumber: dayNumber,
      completedChapters: existing?.completedChapters ??
          (day?.chapterKeys.where(_globalCompletedChapters.contains).toList() ??
              const []),
      isDayCompleted: existing?.isDayCompleted ?? false,
      quizScore: score,
      quizTotal: total,
      completedAt: existing?.completedAt,
      updatedAt: nowMs,
    );

    _progressById[id] = updated;
    notifyListeners();
    await _upsertProgress(updated);
  }

  /// Guarda la reflexión escrita en el Diario Anual y opcionalmente marca el día completado.
  Future<void> saveReflection({
    required int dayNumber,
    required String passagesLabel,
    required String summaryAnswer,
    required String godCharacterAnswer,
    required String applicationAnswer,
    required String dailyPromptAnswer,
    int? quizScore,
    int? quizTotal,
    bool markDayAsCompleted = true,
  }) async {
    final id = _progressKey(_activePlanId, dayNumber);
    final nowMs = DateTime.now().millisecondsSinceEpoch;

    final reflection = UserReadingReflection(
      id: id,
      planId: _activePlanId,
      dayNumber: dayNumber,
      passagesLabel: passagesLabel,
      summaryAnswer: summaryAnswer.trim(),
      godCharacterAnswer: godCharacterAnswer.trim(),
      applicationAnswer: applicationAnswer.trim(),
      dailyPromptAnswer: dailyPromptAnswer.trim(),
      updatedAt: nowMs,
    );

    _reflectionsById[id] = reflection;
    await _upsertReflection(reflection);

    if (quizScore != null && quizTotal != null) {
      await saveQuizScore(
        dayNumber: dayNumber,
        score: quizScore,
        total: quizTotal,
      );
    }

    if (markDayAsCompleted) {
      await markDayCompleted(dayNumber);
    } else {
      notifyListeners();
    }
  }

  Future<void> _upsertProgress(UserReadingProgress item) async {
    try {
      final db = await StudyService.instance.getUserDatabase();
      if (db == null) return;
      await db.insert(
        'user_reading_progress',
        item.toMap(),
        conflictAlgorithm: ConflictAlgorithm.replace,
      );
    } catch (e) {
      if (kDebugMode) {
        debugPrint('[ReadingPlanService] Error guardando progreso: $e');
      }
    }
  }

  Future<void> _upsertReflection(UserReadingReflection item) async {
    try {
      final db = await StudyService.instance.getUserDatabase();
      if (db == null) return;
      await db.insert(
        'user_reading_reflections',
        item.toMap(),
        conflictAlgorithm: ConflictAlgorithm.replace,
      );
    } catch (e) {
      if (kDebugMode) {
        debugPrint('[ReadingPlanService] Error guardando reflexión: $e');
      }
    }
  }

  // ── Configuración de Notificaciones (Principal + Nocturno Opcional) ───────

  Future<void> updateNotificationSettings({
    bool? enabled,
    int? hour,
    int? minute,
    bool? eveningEnabled,
    int? eveningHour,
    int? eveningMinute,
  }) async {
    final study = StudyService.instance;
    if (enabled != null) {
      _notifEnabled = enabled;
      await study.setUserSetting(keyNotifEnabled, enabled ? 'true' : 'false');
    }
    if (hour != null) {
      _notifHour = hour.clamp(0, 23);
      await study.setUserSetting(keyNotifHour, _notifHour.toString());
    }
    if (minute != null) {
      _notifMinute = minute.clamp(0, 59);
      await study.setUserSetting(keyNotifMinute, _notifMinute.toString());
    }
    if (eveningEnabled != null) {
      _eveningReminderEnabled = eveningEnabled;
      await study.setUserSetting(
        keyEveningReminder,
        eveningEnabled ? 'true' : 'false',
      );
    }
    if (eveningHour != null) {
      _eveningHour = eveningHour.clamp(0, 23);
      await study.setUserSetting(keyEveningHour, _eveningHour.toString());
    }
    if (eveningMinute != null) {
      _eveningMinute = eveningMinute.clamp(0, 59);
      await study.setUserSetting(keyEveningMinute, _eveningMinute.toString());
    }
    notifyListeners();

    if (!_isRunningInTest) {
      await syncNativeSchedule();
    }
  }

  /// Formato amigable 12h (ej. `7:00 AM`, `8:30 PM`).
  static String formatTime12h(int hour, int minute) {
    final period = hour >= 12 ? 'PM' : 'AM';
    final h12 = hour % 12 == 0 ? 12 : hour % 12;
    final mStr = minute.toString().padLeft(2, '0');
    return '$h12:$mStr $period';
  }

  // ── Puente Nativo (Android AlarmManager + Pantalla Bloqueada / iOS) ───────

  void initializeNativeBridge() {
    if (_bridgeInitialized || kIsWeb || _isRunningInTest) return;
    _bridgeInitialized = true;
    _channel.setMethodCallHandler((call) async {
      if (call.method == 'onDailyReadingNotificationTapped') {
        final raw = call.arguments;
        final payload = raw is Map
            ? Map<String, dynamic>.from(raw)
            : <String, dynamic>{'dayNumber': getTodayDayNumber()};
        _notifTapController.add(payload);
      }
    });
  }

  Future<Map<String, dynamic>?> consumePendingDeepLink() async {
    if (kIsWeb || _isRunningInTest) return null;
    try {
      final res = await _channel.invokeMethod<dynamic>('consumePendingDeepLink');
      if (res is Map) {
        return Map<String, dynamic>.from(res);
      }
    } catch (_) {}
    return null;
  }

  /// Envía la agenda de los próximos 14 días al motor nativo (SharedPreferences + AlarmManager)
  /// para que las notificaciones en pantalla bloqueada muestren el pasaje exacto
  /// incluso si el usuario no abre la app durante varios días.
  Future<bool> syncNativeSchedule({DateTime? now}) async {
    if (kIsWeb || _isRunningInTest) return false;
    try {
      final base = now ?? DateTime.now();
      final upcoming = <Map<String, dynamic>>[];

      for (int offset = 0; offset < 14; offset++) {
        final targetDate = DateTime(base.year, base.month, base.day)
            .add(Duration(days: offset));
        final info = getTodayInfo(now: targetDate);
        final day = getDay(info.dayNumber);
        final dateIso = formatIsoDate(targetDate);

        if (info.isLeapGraceDay) {
          upcoming.add({
            'dateIso': dateIso,
            'dayNumber': info.dayNumber,
            'title': 'Día de Gracia y Repaso (29 de febrero)',
            'passagesLabel': 'Ponte al día o medita en tu Diario de Reflexiones',
            'estimatedMinutes': 10,
            'isCompleted': false,
            'isLeapGraceDay': true,
          });
        } else if (day != null) {
          upcoming.add({
            'dateIso': dateIso,
            'dayNumber': day.dayNumber,
            'title': day.title,
            'passagesLabel': day.passagesLabel,
            'estimatedMinutes': day.estimatedMinutes,
            'isCompleted': isDayCompleted(day.dayNumber),
            'isLeapGraceDay': false,
          });
        }
      }

      final todayInfo = getTodayInfo(now: base);
      final ok = await _channel.invokeMethod<bool>('syncDailyReadingSchedule', {
        'enabled': _notifEnabled,
        'hour': _notifHour,
        'minute': _notifMinute,
        'eveningEnabled': _eveningReminderEnabled,
        'eveningHour': _eveningHour,
        'eveningMinute': _eveningMinute,
        'planId': _activePlanId,
        'todayDateIso': formatIsoDate(base),
        'todayDayNumber': todayInfo.dayNumber,
        'todayCompleted': isDayCompleted(todayInfo.dayNumber),
        'upcomingJson': jsonEncode(upcoming),
      });
      return ok ?? false;
    } catch (e) {
      if (kDebugMode) {
        debugPrint('[ReadingPlanService] Error syncNativeSchedule: $e');
      }
      return false;
    }
  }

  /// Dispara una notificación de prueba inmediata en bandeja y pantalla bloqueada.
  Future<bool> showTestNotificationNow() async {
    if (kIsWeb || _isRunningInTest) return false;
    try {
      final todayNum = getTodayDayNumber();
      final day = getDay(todayNum);
      final ok = await _channel.invokeMethod<bool>('showTestDailyNotification', {
        'dayNumber': todayNum,
        'title': day?.title ?? 'Lectura Anual',
        'passagesLabel': day?.passagesLabel ?? 'Génesis 1–3',
        'estimatedMinutes': day?.estimatedMinutes ?? 11,
      });
      return ok ?? false;
    } catch (e) {
      if (kDebugMode) {
        debugPrint('[ReadingPlanService] Error showTestNotificationNow: $e');
      }
      return false;
    }
  }

  /// Programa una notificación de verificación en `delaySeconds` segundos (ideal para validar pantalla bloqueada).
  Future<bool> scheduleVerificationNotification({int delaySeconds = 15}) async {
    if (kIsWeb || _isRunningInTest) return false;
    try {
      await syncNativeSchedule();
      final todayNum = getTodayDayNumber();
      final day = getDay(todayNum);
      final ok = await _channel.invokeMethod<bool>(
        'scheduleVerificationNotification',
        {
          'delaySeconds': delaySeconds,
          'dayNumber': todayNum,
          'title': day?.title ?? 'Lectura Anual',
          'passagesLabel': day?.passagesLabel ?? 'Génesis 1–3',
          'estimatedMinutes': day?.estimatedMinutes ?? 11,
        },
      );
      return ok ?? false;
    } catch (e) {
      if (kDebugMode) {
        debugPrint(
          '[ReadingPlanService] Error scheduleVerificationNotification: $e',
        );
      }
      return false;
    }
  }

  /// Solo para pruebas unitarias: reinicia el caché en memoria para aislar casos de prueba.
  @visibleForTesting
  void resetForTesting() {
    _initialized = false;
    _initCompleter = null;
    _activePlanId = planCanonical;
    _startDateSetting = calendarYearMode;
    _hasConfiguredPlan = false;
    _notifEnabled = true;
    _notifHour = 7;
    _notifMinute = 0;
    _eveningReminderEnabled = false;
    _eveningHour = 20;
    _eveningMinute = 30;
    _progressById.clear();
    _reflectionsById.clear();
    _globalCompletedChapters.clear();
    _daysByPlan.clear();
    activeSessionNotifier.value = null;
  }
}
