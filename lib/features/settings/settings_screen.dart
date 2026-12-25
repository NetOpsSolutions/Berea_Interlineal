import 'package:flutter/material.dart';

import '../../core/theme.dart';
import '../../core/tour/tour_steps_factory.dart';
import '../../core/update/update_dialog.dart';
import '../../core/update/update_model.dart';
import '../../core/update/update_service.dart';
import '../../data/models.dart';
import '../../data/reading_plan_service.dart';
import '../../data/study_service.dart';
import '../bible/parallel_compare_sheet.dart';
import '../splash/splash_screen.dart';
import '../study/study_screen.dart';

class SettingsScreen extends StatefulWidget {
  final ThemeMode themeMode;
  final VoidCallback onToggleTheme;
  final void Function(String bookId, int chapter, int verse)? onOpenVerse;
  final VoidCallback? onStartInteractiveGuide;

  const SettingsScreen({
    super.key,
    required this.themeMode,
    required this.onToggleTheme,
    this.onOpenVerse,
    this.onStartInteractiveGuide,
  });

  @override
  State<SettingsScreen> createState() => SettingsScreenState();
}

class SettingsScreenState extends State<SettingsScreen> {
  final ScrollController _scrollController = ScrollController();

  final GlobalKey tourReadingSectionKey = GlobalKey(debugLabel: 'tourSettingsReading');
  final GlobalKey tourUpdaterKey = GlobalKey(debugLabel: 'tourSettingsUpdater');
  final GlobalKey tourReplayGuideKey = GlobalKey(debugLabel: 'tourReplayGuide');

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  /// Desplaza suavemente la vista de Ajustes hasta dejar visible el bloque requerido por la guía
  Future<void> scrollToTourTarget(GlobalKey targetKey, {double alignment = 0.08}) async {
    if (!mounted) return;
    final ctx = targetKey.currentContext;
    if (ctx != null) {
      await Scrollable.ensureVisible(
        ctx,
        duration: const Duration(milliseconds: 300),
        curve: Curves.easeOutCubic,
        alignment: alignment,
      );
    }
  }

