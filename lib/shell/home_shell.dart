import 'dart:async';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import '../core/theme.dart';
import '../core/tour/interactive_tour_overlay.dart';
import '../core/tour/tour_steps_factory.dart';
import '../core/update/update_dialog.dart';
import '../core/update/update_model.dart';
import '../core/update/update_service.dart';
import '../core/update/whats_new_dialog.dart';
import '../data/reading_plan_models.dart';
import '../data/reading_plan_service.dart';
import '../data/study_service.dart';
import '../features/bible/bible_screen.dart';
import '../features/dictionary/dictionary_screen.dart';
import '../features/reading_plan/annual_reading_plan_screen.dart';
import '../features/search/global_search_screen.dart';
import '../features/authors/biblical_authors_screen.dart';
import '../features/settings/settings_screen.dart';
import '../features/study/study_screen.dart';
import '../features/summaries/book_summaries_screen.dart';
import 'widgets/berea_drawer.dart';

class HomeShell extends StatefulWidget {
  final ThemeMode themeMode;
  final VoidCallback onToggleTheme;
  const HomeShell({super.key, required this.themeMode, required this.onToggleTheme});

  @override
  State<HomeShell> createState() => HomeShellState();
}

class HomeShellState extends State<HomeShell> with WidgetsBindingObserver {
  int _index = 0;

  final GlobalKey<ScaffoldState> _scaffoldKey = GlobalKey<ScaffoldState>();
  final GlobalKey<BibleScreenState> _bibleKey = GlobalKey<BibleScreenState>();
  final GlobalKey<StudyScreenState> _studyKey = GlobalKey<StudyScreenState>();
  final GlobalKey<SettingsScreenState> _settingsKey = GlobalKey<SettingsScreenState>();
  final GlobalKey _dictionaryControlsKey = GlobalKey(debugLabel: 'tourDictionaryControls');
  final GlobalKey _studyTabsKey = GlobalKey(debugLabel: 'tourStudyTabs');
  final GlobalKey _searchBarKey = GlobalKey(debugLabel: 'tourSearchBar');

  // Claves de la guía interactiva v1.4.0
  final GlobalKey _tourDrawerButtonKey = GlobalKey(debugLabel: 'tourDrawerButton');
  final GlobalKey _tourBottomNavDictionaryKey = GlobalKey(debugLabel: 'tourBottomNavDictionary');
  final GlobalKey _tourBottomNavStudyKey = GlobalKey(debugLabel: 'tourBottomNavStudy');
  final GlobalKey _tourBookSummaryButtonKey = GlobalKey(debugLabel: 'tourBookSummaryButton');
  final GlobalKey _tourDrawerTheologicalKey = GlobalKey(debugLabel: 'tourDrawerTheological');
  final GlobalKey _tourThemeToggleKey = GlobalKey(debugLabel: 'tourThemeToggle');
  final GlobalKey _tourChapterModeKey = GlobalKey(debugLabel: 'tourChapterMode');
  final GlobalKey _tourTypographyKey = GlobalKey(debugLabel: 'tourTypography');
  final GlobalKey _tourTheologicalPaletteKey = GlobalKey(debugLabel: 'tourTheologicalPalette');
  final GlobalKey _tourDictionaryFirstItemKey = GlobalKey(debugLabel: 'tourDictionaryFirstItem');
  final GlobalKey _tourSimilaritiesKey = GlobalKey(debugLabel: 'tourSimilarities');
  final GlobalKey _tourDerivedFamilyKey = GlobalKey(debugLabel: 'tourDerivedFamily');
  final GlobalKey _tourParallelButtonKey = GlobalKey(debugLabel: 'tourParallelButton');
  final GlobalKey _tourCrossRefChipKey = GlobalKey(debugLabel: 'tourCrossRefChip');
  final GlobalKey _tourDrawerReadingPlanKey = GlobalKey(debugLabel: 'tourDrawerReadingPlan');
  final GlobalKey _tourDrawerEncyclopediaKey = GlobalKey(debugLabel: 'tourDrawerEncyclopedia');
  final GlobalKey _tourDrawerSearchKey = GlobalKey(debugLabel: 'tourDrawerSearch');
  final GlobalKey _tourDrawerSettingsKey = GlobalKey(debugLabel: 'tourDrawerSettings');
  final GlobalKey _tourDrawerGuideKey = GlobalKey(debugLabel: 'tourDrawerGuide');
  final GlobalKey _tourStudyReflectionsKey = GlobalKey(debugLabel: 'tourStudyReflections');

