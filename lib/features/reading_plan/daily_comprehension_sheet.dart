import 'package:flutter/material.dart';

import '../../core/theme.dart';
import '../../data/book_catalog.dart';
import '../../data/database_service.dart';
import '../../data/reading_plan_models.dart';
import '../../data/reading_plan_service.dart';
import '../bible/quick_verse_modal_sheet.dart';

/// Hoja modal interactiva «¿Qué entendiste hoy?» (v1.6.0).
///
/// Combina dos capas ágiles (2–4 minutos):
///  • Paso 1 — Comprobación rápida de comprensión (2–3 preguntas del pasaje de hoy
///    con explicación pastoral y cita bíblica clickeable en `QuickVerseModalSheet`).
///  • Paso 2 — Reflexión personal escrita guardada permanentemente en el Diario Anual
///    (`logos_user_data.db` v3).
class DailyComprehensionSheet extends StatefulWidget {
  final ReadingPlanDay day;
  final List<ComprehensionQuestion>? initialQuestions;
  final int initialTabIndex;
  final void Function(String bookId, int chapter, int verse)? onOpenFullReader;

  const DailyComprehensionSheet({
    super.key,
    required this.day,
    this.initialQuestions,
    this.initialTabIndex = 0,
    this.onOpenFullReader,
  });

  static Future<bool?> show(
    BuildContext context, {
    required ReadingPlanDay day,
    List<ComprehensionQuestion>? initialQuestions,
    int initialTabIndex = 0,
    void Function(String bookId, int chapter, int verse)? onOpenFullReader,
  }) {
    return showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => DailyComprehensionSheet(
        day: day,
        initialQuestions: initialQuestions,
        initialTabIndex: initialTabIndex,
        onOpenFullReader: onOpenFullReader,
      ),
    );
  }

  @override
  State<DailyComprehensionSheet> createState() =>
      _DailyComprehensionSheetState();
}