  void _openStudy(
    BuildContext context, {
    required int initialIndex,
    StudyNotesFilter notesFilter = StudyNotesFilter.all,
  }) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => StudyScreen(
          onOpenVerse: widget.onOpenVerse,
          initialIndex: initialIndex,
          initialNotesFilter: notesFilter,
        ),
      ),
    );
  }

  Widget _buildSectionHeader(ThemeData theme, String title) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
      child: Text(
        title,
        style: theme.textTheme.titleSmall?.copyWith(
          fontWeight: FontWeight.bold,
          color: theme.colorScheme.primary,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return ListenableBuilder(
      listenable: StudyService.instance,
      builder: (context, _) {
        final study = StudyService.instance;
        final bookmarksCount = study.bookmarks.length;
        final highlightsCount = study.highlights.length;
        final verseNotesCount = study.verseNotes.length;
        final strongNotesCount = study.strongNotes.length;
        final historyCount = study.history.length;
        final isFluentDefault = study.fluentReadingMode;
        final isChapterMode = study.chapterReadingMode;
        final scale = study.readingFontScale;
        final scalePercent = (scale * 100).round();
        final currentVersion = UpdateService.instance.currentVersion;

        return Scaffold(
          appBar: AppBar(title: const Text('Ajustes')),
          body: SingleChildScrollView(
            controller: _scrollController,
            padding: const EdgeInsets.symmetric(vertical: 8),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                // ── 1. Bloque: Lectura y Visualización ──────────────────────────
                Column(
                  key: tourReadingSectionKey,
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildSectionHeader(theme, 'Lectura y Visualización'),
                    SwitchListTile(
                      title: const Text('Lectura por capítulo completo'),
                      subtitle: const Text(
                        'Vista corrida con scroll vertical fluido, swipe lateral e interlineal expandible',
                      ),
                      secondary: const Icon(Icons.menu_book_rounded),
                      value: isChapterMode,
                      onChanged: (val) => study.setChapterReadingMode(val),
                    ),
                    SwitchListTile(
                      title: const Text('Modo lectura fluida'),
                      subtitle: const Text(
                        'Oculta el interlineal por defecto y subraya discretamente palabras Strong',
                      ),
                      secondary: const Icon(Icons.auto_stories),
                      value: isFluentDefault,
                      onChanged: (val) => study.setFluentReadingMode(val),
                    ),
                    SwitchListTile(
                      title: const Text('Vista Paralela de traducciones'),
                      subtitle: Text(
                        'Compara ${BibleTranslation.byCode(study.parallelPrimaryCode).shortName} ⇄ ${BibleTranslation.byCode(study.parallelSecondaryCode).shortName} versículo por versículo',
                      ),
                      secondary: const Icon(Icons.view_column_rounded),
                      value: study.parallelModeEnabled,
                      onChanged: (val) => study.setParallelModeEnabled(val),
                    ),
                    Padding(
                      padding: const EdgeInsets.fromLTRB(16, 2, 16, 8),
                      child: Card(
                        child: Padding(
                          padding: const EdgeInsets.all(14),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                children: [
                                  Icon(
                                    Icons.compare_arrows_rounded,
                                    size: 18,
                                    color: theme.colorScheme.primary,
                                  ),
                                  const SizedBox(width: 8),
                                  Text(
                                    'Traducciones paralelas predeterminadas',
                                    style: theme.textTheme.titleSmall?.copyWith(
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                                ],
                              ),
                              const SizedBox(height: 10),
                              Row(
                                children: [
                                  Expanded(
                                    child: OutlinedButton(
                                      onPressed: () async {
                                        final chosen = await TranslationPickerSheet.show(
                                          context,
                                          title: 'Versión Principal (A)',
                                          selectedCode: study.parallelPrimaryCode,
                                          disabledCode: study.parallelSecondaryCode,
                                          disabledLabel: 'Activa en B',
                                          isNewTestament: false,
                                        );
                                        if (chosen != null) {
                                          await study.setParallelPrimaryCode(chosen);
                                        }
                                      },
                                      child: Text(
                                        'A: ${BibleTranslation.byCode(study.parallelPrimaryCode).shortName}',
                                        overflow: TextOverflow.ellipsis,
                                      ),
                                    ),
                                  ),
                                  IconButton(
                                    tooltip: 'Intercambiar A y B',
                                    icon: const Icon(Icons.swap_horiz_rounded),
                                    onPressed: () => study.swapParallelTranslations(),
                                  ),
                                  Expanded(
                                    child: OutlinedButton(
                                      onPressed: () async {
                                        final chosen = await TranslationPickerSheet.show(
                                          context,
                                          title: 'Versión Paralela (B)',
                                          selectedCode: study.parallelSecondaryCode,
                                          disabledCode: study.parallelPrimaryCode,
                                          disabledLabel: 'Activa en A',
                                          isNewTestament: false,
                                        );
                                        if (chosen != null) {
                                          await study.setParallelSecondaryCode(chosen);
                                        }
                                      },
                                      child: Text(
                                        'B: ${BibleTranslation.byCode(study.parallelSecondaryCode).shortName}',
                                        overflow: TextOverflow.ellipsis,
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ],
                ),

                // Control de tamaño de fuente y fuentes académicas SIL OFL
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
                  child: Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              Row(
                                children: [
                                  Icon(
                                    Icons.format_size_rounded,
                                    size: 18,
                                    color: theme.colorScheme.primary,
                                  ),
                                  const SizedBox(width: 8),
                                  Text(
                                    'Tamaño de letra bíblica',
                                    style: theme.textTheme.titleSmall?.copyWith(
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                                ],
                              ),
                              Text(
                                '$scalePercent%',
                                style: theme.textTheme.labelLarge?.copyWith(
                                  fontWeight: FontWeight.bold,
                                  color: theme.colorScheme.primary,
                                ),
                              ),
                            ],
                          ),
                          Slider(
                            value: scale,
                            min: 0.85,
                            max: 1.45,
                            divisions: 12,
                            label: '$scalePercent%',
                            onChanged: (v) => study.setReadingFontScaleTransient(v),
                            onChangeEnd: (v) => study.commitReadingFontScale(v),
                          ),
                          const Divider(height: 16),
                          Text(
                            'Tipografía Hebrea (Antiguo Testamento)',
                            style: theme.textTheme.labelLarge?.copyWith(
                              fontWeight: FontWeight.bold,
                              color: theme.colorScheme.primary,
                            ),
                          ),
                          const SizedBox(height: 8),
                          SegmentedButton<String>(
                            segments: AcademicFonts.hebrewOptions
                                .map((o) => ButtonSegment(
                                      value: o.family,
                                      label: Text(o.name, style: const TextStyle(fontSize: 12)),
                                    ))
                                .toList(),
                            selected: {study.hebrewFontFamily},
                            onSelectionChanged: (s) => study.setHebrewFontFamily(s.first),
                          ),
                          const SizedBox(height: 8),
                          Container(
                            width: double.infinity,
                            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                            decoration: BoxDecoration(
                              color: theme.colorScheme.surfaceContainerHighest.withAlpha(140),
                              borderRadius: BorderRadius.circular(10),
                            ),
                            child: Directionality(
                              textDirection: TextDirection.rtl,
                              child: Text(
                                AcademicFonts.hebrewOptions.first.sampleText,
                                style: study.originalScriptStyle(
                                  isHebrew: true,
                                  fontSize: 19,
                                  color: theme.colorScheme.onSurface,
                                ),
                              ),
                            ),
                          ),
                          const SizedBox(height: 14),
                          Text(
                            'Tipografía Griega (Nuevo Testamento)',
                            style: theme.textTheme.labelLarge?.copyWith(
                              fontWeight: FontWeight.bold,
                              color: theme.colorScheme.primary,
                            ),
                          ),
                          const SizedBox(height: 8),
                          SegmentedButton<String>(
                            segments: AcademicFonts.greekOptions
                                .map((o) => ButtonSegment(
                                      value: o.family,
                                      label: Text(o.name, style: const TextStyle(fontSize: 12)),
                                    ))
                                .toList(),
                            selected: {study.greekFontFamily},
                            onSelectionChanged: (s) => study.setGreekFontFamily(s.first),
                          ),
                          const SizedBox(height: 8),
                          Container(
                            width: double.infinity,
                            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                            decoration: BoxDecoration(
                              color: theme.colorScheme.surfaceContainerHighest.withAlpha(140),
                              borderRadius: BorderRadius.circular(10),
                            ),
                            child: Text(
                              AcademicFonts.greekOptions.first.sampleText,
                              style: study.originalScriptStyle(
                                isHebrew: false,
                                fontSize: 17,
                                color: theme.colorScheme.onSurface,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),

                const Divider(),

                // ── 2b. Bloque: Notificación de Lectura Anual (v1.6.0) ──────────
                _buildReadingPlanNotificationSection(theme),

                const Divider(),

                // ── 2. Bloque: Mi Estudio Personal ──────────────────────────────
                _buildSectionHeader(theme, 'Mi Estudio Personal'),
                _buildStudyCounterTile(
                  theme: theme,
                  icon: Icons.bookmark_outline,
                  title: 'Marcadores guardados',
                  count: bookmarksCount,
                  onTap: () => _openStudy(context, initialIndex: 0),
                ),
                _buildStudyCounterTile(
                  theme: theme,
                  icon: Icons.palette_outlined,
                  title: 'Versículos resaltados',
                  count: highlightsCount,
                  onTap: () => _openStudy(context, initialIndex: 1),
                ),
                _buildStudyCounterTile(
                  theme: theme,
                  icon: Icons.edit_note,
                  title: 'Notas en versículos',
                  count: verseNotesCount,
                  onTap: () => _openStudy(
                    context,
                    initialIndex: 2,
                    notesFilter: StudyNotesFilter.verses,
                  ),
                ),
                _buildStudyCounterTile(
                  theme: theme,
                  icon: Icons.translate,
                  title: 'Notas en palabras Strong',
                  count: strongNotesCount,
                  onTap: () => _openStudy(
                    context,
                    initialIndex: 2,
                    notesFilter: StudyNotesFilter.strong,
                  ),
                ),
                _buildStudyCounterTile(
                  theme: theme,
                  icon: Icons.history,
                  title: 'Historial de visitas',
                  count: historyCount,
                  onTap: () => _openStudy(context, initialIndex: 3),
                ),

                const Divider(),

                // ── 3. Bloque: Acerca de la Aplicación ──────────────────────────
                _buildSectionHeader(theme, 'Acerca de la Aplicación'),
                ListTile(
                  leading: const Icon(Icons.info_outline),
                  title: const Text('Versión instalada'),
                  subtitle: Text('Berea Interlineal v$currentVersion • Edición Oficial'),
                ),
                ListTile(
                  leading: const Icon(Icons.play_circle_outline),
                  title: const Text('Ver animación de bienvenida'),
                  subtitle: const Text('Reproducir presentación de inicio y logo'),
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => SplashScreen(
                          themeMode: widget.themeMode,
                          onToggleTheme: widget.onToggleTheme,
                        ),
                      ),
                    );
                  },
                ),
                ListTile(
                  key: tourReplayGuideKey,
                  leading: const Icon(Icons.explore_outlined),
                  title: const Text('Ver guía de uso'),
                  subtitle: const Text(
                    'Iniciar recorrido interactivo animado de la versión',
                  ),
                  onTap: widget.onStartInteractiveGuide,
                ),

                // ── 4. Tarjeta de Novedades Limpia (Específica de la versión) ───
                _buildCleanVersionFeaturesCard(theme, currentVersion),

                const Divider(),

                // ── 5. Bloque: Centro de Actualizaciones Oficial ────────────────
                Column(
                  key: tourUpdaterKey,
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildSectionHeader(theme, 'Actualizaciones del Sistema'),
                    const _UpdaterCard(),
                  ],
                ),

                const Divider(),

                // ── 6. Bloque: Recursos y Licencias ─────────────────────────────
                _buildSectionHeader(theme, 'Recursos y Licencias'),
                const ListTile(
                  leading: Icon(Icons.source_outlined),
                  title: Text('Fuentes textuales y tipográficas'),
                  subtitle: Text(
                    'BHS (Hebreo), Tischendorf (Griego), Strong, STEPBible, Referencias TSK (OpenBible.info), Biblia del Oso 1569, RV1602, RV1909, VBL (CC BY-SA 4.0), Septuaginta LXX y KJV • Tipografías SIL OFL',
                  ),
                ),
                const ListTile(
                  leading: Icon(Icons.gavel_outlined),
                  title: Text('Licencias y créditos'),
                  subtitle: Text('Recursos de dominio público y licencias académicas abiertas'),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  /// Construye la tarjeta concisa de hitos propios de [rawVersion] (sin listas acumuladas).
  Widget _buildCleanVersionFeaturesCard(ThemeData theme, String rawVersion) {
    final cleanVer = TourStepsFactory.normalizeVersion(rawVersion);
    final items = _featuresForVersion(cleanVer);

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(
                    Icons.auto_awesome_rounded,
                    size: 18,
                    color: theme.colorScheme.primary,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      'Novedades en Versión ${cleanVer.isEmpty ? rawVersion : cleanVer}',
                      style: theme.textTheme.titleSmall?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: theme.colorScheme.onSurface,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              for (final item in items)
                _featureRow(
                  icon: item.icon,
                  title: item.title,
                  desc: item.desc,
                  theme: theme,
                ),
            ],
          ),
        ),
      ),
    );
  }

  List<_VersionFeatureItem> _featuresForVersion(String cleanVer) {
    switch (cleanVer) {
      case '1.3.0':
        return const [
          _VersionFeatureItem(
            icon: Icons.play_circle_outline,
            title: 'Presentación Oficial y Arranque Ágil',
            desc: 'Animación solemne de bienvenida con carga rápida de manuscritos offline.',
          ),
          _VersionFeatureItem(
            icon: Icons.menu_book_rounded,
            title: 'Lectura Bíblica Interlineal',
            desc: 'Texto en Hebreo, Griego y Español palabra por palabra con fonética y morfología.',
          ),
          _VersionFeatureItem(
            icon: Icons.search_rounded,
            title: 'Búsqueda Global y Léxicos Strong',
            desc: 'Consulta instantánea de citas bíblicas, palabras clave y raíces del AT y NT.',
          ),
          _VersionFeatureItem(
            icon: Icons.bookmarks_rounded,
            title: 'Mi Estudio y Modo Oscuro',
            desc: 'Marcadores, notas personales e historial con tema oscuro cómodo por defecto.',
          ),
          _VersionFeatureItem(
            icon: Icons.explore_rounded,
            title: 'Guía Interactiva de Uso',
            desc: 'Recorrido animado en el primer inicio y disponible bajo demanda en Ajustes.',
          ),
        ];

      case '1.3.1':
        return const [
          _VersionFeatureItem(
            icon: Icons.auto_stories_rounded,
            title: 'Entorno Visual Pergamino Alejandrino',
            desc:
                'Nuevo diseño cálido inspirado en los manuscritos antiguos de papiro y vitela. Reduce el cansancio visual y brinda una experiencia de lectura bíblica inmersiva tanto en Modo Claro como en Modo Oscuro.',
          ),
          _VersionFeatureItem(
            icon: Icons.movie_filter_rounded,
            title: 'Nueva Introducción y Lema de Berea',
            desc:
                'Pantalla de bienvenida solemne con fondo de cuero antiguo, iluminación celestial, barra de progreso en oro ámbar y el lema bíblico oficial: «...escudriñando cada día las Escrituras» (Hechos 17:11).',
          ),
          _VersionFeatureItem(
            icon: Icons.storage_rounded,
            title: 'Persistencia permanente en SQLite',
            desc:
                'Marcadores, notas e historial ahora se resguardan de forma atómica en logos_user_data.db, garantizando que nunca se borren al cerrar o reiniciar la app.',
          ),
          _VersionFeatureItem(
            icon: Icons.system_update_rounded,
            title: 'Actualizador In-App OTA Multi-Procesador',
            desc:
                'Detección automática de procesador (arm64, armv7, x86_64, universal) y descarga directa con barra de progreso desde GitHub Releases.',
          ),
          _VersionFeatureItem(
            icon: Icons.link_rounded,
            title: 'Hipervínculos en códigos Strong derivados',
            desc:
                'Toca las referencias derivadas entre paréntesis dentro de las definiciones para abrir ese Strong directamente sin perder el contexto.',
          ),
          _VersionFeatureItem(
            icon: Icons.format_list_bulleted_rounded,
            title: 'Dónde aparece desplegable',
            desc:
                'Acordeón por libro con todas las apariciones de cada palabra y resaltado de marcador que conserva el color de fuente original.',
          ),
        ];

      case '1.3.2':
        return const [
          _VersionFeatureItem(
            icon: Icons.verified_rounded,
            title: 'Identidad Oficial Berea Interlineal',
            desc: 'Nuevo logotipo inspirado en Hechos 17:11 con Biblia iluminada y lupa exegética.',
          ),
          _VersionFeatureItem(
            icon: Icons.menu_book_rounded,
            title: 'Lectura por Capítulo Completo y Swipe',
            desc: 'Scroll continuo con expansión interlineal al toque y gestos laterales entre capítulos.',
          ),
          _VersionFeatureItem(
            icon: Icons.text_fields_rounded,
            title: 'Tipografías Académicas SIL OFL',
            desc: 'Fuentes Ezra SIL, Frank Ruhl Libre, Cardo y Gentium Plus con selector «TT».',
          ),
          _VersionFeatureItem(
            icon: Icons.palette_rounded,
            title: '5 Resaltadores Teológicos',
            desc: 'Clasifica versículos o frases en Promesas, Mandamientos, Atributos, Advertencias y Profecía.',
          ),
          _VersionFeatureItem(
            icon: Icons.notifications_active_outlined,
            title: 'Notificaciones Nativas y Contraste AAA',
            desc: 'Avisos de actualización en la bandeja de Android con legibilidad óptima claro/oscuro.',
          ),
          _VersionFeatureItem(
            icon: Icons.explore_rounded,
            title: 'Guía de Uso Interactiva Contextual',
            desc: 'Recorrido animado automático tras actualizar, repetible siempre en «Ver guía de uso».',
          ),
        ];

      case '1.3.5':
        return const [
          _VersionFeatureItem(
            icon: Icons.account_tree_outlined,
            title: '100% de Derivaciones y Etimologías',
            desc: 'Poblado íntegro en las 8.674 palabras hebreas y 5.523 griegas, identificando raíces semíticas y helénicas.',
          ),
          _VersionFeatureItem(
            icon: Icons.menu_book_rounded,
            title: 'Léxico Académico Extendido STEPBible',
            desc: 'Definiciones contextuales de Tyndale House (Cambridge) integradas al español.',
          ),
          _VersionFeatureItem(
            icon: Icons.verified_outlined,
            title: 'Cero Guiones y Distintivo de Raíz Primaria',
            desc: 'Supresión total de guiones vacíos y distintivo formal para términos que no provienen de otra palabra.',
          ),
          _VersionFeatureItem(
            icon: Icons.link_rounded,
            title: 'Hipervínculos Táctiles en Derivaciones',
            desc: 'Acceso directo a códigos Strong referenciados dentro de las etimologías.',
          ),
          _VersionFeatureItem(
            icon: Icons.light_mode_rounded,
            title: 'Alternador Rápido Sol / Luna (☀️/🌙)',
            desc: 'Cambio instantáneo de modo claro u oscuro en la barra superior sin entrar a Ajustes.',
          ),
        ];

      case '1.3.7':
        return const [
          _VersionFeatureItem(
            icon: Icons.balance_rounded,
            title: 'Similitudes y Contrastes Teológicos',
            desc: 'Análisis doctrinal de palabras afines en hebreo y griego mediante pastillas táctiles doradas.',
          ),
          _VersionFeatureItem(
            icon: Icons.park_outlined,
            title: 'Familia de Palabras Derivadas (Árbol Léxico)',
            desc: 'Visualización y navegación entre todos los términos bíblicos nacidos de la misma raíz.',
          ),
          _VersionFeatureItem(
            icon: Icons.account_tree_outlined,
            title: '100% de Derivaciones y Léxico STEPBible',
            desc: 'Cobertura lexicográfica completa sin guiones vacíos y con enlaces táctiles.',
          ),
          _VersionFeatureItem(
            icon: Icons.table_chart_rounded,
            title: 'Tabla Relacional SQLite strong_relations',
            desc: 'Estructura relacional de alta velocidad para conexiones semánticas y etimológicas.',
          ),
          _VersionFeatureItem(
            icon: Icons.light_mode_rounded,
            title: 'Alternador Rápido Sol / Luna (☀️/🌙)',
            desc: 'Cambio instantáneo de modo claro u oscuro en la barra superior sin entrar a Ajustes.',
          ),
        ];

      case '1.4.0':
        return const [
          _VersionFeatureItem(
            icon: Icons.menu_rounded,
            title: 'Navegación Híbrida y Menú Persiana Lateral',
            desc: 'Barra inferior rápida de 3 botones esenciales y menú persiana deslizable con herramientas avanzadas.',
          ),
          _VersionFeatureItem(
            icon: Icons.history_edu_rounded,
            title: 'Resumen Bíblico Canónico Enriquecido (66 Libros)',
            desc: 'Fichas ampliadas con autor, fecha, destinatarios, estructura panorámica, contexto histórico, temas doctrinales, enfoque cristocéntrico y aplicación práctica.',
          ),
          _VersionFeatureItem(
            icon: Icons.person_search_rounded,
            title: 'Biografías Enriquecidas de 35 Escritores Sagrados',
            desc: 'Etimología del nombre, trasfondo histórico, llamamiento, hitos clave, legado mesiánico y códigos Strong enlazados.',
          ),
          _VersionFeatureItem(
            icon: Icons.balance_rounded,
            title: 'Módulo Exegético Desplegable (STEPBible, Similitudes y Familias)',
            desc: 'Similitudes teológicas, árboles de palabras derivadas con buscador interno y accesos STEPBible organizados en tarjetas desplegables.',
          ),
          _VersionFeatureItem(
            icon: Icons.palette_rounded,
            title: 'Filtros Teológicos Rápidos en Mi Estudio',
            desc: 'Acceso directo desde la persiana para filtrar versículos en Promesas, Mandamientos, Atributos, Advertencias y Profecía.',
          ),
          _VersionFeatureItem(
            icon: Icons.light_mode_rounded,
            title: 'Alternador Rápido de Tema (Sol / Luna ☀️/🌙)',
            desc: 'Cambia al instante entre modo claro y oscuro con un toque en la barra superior o en la persiana, sin entrar a Ajustes.',
          ),
          _VersionFeatureItem(
            icon: Icons.explore_rounded,
            title: 'Guía de Uso Integral de 9 Pasos',
            desc: 'Recorrido interactivo coordinado que repasa las funciones consolidadas y presenta las novedades de la versión 1.4.0.',
          ),
        ];

      case '1.5.0':
        return const [
          _VersionFeatureItem(
            icon: Icons.link_rounded,
            title: 'Referencias Cruzadas TSK (~344.000 Vínculos Offline)',
            desc: 'Integración completa del Treasury of Scripture Knowledge ordenada por relevancia con filtros AT, NT, AT ↔ NT y Más relevantes.',
          ),
          _VersionFeatureItem(
            icon: Icons.auto_stories_rounded,
            title: 'Lectura Rápida en Rangos y Navegación Encadenada',
            desc: 'QuickVerseModalSheet ahora lee rangos completos (ej. Isaías 53:4-6) y permite explorar referencias encadenadas con historial y retorno instantáneo.',
          ),
          _VersionFeatureItem(
            icon: Icons.view_column_rounded,
            title: 'Vista Paralela de Capítulo Completo (9 Capas Offline)',
            desc: 'Contrasta RV1960, Literal Interlineal, Original Hebreo/Griego, Biblia del Oso (1569), RV1602 (del Cántaro), RV1909, VBL, Septuaginta LXX (AT) y KJV.',
          ),
          _VersionFeatureItem(
            icon: Icons.splitscreen_rounded,
            title: 'Diseño Responsivo: Apilado Móvil y Split-Screen Horizontal',
            desc: 'En vertical muestra tarjetas sincronizadas en Pergamino; en tablet u horizontal cambia automáticamente a 2 columnas alineadas por versículo.',
          ),
          _VersionFeatureItem(
            icon: Icons.balance_rounded,
            title: 'Comparador Rápido Multi-Versión por Versículo',
            desc: 'Compara todas tus traducciones activas en una sola hoja modal con selección personalizable y copiado limpio al portapapeles.',
          ),
          _VersionFeatureItem(
            icon: Icons.explore_rounded,
            title: 'Guía de Uso Interactiva v1.5.0',
            desc: 'Recorrido renovado destacando Vista Paralela y Referencias Cruzadas TSK junto con todo el ecosistema exegético de Berea.',
          ),
        ];

      case '1.6.0':
      default:
        return const [
          _VersionFeatureItem(
            icon: Icons.calendar_month_rounded,
            title: 'Plan de Lectura Anual (365 Días = 1.189 Capítulos)',
            desc: 'Dos modalidades completas offline: Plan Canónico Continuo (Gn → Ap) y Plan Equilibrado (AT + NT + Salmos), con reajuste sin culpa «Ponerme al día» y Día de Gracia en año bisiesto.',
          ),
          _VersionFeatureItem(
            icon: Icons.notifications_active_rounded,
            title: 'Notificaciones Diarias en Pantalla Bloqueada',
            desc: 'Recordatorio diario 100% offline visible en bandeja y pantalla bloqueada con tus capítulos de hoy, hora editable, recordatorio nocturno opcional y acceso directo en 1 toque.',
          ),
          _VersionFeatureItem(
            icon: Icons.psychology_alt_rounded,
            title: 'Módulo «¿Qué entendiste?» y Diario Anual SQLite',
            desc: 'Comprobación rápida de comprensión con citas clickeables al interlineal + preguntas guiadas de reflexión personal guardadas permanentemente en tu Diario del Año.',
          ),
          _VersionFeatureItem(
            icon: Icons.verified_rounded,
            title: 'Base Completa Preservada (v1.5.0 + v1.6.0)',
            desc: 'Conserva intactos tus marcadores, notas, resaltados, 344.742 referencias TSK, 9 capas paralelas, Diccionario Strong y 66 resúmenes.',
          ),
        ];
    }
  }

  Widget _buildReadingPlanNotificationSection(ThemeData theme) {
    return ListenableBuilder(
      listenable: ReadingPlanService.instance,
      builder: (context, _) {
        final rp = ReadingPlanService.instance;
        final morningLabel =
            ReadingPlanService.formatTime12h(rp.notifHour, rp.notifMinute);
        final eveningLabel =
            ReadingPlanService.formatTime12h(rp.eveningHour, rp.eveningMinute);

        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _buildSectionHeader(theme, 'Notificación de Lectura Anual'),
            SwitchListTile(
              title: const Text('Recordatorio diario en pantalla bloqueada'),
              subtitle: Text(
                rp.notifEnabled
                    ? 'Activo a las $morningLabel • Visible en bandeja y pantalla bloqueada'
                    : 'Desactivado • Actívalo para recibir tu lectura de hoy',
              ),
              secondary: const Icon(Icons.notifications_active_outlined),
              value: rp.notifEnabled,
              onChanged: (val) => rp.updateNotificationSettings(enabled: val),
            ),
            ListTile(
              enabled: rp.notifEnabled,
              leading: const Icon(Icons.schedule_rounded),
              title: const Text('Hora del recordatorio principal'),
              subtitle: Text('$morningLabel (toca para cambiar)'),
              trailing: const Icon(Icons.chevron_right_rounded),
              onTap: rp.notifEnabled
                  ? () async {
                      final picked = await showTimePicker(
                        context: context,
                        initialTime: TimeOfDay(
                          hour: rp.notifHour,
                          minute: rp.notifMinute,
                        ),
                      );
                      if (picked != null) {
                        await rp.updateNotificationSettings(
                          enabled: true,
                          hour: picked.hour,
                          minute: picked.minute,
                        );
                      }
                    }
                  : null,
            ),
            SwitchListTile(
              title: const Text('Recordatorio nocturno (solo si faltó leer hoy)'),
              subtitle: Text(
                rp.eveningReminderEnabled
                    ? 'Activo a las $eveningLabel • Se omite si ya completaste hoy'
                    : 'Opcional ($eveningLabel editable)',
              ),
              secondary: const Icon(Icons.nightlight_outlined),
              value: rp.eveningReminderEnabled,
              onChanged: rp.notifEnabled
                  ? (val) => rp.updateNotificationSettings(eveningEnabled: val)
                  : null,
            ),
            if (rp.notifEnabled && rp.eveningReminderEnabled)
              ListTile(
                leading: const Icon(Icons.access_time_rounded),
                title: const Text('Hora del recordatorio nocturno'),
                subtitle: Text('$eveningLabel (toca para cambiar)'),
                trailing: const Icon(Icons.chevron_right_rounded),
                onTap: () async {
                  final picked = await showTimePicker(
                    context: context,
                    initialTime: TimeOfDay(
                      hour: rp.eveningHour,
                      minute: rp.eveningMinute,
                    ),
                  );
                  if (picked != null) {
                    await rp.updateNotificationSettings(
                      eveningEnabled: true,
                      eveningHour: picked.hour,
                      eveningMinute: picked.minute,
                    );
                  }
                },
              ),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 8),
              child: OutlinedButton.icon(
                icon: const Icon(Icons.notifications_none_rounded),
                label: const Text('Enviar notificación de verificación ahora'),
                onPressed: () async {
                  final ok = await rp.showTestNotificationNow();
                  if (!context.mounted) return;
                  AppSnackBar.show(
                    context,
                    icon: ok
                        ? Icons.check_circle_rounded
                        : Icons.warning_amber_rounded,
                    tone: ok ? AppSnackBarTone.success : AppSnackBarTone.warning,
                    message: ok
                        ? 'Notificación diaria enviada. Verifica la bandeja o la pantalla bloqueada.'
                        : 'Habilita el permiso de notificaciones del sistema para recibir el aviso.',
                  );
                },
              ),
            ),
          ],
        );
      },
    );
  }

  Widget _buildStudyCounterTile({
    required ThemeData theme,
    required IconData icon,
    required String title,
    required int count,
    required VoidCallback onTap,
  }) {
    return ListTile(
      leading: Icon(icon),
      title: Text(title),
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            '$count',
            style: theme.textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.bold,
              color: theme.colorScheme.primary,
            ),
          ),
          const SizedBox(width: 4),
          Icon(
            Icons.chevron_right,
            size: 20,
            color: theme.colorScheme.outline,
          ),
        ],
      ),
      onTap: onTap,
    );
  }

  Widget _featureRow({
    required IconData icon,
    required String title,
    required String desc,
    required ThemeData theme,
  }) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 16, color: theme.colorScheme.primary),
          const SizedBox(width: 8),
          Expanded(
            child: Text.rich(
              TextSpan(
                style: TextStyle(
                  fontSize: 13,
                  height: 1.35,
                  color: theme.colorScheme.onSurface,
                ),
                children: [
                  TextSpan(
                    text: '$title: ',
                    style: TextStyle(
                      fontWeight: FontWeight.bold,
                      color: theme.colorScheme.onSurface,
                    ),
                  ),
                  TextSpan(
                    text: desc,
                    style: TextStyle(
                      color: theme.colorScheme.onSurface.withAlpha(220),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _VersionFeatureItem {
  final IconData icon;
  final String title;
  final String desc;

  const _VersionFeatureItem({
    required this.icon,
    required this.title,
    required this.desc,
  });
}

/// Tarjeta limpia de producción para el sistema de actualizaciones OTA (sin simuladores)
class _UpdaterCard extends StatefulWidget {
  const _UpdaterCard();

  @override
  State<_UpdaterCard> createState() => _UpdaterCardState();
}

class _UpdaterCardState extends State<_UpdaterCard> {
  bool _isChecking = false;
  DeviceArchitecture? _arch;
  DateTime? _lastCheckedAt;

  @override
  void initState() {
    super.initState();
    UpdateService.instance.getDeviceArchitecture().then((arch) {
      if (mounted) setState(() => _arch = arch);
    });
  }

  String _formatCheckTime(DateTime dt) {
    final hh = dt.hour.toString().padLeft(2, '0');
    final mm = dt.minute.toString().padLeft(2, '0');
    final dd = dt.day.toString().padLeft(2, '0');
    final mo = dt.month.toString().padLeft(2, '0');
    return '$dd/$mo/${dt.year} $hh:$mm';
  }

  Future<void> _checkUpdates() async {
    if (_isChecking) return;
    setState(() => _isChecking = true);

    try {
      final res = await UpdateService.instance.checkForUpdates(isManual: true);

      if (!mounted) return;
      setState(() => _lastCheckedAt = DateTime.now());

      if (res.hasUpdate && res.releaseInfo != null) {
        await UpdateService.instance.showSystemUpdateNotification(
          res.releaseInfo!,
          force: true,
        );
        if (!mounted) return;
        showUpdateDialog(context, res.releaseInfo!);
      } else if (res.isIncompatible) {
        AppSnackBar.show(
          context,
          icon: Icons.phonelink_erase_rounded,
          tone: AppSnackBarTone.warning,
          message: res.message,
          duration: const Duration(seconds: 6),
        );
      } else if (res.status == UpdateStatus.upToDate) {
        AppSnackBar.show(
          context,
          icon: Icons.check_circle_rounded,
          tone: AppSnackBarTone.success,
          message: res.message,
          duration: const Duration(seconds: 4),
        );
      } else if (res.status == UpdateStatus.noReleases) {
        AppSnackBar.show(
          context,
          icon: Icons.info_outline_rounded,
          tone: AppSnackBarTone.info,
          message: res.message,
          duration: const Duration(seconds: 4),
        );
      } else {
        AppSnackBar.show(
          context,
          icon: Icons.warning_amber_rounded,
          tone: AppSnackBarTone.warning,
          message: res.message,
          duration: const Duration(seconds: 4),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isChecking = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final currentVer = UpdateService.instance.currentVersion;

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
      child: Card(
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: BorderSide(
            color: theme.colorScheme.outlineVariant.withAlpha(140),
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: theme.colorScheme.primaryContainer.withAlpha(160),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(
                      Icons.cloud_sync_rounded,
                      color: theme.colorScheme.primary,
                      size: 24,
                    ),
                  ),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Buscar actualizaciones',
                          style: theme.textTheme.titleMedium?.copyWith(
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 3),
                        Text(
                          'Versión actual: v$currentVer',
                          style: theme.textTheme.bodySmall?.copyWith(
                            color: theme.colorScheme.onSurfaceVariant,
                          ),
                        ),
                        const SizedBox(height: 5),
                        Row(
                          children: [
                            Icon(
                              Icons.memory_rounded,
                              size: 14,
                              color: theme.colorScheme.primary,
                            ),
                            const SizedBox(width: 5),
                            Expanded(
                              child: Text(
                                _arch != null
                                    ? 'CPU: ${_arch!.readableName}'
                                    : 'Detectando arquitectura...',
                                style: TextStyle(
                                  fontSize: 11.5,
                                  fontWeight: FontWeight.w600,
                                  color: theme.colorScheme.primary,
                                ),
                              ),
                            ),
                          ],
                        ),
                        if (_lastCheckedAt != null) ...[
                          const SizedBox(height: 3),
                          Text(
                            'Última verificación: ${_formatCheckTime(_lastCheckedAt!)}',
                            style: theme.textTheme.bodySmall?.copyWith(
                              fontSize: 11,
                              color: theme.colorScheme.outline,
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 14),
              SizedBox(
                width: double.infinity,
                child: FilledButton.tonalIcon(
                  onPressed: _isChecking ? null : _checkUpdates,
                  icon: _isChecking
                      ? const SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(strokeWidth: 2.2),
                        )
                      : const Icon(Icons.system_update_rounded, size: 19),
                  label: Text(
                    _isChecking ? 'Comprobando actualizaciones...' : 'Comprobar actualizaciones',
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
