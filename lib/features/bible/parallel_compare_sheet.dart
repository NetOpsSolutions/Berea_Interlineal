import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../core/theme.dart';
import '../../data/book_catalog.dart';
import '../../data/database_service.dart';
import '../../data/models.dart';
import '../../data/study_service.dart';

/// Selector rápido de traducciones agrupadas por idioma (*Español*, *Lenguas Originales / LXX*, *Inglés*).
class TranslationPickerSheet extends StatelessWidget {
  final String title;
  final String selectedCode;
  final String? disabledCode;
  final String? disabledLabel;
  final List<BibleTranslation> catalog;
  final bool isNewTestament;

  const TranslationPickerSheet({
    super.key,
    required this.title,
    required this.selectedCode,
    this.disabledCode,
    this.disabledLabel,
    required this.catalog,
    required this.isNewTestament,
  });

  static Future<String?> show(
    BuildContext context, {
    required String title,
    required String selectedCode,
    String? disabledCode,
    String? disabledLabel,
    required bool isNewTestament,
    List<BibleTranslation>? catalog,
  }) async {
    final list = catalog ?? await DatabaseService.instance.getAvailableTranslations();
    if (!context.mounted) return null;
    return showModalBottomSheet<String>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => TranslationPickerSheet(
        title: title,
        selectedCode: selectedCode,
        disabledCode: disabledCode,
        disabledLabel: disabledLabel,
        catalog: list,
        isNewTestament: isNewTestament,
      ),
    );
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
    final mutedColor = isDark ? const Color(0xFFA89F91) : const Color(0xFF6B5A4B);

    final groups = <String, List<BibleTranslation>>{
      'Español': catalog.where((t) => t.isSpanish).toList(),
      'Lenguas Originales / LXX':
          catalog.where((t) => t.isOriginalScript || t.isGreekScript).toList(),
      'Inglés': catalog.where((t) => t.isEnglish).toList(),
    };

