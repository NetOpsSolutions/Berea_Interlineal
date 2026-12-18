import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../core/theme.dart';
import '../../data/book_catalog.dart';
import '../../data/database_service.dart';
import '../../data/models.dart';
import '../../data/study_service.dart';
import '../dictionary/strong_detail_screen.dart';
import 'cross_references_sheet.dart';

/// Elemento del historial de navegación encadenada entre referencias cruzadas
class QuickVerseCrumb {
  final String bookId;
  final int chapter;
  final int verse;
  final String label;

  const QuickVerseCrumb({
    required this.bookId,
    required this.chapter,
    required this.verse,
    required this.label,
  });
}

/// Ventana emergente tipo modal para lectura interlineal rápida de un versículo o rango
/// sin necesidad de abandonar la pantalla actual (lector bíblico, referencias cruzadas,
/// biografía de autor o resumen de libro).
class QuickVerseModalSheet extends StatefulWidget {
  final String bookId;
  final int chapter;
  final int verse;
  final int? endVerse;
  final String? rawRef;
  final List<QuickVerseCrumb> breadcrumbs;
  final void Function(String bookId, int chapter, int verse)? onOpenFullReader;

  const QuickVerseModalSheet({
    super.key,
    required this.bookId,
    required this.chapter,
    required this.verse,
    this.endVerse,
    this.rawRef,
    this.breadcrumbs = const [],
    this.onOpenFullReader,
  });

  static Future<void> show(
    BuildContext context, {
    required String bookId,
    required int chapter,
    required int verse,
    int? endVerse,
    String? rawRef,
    List<QuickVerseCrumb> breadcrumbs = const [],
    void Function(String bookId, int chapter, int verse)? onOpenFullReader,
  }) {
    return showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => QuickVerseModalSheet(
        bookId: bookId,
        chapter: chapter,
        verse: verse,
        endVerse: endVerse,
        rawRef: rawRef,
        breadcrumbs: breadcrumbs,
        onOpenFullReader: onOpenFullReader,
      ),
    );
  }

  @override
  State<QuickVerseModalSheet> createState() => _QuickVerseModalSheetState();
}

class _QuickVerseModalSheetState extends State<QuickVerseModalSheet> {
  List<Verse> _verses = const [];
  int _selectedVerseIdx = 0;
  int _crossRefCount = 0;
  bool _loading = true;

  Verse? get _activeVerse =>
      (_verses.isNotEmpty && _selectedVerseIdx < _verses.length)
          ? _verses[_selectedVerseIdx]
          : null;

  bool get _isRange =>
      widget.endVerse != null && widget.endVerse! > widget.verse;

  @override
  void initState() {
    super.initState();
    _loadVerses();
  }

  Future<void> _loadVerses() async {
    List<Verse> loaded;
    if (_isRange) {
      loaded = await DatabaseService.instance.getVerseRange(
        widget.bookId,
        widget.chapter,
        widget.verse,
        widget.endVerse!,
      );
    } else {
      final v = await DatabaseService.instance.getVerse(
        widget.bookId,
        widget.chapter,
        widget.verse,
      );
      loaded = v != null ? [v] : const [];
    }

    int xrefCount = 0;
    if (loaded.isNotEmpty) {
      final xrefs = await DatabaseService.instance.getCrossReferencesForVerse(
        loaded.first.id,
        limit: 60,
      );
      xrefCount = xrefs.length;
    }

    if (mounted) {
      setState(() {
        _verses = loaded;
        _selectedVerseIdx = 0;
        _crossRefCount = xrefCount;
        _loading = false;
      });
    }
  }

  Future<void> _selectVerseInRange(int index) async {
    if (index < 0 || index >= _verses.length || index == _selectedVerseIdx) return;
    setState(() => _selectedVerseIdx = index);
    final xrefs = await DatabaseService.instance.getCrossReferencesForVerse(
      _verses[index].id,
      limit: 60,
    );
    if (mounted) {
      setState(() => _crossRefCount = xrefs.length);
    }
  }

