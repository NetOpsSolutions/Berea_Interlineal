import 'package:flutter/material.dart';

import '../../data/book_catalog.dart';
import '../../data/database_service.dart';
import '../../data/models.dart';
import '../../data/study_service.dart';
import 'quick_verse_modal_sheet.dart';

/// Hoja modal deslizable de Referencias Cruzadas (Treasury of Scripture Knowledge — TSK)
/// estilizada en Pergamino Alejandrino (Claro/Oscuro WCAG AAA).
class CrossReferencesSheet extends StatefulWidget {
  final int fromVerseId;
  final String fromBookId;
  final int fromChapter;
  final int fromVerse;
  final void Function(String bookId, int chapter, int verse)? onOpenFullReader;
  final List<QuickVerseCrumb> breadcrumbs;

  const CrossReferencesSheet({
    super.key,
    required this.fromVerseId,
    required this.fromBookId,
    required this.fromChapter,
    required this.fromVerse,
    this.onOpenFullReader,
    this.breadcrumbs = const [],
  });

  static Future<void> show(
    BuildContext context, {
    required int fromVerseId,
    required String fromBookId,
    required int fromChapter,
    required int fromVerse,
    void Function(String bookId, int chapter, int verse)? onOpenFullReader,
    List<QuickVerseCrumb> breadcrumbs = const [],
  }) {
    return showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => CrossReferencesSheet(
        fromVerseId: fromVerseId,
        fromBookId: fromBookId,
        fromChapter: fromChapter,
        fromVerse: fromVerse,
        onOpenFullReader: onOpenFullReader,
        breadcrumbs: breadcrumbs,
      ),
    );
  }

  @override
  State<CrossReferencesSheet> createState() => _CrossReferencesSheetState();
}

class _CrossReferencesSheetState extends State<CrossReferencesSheet> {
  String _selectedFilter = 'all'; // 'all', 'ot', 'nt', 'at_nt', 'top'
  List<CrossReferenceItem> _items = const [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadReferences();
  }

  Future<void> _loadReferences() async {
    setState(() => _loading = true);
    final bool onlyTop = _selectedFilter == 'top';
    final String? tFilter = (_selectedFilter == 'ot' ||
            _selectedFilter == 'nt' ||
            _selectedFilter == 'at_nt')
        ? _selectedFilter
        : null;

    final list = await DatabaseService.instance.getCrossReferencesForVerse(
      widget.fromVerseId,
      limit: 60,
      testamentFilter: tFilter,
      onlyHighRelevance: onlyTop,
    );
    if (!mounted) return;
    setState(() {
      _items = list;
      _loading = false;
    });
  }

  String get _originRef =>
      '${BookCatalog.nameById(widget.fromBookId)} ${widget.fromChapter}:${widget.fromVerse}';

  void _openQuickModal(CrossReferenceItem item) {
    final nextTrail = <QuickVerseCrumb>[
      ...widget.breadcrumbs,
      if (widget.breadcrumbs.isEmpty ||
          widget.breadcrumbs.last.bookId != widget.fromBookId ||
          widget.breadcrumbs.last.chapter != widget.fromChapter ||
          widget.breadcrumbs.last.verse != widget.fromVerse)
        QuickVerseCrumb(
          bookId: widget.fromBookId,
          chapter: widget.fromChapter,
          verse: widget.fromVerse,
          label: _originRef,
        ),
    ];

    QuickVerseModalSheet.show(
      context,
      bookId: item.toBookId,
      chapter: item.toChapter,
      verse: item.toVerseStart,
      endVerse: item.toVerseEnd,
      rawRef: item.formattedRef,
      breadcrumbs: nextTrail,
      onOpenFullReader: widget.onOpenFullReader,
    );
  }

