import 'package:flutter/material.dart';

import '../../core/theme.dart';
import '../../data/book_catalog.dart';
import '../../data/reading_plan_models.dart';
import '../../data/reading_plan_service.dart';
import '../../data/study_service.dart';
import '../bible/quick_verse_modal_sheet.dart';
import 'daily_comprehension_sheet.dart';

enum _CalendarFilter { all, pending, completed }

/// Pantalla principal del Plan de Lectura Anual (365 Días = 1.189 Capítulos).
///
/// Organizada en 3 pestañas limpias bajo el diseño **Pergamino Alejandrino**:
///  1. **Hoy**: Progreso anual, racha, capítulos de hoy, «¿Qué entendiste hoy?» y recordatorios.
///  2. **365 Días**: Calendario completo de los 12 meses con filtro y botón «Ponerme al día».
///  3. **Mis Reflexiones**: Diario permanente de respuestas «¿Qué entendiste?» con buscador.
class AnnualReadingPlanScreen extends StatefulWidget {
  final int initialTabIndex;
  final int? focusDayNumber;
  final void Function(String bookId, int chapter, int verse) onOpenVerse;
  final void Function(
    ReadingPlanDay day,
    ReadingChapterTarget chapterTarget,
  ) onOpenPlanChapter;

  const AnnualReadingPlanScreen({
    super.key,
    this.initialTabIndex = 0,
    this.focusDayNumber,
    required this.onOpenVerse,
    required this.onOpenPlanChapter,
  });

  @override
  State<AnnualReadingPlanScreen> createState() =>
      _AnnualReadingPlanScreenState();
}