  void _openStrong(String language, int code) {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => StrongDetailScreen(
          language: language,
          code: code,
        ),
      ),
    );
  }

  void _openChainedCrossReferences() {
    final v = _activeVerse;
    if (v == null) return;
    final bookName = BookCatalog.nameById(v.bookId);
    final nextTrail = <QuickVerseCrumb>[
      ...widget.breadcrumbs,
      QuickVerseCrumb(
        bookId: v.bookId,
        chapter: v.chapter,
        verse: v.verse,
        label: '$bookName ${v.chapter}:${v.verse}',
      ),
    ];
    CrossReferencesSheet.show(
      context,
      fromVerseId: v.id,
      fromBookId: v.bookId,
      fromChapter: v.chapter,
      fromVerse: v.verse,
      breadcrumbs: nextTrail,
      onOpenFullReader: widget.onOpenFullReader,
    );
  }

  void _returnToOriginalReading() {
    Navigator.of(context).popUntil((route) => route.isFirst);
  }

  Future<void> _copyQuickPassage(String displayTitle) async {
    if (_verses.isEmpty) return;
    final body = _verses.length == 1
        ? '«${_verses.first.translation}»'
        : _verses.map((v) => '${v.verse}. ${v.translation}').join('\n');
    await Clipboard.setData(
      ClipboardData(
        text: '$body\n*$displayTitle (RV1960)*\n*_— Berea Interlineal (Hechos 17:11)_*',
      ),
    );
    if (!mounted) return;
    AppSnackBar.show(
      context,
      icon: Icons.copy_rounded,
      tone: AppSnackBarTone.success,
      message: '$displayTitle copiado al portapapeles',
      duration: const Duration(seconds: 2),
    );
  }

  void _openInBible() {
    Navigator.of(context).popUntil((route) => route.isFirst);
    widget.onOpenFullReader?.call(widget.bookId, widget.chapter, widget.verse);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;

    final sheetBg = isDark ? const Color(0xFF1B1613) : const Color(0xFFF7F1E1);
    final cardBg = isDark ? const Color(0xFF241D19) : const Color(0xFFEDE4CE);
    final borderColor = isDark ? const Color(0xFF3D3025) : const Color(0xFFDFCFAF);
    final accentGold = isDark ? const Color(0xFFFBBF24) : const Color(0xFFB45309);
    final titleColor = isDark ? const Color(0xFFFDFBF7) : const Color(0xFF261D17);
    final bodyColor = isDark ? const Color(0xFFE5DDD0) : const Color(0xFF3D3025);
    final mutedColor = isDark ? const Color(0xFFA89F91) : const Color(0xFF6B5A4B);

    final bookName = BookCatalog.nameById(widget.bookId);
    final book = BookCatalog.byId(widget.bookId);
    final isHebrew = book?.testament == 1;
    final computedTitle = _isRange
        ? '$bookName ${widget.chapter}:${widget.verse}-${widget.endVerse}'
        : '$bookName ${widget.chapter}:${widget.verse}';
    final displayTitle = widget.rawRef ?? computedTitle;
    final activeVerse = _activeVerse;

    return DraggableScrollableSheet(
      initialChildSize: 0.74,
      minChildSize: 0.42,
      maxChildSize: 0.94,
      builder: (context, scrollController) {
        return Container(
          decoration: BoxDecoration(
            color: sheetBg,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(20)),
            border: Border.all(color: borderColor, width: 1.2),
            boxShadow: const [
              BoxShadow(
                color: Color(0x66000000),
                blurRadius: 18,
                offset: Offset(0, -4),
              ),
            ],
          ),
          child: Column(
            children: [
              // Barra de arrastre superior
              Center(
                child: Container(
                  margin: const EdgeInsets.symmetric(vertical: 10),
                  width: 44,
                  height: 4.5,
                  decoration: BoxDecoration(
                    color: isDark ? const Color(0xFF4A3E34) : const Color(0xFFC7B698),
                    borderRadius: BorderRadius.circular(10),
                  ),
                ),
              ),

              // Breadcrumb de navegación encadenada (si viene de referencias cruzadas)
              if (widget.breadcrumbs.isNotEmpty)
                Container(
                  width: double.infinity,
                  margin: const EdgeInsets.fromLTRB(16, 0, 16, 6),
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                  decoration: BoxDecoration(
                    color: cardBg,
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(color: borderColor, width: 0.8),
                  ),
                  child: SingleChildScrollView(
                    scrollDirection: Axis.horizontal,
                    child: Row(
                      children: [
                        Icon(Icons.route_rounded, size: 14, color: accentGold),
                        const SizedBox(width: 6),
                        for (int i = 0; i < widget.breadcrumbs.length; i++) ...[
                          Text(
                            widget.breadcrumbs[i].label,
                            style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w600,
                              color: mutedColor,
                            ),
                          ),
                          Padding(
                            padding: const EdgeInsets.symmetric(horizontal: 4),
                            child: Icon(Icons.chevron_right_rounded, size: 14, color: accentGold),
                          ),
                        ],
                        Text(
                          displayTitle,
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w800,
                            color: accentGold,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),

              // Cabecera: Título del versículo y acciones
              Padding(
                padding: const EdgeInsets.fromLTRB(18, 4, 12, 10),
                child: Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(8),
                      decoration: BoxDecoration(
                        color: accentGold.withValues(alpha: 0.15),
                        borderRadius: BorderRadius.circular(10),
                        border: Border.all(color: accentGold.withValues(alpha: 0.3)),
                      ),
                      child: Icon(Icons.auto_stories_rounded, color: accentGold, size: 22),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            displayTitle,
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.w900,
                              color: titleColor,
                            ),
                          ),
                          Wrap(
                            spacing: 6,
                            runSpacing: 4,
                            crossAxisAlignment: WrapCrossAlignment.center,
                            children: [
                              Text(
                                isHebrew
                                    ? 'Antiguo Testamento • Texto Hebreo'
                                    : 'Nuevo Testamento • Texto Griego',
                                style: TextStyle(
                                  fontSize: 11.5,
                                  fontWeight: FontWeight.w600,
                                  color: accentGold,
                                ),
                              ),
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 1.5),
                                decoration: BoxDecoration(
                                  color: accentGold.withValues(alpha: 0.12),
                                  borderRadius: BorderRadius.circular(4),
                                ),
                                child: Text(
                                  _verses.length > 1
                                      ? 'Rango (${_verses.length} vv.)'
                                      : 'Vista Rápida',
                                  style: TextStyle(
                                    fontSize: 10,
                                    fontWeight: FontWeight.w700,
                                    color: accentGold,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                    if (_verses.isNotEmpty)
                      IconButton(
                        icon: Icon(Icons.copy_rounded, color: accentGold, size: 20),
                        tooltip: 'Copiar pasaje',
                        onPressed: () => _copyQuickPassage(displayTitle),
                      ),
                    IconButton(
                      icon: const Icon(Icons.close_rounded),
                      tooltip: 'Cerrar ventana',
                      onPressed: () => Navigator.of(context).pop(),
                    ),
                  ],
                ),
              ),

              const Divider(height: 1),

              // Contenido con scroll
              Expanded(
                child: _loading
                    ? const Center(child: CircularProgressIndicator())
                    : activeVerse == null
                        ? Center(
                            child: Padding(
                              padding: const EdgeInsets.all(24),
                              child: Text(
                                'No se pudo cargar el pasaje en este momento.',
                                style: TextStyle(color: bodyColor),
                              ),
                            ),
                          )
                        : SelectionArea(
                            child: ListView(
                              controller: scrollController,
                              padding: const EdgeInsets.all(16),
                              children: [
                              // Traducción en español (Reina-Valera 1960) del versículo o rango
                              Container(
                                padding: const EdgeInsets.all(14),
                                decoration: BoxDecoration(
                                  color: cardBg,
                                  borderRadius: BorderRadius.circular(12),
                                  border: Border.all(color: borderColor, width: 0.9),
                                ),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Row(
                                      children: [
                                        Icon(Icons.format_quote_rounded, size: 16, color: accentGold),
                                        const SizedBox(width: 6),
                                        Text(
                                          'Traducción en Español (RVR1960)',
                                          style: TextStyle(
                                            fontSize: 11,
                                            fontWeight: FontWeight.bold,
                                            color: accentGold,
                                          ),
                                        ),
                                      ],
                                    ),
                                    const SizedBox(height: 8),
                                    ..._verses.asMap().entries.map((entry) {
                                      final idx = entry.key;
                                      final v = entry.value;
                                      final isSel = idx == _selectedVerseIdx;
                                      return InkWell(
                                        borderRadius: BorderRadius.circular(8),
                                        onTap: _verses.length > 1
                                            ? () => _selectVerseInRange(idx)
                                            : null,
                                        child: Container(
                                          margin: EdgeInsets.only(
                                            bottom: idx < _verses.length - 1 ? 8 : 0,
                                          ),
                                          padding: _verses.length > 1
                                              ? const EdgeInsets.symmetric(
                                                  horizontal: 8,
                                                  vertical: 6,
                                                )
                                              : EdgeInsets.zero,
                                          decoration: _verses.length > 1
                                              ? BoxDecoration(
                                                  color: isSel
                                                      ? accentGold.withValues(alpha: 0.14)
                                                      : Colors.transparent,
                                                  borderRadius: BorderRadius.circular(8),
                                                  border: Border.all(
                                                    color: isSel
                                                        ? accentGold.withValues(alpha: 0.5)
                                                        : Colors.transparent,
                                                  ),
                                                )
                                              : null,
                                          child: Text.rich(
                                            TextSpan(
                                              children: [
                                                if (_verses.length > 1)
                                                  TextSpan(
                                                    text: '${v.verse} ',
                                                    style: TextStyle(
                                                      fontSize: 12.5,
                                                      fontWeight: FontWeight.w900,
                                                      color: accentGold,
                                                    ),
                                                  ),
                                                TextSpan(
                                                  text: v.translation,
                                                  style: TextStyle(
                                                    fontSize: 14.5 *
                                                        StudyService.instance.readingFontScale,
                                                    height: 1.48,
                                                    fontStyle: FontStyle.italic,
                                                    color: titleColor,
                                                  ),
                                                ),
                                              ],
                                            ),
                                          ),
                                        ),
                                      );
                                    }),
                                    if (_verses.length > 1) ...[
                                      const SizedBox(height: 6),
                                      Text(
                                        'Toca cualquier versículo del rango para ver su interlineal y referencias.',
                                        style: TextStyle(
                                          fontSize: 11,
                                          color: mutedColor,
                                        ),
                                      ),
                                    ],
                                  ],
                                ),
                              ),
                              const SizedBox(height: 12),

                              // Botón de referencias cruzadas encadenadas
                              if (_crossRefCount > 0) ...[
                                OutlinedButton.icon(
                                  style: OutlinedButton.styleFrom(
                                    foregroundColor: accentGold,
                                    side: BorderSide(color: accentGold.withValues(alpha: 0.55)),
                                    padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 14),
                                    shape: RoundedRectangleBorder(
                                      borderRadius: BorderRadius.circular(12),
                                    ),
                                  ),
                                  icon: const Icon(Icons.link_rounded, size: 18),
                                  label: Text(
                                    'Ver referencias de $bookName ${activeVerse.chapter}:${activeVerse.verse} ($_crossRefCount)',
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w700,
                                      fontSize: 13,
                                    ),
                                  ),
                                  onPressed: _openChainedCrossReferences,
                                ),
                                const SizedBox(height: 14),
                              ],

                              // Título de la sección interlineal
                              Row(
                                children: [
                                  Icon(Icons.translate_rounded, size: 16, color: accentGold),
                                  const SizedBox(width: 8),
                                  Expanded(
                                    child: Text(
                                      _verses.length > 1
                                          ? 'INTERLINEAL DE ${bookName.toUpperCase()} ${activeVerse.chapter}:${activeVerse.verse}'
                                          : 'PALABRAS INTERLINEALES Y CONCORDANCIA',
                                      style: TextStyle(
                                        fontSize: 11.5,
                                        fontWeight: FontWeight.w800,
                                        letterSpacing: 0.5,
                                        color: accentGold,
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                              const SizedBox(height: 10),

                              // Fichas de palabras interlineales
                              Directionality(
                                textDirection: isHebrew ? TextDirection.rtl : TextDirection.ltr,
                                child: Wrap(
                                  spacing: 8,
                                  runSpacing: 10,
                                  children: activeVerse.words.map((w) {
                                    final strongCode = w.strongCode;
                                    final lang = w.language;

                                    return Directionality(
                                      textDirection: TextDirection.ltr,
                                      child: Container(
                                        padding: const EdgeInsets.symmetric(
                                          horizontal: 10,
                                          vertical: 8,
                                        ),
                                        decoration: BoxDecoration(
                                          color: cardBg,
                                          borderRadius: BorderRadius.circular(10),
                                          border: Border.all(color: borderColor, width: 0.8),
                                        ),
                                        child: Column(
                                          mainAxisSize: MainAxisSize.min,
                                          crossAxisAlignment: CrossAxisAlignment.center,
                                          children: [
                                            Directionality(
                                              textDirection:
                                                  isHebrew ? TextDirection.rtl : TextDirection.ltr,
                                              child: Text(
                                                w.surface,
                                                style: StudyService.instance.originalScriptStyle(
                                                  isHebrew: isHebrew,
                                                  fontSize: isHebrew ? 22 : 19,
                                                  fontWeight: FontWeight.bold,
                                                  color: titleColor,
                                                ),
                                              ),
                                            ),
                                            if (w.lemma.isNotEmpty && w.lemma != w.surface) ...[
                                              const SizedBox(height: 2),
                                              Text(
                                                '(${w.lemma})',
                                                style: TextStyle(
                                                  fontSize: 11,
                                                  fontStyle: FontStyle.italic,
                                                  color: accentGold,
                                                ),
                                              ),
                                            ],
                                            if (strongCode != null) ...[
                                              const SizedBox(height: 4),
                                              InkWell(
                                                borderRadius: BorderRadius.circular(4),
                                                onTap: () => _openStrong(lang, strongCode),
                                                child: Container(
                                                  padding: const EdgeInsets.symmetric(
                                                    horizontal: 6,
                                                    vertical: 1.5,
                                                  ),
                                                  decoration: BoxDecoration(
                                                    color: accentGold.withValues(alpha: 0.15),
                                                    borderRadius: BorderRadius.circular(4),
                                                    border: Border.all(
                                                      color: accentGold.withValues(alpha: 0.4),
                                                      width: 0.6,
                                                    ),
                                                  ),
                                                  child: Text(
                                                    '#${lang == 'hebrew' ? 'H' : 'G'}$strongCode',
                                                    style: TextStyle(
                                                      fontSize: 10,
                                                      fontWeight: FontWeight.w800,
                                                      color: accentGold,
                                                    ),
                                                  ),
                                                ),
                                              ),
                                            ],
                                            if (w.translation.isNotEmpty) ...[
                                              const SizedBox(height: 4),
                                              Text(
                                                w.translation,
                                                style: TextStyle(
                                                  fontSize: 12,
                                                  fontWeight: FontWeight.w600,
                                                  color: bodyColor,
                                                ),
                                              ),
                                            ],
                                          ],
                                        ),
                                      ),
                                    );
                                  }).toList(),
                                ),
                              ),
                            ],
                            ),
                          ),
              ),

              const Divider(height: 1),

              // Botonera inferior: Volver a mi lectura (si encadenado) + Abrir en Biblia Interlineal
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
                child: Row(
                  children: [
                    if (widget.breadcrumbs.isNotEmpty) ...[
                      OutlinedButton.icon(
                        style: OutlinedButton.styleFrom(
                          foregroundColor: titleColor,
                          side: BorderSide(color: borderColor, width: 1.2),
                          padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 12),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                        icon: const Icon(Icons.undo_rounded, size: 18),
                        label: const Text(
                          'Volver',
                          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13),
                        ),
                        onPressed: _returnToOriginalReading,
                      ),
                      const SizedBox(width: 10),
                    ],
                    Expanded(
                      child: FilledButton.icon(
                        style: FilledButton.styleFrom(
                          backgroundColor: accentGold,
                          foregroundColor: isDark ? const Color(0xFF1B1613) : Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 12),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                        icon: const Icon(Icons.menu_book_rounded, size: 20),
                        label: const Text(
                          'Abrir en Biblia Interlineal',
                          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13.5),
                        ),
                        onPressed: widget.onOpenFullReader != null ? _openInBible : null,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}
