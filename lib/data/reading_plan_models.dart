import 'dart:convert';

import 'book_catalog.dart';

/// Catálogo de un Plan de Lectura Anual (tabla `reading_plans` en `logos_k_logos.db`).
class ReadingPlan {
  final String planId;
  final String name;
  final String description;
  final int totalDays;
  final int totalChapters;

  const ReadingPlan({
    required this.planId,
    required this.name,
    required this.description,
    this.totalDays = 365,
    this.totalChapters = 1189,
  });

  factory ReadingPlan.fromMap(Map<String, Object?> map) => ReadingPlan(
        planId: (map['plan_id'] as String?) ?? 'canonical_365',
        name: (map['name'] as String?) ?? '',
        description: (map['description'] as String?) ?? '',
        totalDays: (map['total_days'] as num?)?.toInt() ?? 365,
        totalChapters: (map['total_chapters'] as num?)?.toInt() ?? 1189,
      );

  static const List<ReadingPlan> defaultCatalog = [
    ReadingPlan(
      planId: 'canonical_365',
      name: 'Plan Canónico Continuo (365 Días)',
      description:
          'Recorre toda la Biblia en orden desde Génesis 1 hasta Apocalipsis 22, manteniendo cada libro completo con tiempos diarios equilibrados.',
      totalDays: 365,
      totalChapters: 1189,
    ),
    ReadingPlan(
      planId: 'blended_365',
      name: 'Plan Equilibrado AT + NT + Salmos (365 Días)',
      description:
          'Combina cada día porciones del Antiguo Testamento con el Nuevo Testamento y Salmos/Proverbios, completando los 66 libros y 1.189 capítulos en un año.',
      totalDays: 365,
      totalChapters: 1189,
    ),
  ];
}

/// Bloque de capítulos de un mismo libro dentro de la lectura de un día.
class ReadingPassageRef {
  final String bookId;
  final List<int> chapters;

  const ReadingPassageRef({
    required this.bookId,
    required this.chapters,
  });

  String get bookName => BookCatalog.nameById(bookId);

  List<String> get chapterKeys =>
      chapters.map((ch) => '$bookId:$ch').toList(growable: false);

  String get formattedLabel {
    if (chapters.isEmpty) return bookName;
    if (chapters.length == 1) return '$bookName ${chapters.first}';
    final isContiguous =
        chapters.last - chapters.first + 1 == chapters.length;
    if (isContiguous) {
      return '$bookName ${chapters.first}–${chapters.last}';
    }
    return '$bookName ${chapters.join(', ')}';
  }

  factory ReadingPassageRef.fromJson(Map<String, dynamic> json) {
    final rawChs = (json['chapters'] as List?) ?? const [];
    return ReadingPassageRef(
      bookId: (json['bookId'] as String?) ?? '',
      chapters: rawChs.map((e) => (e as num).toInt()).toList(),
    );
  }

  Map<String, dynamic> toJson() => {
        'bookId': bookId,
        'chapters': chapters,
      };
}

/// Destino atómico de un capítulo dentro de una jornada del plan.
class ReadingChapterTarget {
  final String bookId;
  final String bookName;
  final int chapter;

  const ReadingChapterTarget({
    required this.bookId,
    required this.bookName,
    required this.chapter,
  });

  String get key => '$bookId:$chapter';
  String get label => '$bookName $chapter';
}

/// Definición de un día concreto (1..365) del Plan de Lectura Anual.
class ReadingPlanDay {
  final int id;
  final String planId;
  final int dayNumber;
  final String title;
  final String passagesLabel;
  final List<ReadingPassageRef> passages;
  final int estimatedMinutes;
  final String reflectionPrompt;
  final String keyVerseRef;

  const ReadingPlanDay({
    required this.id,
    required this.planId,
    required this.dayNumber,
    required this.title,
    required this.passagesLabel,
    required this.passages,
    required this.estimatedMinutes,
    required this.reflectionPrompt,
    required this.keyVerseRef,
  });

  List<ReadingChapterTarget> get chapterTargets {
    final out = <ReadingChapterTarget>[];
    for (final p in passages) {
      final name = BookCatalog.nameById(p.bookId);
      for (final ch in p.chapters) {
        out.add(ReadingChapterTarget(
          bookId: p.bookId,
          bookName: name,
          chapter: ch,
        ));
      }
    }
    return out;
  }

  List<String> get chapterKeys =>
      chapterTargets.map((t) => t.key).toList(growable: false);