    return DraggableScrollableSheet(
      initialChildSize: 0.72,
      minChildSize: 0.45,
      maxChildSize: 0.92,
      builder: (context, scrollController) {
        return Container(
          decoration: BoxDecoration(
            color: sheetBg,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(20)),
            border: Border.all(color: borderColor, width: 1.2),
          ),
          child: Column(
            children: [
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
              Padding(
                padding: const EdgeInsets.fromLTRB(18, 2, 12, 10),
                child: Row(
                  children: [
                    Icon(Icons.translate_rounded, color: accentGold, size: 22),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        title,
                        style: TextStyle(
                          fontSize: 17,
                          fontWeight: FontWeight.w900,
                          color: titleColor,
                        ),
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close_rounded),
                      onPressed: () => Navigator.of(context).pop(),
                    ),
                  ],
                ),
              ),
              const Divider(height: 1),
              Expanded(
                child: ListView(
                  controller: scrollController,
                  padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
                  children: [
                    for (final entry in groups.entries) ...[
                      if (entry.value.isNotEmpty) ...[
                        Padding(
                          padding: const EdgeInsets.only(top: 6, bottom: 8, left: 4),
                          child: Text(
                            entry.key.toUpperCase(),
                            style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w800,
                              letterSpacing: 0.8,
                              color: accentGold,
                            ),
                          ),
                        ),
                        ...entry.value.map((t) {
                          final isSelected = t.code == selectedCode;
                          final isDisabled =
                              disabledCode != null && t.code == disabledCode && !isSelected;
                          final isOtBadge = t.isOtOnly;
                          return Padding(
                            padding: const EdgeInsets.only(bottom: 8),
                            child: Opacity(
                              opacity: isDisabled ? 0.55 : 1.0,
                              child: Material(
                                color: isSelected
                                    ? accentGold.withValues(alpha: isDark ? 0.18 : 0.14)
                                    : cardBg,
                                borderRadius: BorderRadius.circular(12),
                                child: InkWell(
                                  borderRadius: BorderRadius.circular(12),
                                  onTap: isDisabled
                                      ? null
                                      : () => Navigator.of(context).pop(t.code),
                                  child: Container(
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: 14,
                                      vertical: 11,
                                    ),
                                    decoration: BoxDecoration(
                                      borderRadius: BorderRadius.circular(12),
                                      border: Border.all(
                                        color: isSelected ? accentGold : borderColor,
                                        width: isSelected ? 1.5 : 0.9,
                                      ),
                                    ),
                                    child: Row(
                                      children: [
                                        Container(
                                          padding: const EdgeInsets.symmetric(
                                            horizontal: 8,
                                            vertical: 4,
                                          ),
                                          decoration: BoxDecoration(
                                            color: isSelected
                                                ? accentGold
                                                : accentGold.withValues(alpha: 0.14),
                                            borderRadius: BorderRadius.circular(7),
                                          ),
                                          child: Text(
                                            t.shortName,
                                            style: TextStyle(
                                              fontSize: 11,
                                              fontWeight: FontWeight.w900,
                                              color: isSelected
                                                  ? (isDark
                                                      ? const Color(0xFF1B1613)
                                                      : Colors.white)
                                                  : accentGold,
                                            ),
                                          ),
                                        ),
                                        const SizedBox(width: 12),
                                        Expanded(
                                          child: Column(
                                            crossAxisAlignment: CrossAxisAlignment.start,
                                            children: [
                                              Wrap(
                                                spacing: 6,
                                                runSpacing: 4,
                                                crossAxisAlignment: WrapCrossAlignment.center,
                                                children: [
                                                  Text(
                                                    t.name,
                                                    style: TextStyle(
                                                      fontSize: 14,
                                                      fontWeight: FontWeight.w700,
                                                      color: titleColor,
                                                    ),
                                                  ),
                                                  if (isDisabled)
                                                    Container(
                                                      padding: const EdgeInsets.symmetric(
                                                        horizontal: 6,
                                                        vertical: 1.5,
                                                      ),
                                                      decoration: BoxDecoration(
                                                        color: isDark
                                                            ? const Color(0xFF3A2F26)
                                                            : const Color(0xFFDCC9A8),
                                                        borderRadius: BorderRadius.circular(5),
                                                      ),
                                                      child: Text(
                                                        disabledLabel ?? 'En uso en el otro lado',
                                                        style: TextStyle(
                                                          fontSize: 9.5,
                                                          fontWeight: FontWeight.w800,
                                                          color: mutedColor,
                                                        ),
                                                      ),
                                                    ),
                                                  if (isOtBadge)
                                                    Container(
                                                      padding: const EdgeInsets.symmetric(
                                                        horizontal: 5,
                                                        vertical: 1.5,
                                                      ),
                                                      decoration: BoxDecoration(
                                                        color: isNewTestament
                                                            ? Colors.amber.withValues(alpha: 0.22)
                                                            : accentGold.withValues(alpha: 0.14),
                                                        borderRadius: BorderRadius.circular(5),
                                                      ),
                                                      child: Text(
                                                        'Solo AT',
                                                        style: TextStyle(
                                                          fontSize: 9.5,
                                                          fontWeight: FontWeight.w800,
                                                          color: accentGold,
                                                        ),
                                                      ),
                                                    ),
                                                ],
                                              ),
                                              if (t.description.isNotEmpty) ...[
                                                const SizedBox(height: 3),
                                                Text(
                                                  t.description,
                                                  maxLines: 2,
                                                  overflow: TextOverflow.ellipsis,
                                                  style: TextStyle(
                                                    fontSize: 11.5,
                                                    color: mutedColor,
                                                  ),
                                                ),
                                              ],
                                            ],
                                          ),
                                        ),
                                        if (isSelected)
                                          Icon(Icons.check_circle_rounded,
                                              color: accentGold, size: 20)
                                        else if (isDisabled)
                                          Icon(Icons.block_rounded,
                                              color: mutedColor, size: 18),
                                      ],
                                    ),
                                  ),
                                ),
                              ),
                            ),
                          );
                        }),
                      ],
                    ],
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

/// Modalidad 1: Comparador Rápido de un Versículo en todas las traducciones activas.
class ParallelCompareSheet extends StatefulWidget {
  final Verse verse;

  const ParallelCompareSheet({
    super.key,
    required this.verse,
  });

  static Future<void> show(
    BuildContext context, {
    required Verse verse,
  }) {
    return showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => ParallelCompareSheet(verse: verse),
    );
  }

  @override
  State<ParallelCompareSheet> createState() => _ParallelCompareSheetState();
}

class _ParallelCompareSheetState extends State<ParallelCompareSheet> {
  List<BibleTranslation> _catalog = BibleTranslation.defaultCatalog;
  ParallelVerseBundle? _bundle;
  bool _loading = true;
  bool _configuring = false;

  bool get _isOldTestament {
    final b = BookCatalog.byId(widget.verse.bookId);
    return (b?.testament ?? 1) == 1;
  }

  String get _verseRef =>
      '${BookCatalog.nameById(widget.verse.bookId)} ${widget.verse.chapter}:${widget.verse.verse}';

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    final results = await Future.wait([
      DatabaseService.instance.getAvailableTranslations(),
      DatabaseService.instance.getParallelVerseBundle(widget.verse),
    ]);
    if (!mounted) return;
    setState(() {
      _catalog = results[0] as List<BibleTranslation>;
      _bundle = results[1] as ParallelVerseBundle;
      _loading = false;
    });
  }

  List<BibleTranslation> _activeTranslations() {
    final selectedCodes = StudyService.instance.compareSelectedCodes;
    final byCode = {for (final t in _catalog) t.code: t};
    final out = <BibleTranslation>[];
    for (final code in selectedCodes) {
      final t = byCode[code];
      if (t == null) continue;
      // Filtrar automáticamente LXX en libros del Nuevo Testamento
      if (t.isOtOnly && !_isOldTestament) continue;
      out.add(t);
    }
    return out;
  }

  Future<void> _copyComparison() async {
    final bundle = _bundle;
    if (bundle == null) return;
    final active = _activeTranslations();
    final sb = StringBuffer('*⚖️ Comparativa Bíblica — $_verseRef*\n');
    sb.writeln('━━━━━━━━━━━━━━━━━━━━━━');
    for (final t in active) {
      final txt = bundle.textFor(t.code);
      if (txt != null && txt.trim().isNotEmpty) {
        sb.writeln('*[${t.shortName}] ${t.name}:*');
        sb.writeln(txt.trim());
        sb.writeln();
      }
    }
    sb.writeln('*_— Berea Interlineal (Hechos 17:11)_*');
    await Clipboard.setData(ClipboardData(text: sb.toString().trim()));
    if (!mounted) return;
    AppSnackBar.show(
      context,
      icon: Icons.copy_rounded,
      tone: AppSnackBarTone.success,
      message: 'Comparativa de $_verseRef copiada al portapapeles',
      duration: const Duration(seconds: 2),
    );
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

    return ListenableBuilder(
      listenable: StudyService.instance,
      builder: (context, _) {
        final scale = StudyService.instance.readingFontScale;
        final activeList = _activeTranslations();
        final selectedCodes = StudyService.instance.compareSelectedCodes;

        return DraggableScrollableSheet(
          initialChildSize: 0.80,
          minChildSize: 0.45,
          maxChildSize: 0.95,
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
                    padding: const EdgeInsets.fromLTRB(16, 2, 10, 10),
                    child: Row(
                      children: [
                        Container(
                          padding: const EdgeInsets.all(8),
                          decoration: BoxDecoration(
                            color: accentGold.withValues(alpha: 0.15),
                            borderRadius: BorderRadius.circular(10),
                            border: Border.all(color: accentGold.withValues(alpha: 0.35)),
                          ),
                          child: Icon(Icons.balance_rounded, color: accentGold, size: 21),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                'Comparativa — $_verseRef',
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: TextStyle(
                                  fontSize: 16.5,
                                  fontWeight: FontWeight.w900,
                                  color: titleColor,
                                ),
                              ),
                              Text(
                                '${activeList.length} versiones activas • 100% offline',
                                style: TextStyle(
                                  fontSize: 11.5,
                                  fontWeight: FontWeight.w600,
                                  color: accentGold,
                                ),
                              ),
                            ],
                          ),
                        ),
                        IconButton(
                          tooltip: 'Copiar comparativa',
                          icon: Icon(Icons.copy_rounded, size: 20, color: accentGold),
                          onPressed: _bundle != null ? _copyComparison : null,
                        ),
                        TextButton.icon(
                          style: TextButton.styleFrom(
                            foregroundColor: accentGold,
                            visualDensity: VisualDensity.compact,
                            padding: const EdgeInsets.symmetric(horizontal: 8),
                          ),
                          onPressed: () => setState(() => _configuring = !_configuring),
                          icon: Icon(
                            _configuring ? Icons.check_rounded : Icons.tune_rounded,
                            size: 17,
                          ),
                          label: Text(
                            _configuring ? 'Listo' : 'Configurar',
                            style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w800),
                          ),
                        ),
                      ],
                    ),
                  ),

                  // Panel opcional de configuración de versiones visibles
                  if (_configuring)
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.fromLTRB(16, 10, 16, 12),
                      decoration: BoxDecoration(
                        color: cardBg,
                        border: Border.symmetric(
                          horizontal: BorderSide(color: borderColor, width: 1),
                        ),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Selecciona las traducciones visibles en la comparativa:',
                            style: TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w700,
                              color: titleColor,
                            ),
                          ),
                          const SizedBox(height: 8),
                          Wrap(
                            spacing: 6,
                            runSpacing: 6,
                            children: _catalog.map((t) {
                              final checked = selectedCodes.contains(t.code);
                              return FilterChip(
                                label: Text(
                                  t.shortName,
                                  style: TextStyle(
                                    fontSize: 11.5,
                                    fontWeight: checked ? FontWeight.w800 : FontWeight.w600,
                                    color: checked
                                        ? (isDark ? const Color(0xFF1B1613) : Colors.white)
                                        : titleColor,
                                  ),
                                ),
                                selected: checked,
                                selectedColor: accentGold,
                                checkmarkColor:
                                    isDark ? const Color(0xFF1B1613) : Colors.white,
                                backgroundColor: sheetBg,
                                visualDensity: VisualDensity.compact,
                                onSelected: (_) => StudyService.instance
                                    .toggleCompareTranslationCode(t.code),
                              );
                            }).toList(),
                          ),
                        ],
                      ),
                    ),

                  const Divider(height: 1),

                  // Lista de versiones comparadas
                  Expanded(
                    child: _loading || _bundle == null
                        ? const Center(child: CircularProgressIndicator())
                        : ListView.separated(
                            controller: scrollController,
                            padding: const EdgeInsets.fromLTRB(16, 14, 16, 26),
                            itemCount: activeList.length,
                            separatorBuilder: (_, __) => const SizedBox(height: 10),
                            itemBuilder: (context, idx) {
                              final t = activeList[idx];
                              final rawText = _bundle!.textFor(t.code);
                              final isHebrewOriginal =
                                  t.code == 'original' && _isOldTestament;
                              final isGreek =
                                  t.code == 'lxx' || (t.code == 'original' && !_isOldTestament);

                              final badgeLabel = t.code == 'original'
                                  ? (_isOldTestament
                                      ? 'ORIGINAL • HEBREO BHS'
                                      : 'ORIGINAL • GRIEGO KOINÉ')
                                  : '${t.shortName} • ${t.name}';

                              TextStyle textStyle;
                              if (isHebrewOriginal || isGreek) {
                                textStyle = StudyService.instance.originalScriptStyle(
                                  isHebrew: isHebrewOriginal,
                                  fontSize: isHebrewOriginal ? 20 : 17.5,
                                  fontWeight: FontWeight.w500,
                                  color: titleColor,
                                  height: 1.6,
                                );
                              } else {
                                textStyle = TextStyle(
                                  fontSize: 15.5 * scale,
                                  height: 1.52,
                                  color: bodyColor,
                                );
                              }

                              return Container(
                                padding: const EdgeInsets.all(14),
                                decoration: BoxDecoration(
                                  color: cardBg,
                                  borderRadius: BorderRadius.circular(14),
                                  border: Border.all(
                                    color: t.code == 'rv60'
                                        ? accentGold.withValues(alpha: 0.5)
                                        : borderColor,
                                    width: t.code == 'rv60' ? 1.2 : 0.9,
                                  ),
                                ),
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
                                            borderRadius: BorderRadius.circular(6),
                                          ),
                                          child: Text(
                                            badgeLabel,
                                            style: TextStyle(
                                              fontSize: 10.5,
                                              fontWeight: FontWeight.w900,
                                              letterSpacing: 0.3,
                                              color: accentGold,
                                            ),
                                          ),
                                        ),
                                        const Spacer(),
                                        if (t.license.isNotEmpty)
                                          Text(
                                            t.license,
                                            style: TextStyle(
                                              fontSize: 10,
                                              color: mutedColor,
                                            ),
                                          ),
                                      ],
                                    ),
                                    const SizedBox(height: 8),
                                    if (rawText != null && rawText.trim().isNotEmpty)
                                      Directionality(
                                        textDirection: isHebrewOriginal
                                            ? TextDirection.rtl
                                            : TextDirection.ltr,
                                        child: SelectableText(
                                          rawText.trim(),
                                          textAlign: isHebrewOriginal
                                              ? TextAlign.right
                                              : TextAlign.left,
                                          style: textStyle,
                                        ),
                                      )
                                    else
                                      Text(
                                        'Este versículo no posee equivalencia exacta en ${t.shortName} por diferencia de numeración textual.',
                                        style: TextStyle(
                                          fontSize: 12.5,
                                          fontStyle: FontStyle.italic,
                                          color: mutedColor,
                                        ),
                                      ),
                                  ],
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
      },
    );
  }
}