class _DailyComprehensionSheetState extends State<DailyComprehensionSheet>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  List<ComprehensionQuestion> _questions = const [];
  bool _loadingQuestions = true;
  bool _saving = false;

  // Map<questionOrder, selectedOptionIndex>
  final Map<int, int> _selectedAnswers = {};

  final TextEditingController _summaryCtrl = TextEditingController();
  final TextEditingController _godCtrl = TextEditingController();
  final TextEditingController _applicationCtrl = TextEditingController();
  final TextEditingController _dailyPromptCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    _tabController = TabController(
      length: 2,
      vsync: this,
      initialIndex: widget.initialTabIndex.clamp(0, 1),
    );

    final existing = ReadingPlanService.instance
        .getReflectionForDay(widget.day.dayNumber, planId: widget.day.planId);
    if (existing != null) {
      _summaryCtrl.text = existing.summaryAnswer;
      _godCtrl.text = existing.godCharacterAnswer;
      _applicationCtrl.text = existing.applicationAnswer;
      _dailyPromptCtrl.text = existing.dailyPromptAnswer;
    }

    if (widget.initialQuestions != null) {
      _questions = widget.initialQuestions!;
      _loadingQuestions = false;
    } else {
      _loadQuestions();
    }
  }

  @override
  void dispose() {
    _tabController.dispose();
    _summaryCtrl.dispose();
    _godCtrl.dispose();
    _applicationCtrl.dispose();
    _dailyPromptCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadQuestions() async {
    final qs = await DatabaseService.instance.getReadingPlanQuestions(
      widget.day.planId,
      widget.day.dayNumber,
    );
    if (mounted) {
      setState(() {
        _questions = qs;
        _loadingQuestions = false;
      });
    }
  }

  int get _correctCount {
    int score = 0;
    for (final q in _questions) {
      if (_selectedAnswers[q.questionOrder] == q.correctIndex) {
        score++;
      }
    }
    return score;
  }

  void _openCitation(String verseRef) {
    final parsed = BookCatalog.parseReference(verseRef);
    if (parsed == null) return;
    QuickVerseModalSheet.show(
      context,
      bookId: parsed.bookId,
      chapter: parsed.chapter,
      verse: parsed.verse,
      rawRef: '${parsed.bookName} ${parsed.chapter}:${parsed.verse}',
      onOpenFullReader: widget.onOpenFullReader,
    );
  }

  Future<void> _saveAndComplete() async {
    if (_saving) return;
    setState(() => _saving = true);

    final answeredQuiz = _selectedAnswers.isNotEmpty && _questions.isNotEmpty;
    await ReadingPlanService.instance.saveReflection(
      dayNumber: widget.day.dayNumber,
      passagesLabel: widget.day.passagesLabel,
      summaryAnswer: _summaryCtrl.text,
      godCharacterAnswer: _godCtrl.text,
      applicationAnswer: _applicationCtrl.text,
      dailyPromptAnswer: _dailyPromptCtrl.text,
      quizScore: answeredQuiz ? _correctCount : null,
      quizTotal: answeredQuiz ? _questions.length : null,
      markDayAsCompleted: true,
    );

    if (!mounted) return;
    setState(() => _saving = false);
    Navigator.of(context).pop(true);
    AppSnackBar.show(
      context,
      icon: Icons.check_circle_rounded,
      tone: AppSnackBarTone.success,
      message:
          'Día ${widget.day.dayNumber} completado y guardado en tu Diario Anual.',
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final bottomInset = MediaQuery.of(context).viewInsets.bottom;

    final sheetBg = isDark ? const Color(0xFF1B1613) : const Color(0xFFF7F1E1);
    final cardBg = isDark ? const Color(0xFF241D19) : const Color(0xFFFAF5EA);
    final borderColor =
        isDark ? const Color(0xFF3D3025) : const Color(0xFFDFCFAF);
    final accentGold =
        isDark ? const Color(0xFFFBBF24) : const Color(0xFFB45309);
    final titleColor =
        isDark ? const Color(0xFFFDFBF7) : const Color(0xFF261D17);
    final mutedColor =
        isDark ? const Color(0xFFA89F91) : const Color(0xFF6B5A4B);

    return Padding(
      padding: EdgeInsets.only(bottom: bottomInset),
      child: DraggableScrollableSheet(
        initialChildSize: 0.88,
        minChildSize: 0.55,
        maxChildSize: 0.96,
        builder: (context, scrollController) {
          return Container(
            decoration: BoxDecoration(
              color: sheetBg,
              borderRadius:
                  const BorderRadius.vertical(top: Radius.circular(22)),
              border: Border.all(color: borderColor, width: 1.2),
              boxShadow: const [
                BoxShadow(
                  color: Color(0x55000000),
                  blurRadius: 18,
                  offset: Offset(0, -4),
                ),
              ],
            ),
            child: Column(
              children: [
                // Handle superior
                Center(
                  child: Container(
                    margin: const EdgeInsets.symmetric(vertical: 10),
                    width: 44,
                    height: 4.5,
                    decoration: BoxDecoration(
                      color: isDark
                          ? const Color(0xFF4A3E34)
                          : const Color(0xFFC7B698),
                      borderRadius: BorderRadius.circular(10),
                    ),
                  ),
                ),

                // Cabecera
                Padding(
                  padding: const EdgeInsets.fromLTRB(18, 2, 10, 8),
                  child: Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.all(9),
                        decoration: BoxDecoration(
                          color: accentGold.withValues(alpha: 0.16),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(
                            color: accentGold.withValues(alpha: 0.35),
                          ),
                        ),
                        child: Icon(
                          Icons.psychology_alt_rounded,
                          color: accentGold,
                          size: 22,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '¿Qué entendiste hoy?',
                              style: TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.w900,
                                color: titleColor,
                              ),
                            ),
                            const SizedBox(height: 2),
                            Text(
                              'Día ${widget.day.dayNumber} de 365 • ${widget.day.passagesLabel}',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(
                                fontSize: 12.5,
                                fontWeight: FontWeight.w600,
                                color: accentGold,
                              ),
                            ),
                          ],
                        ),
                      ),
                      IconButton(
                        icon: const Icon(Icons.close_rounded),
                        tooltip: 'Cerrar',
                        onPressed: () => Navigator.of(context).pop(false),
                      ),
                    ],
                  ),
                ),

                // Dos pasos / pestañas claras
                Container(
                  margin: const EdgeInsets.symmetric(horizontal: 16),
                  decoration: BoxDecoration(
                    color: isDark
                        ? const Color(0xFF261F1A)
                        : const Color(0xFFEDE4CE),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: borderColor),
                  ),
                  child: TabBar(
                    controller: _tabController,
                    indicatorSize: TabBarIndicatorSize.tab,
                    dividerColor: Colors.transparent,
                    indicator: BoxDecoration(
                      color: accentGold,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    labelColor:
                        isDark ? const Color(0xFF181412) : Colors.white,
                    unselectedLabelColor: mutedColor,
                    labelStyle: const TextStyle(
                      fontWeight: FontWeight.w800,
                      fontSize: 12.5,
                    ),
                    tabs: [
                      Tab(
                        text:
                            '1. Comprensión (${_selectedAnswers.length}/${_questions.length})',
                      ),
                      const Tab(text: '2. Mi Reflexión'),
                    ],
                  ),
                ),
                const SizedBox(height: 8),

                Expanded(
                  child: TabBarView(
                    controller: _tabController,
                    children: [
                      _buildQuizTab(
                        scrollController: scrollController,
                        cardBg: cardBg,
                        borderColor: borderColor,
                        accentGold: accentGold,
                        titleColor: titleColor,
                        mutedColor: mutedColor,
                        isDark: isDark,
                      ),
                      _buildReflectionTab(
                        cardBg: cardBg,
                        borderColor: borderColor,
                        accentGold: accentGold,
                        titleColor: titleColor,
                        mutedColor: mutedColor,
                        isDark: isDark,
                      ),
                    ],
                  ),
                ),
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _buildQuizTab({
    required ScrollController scrollController,
    required Color cardBg,
    required Color borderColor,
    required Color accentGold,
    required Color titleColor,
    required Color mutedColor,
    required bool isDark,
  }) {
    if (_loadingQuestions) {
      return const Center(child: CircularProgressIndicator());
    }

    final allAnswered =
        _questions.isNotEmpty && _selectedAnswers.length >= _questions.length;

    return ListView(
      controller: scrollController,
      padding: const EdgeInsets.fromLTRB(16, 6, 16, 24),
      children: [
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: accentGold.withValues(alpha: 0.1),
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: accentGold.withValues(alpha: 0.3)),
          ),
          child: Row(
            children: [
              Icon(Icons.auto_stories_rounded, size: 18, color: accentGold),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  'Comprobación amable del pasaje leído. Toca tu respuesta para ver la explicación y verificar el versículo.',
                  style: TextStyle(
                    fontSize: 12.5,
                    color: titleColor,
                    height: 1.35,
                  ),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),

        for (int idx = 0; idx < _questions.length; idx++)
          _buildQuestionCard(
            question: _questions[idx],
            number: idx + 1,
            cardBg: cardBg,
            borderColor: borderColor,
            accentGold: accentGold,
            titleColor: titleColor,
            mutedColor: mutedColor,
            isDark: isDark,
          ),

        if (allAnswered) ...[
          Container(
            padding: const EdgeInsets.all(14),
            margin: const EdgeInsets.only(bottom: 14),
            decoration: BoxDecoration(
              color: isDark
                  ? const Color(0xFF143528)
                  : const Color(0xFFECFDF5),
              borderRadius: BorderRadius.circular(14),
              border: Border.all(
                color: const Color(0xFF10B981).withValues(alpha: 0.5),
              ),
            ),
            child: Row(
              children: [
                const Icon(
                  Icons.verified_rounded,
                  color: Color(0xFF10B981),
                  size: 24,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    '¡Excelente ejercicio! Acertaste $_correctCount de ${_questions.length}. Ahora consolida lo aprendido en tu reflexión personal.',
                    style: TextStyle(
                      fontSize: 13,
                      fontWeight: FontWeight.w600,
                      color: isDark
                          ? const Color(0xFFD1FAE5)
                          : const Color(0xFF065F46),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],

        FilledButton.icon(
          style: FilledButton.styleFrom(
            backgroundColor: accentGold,
            foregroundColor:
                isDark ? const Color(0xFF181412) : Colors.white,
            padding: const EdgeInsets.symmetric(vertical: 14),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12),
            ),
          ),
          icon: const Icon(Icons.edit_note_rounded),
          label: const Text(
            'Continuar a Mi Reflexión Personal ›',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 14),
          ),
          onPressed: () => _tabController.animateTo(1),
        ),
      ],
    );
  }

  Widget _buildQuestionCard({
    required ComprehensionQuestion question,
    required int number,
    required Color cardBg,
    required Color borderColor,
    required Color accentGold,
    required Color titleColor,
    required Color mutedColor,
    required bool isDark,
  }) {
    final chosen = _selectedAnswers[question.questionOrder];
    final answered = chosen != null;
    final isCorrect = chosen == question.correctIndex;
    const letters = ['A', 'B', 'C', 'D'];

    return Container(
      margin: const EdgeInsets.only(bottom: 14),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: cardBg,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: borderColor, width: 1.0),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                padding:
                    const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(
                  color: accentGold.withValues(alpha: 0.16),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  'Pregunta $number',
                  style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.w800,
                    color: accentGold,
                  ),
                ),
              ),
              const Spacer(),
              if (answered)
                Icon(
                  isCorrect
                      ? Icons.check_circle_rounded
                      : Icons.info_outline_rounded,
                  size: 18,
                  color: isCorrect
                      ? const Color(0xFF10B981)
                      : accentGold,
                ),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            question.questionText,
            style: TextStyle(
              fontSize: 14.5,
              fontWeight: FontWeight.w700,
              color: titleColor,
              height: 1.4,
            ),
          ),
          const SizedBox(height: 12),

          for (int i = 0; i < question.options.length; i++) ...[
            Builder(
              builder: (context) {
                final isThisSelected = chosen == i;
                final isThisRight = i == question.correctIndex;

                Color optBg = isDark
                    ? const Color(0xFF1E1814)
                    : const Color(0xFFF3EAD5);
                Color optBorder = borderColor;
                Color letterBg = accentGold.withValues(alpha: 0.15);
                Color letterFg = accentGold;

                if (answered) {
                  if (isThisRight) {
                    optBg = isDark
                        ? const Color(0xFF123524)
                        : const Color(0xFFECFDF5);
                    optBorder = const Color(0xFF10B981);
                    letterBg = const Color(0xFF10B981);
                    letterFg = Colors.white;
                  } else if (isThisSelected && !isThisRight) {
                    optBg = isDark
                        ? const Color(0xFF3A1E1B)
                        : const Color(0xFFFEF2F2);
                    optBorder = const Color(0xFFDC2626);
                    letterBg = const Color(0xFFDC2626);
                    letterFg = Colors.white;
                  }
                }

                return Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: InkWell(
                    borderRadius: BorderRadius.circular(10),
                    onTap: () {
                      setState(() {
                        _selectedAnswers[question.questionOrder] = i;
                      });
                    },
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 10,
                        vertical: 10,
                      ),
                      decoration: BoxDecoration(
                        color: optBg,
                        borderRadius: BorderRadius.circular(10),
                        border: Border.all(
                          color: optBorder,
                          width: (answered && (isThisRight || isThisSelected))
                              ? 1.5
                              : 1.0,
                        ),
                      ),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Container(
                            width: 24,
                            height: 24,
                            alignment: Alignment.center,
                            decoration: BoxDecoration(
                              color: letterBg,
                              borderRadius: BorderRadius.circular(6),
                            ),
                            child: Text(
                              i < letters.length ? letters[i] : '${i + 1}',
                              style: TextStyle(
                                fontSize: 12,
                                fontWeight: FontWeight.w800,
                                color: letterFg,
                              ),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Text(
                              question.options[i],
                              style: TextStyle(
                                fontSize: 13.5,
                                fontWeight: isThisRight && answered
                                    ? FontWeight.w700
                                    : FontWeight.w500,
                                color: titleColor,
                                height: 1.35,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                );
              },
            ),
          ],

          // Retroalimentación pastoral + cita clickeable en QuickVerseModalSheet
          if (answered) ...[
            const SizedBox(height: 6),
            Container(
              padding: const EdgeInsets.all(11),
              decoration: BoxDecoration(
                color: isDark
                    ? const Color(0xFF2B221B)
                    : const Color(0xFFEDE4CE),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: accentGold.withValues(alpha: 0.35)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    isCorrect
                        ? '¡Correcto! Muy buena comprensión:'
                        : 'Repasemos juntos lo que dice la Escritura:',
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w800,
                      color: isCorrect ? const Color(0xFF10B981) : accentGold,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    question.explanation,
                    style: TextStyle(
                      fontSize: 12.8,
                      color: titleColor,
                      height: 1.4,
                    ),
                  ),
                  if (question.verseRef.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    ActionChip(
                      avatar: Icon(
                        Icons.menu_book_rounded,
                        size: 16,
                        color: accentGold,
                      ),
                      label: Text(
                        'Ver ${question.verseRef} en interlineal',
                        style: TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w700,
                          color: accentGold,
                        ),
                      ),
                      backgroundColor: cardBg,
                      side: BorderSide(
                        color: accentGold.withValues(alpha: 0.45),
                      ),
                      onPressed: () => _openCitation(question.verseRef),
                    ),
                  ],
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildReflectionTab({
    required Color cardBg,
    required Color borderColor,
    required Color accentGold,
    required Color titleColor,
    required Color mutedColor,
    required bool isDark,
  }) {
    return ListView(
      key: const ValueKey('reflection_list_view'),
      padding: const EdgeInsets.fromLTRB(16, 6, 16, 28),
      children: [
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: accentGold.withValues(alpha: 0.1),
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: accentGold.withValues(alpha: 0.3)),
          ),
          child: Text(
            'Tómate un momento sereno para escribir lo que Dios habló a tu corazón hoy. Todo queda guardado de forma permanente en tu Diario Anual.',
            style: TextStyle(
              fontSize: 12.5,
              color: titleColor,
              height: 1.38,
            ),
          ),
        ),
        const SizedBox(height: 14),

        _buildPromptField(
          icon: Icons.lightbulb_outline_rounded,
          label: 'Idea principal',
          prompt: 'Con tus propias palabras, ¿qué entendiste hoy de esta lectura?',
          controller: _summaryCtrl,
          hint: 'Escribe un resumen breve de lo que más te impactó...',
          accentGold: accentGold,
          titleColor: titleColor,
          mutedColor: mutedColor,
          cardBg: cardBg,
          borderColor: borderColor,
        ),
        _buildPromptField(
          icon: Icons.wb_sunny_outlined,
          label: 'Sobre Dios',
          prompt:
              '¿Qué atributo, promesa o verdad acerca de Dios destaca en estos capítulos?',
          controller: _godCtrl,
          hint: 'Ej. Su fidelidad, misericordia, soberanía, santidad...',
          accentGold: accentGold,
          titleColor: titleColor,
          mutedColor: mutedColor,
          cardBg: cardBg,
          borderColor: borderColor,
        ),
        _buildPromptField(
          icon: Icons.spa_outlined,
          label: 'Aplicación práctica',
          prompt:
              '¿Qué enseñanza, mandamiento o actitud aplicarás hoy a tu vida?',
          controller: _applicationCtrl,
          hint: 'Un paso concreto para poner en práctica hoy...',
          accentGold: accentGold,
          titleColor: titleColor,
          mutedColor: mutedColor,
          cardBg: cardBg,
          borderColor: borderColor,
        ),
        if (widget.day.reflectionPrompt.isNotEmpty)
          _buildPromptField(
            icon: Icons.auto_awesome_rounded,
            label: 'Pregunta del Día ${widget.day.dayNumber}',
            prompt: widget.day.reflectionPrompt,
            controller: _dailyPromptCtrl,
            hint: 'Tu respuesta personal para la porción de hoy...',
            accentGold: accentGold,
            titleColor: titleColor,
            mutedColor: mutedColor,
            cardBg: cardBg,
            borderColor: borderColor,
          ),

        const SizedBox(height: 6),
        FilledButton.icon(
          style: FilledButton.styleFrom(
            backgroundColor: accentGold,
            foregroundColor:
                isDark ? const Color(0xFF181412) : Colors.white,
            padding: const EdgeInsets.symmetric(vertical: 15),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
          ),
          icon: _saving
              ? const SizedBox(
                  width: 18,
                  height: 18,
                  child: CircularProgressIndicator(strokeWidth: 2),
                )
              : const Icon(Icons.bookmark_added_rounded),
          label: Text(
            _saving
                ? 'Guardando en Diario Anual...'
                : 'Guardar mi reflexión y completar Día ${widget.day.dayNumber}',
            style: const TextStyle(
              fontWeight: FontWeight.w800,
              fontSize: 14,
            ),
          ),
          onPressed: _saving ? null : _saveAndComplete,
        ),
      ],
    );
  }

  Widget _buildPromptField({
    required IconData icon,
    required String label,
    required String prompt,
    required TextEditingController controller,
    required String hint,
    required Color accentGold,
    required Color titleColor,
    required Color mutedColor,
    required Color cardBg,
    required Color borderColor,
  }) {
    return Container(
      margin: const EdgeInsets.only(bottom: 14),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: cardBg,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: borderColor),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, size: 17, color: accentGold),
              const SizedBox(width: 6),
              Text(
                label.toUpperCase(),
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w800,
                  letterSpacing: 0.6,
                  color: accentGold,
                ),
              ),
            ],
          ),
          const SizedBox(height: 5),
          Text(
            prompt,
            style: TextStyle(
              fontSize: 13.5,
              fontWeight: FontWeight.w700,
              color: titleColor,
              height: 1.35,
            ),
          ),
          const SizedBox(height: 8),
          TextField(
            controller: controller,
            minLines: 2,
            maxLines: 5,
            textCapitalization: TextCapitalization.sentences,
            style: TextStyle(fontSize: 13.5, color: titleColor),
            decoration: InputDecoration(
              hintText: hint,
              hintStyle: TextStyle(fontSize: 12.5, color: mutedColor),
              contentPadding:
                  const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
            ),
          ),
        ],
      ),
    );
  }
}