  factory ReadingPlanDay.fromMap(Map<String, Object?> map) {
    final rawJson = (map['passages_json'] as String?) ?? '[]';
    List<ReadingPassageRef> parsedPassages = const [];
    try {
      final decoded = jsonDecode(rawJson);
      if (decoded is List) {
        parsedPassages = decoded
            .whereType<Map>()
            .map((m) => ReadingPassageRef.fromJson(Map<String, dynamic>.from(m)))
            .toList();
      }
    } catch (_) {}

    return ReadingPlanDay(
      id: (map['id'] as num?)?.toInt() ?? 0,
      planId: (map['plan_id'] as String?) ?? 'canonical_365',
      dayNumber: (map['day_number'] as num?)?.toInt() ?? 1,
      title: (map['title'] as String?) ?? '',
      passagesLabel: (map['passages_label'] as String?) ?? '',
      passages: parsedPassages,
      estimatedMinutes: (map['estimated_minutes'] as num?)?.toInt() ?? 10,
      reflectionPrompt: (map['reflection_prompt'] as String?) ?? '',
      keyVerseRef: (map['key_verse_ref'] as String?) ?? '',
    );
  }
}

/// Pregunta de comprobación rápida de comprensión («¿Qué entendiste?»).
class ComprehensionQuestion {
  final int id;
  final String planId;
  final int dayNumber;
  final int questionOrder;
  final String questionText;
  final List<String> options;
  final int correctIndex;
  final String explanation;
  final String verseRef;

  const ComprehensionQuestion({
    required this.id,
    required this.planId,
    required this.dayNumber,
    required this.questionOrder,
    required this.questionText,
    required this.options,
    required this.correctIndex,
    required this.explanation,
    required this.verseRef,
  });

  factory ComprehensionQuestion.fromMap(Map<String, Object?> map) {
    final rawOpts = (map['options_json'] as String?) ?? '[]';
    List<String> opts = const [];
    try {
      final decoded = jsonDecode(rawOpts);
      if (decoded is List) {
        opts = decoded.map((e) => e.toString()).toList();
      }
    } catch (_) {}

    return ComprehensionQuestion(
      id: (map['id'] as num?)?.toInt() ?? 0,
      planId: (map['plan_id'] as String?) ?? 'canonical_365',
      dayNumber: (map['day_number'] as num?)?.toInt() ?? 1,
      questionOrder: (map['question_order'] as num?)?.toInt() ?? 1,
      questionText: (map['question_text'] as String?) ?? '',
      options: opts,
      correctIndex: (map['correct_index'] as num?)?.toInt() ?? 0,
      explanation: (map['explanation'] as String?) ?? '',
      verseRef: (map['verse_ref'] as String?) ?? '',
    );
  }
}

/// Progreso persistente por día en `logos_user_data.db` (`user_reading_progress`).
class UserReadingProgress {
  final String id; // '{plan_id}_{day_number}'
  final String planId;
  final int dayNumber;
  final List<String> completedChapters; // ['Gn:1', 'Gn:2', 'Gn:3']
  final bool isDayCompleted;
  final int? quizScore;
  final int? quizTotal;
  final int? completedAt; // epoch ms
  final int updatedAt; // epoch ms

  const UserReadingProgress({
    required this.id,
    required this.planId,
    required this.dayNumber,
    required this.completedChapters,
    required this.isDayCompleted,
    this.quizScore,
    this.quizTotal,
    this.completedAt,
    required this.updatedAt,
  });

  Map<String, dynamic> toMap() => {
        'id': id,
        'plan_id': planId,
        'day_number': dayNumber,
        'completed_chapters_json': jsonEncode(completedChapters),
        'is_day_completed': isDayCompleted ? 1 : 0,
        'quiz_score': quizScore,
        'quiz_total': quizTotal,
        'completed_at': completedAt,
        'updated_at': updatedAt,
      };

  factory UserReadingProgress.fromMap(Map<String, Object?> map) {
    final raw = (map['completed_chapters_json'] as String?) ?? '[]';
    List<String> chs = const [];
    try {
      final decoded = jsonDecode(raw);
      if (decoded is List) {
        chs = decoded.map((e) => e.toString()).toList();
      }
    } catch (_) {}

    return UserReadingProgress(
      id: (map['id'] as String?) ?? '',
      planId: (map['plan_id'] as String?) ?? 'canonical_365',
      dayNumber: (map['day_number'] as num?)?.toInt() ?? 1,
      completedChapters: chs,
      isDayCompleted: ((map['is_day_completed'] as num?)?.toInt() ?? 0) == 1,
      quizScore: (map['quiz_score'] as num?)?.toInt(),
      quizTotal: (map['quiz_total'] as num?)?.toInt(),
      completedAt: (map['completed_at'] as num?)?.toInt(),
      updatedAt: (map['updated_at'] as num?)?.toInt() ??
          DateTime.now().millisecondsSinceEpoch,
    );
  }