class _AnnualReadingPlanScreenState extends State<AnnualReadingPlanScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  int _selectedMonth = 1; // 1..12
  _CalendarFilter _calendarFilter = _CalendarFilter.all;
  String _journalQuery = '';
  final TextEditingController _journalSearchCtrl = TextEditingController();

  static const List<String> _monthNamesShort = [
    'Ene',
    'Feb',
    'Mar',
    'Abr',
    'May',
    'Jun',
    'Jul',
    'Ago',
    'Sep',
    'Oct',
    'Nov',
    'Dic',
  ];

  // Límites exactos de día (1..365) por mes en un año estándar de 365 días
  static const List<(int, int)> _monthDayRanges = [
    (1, 31),
    (32, 59),
    (60, 90),
    (91, 120),
    (121, 151),
    (152, 181),
    (182, 212),
    (213, 243),
    (244, 273),
    (274, 304),
    (305, 334),
    (335, 365),
  ];

  @override
  void initState() {
    super.initState();
    _tabController = TabController(
      length: 3,
      vsync: this,
      initialIndex: widget.initialTabIndex.clamp(0, 2),
    );
    _initPlan();
  }

  Future<void> _initPlan() async {
    await ReadingPlanService.instance.initialize();
    if (!mounted) return;
    final dayNum =
        widget.focusDayNumber ?? ReadingPlanService.instance.getTodayDayNumber();
    setState(() {
      _selectedMonth = _monthForDay(dayNum);
    });
  }

  @override
  void dispose() {
    _tabController.dispose();
    _journalSearchCtrl.dispose();
    super.dispose();
  }

  int _monthForDay(int dayNumber) {
    final d = dayNumber.clamp(1, 365);
    for (int i = 0; i < _monthDayRanges.length; i++) {
      final (start, end) = _monthDayRanges[i];
      if (d >= start && d <= end) return i + 1;
    }
    return 1;
  }

  String _formatDateSpanish(DateTime d) {
    const months = [
      'ene',
      'feb',
      'mar',
      'abr',
      'may',
      'jun',
      'jul',
      'ago',
      'sep',
      'oct',
      'nov',
      'dic',
    ];
    return '${d.day} ${months[d.month - 1]} ${d.year}';
  }

  Future<void> _pickNotificationTime({required bool isEvening}) async {
    final service = ReadingPlanService.instance;
    final initial = TimeOfDay(
      hour: isEvening ? service.eveningHour : service.notifHour,
      minute: isEvening ? service.eveningMinute : service.notifMinute,
    );
    final picked = await showTimePicker(
      context: context,
      initialTime: initial,
      helpText: isEvening
          ? 'Hora del recordatorio nocturno (si faltó leer hoy)'
          : 'Hora de tu recordatorio diario en pantalla bloqueada',
    );
    if (picked == null || !mounted) return;
    if (isEvening) {
      await service.updateNotificationSettings(
        eveningEnabled: true,
        eveningHour: picked.hour,
        eveningMinute: picked.minute,
      );
    } else {
      await service.updateNotificationSettings(
        enabled: true,
        hour: picked.hour,
        minute: picked.minute,
      );
    }
    if (!mounted) return;
    AppSnackBar.show(
      context,
      icon: Icons.notifications_active_rounded,
      tone: AppSnackBarTone.success,
      message: isEvening
          ? 'Recordatorio nocturno actualizado a ${ReadingPlanService.formatTime12h(picked.hour, picked.minute)}.'
          : 'Recordatorio diario actualizado a ${ReadingPlanService.formatTime12h(picked.hour, picked.minute)}.',
    );
  }

  Future<void> _openPlanConfigurationSheet() async {
    final service = ReadingPlanService.instance;
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final accentGold =
        isDark ? const Color(0xFFFBBF24) : const Color(0xFFB45309);

    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (ctx) {
        return ListenableBuilder(
          listenable: service,
          builder: (ctx, _) {
            return SafeArea(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(18, 16, 18, 22),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.tune_rounded, color: accentGold),
                        const SizedBox(width: 10),
                        const Expanded(
                          child: Text(
                            'Configurar Plan Anual',
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                        ),
                        IconButton(
                          icon: const Icon(Icons.close_rounded),
                          onPressed: () => Navigator.of(ctx).pop(),
                        ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    Text(
                      'Ambas modalidades cubren exactamente los 66 libros y 1.189 capítulos. Puedes cambiar cuando quieras sin perder tus capítulos ya leídos.',
                      style: theme.textTheme.bodySmall,
                    ),
                    const SizedBox(height: 14),

                    for (final plan in service.plans)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 10),
                        child: _buildPlanOptionTile(
                          plan: plan,
                          selected: service.activePlanId == plan.planId,
                          accentGold: accentGold,
                          onTap: () async {
                            await service.selectPlan(plan.planId);
                            if (mounted) {
                              AppSnackBar.show(
                                context,
                                icon: Icons.swap_horiz_rounded,
                                tone: AppSnackBarTone.success,
                                message:
                                    'Plan cambiado a «${plan.name}» conservando tus capítulos leídos.',
                              );
                            }
                          },
                        ),
                      ),

                    const Divider(height: 22),
                    Text(
                      'MODO DE CALENDARIO',
                      style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w800,
                        letterSpacing: 0.7,
                        color: accentGold,
                      ),
                    ),
                    const SizedBox(height: 8),
                    SegmentedButton<bool>(
                      segments: const [
                        ButtonSegment<bool>(
                          value: true,
                          icon: Icon(Icons.calendar_today_rounded, size: 16),
                          label: Text('Año Calendario'),
                        ),
                        ButtonSegment<bool>(
                          value: false,
                          icon: Icon(Icons.flag_rounded, size: 16),
                          label: Text('Inicio Personalizado'),
                        ),
                      ],
                      selected: {service.isCalendarYearMode},
                      onSelectionChanged: (s) async {
                        if (s.first) {
                          await service.setStartDateSetting(
                            ReadingPlanService.calendarYearMode,
                          );
                        } else {
                          final picked = await showDatePicker(
                            context: ctx,
                            initialDate: DateTime.now(),
                            firstDate: DateTime(2020, 1, 1),
                            lastDate: DateTime(2035, 12, 31),
                            helpText: 'Elige la fecha de tu Día 1',
                          );
                          if (picked != null) {
                            await service.setStartDateSetting(
                              ReadingPlanService.formatIsoDate(picked),
                            );
                          }
                        }
                      },
                    ),
                    const SizedBox(height: 8),
                    Text(
                      service.isCalendarYearMode
                          ? 'Día 1 = 1 de enero • Día 365 = 31 de diciembre (29 feb es Día de Gracia y Repaso).'
                          : 'Tu Día 1 inició el ${service.startDateSetting}. Puedes reajustarlo en cualquier momento con «Ponerme al día».',
                      style: theme.textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
            );
          },
        );
      },
    );
  }

  Widget _buildPlanOptionTile({
    required ReadingPlan plan,
    required bool selected,
    required Color accentGold,
    required VoidCallback onTap,
  }) {
    final theme = Theme.of(context);
    return InkWell(
      borderRadius: BorderRadius.circular(12),
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: selected
              ? accentGold.withValues(alpha: 0.12)
              : theme.colorScheme.surface,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: selected ? accentGold : theme.colorScheme.outlineVariant,
            width: selected ? 1.6 : 1.0,
          ),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(
              selected
                  ? Icons.radio_button_checked_rounded
                  : Icons.radio_button_off_rounded,
              color: selected ? accentGold : theme.colorScheme.onSurfaceVariant,
              size: 20,
            ),
            const SizedBox(width: 10),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    plan.name,
                    style: const TextStyle(
                      fontWeight: FontWeight.w800,
                      fontSize: 13.5,
                    ),
                  ),
                  const SizedBox(height: 3),
                  Text(
                    plan.description,
                    style: theme.textTheme.bodySmall?.copyWith(height: 1.35),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _handleCatchUp() async {
    final service = ReadingPlanService.instance;
    final nextPending = service.getNextPendingDay();
    final confirm = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Ponerme al día sin culpa'),
        content: Text(
          'Reajustaremos tu fecha de inicio para que el Día $nextPending (tu próximo día pendiente) pase a ser «Hoy». Mantendrás 100% de tus capítulos leídos y reflexiones.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(false),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(ctx).pop(true),
            child: const Text('Reajustar ahora'),
          ),
        ],
      ),
    );
    if (confirm != true || !mounted) return;
    final dayNum = await service.catchUpToNextPending();
    if (!mounted) return;
    setState(() => _selectedMonth = _monthForDay(dayNum));
    AppSnackBar.show(
      context,
      icon: Icons.event_available_rounded,
      tone: AppSnackBarTone.success,
      message: '¡Listo! Tu jornada de hoy ahora es el Día $dayNum.',
    );
  }

  void _openComprehension(ReadingPlanDay day, {int initialTab = 0}) {
    DailyComprehensionSheet.show(
      context,
      day: day,
      initialTabIndex: initialTab,
      onOpenFullReader: widget.onOpenVerse,
    );
  }

  void _openKeyVerse(String ref) {
    final parsed = BookCatalog.parseReference(ref);
    if (parsed == null) return;
    QuickVerseModalSheet.show(
      context,
      bookId: parsed.bookId,
      chapter: parsed.chapter,
      verse: parsed.verse,
      rawRef: '${parsed.bookName} ${parsed.chapter}:${parsed.verse}',
      onOpenFullReader: widget.onOpenVerse,
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final accentGold =
        isDark ? const Color(0xFFFBBF24) : const Color(0xFFB45309);

    return ListenableBuilder(
      listenable: ReadingPlanService.instance,
      builder: (context, _) {
        final service = ReadingPlanService.instance;
        final reflectionsCount = service.allReflections.length;

        return Scaffold(
          appBar: AppBar(
            title: const Text('Lectura Anual'),
            actions: [
              IconButton(
                icon: Icon(
                  isDark ? Icons.light_mode_rounded : Icons.dark_mode_rounded,
                  color: accentGold,
                ),
                tooltip: isDark ? 'Modo claro' : 'Modo oscuro',
                onPressed: () => StudyService.instance.toggleTheme(),
              ),
              IconButton(
                icon: const Icon(Icons.tune_rounded),
                tooltip: 'Cambiar modalidad de plan y calendario',
                onPressed: _openPlanConfigurationSheet,
              ),
            ],
            bottom: TabBar(
              controller: _tabController,
              indicatorColor: accentGold,
              labelColor: accentGold,
              unselectedLabelColor: theme.colorScheme.onSurfaceVariant,
              labelStyle: const TextStyle(
                fontWeight: FontWeight.w800,
                fontSize: 13,
              ),
              tabs: [
                const Tab(icon: Icon(Icons.today_rounded), text: 'Hoy'),
                const Tab(
                  icon: Icon(Icons.calendar_month_rounded),
                  text: '365 Días',
                ),
                Tab(
                  icon: const Icon(Icons.auto_stories_rounded),
                  text: 'Reflexiones ($reflectionsCount)',
                ),
              ],
            ),
          ),
          body: !service.isInitialized
              ? const Center(child: CircularProgressIndicator())
              : TabBarView(
                  controller: _tabController,
                  children: [
                    _buildTodayTab(service, theme, isDark, accentGold),
                    _buildCalendarTab(service, theme, isDark, accentGold),
                    _buildJournalTab(service, theme, isDark, accentGold),
                  ],
                ),
        );
      },
    );
  }

  // ───────────────────────────────────────────────────────────────────────────
  // PESTAÑA 1 — HOY
  // ───────────────────────────────────────────────────────────────────────────
  Widget _buildTodayTab(
    ReadingPlanService service,
    ThemeData theme,
    bool isDark,
    Color accentGold,
  ) {
    final todayInfo = service.getTodayInfo();
    final activeDayNum = widget.focusDayNumber ?? todayInfo.dayNumber;
    final todayDay = service.getDay(activeDayNum) ??
        (service.activePlanDays.isNotEmpty
            ? service.activePlanDays.first
            : null);

    final completedChapters = service.completedChaptersCount;
    final pct = service.completionPercentage;
    final streak = service.getCurrentStreak();
    final behind = service.getBehindDaysCount();

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 28),
      children: [
        // Selector rápido inicial si el usuario aún no ha elegido modalidad
        if (!service.hasConfiguredPlan)
          _buildFirstTimeSelectorCard(service, theme, accentGold),

        // 1. Cabecera de Progreso Anual
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                Row(
                  children: [
                    SizedBox(
                      width: 74,
                      height: 74,
                      child: Stack(
                        fit: StackFit.expand,
                        children: [
                          CircularProgressIndicator(
                            value: (pct / 100.0).clamp(0.0, 1.0),
                            strokeWidth: 7,
                            backgroundColor:
                                accentGold.withValues(alpha: 0.16),
                            valueColor:
                                AlwaysStoppedAnimation<Color>(accentGold),
                          ),
                          Center(
                            child: Text(
                              '${pct.toStringAsFixed(pct >= 10 ? 0 : 1)}%',
                              style: TextStyle(
                                fontSize: 15,
                                fontWeight: FontWeight.w900,
                                color: accentGold,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            service.activePlan.name,
                            style: theme.textTheme.titleSmall?.copyWith(
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '$completedChapters / 1.189 capítulos • ${service.completedDaysCount} / 365 días',
                            style: theme.textTheme.bodySmall?.copyWith(
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            spacing: 8,
                            runSpacing: 6,
                            children: [
                              _buildMetricPill(
                                icon: Icons.local_fire_department_rounded,
                                label: streak == 1
                                    ? '1 día seguido'
                                    : '$streak días seguidos',
                                color: const Color(0xFFEA580C),
                                isDark: isDark,
                              ),
                              _buildMetricPill(
                                icon: behind == 0
                                    ? Icons.check_circle_rounded
                                    : Icons.schedule_rounded,
                                label: behind == 0
                                    ? 'Al día'
                                    : '$behind por recuperar',
                                color: behind == 0
                                    ? const Color(0xFF10B981)
                                    : accentGold,
                                isDark: isDark,
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                if (behind > 0) ...[
                  const SizedBox(height: 12),
                  SizedBox(
                    width: double.infinity,
                    child: OutlinedButton.icon(
                      icon: const Icon(Icons.auto_fix_high_rounded, size: 18),
                      label: const Text('Ponerme al día sin culpa'),
                      onPressed: _handleCatchUp,
                    ),
                  ),
                ],
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),

        // Aviso especial de año bisiesto (29 de febrero)
        if (todayInfo.isLeapGraceDay)
          Container(
            margin: const EdgeInsets.only(bottom: 12),
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: accentGold.withValues(alpha: 0.14),
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: accentGold.withValues(alpha: 0.45)),
            ),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(Icons.auto_awesome_rounded, color: accentGold),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '29 de febrero — Día de Gracia y Repaso',
                        style: TextStyle(
                          fontWeight: FontWeight.w800,
                          color: accentGold,
                        ),
                      ),
                      const SizedBox(height: 4),
                      const Text(
                        'Hoy es una jornada de regalo en el año bisiesto para ponerte al día con lecturas pendientes o repasar tu Diario de Reflexiones sin desplazar el calendario de 365 días.',
                        style: TextStyle(fontSize: 12.5, height: 1.38),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

        // 2. Tarjeta «Lectura del Día X»
        if (todayDay != null)
          _buildTodayReadingCard(service, todayDay, theme, isDark, accentGold),

        const SizedBox(height: 12),

        // 3. Tarjeta rápida de Notificaciones (Pantalla Bloqueada + Nocturno Editable)
        _buildReminderQuickCard(service, theme, isDark, accentGold),
      ],
    );
  }

  Widget _buildFirstTimeSelectorCard(
    ReadingPlanService service,
    ThemeData theme,
    Color accentGold,
  ) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: accentGold.withValues(alpha: 0.11),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: accentGold.withValues(alpha: 0.45)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.waving_hand_rounded, color: accentGold, size: 20),
              const SizedBox(width: 8),
              const Expanded(
                child: Text(
                  'Elige tu Plan de Lectura Anual',
                  style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14.5),
                ),
              ),
            ],
          ),
          const SizedBox(height: 6),
          const Text(
            'Ambos recorren el 100% de la Biblia (66 libros / 1.189 capítulos) en 365 días. Puedes cambiar luego sin perder avances.',
            style: TextStyle(fontSize: 12.5, height: 1.35),
          ),
          const SizedBox(height: 10),
          Row(
            children: [
              Expanded(
                child: FilledButton(
                  onPressed: () => service.selectPlan(
                    ReadingPlanService.planCanonical,
                    startDateSetting:
                        ReadingPlanService.formatIsoDate(DateTime.now()),
                  ),
                  child: const Text(
                    'Canónico\n(Gn → Ap)',
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: OutlinedButton(
                  onPressed: () => service.selectPlan(
                    ReadingPlanService.planBlended,
                    startDateSetting:
                        ReadingPlanService.formatIsoDate(DateTime.now()),
                  ),
                  child: const Text(
                    'Equilibrado\n(AT + NT + Sal)',
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildTodayReadingCard(
    ReadingPlanService service,
    ReadingPlanDay day,
    ThemeData theme,
    bool isDark,
    Color accentGold,
  ) {
    final targets = day.chapterTargets;
    final dayCompleted = service.isDayCompleted(day.dayNumber);
    final progress = service.getProgressForDay(day.dayNumber);
    final reflection = service.getReflectionForDay(day.dayNumber);
    final hasReflection = reflection != null && reflection.hasAnyAnswer;
    final scheduledDate = ReadingPlanService.dateForDayNumber(
      dayNumber: day.dayNumber,
      startDateSetting: service.startDateSetting,
    );

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                  decoration: BoxDecoration(
                    color: accentGold.withValues(alpha: 0.16),
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    'DÍA ${day.dayNumber} DE 365',
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.w900,
                      letterSpacing: 0.6,
                      color: accentGold,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    '${_formatDateSpanish(scheduledDate)} • ≈ ${day.estimatedMinutes} min',
                    style: theme.textTheme.bodySmall?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
                if (dayCompleted)
                  const Icon(
                    Icons.check_circle_rounded,
                    color: Color(0xFF10B981),
                    size: 22,
                  ),
              ],
            ),
            const SizedBox(height: 10),
            Text(
              day.passagesLabel,
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.w900,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              day.title,
              style: theme.textTheme.bodyMedium?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
                fontWeight: FontWeight.w600,
              ),
            ),
            if (day.keyVerseRef.isNotEmpty) ...[
              const SizedBox(height: 8),
              InkWell(
                borderRadius: BorderRadius.circular(8),
                onTap: () => _openKeyVerse(day.keyVerseRef),
                child: Container(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                  decoration: BoxDecoration(
                    color: theme.colorScheme.surfaceContainer,
                    borderRadius: BorderRadius.circular(8),
                    border: Border.all(color: theme.colorScheme.outlineVariant),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.auto_awesome_rounded,
                          size: 14, color: accentGold),
                      const SizedBox(width: 6),
                      Text(
                        'Versículo clave: ${day.keyVerseRef}',
                        style: TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w700,
                          color: accentGold,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ],
            const Divider(height: 22),

            // Lista interactiva de capítulos de hoy
            for (final target in targets) ...[
              Builder(
                builder: (context) {
                  final done =
                      service.isChapterCompleted(day.dayNumber, target.key);
                  return Container(
                    margin: const EdgeInsets.only(bottom: 8),
                    decoration: BoxDecoration(
                      color: done
                          ? (isDark
                              ? const Color(0xFF152D22)
                              : const Color(0xFFECFDF5))
                          : theme.colorScheme.surfaceContainerLow,
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: done
                            ? const Color(0xFF10B981).withValues(alpha: 0.5)
                            : theme.colorScheme.outlineVariant,
                      ),
                    ),
                    child: ListTile(
                      dense: true,
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 8,
                        vertical: 2,
                      ),
                      leading: Checkbox(
                        value: done,
                        activeColor: const Color(0xFF10B981),
                        onChanged: (val) async {
                          final justCompleted =
                              await service.toggleChapterCompleted(
                            dayNumber: day.dayNumber,
                            chapterKey: target.key,
                            forceValue: val ?? false,
                          );
                          if (justCompleted && mounted) {
                            _promptComprehensionAfterCompletion(day);
                          }
                        },
                      ),
                      title: Text(
                        target.label,
                        style: TextStyle(
                          fontWeight: FontWeight.w700,
                          fontSize: 14.5,
                          decoration:
                              done ? TextDecoration.lineThrough : null,
                        ),
                      ),
                      subtitle: Text(
                        done ? 'Leído ✓' : 'Toca «Leer» para abrir en Biblia Interlineal',
                        style: theme.textTheme.bodySmall,
                      ),
                      trailing: FilledButton.tonalIcon(
                        style: FilledButton.styleFrom(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 12,
                            vertical: 6,
                          ),
                          visualDensity: VisualDensity.compact,
                        ),
                        icon: const Icon(Icons.menu_book_rounded, size: 16),
                        label: const Text('Leer'),
                        onPressed: () {
                          widget.onOpenPlanChapter(day, target);
                        },
                      ),
                    ),
                  );
                },
              ),
            ],

            const SizedBox(height: 8),

            // Botón destacado «¿Qué entendiste hoy?»
            SizedBox(
              width: double.infinity,
              child: FilledButton.icon(
                style: FilledButton.styleFrom(
                  backgroundColor:
                      hasReflection ? const Color(0xFF059669) : accentGold,
                  foregroundColor: (hasReflection || !isDark)
                      ? Colors.white
                      : const Color(0xFF181412),
                  padding: const EdgeInsets.symmetric(vertical: 14),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
                icon: Icon(
                  hasReflection
                      ? Icons.check_circle_outline_rounded
                      : Icons.psychology_alt_rounded,
                ),
                label: Text(
                  hasReflection
                      ? 'Reflexión guardada • Editar${progress?.quizScore != null ? ' (${progress!.quizScore}/${progress.quizTotal})' : ''}'
                      : '✍️ ¿Qué entendiste hoy?',
                  style: const TextStyle(
                    fontWeight: FontWeight.w800,
                    fontSize: 14,
                  ),
                ),
                onPressed: () => _openComprehension(day),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _promptComprehensionAfterCompletion(ReadingPlanDay day) async {
    final go = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('¡Lectura del Día ${day.dayNumber} completada!'),
        content: const Text(
          '¿Deseas responder las preguntas rápidas de «¿Qué entendiste hoy?» y guardar tu reflexión en el Diario Anual?',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(false),
            child: const Text('Más tarde'),
          ),
          FilledButton.icon(
            icon: const Icon(Icons.psychology_alt_rounded, size: 18),
            label: const Text('Responder ahora'),
            onPressed: () => Navigator.of(ctx).pop(true),
          ),
        ],
      ),
    );
    if (go == true && mounted) {
      _openComprehension(day);
    }
  }

  Widget _buildReminderQuickCard(
    ReadingPlanService service,
    ThemeData theme,
    bool isDark,
    Color accentGold,
  ) {
    final primaryTime =
        ReadingPlanService.formatTime12h(service.notifHour, service.notifMinute);
    final eveningTime = ReadingPlanService.formatTime12h(
      service.eveningHour,
      service.eveningMinute,
    );

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.notifications_active_rounded,
                    size: 19, color: accentGold),
                const SizedBox(width: 8),
                const Expanded(
                  child: Text(
                    'Recordatorios Diarios (Pantalla Bloqueada)',
                    style: TextStyle(fontWeight: FontWeight.w800, fontSize: 13.5),
                  ),
                ),
                TextButton(
                  onPressed: () async {
                    final shown = await service.showTestNotificationNow();
                    if (!mounted) return;
                    AppSnackBar.show(
                      context,
                      icon: shown
                          ? Icons.notifications_active_rounded
                          : Icons.warning_amber_rounded,
                      tone: shown
                          ? AppSnackBarTone.success
                          : AppSnackBarTone.warning,
                      message: shown
                          ? 'Notificación de prueba enviada a la bandeja y pantalla bloqueada.'
                          : 'Activa el permiso de notificaciones en Android para ver el aviso.',
                    );
                  },
                  child: const Text('Probar'),
                ),
              ],
            ),
            const SizedBox(height: 6),
            ListTile(
              dense: true,
              contentPadding: EdgeInsets.zero,
              leading: Icon(Icons.wb_twilight_rounded, color: accentGold),
              title: Text(
                'Recordatorio diario: $primaryTime',
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
              subtitle: const Text(
                'Toca la hora para editar • Visible en pantalla bloqueada',
              ),
              onTap: () => _pickNotificationTime(isEvening: false),
              trailing: Switch(
                value: service.notifEnabled,
                onChanged: (v) =>
                    service.updateNotificationSettings(enabled: v),
              ),
            ),
            if (service.notifEnabled) ...[
              const Divider(height: 12),
              ListTile(
                dense: true,
                contentPadding: EdgeInsets.zero,
                leading: const Icon(Icons.nightlight_round),
                title: Text(
                  'Recordatorio nocturno: $eveningTime',
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
                subtitle: const Text(
                  'Solo si aún faltó completar la lectura de hoy (editable)',
                ),
                onTap: () => _pickNotificationTime(isEvening: true),
                trailing: Switch(
                  value: service.eveningReminderEnabled,
                  onChanged: (v) =>
                      service.updateNotificationSettings(eveningEnabled: v),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildMetricPill({
    required IconData icon,
    required String label,
    required Color color,
    required bool isDark,
  }) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color.withValues(alpha: isDark ? 0.2 : 0.12),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: color.withValues(alpha: 0.4)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: color),
          const SizedBox(width: 4),
          Text(
            label,
            style: TextStyle(
              fontSize: 11.5,
              fontWeight: FontWeight.w700,
              color: isDark ? Colors.white : color,
            ),
          ),
        ],
      ),
    );
  }

  // ───────────────────────────────────────────────────────────────────────────
  // PESTAÑA 2 — 365 DÍAS (CALENDARIO COMPLETO MESES 1–12)
  // ───────────────────────────────────────────────────────────────────────────
  Widget _buildCalendarTab(
    ReadingPlanService service,
    ThemeData theme,
    bool isDark,
    Color accentGold,
  ) {
    final todayNum = service.getTodayDayNumber();
    final (startDay, endDay) = _monthDayRanges[_selectedMonth - 1];
    final monthDays = service.activePlanDays.where((d) {
      if (d.dayNumber < startDay || d.dayNumber > endDay) return false;
      final done = service.isDayCompleted(d.dayNumber);
      if (_calendarFilter == _CalendarFilter.completed) return done;
      if (_calendarFilter == _CalendarFilter.pending) return !done;
      return true;
    }).toList();

    return Column(
      children: [
        // Selector horizontal de los 12 meses
        SizedBox(
          height: 50,
          child: ListView.separated(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
            scrollDirection: Axis.horizontal,
            itemCount: 12,
            separatorBuilder: (_, __) => const SizedBox(width: 6),
            itemBuilder: (context, index) {
              final m = index + 1;
              final selected = m == _selectedMonth;
              final label = service.isCalendarYearMode
                  ? _monthNamesShort[index]
                  : 'Mes $m';
              return ChoiceChip(
                label: Text(label),
                selected: selected,
                selectedColor: accentGold.withValues(alpha: 0.22),
                labelStyle: TextStyle(
                  fontWeight: selected ? FontWeight.w800 : FontWeight.w600,
                  color: selected ? accentGold : null,
                ),
                onSelected: (_) => setState(() => _selectedMonth = m),
              );
            },
          ),
        ),

        // Filtros + Ir a Hoy
        Padding(
          padding: const EdgeInsets.fromLTRB(14, 0, 14, 8),
          child: Row(
            children: [
              Expanded(
                child: Wrap(
                  spacing: 6,
                  children: [
                    FilterChip(
                      label: const Text('Todos', style: TextStyle(fontSize: 12)),
                      selected: _calendarFilter == _CalendarFilter.all,
                      onSelected: (_) =>
                          setState(() => _calendarFilter = _CalendarFilter.all),
                    ),
                    FilterChip(
                      label: const Text('Pendientes',
                          style: TextStyle(fontSize: 12)),
                      selected: _calendarFilter == _CalendarFilter.pending,
                      onSelected: (_) => setState(
                          () => _calendarFilter = _CalendarFilter.pending),
                    ),
                    FilterChip(
                      label: const Text('Completados',
                          style: TextStyle(fontSize: 12)),
                      selected: _calendarFilter == _CalendarFilter.completed,
                      onSelected: (_) => setState(
                          () => _calendarFilter = _CalendarFilter.completed),
                    ),
                  ],
                ),
              ),
              TextButton.icon(
                icon: const Icon(Icons.my_location_rounded, size: 16),
                label: const Text('Hoy'),
                onPressed: () {
                  setState(() {
                    _selectedMonth = _monthForDay(todayNum);
                    _calendarFilter = _CalendarFilter.all;
                  });
                },
              ),
            ],
          ),
        ),

        Expanded(
          child: monthDays.isEmpty
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text(
                      'No hay jornadas en este mes con el filtro seleccionado.',
                      style: theme.textTheme.bodyMedium,
                      textAlign: TextAlign.center,
                    ),
                  ),
                )
              : ListView.builder(
                  padding: const EdgeInsets.fromLTRB(14, 2, 14, 24),
                  itemCount: monthDays.length,
                  itemBuilder: (context, idx) {
                    final day = monthDays[idx];
                    final done = service.isDayCompleted(day.dayNumber);
                    final isToday = day.dayNumber == todayNum;
                    final isOverdue = !done && day.dayNumber < todayNum;
                    final hasRefl = service
                            .getReflectionForDay(day.dayNumber)
                            ?.hasAnyAnswer ??
                        false;

                    Color badgeBg = theme.colorScheme.surfaceContainerHighest;
                    Color badgeFg = theme.colorScheme.onSurfaceVariant;
                    String statusLabel = 'Pendiente';

                    if (done) {
                      badgeBg = const Color(0xFF10B981).withValues(alpha: 0.16);
                      badgeFg = const Color(0xFF10B981);
                      statusLabel = 'Completado';
                    } else if (isToday) {
                      badgeBg = accentGold.withValues(alpha: 0.2);
                      badgeFg = accentGold;
                      statusLabel = 'Hoy';
                    } else if (isOverdue) {
                      badgeBg = const Color(0xFFEA580C).withValues(alpha: 0.16);
                      badgeFg = const Color(0xFFEA580C);
                      statusLabel = 'Atrasado';
                    }

                    return Card(
                      margin: const EdgeInsets.only(bottom: 8),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                        side: BorderSide(
                          color: isToday
                              ? accentGold
                              : theme.colorScheme.outlineVariant,
                          width: isToday ? 1.6 : 1.0,
                        ),
                      ),
                      child: ListTile(
                        leading: CircleAvatar(
                          backgroundColor: badgeBg,
                          foregroundColor: badgeFg,
                          radius: 20,
                          child: done
                              ? const Icon(Icons.check_rounded, size: 20)
                              : Text(
                                  '${day.dayNumber}',
                                  style: const TextStyle(
                                    fontWeight: FontWeight.w900,
                                    fontSize: 12.5,
                                  ),
                                ),
                        ),
                        title: Text(
                          day.passagesLabel,
                          style: const TextStyle(
                            fontWeight: FontWeight.w800,
                            fontSize: 14,
                          ),
                        ),
                        subtitle: Row(
                          children: [
                            Text(
                              'Día ${day.dayNumber} • ≈ ${day.estimatedMinutes} min',
                              style: theme.textTheme.bodySmall,
                            ),
                            if (hasRefl) ...[
                              const SizedBox(width: 6),
                              Icon(Icons.edit_note_rounded,
                                  size: 15, color: accentGold),
                            ],
                          ],
                        ),
                        trailing: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 4,
                          ),
                          decoration: BoxDecoration(
                            color: badgeBg,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            statusLabel,
                            style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w800,
                              color: badgeFg,
                            ),
                          ),
                        ),
                        onTap: () => _showDayDetailSheet(day),
                      ),
                    );
                  },
                ),
        ),
      ],
    );
  }

  void _showDayDetailSheet(ReadingPlanDay day) {
    final service = ReadingPlanService.instance;
    showModalBottomSheet<void>(
      context: context,
      builder: (ctx) {
        return ListenableBuilder(
          listenable: service,
          builder: (ctx, _) {
            final targets = day.chapterTargets;
            return SafeArea(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(18, 16, 18, 20),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Día ${day.dayNumber} de 365 • ${day.passagesLabel}',
                      style: const TextStyle(
                        fontSize: 17,
                        fontWeight: FontWeight.w900,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(day.title, style: Theme.of(ctx).textTheme.bodySmall),
                    const SizedBox(height: 12),
                    for (final target in targets)
                      ListTile(
                        dense: true,
                        contentPadding: EdgeInsets.zero,
                        leading: Checkbox(
                          value:
                              service.isChapterCompleted(day.dayNumber, target.key),
                          onChanged: (v) => service.toggleChapterCompleted(
                            dayNumber: day.dayNumber,
                            chapterKey: target.key,
                            forceValue: v ?? false,
                          ),
                        ),
                        title: Text(
                          target.label,
                          style: const TextStyle(fontWeight: FontWeight.w700),
                        ),
                        trailing: TextButton.icon(
                          icon: const Icon(Icons.menu_book_rounded, size: 16),
                          label: const Text('Leer'),
                          onPressed: () {
                            Navigator.of(ctx).pop();
                            widget.onOpenPlanChapter(day, target);
                          },
                        ),
                      ),
                    const SizedBox(height: 8),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        icon: const Icon(Icons.psychology_alt_rounded),
                        label: const Text('Responder «¿Qué entendiste?»'),
                        onPressed: () {
                          Navigator.of(ctx).pop();
                          _openComprehension(day);
                        },
                      ),
                    ),
                  ],
                ),
              ),
            );
          },
        );
      },
    );
  }

  // ───────────────────────────────────────────────────────────────────────────
  // PESTAÑA 3 — MIS REFLEXIONES (DIARIO ANUAL «¿QUÉ ENTENDISTE?»)
  // ───────────────────────────────────────────────────────────────────────────
  Widget _buildJournalTab(
    ReadingPlanService service,
    ThemeData theme,
    bool isDark,
    Color accentGold,
  ) {
    final all = service.allReflections;
    final q = _journalQuery.trim().toLowerCase();
    final filtered = q.isEmpty
        ? all
        : all.where((r) {
            return r.passagesLabel.toLowerCase().contains(q) ||
                r.summaryAnswer.toLowerCase().contains(q) ||
                r.godCharacterAnswer.toLowerCase().contains(q) ||
                r.applicationAnswer.toLowerCase().contains(q) ||
                r.dailyPromptAnswer.toLowerCase().contains(q) ||
                'día ${r.dayNumber}'.contains(q);
          }).toList();

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
          child: TextField(
            controller: _journalSearchCtrl,
            decoration: InputDecoration(
              prefixIcon: const Icon(Icons.search_rounded),
              hintText: 'Buscar por libro, día o palabra clave...',
              suffixIcon: _journalQuery.isNotEmpty
                  ? IconButton(
                      icon: const Icon(Icons.clear_rounded),
                      onPressed: () {
                        _journalSearchCtrl.clear();
                        setState(() => _journalQuery = '');
                      },
                    )
                  : null,
              contentPadding:
                  const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
            ),
            onChanged: (v) => setState(() => _journalQuery = v),
          ),
        ),
        Expanded(
          child: filtered.isEmpty
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(28),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(
                          Icons.auto_stories_outlined,
                          size: 54,
                          color: accentGold.withValues(alpha: 0.6),
                        ),
                        const SizedBox(height: 12),
                        Text(
                          all.isEmpty
                              ? 'Tu Diario Anual aún está en blanco'
                              : 'Sin coincidencias para «$_journalQuery»',
                          style: theme.textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.w800,
                          ),
                          textAlign: TextAlign.center,
                        ),
                        const SizedBox(height: 6),
                        Text(
                          all.isEmpty
                              ? 'Al completar tu lectura diaria, pulsa «¿Qué entendiste hoy?» para atesorar aquí tus reflexiones de todo el año.'
                              : 'Prueba con otro libro o término.',
                          style: theme.textTheme.bodySmall,
                          textAlign: TextAlign.center,
                        ),
                      ],
                    ),
                  ),
                )
              : ListView.builder(
                  padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                  itemCount: filtered.length,
                  itemBuilder: (context, idx) {
                    final refl = filtered[idx];
                    final prog = service.getProgressForDay(
                      refl.dayNumber,
                      planId: refl.planId,
                    );
                    final dayObj = service.getDay(
                      refl.dayNumber,
                      planId: refl.planId,
                    );

                    return Card(
                      margin: const EdgeInsets.only(bottom: 12),
                      child: Padding(
                        padding: const EdgeInsets.all(14),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                Container(
                                  padding: const EdgeInsets.symmetric(
                                    horizontal: 8,
                                    vertical: 3,
                                  ),
                                  decoration: BoxDecoration(
                                    color: accentGold.withValues(alpha: 0.16),
                                    borderRadius: BorderRadius.circular(8),
                                  ),
                                  child: Text(
                                    'Día ${refl.dayNumber}',
                                    style: TextStyle(
                                      fontSize: 11.5,
                                      fontWeight: FontWeight.w800,
                                      color: accentGold,
                                    ),
                                  ),
                                ),
                                const SizedBox(width: 8),
                                Expanded(
                                  child: Text(
                                    refl.passagesLabel,
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w800,
                                      fontSize: 14,
                                    ),
                                    overflow: TextOverflow.ellipsis,
                                  ),
                                ),
                                if (prog?.quizScore != null &&
                                    prog?.quizTotal != null)
                                  Container(
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: 7,
                                      vertical: 2,
                                    ),
                                    decoration: BoxDecoration(
                                      color: const Color(0xFF10B981)
                                          .withValues(alpha: 0.16),
                                      borderRadius: BorderRadius.circular(8),
                                    ),
                                    child: Text(
                                      '${prog!.quizScore}/${prog.quizTotal}',
                                      style: const TextStyle(
                                        fontSize: 11,
                                        fontWeight: FontWeight.w800,
                                        color: Color(0xFF10B981),
                                      ),
                                    ),
                                  ),
                              ],
                            ),
                            const SizedBox(height: 4),
                            Text(
                              _formatDateSpanish(refl.updatedDateTime),
                              style: theme.textTheme.bodySmall,
                            ),
                            const Divider(height: 16),
                            if (refl.summaryAnswer.isNotEmpty)
                              _buildJournalEntry(
                                '💡 Idea principal',
                                refl.summaryAnswer,
                                accentGold,
                              ),
                            if (refl.godCharacterAnswer.isNotEmpty)
                              _buildJournalEntry(
                                '👑 Sobre Dios',
                                refl.godCharacterAnswer,
                                accentGold,
                              ),
                            if (refl.applicationAnswer.isNotEmpty)
                              _buildJournalEntry(
                                '🌱 Aplicación práctica',
                                refl.applicationAnswer,
                                accentGold,
                              ),
                            if (refl.dailyPromptAnswer.isNotEmpty)
                              _buildJournalEntry(
                                '✨ Reflexión del día',
                                refl.dailyPromptAnswer,
                                accentGold,
                              ),
                            const SizedBox(height: 6),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.end,
                              children: [
                                if (dayObj != null &&
                                    dayObj.chapterTargets.isNotEmpty)
                                  TextButton.icon(
                                    icon: const Icon(Icons.menu_book_rounded,
                                        size: 16),
                                    label: const Text('Ir al pasaje'),
                                    onPressed: () {
                                      final first =
                                          dayObj.chapterTargets.first;
                                      widget.onOpenVerse(
                                        first.bookId,
                                        first.chapter,
                                        1,
                                      );
                                    },
                                  ),
                                if (dayObj != null)
                                  TextButton.icon(
                                    icon: const Icon(Icons.edit_rounded,
                                        size: 16),
                                    label: const Text('Editar'),
                                    onPressed: () => _openComprehension(
                                      dayObj,
                                      initialTab: 1,
                                    ),
                                  ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    );
                  },
                ),
        ),
      ],
    );
  }

  Widget _buildJournalEntry(String title, String body, Color accentGold) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: TextStyle(
              fontSize: 11.5,
              fontWeight: FontWeight.w800,
              color: accentGold,
            ),
          ),
          const SizedBox(height: 2),
          Text(
            body,
            style: const TextStyle(fontSize: 13.5, height: 1.4),
          ),
        ],
      ),
    );
  }
}