  Timer? _updateTimer;
  Timer? _periodicUpdateTimer;
  Timer? _autoTourTimer;
  Timer? _preloadWatchTimer;
  StreamSubscription<AppReleaseInfo>? _notificationTapSub;
  StreamSubscription<Map<String, dynamic>>? _readingPlanNotifSub;
  String? _lastInAppPromptTag;
  String? _watchingPreloadVersion;

  bool _showInteractiveTour = false;
  String _tourVersionLabel = UpdateService.fallbackVersion;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _setupUpdateNotificationsAndTour();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _updateTimer?.cancel();
    _periodicUpdateTimer?.cancel();
    _autoTourTimer?.cancel();
    _preloadWatchTimer?.cancel();
    _notificationTapSub?.cancel();
    _readingPlanNotifSub?.cancel();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      // 1. Verificar de inmediato si llegó un push FCM obligatorio mientras la app estaba en segundo plano
      _enforcePendingMandatoryIfAny();

      // 2. Al volver a la app o reconectar pantalla/red, verificar si venció la ventana de enfriamiento (5 min)
      if (UpdateService.instance.canCheckSilently(minCooldown: const Duration(minutes: 5))) {
        _checkUpdateSilently();
      }
    }
  }

  Future<void> _enforcePendingMandatoryIfAny() async {
    if (!kIsWeb && Platform.environment.containsKey('FLUTTER_TEST')) return;
    try {
      final pendingMandatory = await UpdateService.instance.getPendingMandatoryRelease();
      if (!mounted || pendingMandatory == null) return;
      final preloaded = await UpdateService.instance.getPreloadedApkForVersion(pendingMandatory.version);
      if (!mounted) return;
      if (preloaded != null) {
        if (_showInteractiveTour) {
          setState(() => _showInteractiveTour = false);
        }
        showUpdateDialog(context, pendingMandatory, forceMandatory: true);
        return;
      }
      final onWifi = await UpdateService.instance.isOnUnmeteredWifi();
      if (!mounted) return;
      if (onWifi) {
        await UpdateService.instance.triggerWifiPreloadIfAvailable();
        if (!mounted) return;
        _watchBackgroundPreloadAndNotify(pendingMandatory, isMandatory: true);
      } else {
        if (_showInteractiveTour) {
          setState(() => _showInteractiveTour = false);
        }
        showUpdateDialog(context, pendingMandatory, forceMandatory: true);
      }
    } catch (_) {}
  }

  /// Permite iniciar o repetir manualmente la guía visual interactiva en cualquier momento
  Future<void> startInteractiveTour() async {
    final ver = await UpdateService.instance.getAppVersion();
    await StudyService.instance.markVersionTourSeen(ver);
    if (!mounted) return;
    setState(() {
      _tourVersionLabel = ver;
      _showInteractiveTour = true;
    });
  }

  void _setupUpdateNotificationsAndTour() {
    // Evitar canales o temporizadores asíncronos pendientes durante pruebas unitarias/widget
    if (!kIsWeb && Platform.environment.containsKey('FLUTTER_TEST')) {
      return;
    }

    UpdateService.instance.initializeNotificationBridge();
    UpdateService.instance.ensureFcmSubscribed();
    UpdateService.instance.ensurePeriodicReminderScheduled();

    ReadingPlanService.instance.initializeNativeBridge();
    _readingPlanNotifSub =
        ReadingPlanService.instance.onNotificationTappedStream.listen((payload) {
      if (!mounted) return;
      if (_showInteractiveTour) {
        setState(() => _showInteractiveTour = false);
      }
      final dayNum = (payload['dayNumber'] as num?)?.toInt();
      _openReadingPlan(focusDayNumber: (dayNum != null && dayNum > 0) ? dayNum : null);
    });

    _notificationTapSub = UpdateService.instance.onNotificationTapStream.listen((release) {
      if (!mounted) return;
      if (_showInteractiveTour) {
        setState(() => _showInteractiveTour = false);
      }
      final isMandatory = !release.isDemo &&
          release.isMandatoryForVersion(
            UpdateService.instance.currentVersion,
            UpdateService.isRemoteVersionNewer,
          );
      showUpdateDialog(
        context,
        release,
        isDemo: release.isDemo,
        forceMandatory: isMandatory,
      );
    });

    WidgetsBinding.instance.addPostFrameCallback((_) async {
      if (!mounted) return;
      // 1. Verificar si la app fue abierta pulsando la notificación en el Centro de Notificaciones Android / FCM
      final pendingRelease = await UpdateService.instance.consumePendingNotificationRelease();
      if (!mounted) return;
      if (pendingRelease != null) {
        final isMandatory = !pendingRelease.isDemo &&
            pendingRelease.isMandatoryForVersion(
              UpdateService.instance.currentVersion,
              UpdateService.isRemoteVersionNewer,
            );
        showUpdateDialog(
          context,
          pendingRelease,
          isDemo: pendingRelease.isDemo,
          forceMandatory: isMandatory,
        );
        return;
      }

      // 1b. Verificar si la app fue abierta desde la notificación diaria del Plan de Lectura Anual (pantalla bloqueada/bandeja)
      final pendingReadingLink =
          await ReadingPlanService.instance.consumePendingDeepLink();
      if (!mounted) return;
      if (pendingReadingLink != null) {
        final dayNum = (pendingReadingLink['dayNumber'] as num?)?.toInt();
        _openReadingPlan(
          focusDayNumber: (dayNum != null && dayNum > 0) ? dayNum : null,
        );
        return;
      }

      // 2. Verificar si existe una actualización obligatoria pendiente (push FCM en segundo plano o caché previa)
      final pendingMandatory = await UpdateService.instance.getPendingMandatoryRelease();
      if (!mounted) return;
      if (pendingMandatory != null) {
        final preloaded = await UpdateService.instance.getPreloadedApkForVersion(pendingMandatory.version);
        if (!mounted) return;
        if (preloaded != null) {
          showUpdateDialog(context, pendingMandatory, forceMandatory: true);
          return;
        }
        final onWifi = await UpdateService.instance.isOnUnmeteredWifi();
        if (!mounted) return;
        if (onWifi) {
          await UpdateService.instance.triggerWifiPreloadIfAvailable();
          if (!mounted) return;
          _watchBackgroundPreloadAndNotify(pendingMandatory, isMandatory: true);
        } else {
          showUpdateDialog(context, pendingMandatory, forceMandatory: true);
          return;
        }
      }

      // 3. Solicitar permiso de notificaciones en Android 13+ de forma amigable
      await UpdateService.instance.requestNotificationPermissionIfNeeded();
      if (!mounted) return;

      // 3b. Si el usuario acaba de actualizar desde una versión anterior, mostrar «🎉 Novedades»
      final whatsNew = await UpdateService.instance.checkAndConsumeWhatsNewAfterUpgrade();
      if (!mounted) return;
      if (whatsNew != null) {
        await showWhatsNewDialog(
          context,
          version: whatsNew['version'] ?? '',
          tagName: whatsNew['tagName'] ?? '',
          title: whatsNew['title'] ?? '',
          releaseNotes: whatsNew['releaseNotes'] ?? '',
        );
        if (!mounted) return;
      }

      // 4. Mostrar la guía visual interactiva UNA SOLA VEZ tras cada instalación o actualización
      final appVer = await UpdateService.instance.getAppVersion();
      if (!mounted) return;
      if (StudyService.instance.shouldShowVersionTour(appVer)) {
        _autoTourTimer = Timer(const Duration(milliseconds: 650), () async {
          if (!mounted) return;
          await StudyService.instance.markVersionTourSeen(appVer);
          if (!mounted) return;
          setState(() {
            _tourVersionLabel = appVer;
            _showInteractiveTour = true;
          });
        });
      }
    });

    // 1. Espera de cortesía de 15 segundos: arranque suave sin competir por I/O, BD ni CPU
    _updateTimer = Timer(const Duration(seconds: 15), () {
      if (mounted && !_showInteractiveTour) {
        _checkUpdateSilently();
      }
      // 2. Revisión periódica prudente cada 15 minutos mientras la app esté en uso prolongado
      _periodicUpdateTimer = Timer.periodic(const Duration(minutes: 15), (_) {
        if (mounted && !_showInteractiveTour) {
          _checkUpdateSilently();
        }
      });
    });
  }

  Future<void> _checkUpdateSilently() async {
    try {
      final res = await UpdateService.instance.checkForUpdates();
      if (!mounted) return;
      if (res.hasUpdate && res.releaseInfo != null) {
        final release = res.releaseInfo!;
        final isMandatory = release.isMandatoryForVersion(
          UpdateService.instance.currentVersion,
          UpdateService.isRemoteVersionNewer,
        );

        // 1. Verificar si la actualización ya está descargada y verificada (SHA-256) en caché
        final preloaded = await UpdateService.instance.getPreloadedApkForVersion(release.version);
        if (!mounted) return;

        if (preloaded != null) {
          // Ya está lista: publicar notificación de "lista para instalar" y abrir directo para instalar en 1 toque
          await UpdateService.instance.showSystemUpdateNotification(release);
          if (!mounted) return;
          if (isMandatory) {
            if (_showInteractiveTour) {
              setState(() => _showInteractiveTour = false);
            }
            showUpdateDialog(context, release, forceMandatory: true);
            return;
          }
          if (_lastInAppPromptTag != release.tagName) {
            _lastInAppPromptTag = release.tagName;
            AppSnackBar.show(
              context,
              icon: Icons.bolt_rounded,
              tone: AppSnackBarTone.success,
              message: 'Berea Interlineal ${release.tagName} lista para instalar',
              actionLabel: 'INSTALAR',
              duration: const Duration(seconds: 10),
              onAction: () {
                showUpdateDialog(context, release);
              },
            );
          }
          return;
        }

        // 2. Si la app está abierta y hay Wi-Fi, NO interrumpimos con "descargar ahora":
        //    solo mostramos un aviso discreto de que se está descargando en segundo plano
        //    y al finalizar mostramos la notificación y el modal listo para instalar en 1 toque.
        final onWifi = await UpdateService.instance.isOnUnmeteredWifi();
        if (!mounted) return;
        if (onWifi) {
          await UpdateService.instance.triggerWifiPreloadIfAvailable();
          if (!mounted) return;
          _watchBackgroundPreloadAndNotify(release, isMandatory: isMandatory);
          return;
        }

        // 3. Fallback en datos móviles (sin Wi-Fi): avisar al usuario para que decida si descargar
        await UpdateService.instance.showSystemUpdateNotification(release);
        if (!mounted) return;

        if (isMandatory) {
          if (_showInteractiveTour) {
            setState(() => _showInteractiveTour = false);
          }
          showUpdateDialog(context, release, forceMandatory: true);
          return;
        }

        if (_lastInAppPromptTag != release.tagName) {
          _lastInAppPromptTag = release.tagName;
          AppSnackBar.show(
            context,
            icon: Icons.system_update_rounded,
            tone: AppSnackBarTone.update,
            message: 'Nueva versión ${release.tagName} disponible',
            actionLabel: 'VER NOVEDADES',
            duration: const Duration(seconds: 10),
            onAction: () {
              showUpdateDialog(context, release);
            },
          );
        }
      }
    } catch (_) {}
  }

  void _watchBackgroundPreloadAndNotify(
    AppReleaseInfo release, {
    required bool isMandatory,
  }) {
    if (_watchingPreloadVersion == release.version) return;
    _watchingPreloadVersion = release.version;
    _preloadWatchTimer?.cancel();

    AppSnackBar.show(
      context,
      icon: Icons.downloading_rounded,
      tone: AppSnackBarTone.info,
      message: 'Descargando actualización ${release.tagName} en segundo plano...',
      duration: const Duration(seconds: 6),
    );

    int ticks = 0;
    _preloadWatchTimer = Timer.periodic(const Duration(seconds: 2), (timer) async {
      ticks++;
      if (!mounted) {
        timer.cancel();
        return;
      }
      final preloaded = await UpdateService.instance.getPreloadedApkForVersion(release.version);
      if (!mounted) {
        timer.cancel();
        return;
      }
      if (preloaded != null) {
        timer.cancel();
        _watchingPreloadVersion = null;
        if (isMandatory) {
          if (_showInteractiveTour) {
            setState(() => _showInteractiveTour = false);
          }
          showUpdateDialog(context, release, forceMandatory: true);
        } else {
          AppSnackBar.show(
            context,
            icon: Icons.bolt_rounded,
            tone: AppSnackBarTone.success,
            message: 'Actualización ${release.tagName} descargada y lista para instalar',
            actionLabel: 'INSTALAR',
            duration: const Duration(seconds: 12),
            onAction: () {
              showUpdateDialog(context, release);
            },
          );
        }
        return;
      }
      // Si después de 3 minutos no pudo completar en Wi-Fi, caer al modal manual si es obligatoria
      if (ticks >= 90) {
        timer.cancel();
        _watchingPreloadVersion = null;
        if (isMandatory) {
          showUpdateDialog(context, release, forceMandatory: true);
        }
      }
    });
  }

  void _navigateToVerse(String bookId, int chapter, int verse) {
    // Cerrar cualquier diálogo, pantalla o modal apilado sobre HomeShell
    Navigator.of(context).popUntil((route) => route.isFirst);
    setState(() => _index = 0);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _bibleKey.currentState?.goToVerse(bookId, chapter, verse);
    });
  }

  void _openPlanChapter(ReadingPlanDay day, ReadingChapterTarget target) {
    ReadingPlanService.instance.setActiveSession(
      ActiveReadingSession(
        planId: day.planId,
        dayNumber: day.dayNumber,
        dayTitle: day.title,
        passagesLabel: day.passagesLabel,
        chapters: day.chapterTargets,
      ),
    );
    _navigateToVerse(target.bookId, target.chapter, 1);
  }

  void _openReadingPlan({int initialTabIndex = 0, int? focusDayNumber}) {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => AnnualReadingPlanScreen(
          initialTabIndex: initialTabIndex,
          focusDayNumber: focusDayNumber,
          onOpenVerse: _navigateToVerse,
          onOpenPlanChapter: _openPlanChapter,
        ),
      ),
    );
  }

  void _openBookSummaries() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => BookSummariesScreen(onOpenVerse: _navigateToVerse),
      ),
    );
  }

  void _openAuthors() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => BiblicalAuthorsScreen(onOpenVerse: _navigateToVerse),
      ),
    );
  }

  void _openGlobalSearch() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => GlobalSearchScreen(
          onOpenVerse: _navigateToVerse,
          tourSearchBarKey: _searchBarKey,
        ),
      ),
    );
  }

  void _openTheologicalFilter(String colorKey) {
    setState(() => _index = 2);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _studyKey.currentState?.setHighlightFilter(colorKey);
    });
  }

  void _openSettings() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => SettingsScreen(
          key: _settingsKey,
          themeMode: widget.themeMode,
          onToggleTheme: widget.onToggleTheme,
          onOpenVerse: _navigateToVerse,
          onStartInteractiveGuide: () {
            Navigator.of(context).pop();
            startInteractiveTour();
          },
        ),
      ),
    );
  }

  Future<void> _openDrawerAndFocus(GlobalKey? targetKey) async {
    if (!mounted) return;
    final scaffoldState = _scaffoldKey.currentState;
    if (scaffoldState == null) return;
    if (!scaffoldState.isDrawerOpen) {
      scaffoldState.openDrawer();
      // Esperar a que la animación nativa de apertura del Drawer finalice (~250ms)
      await Future<void>.delayed(const Duration(milliseconds: 340));
    }
    if (!mounted) return;
    final ctx = targetKey?.currentContext;
    if (ctx != null && ctx.mounted) {
      try {
        await Scrollable.ensureVisible(
          ctx,
          duration: const Duration(milliseconds: 220),
          curve: Curves.easeOutCubic,
          alignment: 0.35,
        );
      } catch (_) {}
    }
  }

  Future<void> _closeDrawerIfOpen() async {
    if (!mounted) return;
    final scaffoldState = _scaffoldKey.currentState;
    if (scaffoldState != null && scaffoldState.isDrawerOpen) {
      scaffoldState.closeDrawer();
      await Future<void>.delayed(const Duration(milliseconds: 260));
    }
  }

  List<TourStepConfig> _buildTourSteps() {
    return TourStepsFactory.getStepsForVersion(
      version: _tourVersionLabel,
      bibleKey: _bibleKey,
      searchBarKey: _searchBarKey,
      dictionaryControlsKey: _dictionaryControlsKey,
      studyTabsKey: _studyTabsKey,
      settingsKey: _settingsKey,
      bibleVerseKeyResolver: () => _bibleKey.currentState?.tourActiveVerseKey,
      bibleAppBarKeyResolver: () => _bibleKey.currentState?.tourAppBarActionsKey,
      settingsReadingKeyResolver: () => _settingsKey.currentState?.tourReadingSectionKey,
      settingsUpdaterKeyResolver: () => _settingsKey.currentState?.tourUpdaterKey,
      settingsReplayGuideKeyResolver: () => _settingsKey.currentState?.tourReplayGuideKey,
      tourDrawerButtonKey: _tourDrawerButtonKey,
      tourBottomNavDictionaryKey: _tourBottomNavDictionaryKey,
      tourBottomNavStudyKey: _tourBottomNavStudyKey,
      tourBookSummaryButtonKey: _tourBookSummaryButtonKey,
      tourDrawerReadingPlanKey: _tourDrawerReadingPlanKey,
      tourDrawerEncyclopediaKey: _tourDrawerEncyclopediaKey,
      tourDrawerSearchKey: _tourDrawerSearchKey,
      tourDrawerTheologicalKey: _tourDrawerTheologicalKey,
      tourDrawerSettingsKey: _tourDrawerSettingsKey,
      tourDrawerGuideKey: _tourDrawerGuideKey,
      tourStudyReflectionsKey: _tourStudyReflectionsKey,
      tourThemeToggleKey: _tourThemeToggleKey,
      tourChapterModeButtonKey: _tourChapterModeKey,
      tourTypographyButtonKey: _tourTypographyKey,
      tourTheologicalPaletteKey: _tourTheologicalPaletteKey,
      tourDictionaryFirstItemKey: _tourDictionaryFirstItemKey,
      tourSimilaritiesKey: _tourSimilaritiesKey,
      tourDerivedFamilyKey: _tourDerivedFamilyKey,
      tourParallelButtonKey: _tourParallelButtonKey,
      tourCrossRefChipKey: _tourCrossRefChipKey,
      onPrepareDrawerStep: _openDrawerAndFocus,
      onCloseDrawerStep: _closeDrawerIfOpen,
      onPrepareBibleStep: () async {
        await _bibleKey.currentState?.prepareForInteractiveTourStep1();
      },
      onPrepareSettingsReadingStep: () async {
        final st = _settingsKey.currentState;
        if (st != null) {
          await st.scrollToTourTarget(st.tourReadingSectionKey, alignment: 0.0);
        }
      },
      onPrepareSettingsUpdaterStep: () async {
        final st = _settingsKey.currentState;
        if (st != null) {
          await st.scrollToTourTarget(st.tourUpdaterKey, alignment: 0.12);
        }
      },
      onPrepareSettingsReplayStep: () async {
        final st = _settingsKey.currentState;
        if (st != null) {
          await st.scrollToTourTarget(st.tourReplayGuideKey, alignment: 0.22);
        }
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final screens = [
      BibleScreen(
        key: _bibleKey,
        onOpenDrawer: () => _scaffoldKey.currentState?.openDrawer(),
        tourDrawerButtonKey: _tourDrawerButtonKey,
        tourBookSummaryButtonKey: _tourBookSummaryButtonKey,
        tourThemeToggleKey: _tourThemeToggleKey,
        tourChapterModeButtonKey: _tourChapterModeKey,
        tourTypographyButtonKey: _tourTypographyKey,
        tourTheologicalPaletteKey: _tourTheologicalPaletteKey,
        tourParallelButtonKey: _tourParallelButtonKey,
        tourCrossRefChipKey: _tourCrossRefChipKey,
      ),
      DictionaryScreen(
        initialLanguage: 'greek',
        tourControlsKey: _dictionaryControlsKey,
        tourFirstItemKey: _tourDictionaryFirstItemKey,
        tourSimilaritiesKey: _tourSimilaritiesKey,
        tourDerivedFamilyKey: _tourDerivedFamilyKey,
        onOpenDrawer: () => _scaffoldKey.currentState?.openDrawer(),
      ),
      StudyScreen(
        key: _studyKey,
        onOpenVerse: _navigateToVerse,
        tourTabsKey: _studyTabsKey,
        tourReflectionsButtonKey: _tourStudyReflectionsKey,
        onOpenDrawer: () => _scaffoldKey.currentState?.openDrawer(),
        onOpenReadingReflections: () => _openReadingPlan(initialTabIndex: 2),
      ),
    ];

    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Stack(
      fit: StackFit.expand,
      children: [
        Scaffold(
          key: _scaffoldKey,
          drawer: BereaDrawer(
            onOpenReadingPlan: _openReadingPlan,
            onOpenBookSummaries: _openBookSummaries,
            onOpenAuthors: _openAuthors,
            onOpenSearch: _openGlobalSearch,
            onSelectTheologicalHighlight: _openTheologicalFilter,
            onOpenSettings: _openSettings,
            onStartTour: startInteractiveTour,
            tourReadingPlanKey: _tourDrawerReadingPlanKey,
            tourEncyclopediaKey: _tourDrawerEncyclopediaKey,
            tourSearchKey: _tourDrawerSearchKey,
            tourTheologicalKey: _tourDrawerTheologicalKey,
            tourSettingsKey: _tourDrawerSettingsKey,
            tourGuideKey: _tourDrawerGuideKey,
          ),
          body: IndexedStack(index: _index, children: screens),
          bottomNavigationBar: Container(
            decoration: BoxDecoration(
              border: Border(
                top: BorderSide(
                  color: isDark
                      ? const Color(0xFF4A3E34)
                      : const Color(0xFFDFCFAF),
                  width: 1.0,
                ),
              ),
            ),
            child: NavigationBar(
              backgroundColor: isDark
                  ? const Color(0xFF1B1613)
                  : const Color(0xFFEDE4CE),
              indicatorColor: isDark
                  ? const Color(0xFF382A1D)
                  : const Color(0xFFE2D3B5),
              selectedIndex: _index,
              onDestinationSelected: (v) => setState(() => _index = v),
              destinations: [
                const NavigationDestination(
                  icon: Icon(Icons.menu_book_outlined),
                  selectedIcon: Icon(Icons.menu_book),
                  label: 'Biblia',
                ),
                NavigationDestination(
                  key: _tourBottomNavDictionaryKey,
                  icon: const Icon(Icons.translate_outlined),
                  selectedIcon: const Icon(Icons.translate),
                  label: 'Diccionario',
                ),
                NavigationDestination(
                  key: _tourBottomNavStudyKey,
                  icon: const Icon(Icons.bookmarks_outlined),
                  selectedIcon: const Icon(Icons.bookmarks),
                  label: 'Mi Estudio',
                ),
              ],
            ),
          ),
        ),
        if (_showInteractiveTour)
          InteractiveTourOverlay(
            versionLabel: _tourVersionLabel,
            steps: _buildTourSteps(),
            onSwitchTab: (tabIdx) {
              if (_index != tabIdx) {
                setState(() => _index = tabIdx);
              }
            },
            onFinish: () {
              if (_scaffoldKey.currentState?.isDrawerOpen == true) {
                _scaffoldKey.currentState?.closeDrawer();
              }
              setState(() {
                _showInteractiveTour = false;
                _index = 0;
              });
            },
            onSkip: () {
              if (_scaffoldKey.currentState?.isDrawerOpen == true) {
                _scaffoldKey.currentState?.closeDrawer();
              }
              setState(() {
                _showInteractiveTour = false;
              });
            },
          ),
      ],
    );
  }
}