  UserReadingProgress copyWith({
    List<String>? completedChapters,
    bool? isDayCompleted,
    int? quizScore,
    int? quizTotal,
    int? completedAt,
    int? updatedAt,
  }) {
    return UserReadingProgress(
      id: id,
      planId: planId,
      dayNumber: dayNumber,
      completedChapters: completedChapters ?? this.completedChapters,
      isDayCompleted: isDayCompleted ?? this.isDayCompleted,
      quizScore: quizScore ?? this.quizScore,
      quizTotal: quizTotal ?? this.quizTotal,
      completedAt: completedAt ?? this.completedAt,
      updatedAt: updatedAt ?? this.updatedAt,
    );
  }
}

/// Diario escrito de reflexiones personales «¿Qué entendiste?» (`user_reading_reflections`).
class UserReadingReflection {
  final String id; // '{plan_id}_{day_number}'
  final String planId;
  final int dayNumber;
  final String passagesLabel;
  final String summaryAnswer;
  final String godCharacterAnswer;
  final String applicationAnswer;
  final String dailyPromptAnswer;
  final int updatedAt; // epoch ms

  const UserReadingReflection({
    required this.id,
    required this.planId,
    required this.dayNumber,
    required this.passagesLabel,
    this.summaryAnswer = '',
    this.godCharacterAnswer = '',
    this.applicationAnswer = '',
    this.dailyPromptAnswer = '',
    required this.updatedAt,
  });

  bool get hasAnyAnswer =>
      summaryAnswer.trim().isNotEmpty ||
      godCharacterAnswer.trim().isNotEmpty ||
      applicationAnswer.trim().isNotEmpty ||
      dailyPromptAnswer.trim().isNotEmpty;

  DateTime get updatedDateTime =>
      DateTime.fromMillisecondsSinceEpoch(updatedAt);

  Map<String, dynamic> toMap() => {
        'id': id,
        'plan_id': planId,
        'day_number': dayNumber,
        'passages_label': passagesLabel,
        'summary_answer': summaryAnswer,
        'god_character_answer': godCharacterAnswer,
        'application_answer': applicationAnswer,
        'daily_prompt_answer': dailyPromptAnswer,
        'updated_at': updatedAt,
      };

  factory UserReadingReflection.fromMap(Map<String, Object?> map) =>
      UserReadingReflection(
        id: (map['id'] as String?) ?? '',
        planId: (map['plan_id'] as String?) ?? 'canonical_365',
        dayNumber: (map['day_number'] as num?)?.toInt() ?? 1,
        passagesLabel: (map['passages_label'] as String?) ?? '',
        summaryAnswer: (map['summary_answer'] as String?) ?? '',
        godCharacterAnswer: (map['god_character_answer'] as String?) ?? '',
        applicationAnswer: (map['application_answer'] as String?) ?? '',
        dailyPromptAnswer: (map['daily_prompt_answer'] as String?) ?? '',
        updatedAt: (map['updated_at'] as num?)?.toInt() ??
            DateTime.now().millisecondsSinceEpoch,
      );
}

/// Estado de la fecha actual dentro del calendario de 365 días (incluyendo 29 feb).
class AnnualPlanDateInfo {
  final int dayNumber; // 1..365
  final bool isLeapGraceDay; // true solo el 29 de febrero
  final bool isCalendarYearMode;

  const AnnualPlanDateInfo({
    required this.dayNumber,
    required this.isLeapGraceDay,
    required this.isCalendarYearMode,
  });
}

/// Sesión contextual activa cuando el usuario entra al lector bíblico desde el Plan Anual.
class ActiveReadingSession {
  final String planId;
  final int dayNumber;
  final String dayTitle;
  final String passagesLabel;
  final List<ReadingChapterTarget> chapters;

  const ActiveReadingSession({
    required this.planId,
    required this.dayNumber,
    required this.dayTitle,
    required this.passagesLabel,
    required this.chapters,
  });

  int indexOfChapter(String bookId, int chapter) {
    final key = '$bookId:$chapter';
    return chapters.indexWhere((c) => c.key == key);
  }

  bool containsChapter(String bookId, int chapter) =>
      indexOfChapter(bookId, chapter) >= 0;

  ReadingChapterTarget? nextChapterAfter(String bookId, int chapter) {
    final idx = indexOfChapter(bookId, chapter);
    if (idx < 0 || idx + 1 >= chapters.length) return null;
    return chapters[idx + 1];
  }
}