  void _jumpToFullReader(CrossReferenceItem item) {
    Navigator.of(context).popUntil((route) => route.isFirst);
    widget.onOpenFullReader?.call(item.toBookId, item.toChapter, item.toVerseStart);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isDark = theme.brightness == Brightness.dark;
    final scale = StudyService.instance.readingFontScale;

    final sheetBg = isDark ? const Color(0xFF1B1613) : const Color(0xFFF7F1E1);
    final cardBg = isDark ? const Color(0xFF241D19) : const Color(0xFFEDE4CE);
    final borderColor = isDark ? const Color(0xFF3D3025) : const Color(0xFFDFCFAF);
    final accentGold = isDark ? const Color(0xFFFBBF24) : const Color(0xFFB45309);
    final titleColor = isDark ? const Color(0xFFFDFBF7) : const Color(0xFF261D17);
    final bodyColor = isDark ? const Color(0xFFE5DDD0) : const Color(0xFF3D3025);
    final mutedColor = isDark ? const Color(0xFFA89F91) : const Color(0xFF6B5A4B);

    return DraggableScrollableSheet(
      initialChildSize: 0.76,
      minChildSize: 0.45,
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
              // Manija de arrastre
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

              // Cabecera
              Padding(
                padding: const EdgeInsets.fromLTRB(18, 2, 10, 8),
                child: Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(8),
                      decoration: BoxDecoration(
                        color: accentGold.withValues(alpha: 0.15),
                        borderRadius: BorderRadius.circular(10),
                        border: Border.all(color: accentGold.withValues(alpha: 0.35)),
                      ),
                      child: Icon(Icons.link_rounded, color: accentGold, size: 22),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Referencias Cruzadas',
                            style: TextStyle(
                              fontSize: 17.5,
                              fontWeight: FontWeight.w900,
                              color: titleColor,
                            ),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            '$_originRef • Tesoro TSK (${_loading ? '...' : _items.length})',
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w600,
                              color: accentGold,
                            ),
                          ),
                        ],
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close_rounded),
                      tooltip: 'Cerrar referencias',
                      onPressed: () => Navigator.of(context).pop(),
                    ),
                  ],
                ),
              ),

              // Píldoras de filtro rápido
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.fromLTRB(16, 2, 16, 10),
                child: Row(
                  children: [
                    _buildFilterPill('all', 'Todas', accentGold, isDark),
                    const SizedBox(width: 8),
                    _buildFilterPill('top', 'Más relevantes', accentGold, isDark),
                    const SizedBox(width: 8),
                    _buildFilterPill('ot', 'Antiguo Testamento', accentGold, isDark),
                    const SizedBox(width: 8),
                    _buildFilterPill('nt', 'Nuevo Testamento', accentGold, isDark),
                    const SizedBox(width: 8),
                    _buildFilterPill('at_nt', 'AT ↔ NT', accentGold, isDark),
                  ],
                ),
              ),

              const Divider(height: 1),

              // Lista de referencias
              Expanded(
                child: _loading
                    ? const Center(child: CircularProgressIndicator())
                    : _items.isEmpty
                        ? Center(
                            child: Padding(
                              padding: const EdgeInsets.all(28),
                              child: Column(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  Icon(
                                    Icons.menu_book_outlined,
                                    size: 44,
                                    color: mutedColor,
                                  ),
                                  const SizedBox(height: 12),
                                  Text(
                                    'No se encontraron referencias para este filtro.',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontSize: 14.5,
                                      fontWeight: FontWeight.w600,
                                      color: titleColor,
                                    ),
                                  ),
                                  const SizedBox(height: 6),
                                  Text(
                                    'Prueba seleccionando «Todas» para consultar todos los pasajes correlacionados.',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(fontSize: 12.5, color: mutedColor),
                                  ),
                                ],
                              ),
                            ),
                          )
                        : ListView.separated(
                            controller: scrollController,
                            padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
                            itemCount: _items.length,
                            separatorBuilder: (_, __) => const SizedBox(height: 10),
                            itemBuilder: (context, index) {
                              final item = _items[index];
                              return Material(
                                color: cardBg,
                                borderRadius: BorderRadius.circular(14),
                                child: InkWell(
                                  borderRadius: BorderRadius.circular(14),
                                  onTap: () => _openQuickModal(item),
                                  child: Container(
                                    padding: const EdgeInsets.all(13),
                                    decoration: BoxDecoration(
                                      borderRadius: BorderRadius.circular(14),
                                      border: Border.all(
                                        color: item.isCrossTestament
                                            ? accentGold.withValues(alpha: 0.45)
                                            : borderColor,
                                        width: 1.0,
                                      ),
                                    ),
                                    child: Column(
                                      crossAxisAlignment: CrossAxisAlignment.start,
                                      children: [
                                        Row(
                                          children: [
                                            Expanded(
                                              child: Wrap(
                                                spacing: 8,
                                                runSpacing: 4,
                                                crossAxisAlignment: WrapCrossAlignment.center,
                                                children: [
                                                  Text(
                                                    item.formattedRef,
                                                    style: TextStyle(
                                                      fontSize: 15,
                                                      fontWeight: FontWeight.w800,
                                                      color: accentGold,
                                                    ),
                                                  ),
                                                  Container(
                                                    padding: const EdgeInsets.symmetric(
                                                      horizontal: 7,
                                                      vertical: 2,
                                                    ),
                                                    decoration: BoxDecoration(
                                                      color: item.isCrossTestament
                                                          ? accentGold.withValues(alpha: 0.18)
                                                          : (isDark
                                                              ? const Color(0xFF332820)
                                                              : const Color(0xFFE2D4B7)),
                                                      borderRadius: BorderRadius.circular(6),
                                                    ),
                                                    child: Text(
                                                      item.scopeLabel,
                                                      style: TextStyle(
                                                        fontSize: 10.5,
                                                        fontWeight: FontWeight.w700,
                                                        color: item.isCrossTestament
                                                            ? accentGold
                                                            : mutedColor,
                                                      ),
                                                    ),
                                                  ),
                                                  if (item.votes > 0)
                                                    Text(
                                                      '★ ${item.votes}',
                                                      style: TextStyle(
                                                        fontSize: 11,
                                                        fontWeight: FontWeight.w600,
                                                        color: mutedColor,
                                                      ),
                                                    ),
                                                ],
                                              ),
                                            ),
                                            if (widget.onOpenFullReader != null)
                                              IconButton(
                                                visualDensity: VisualDensity.compact,
                                                tooltip: 'Ir al capítulo completo',
                                                icon: Icon(
                                                  Icons.open_in_new_rounded,
                                                  size: 18,
                                                  color: accentGold,
                                                ),
                                                onPressed: () => _jumpToFullReader(item),
                                              ),
                                          ],
                                        ),
                                        if (item.previewText != null &&
                                            item.previewText!.trim().isNotEmpty) ...[
                                          const SizedBox(height: 6),
                                          Text(
                                            item.previewText!,
                                            style: TextStyle(
                                              fontSize: 14.5 * scale,
                                              height: 1.48,
                                              color: bodyColor,
                                            ),
                                          ),
                                        ],
                                        const SizedBox(height: 6),
                                        Row(
                                          children: [
                                            Icon(
                                              Icons.auto_stories_outlined,
                                              size: 13,
                                              color: mutedColor,
                                            ),
                                            const SizedBox(width: 5),
                                            Text(
                                              item.isRange
                                                  ? 'Toca para leer el rango completo e interlineal'
                                                  : 'Toca para leer con interlineal sin perder tu lugar',
                                              style: TextStyle(
                                                fontSize: 11,
                                                fontStyle: FontStyle.italic,
                                                color: mutedColor,
                                              ),
                                            ),
                                          ],
                                        ),
                                      ],
                                    ),
                                  ),
                                ),
                              );
                            },
                          ),
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildFilterPill(String key, String label, Color accentGold, bool isDark) {
    final selected = _selectedFilter == key;
    return ChoiceChip(
      label: Text(
        label,
        style: TextStyle(
          fontSize: 12,
          fontWeight: selected ? FontWeight.w800 : FontWeight.w600,
          color: selected
              ? (isDark ? const Color(0xFF1B1613) : Colors.white)
              : (isDark ? const Color(0xFFE5DDD0) : const Color(0xFF3D3025)),
        ),
      ),
      selected: selected,
      selectedColor: accentGold,
      backgroundColor: isDark ? const Color(0xFF28201B) : const Color(0xFFEDE4CE),
      side: BorderSide(
        color: selected
            ? accentGold
            : (isDark ? const Color(0xFF4A3E34) : const Color(0xFFD4C2A1)),
      ),
      visualDensity: VisualDensity.compact,
      onSelected: (val) {
        if (!val || _selectedFilter == key) return;
        setState(() => _selectedFilter = key);
        _loadReferences();
      },
    );
  }
}
