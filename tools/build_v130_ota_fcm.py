#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/build_v130_ota_fcm.py

Compila Berea Interlineal v1.3.0 (1.3.0+4) desde un git worktree aislado inyectando
la arquitectura completa de actualizaciones automáticas:
  - Firebase Cloud Messaging (FCM) suscrito a `berea_updates`
  - Recordatorio automático cada ~12 horas en segundo plano vía Android WorkManager
  - Notificación amigable: "¡No te pierdas las novedades de Berea Interlineal! Por favor actualiza..."
  - Modal bloqueante de actualización obligatoria con notas de versión y preservación de datos
  - Identidad oficial `com.netopssolutions.berea_interlineal` y firma de producción (`berea-release.jks`)

Uso:
  python tools/build_v130_ota_fcm.py --x86-only    # Compilación rápida para pruebas en emulador x86_64
  python tools/build_v130_ota_fcm.py               # Compilación completa (3 split ABIs + universal)
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SHA256_PREFIX = "72a99b196f45"

DIRECT_COPY_FILES = [
    "android/berea-release.jks",
    "android/key.properties",
    "android/settings.gradle.kts",
    "android/app/build.gradle.kts",
    "android/app/google-services.json",
    "android/app/proguard-rules.pro",
    "android/app/src/main/AndroidManifest.xml",
    "android/app/src/main/kotlin/com/netopssolutions/berea_interlineal/MainActivity.kt",
    "android/app/src/main/kotlin/com/netopssolutions/berea_interlineal/BereaFirebaseMessagingService.kt",
    "android/app/src/main/kotlin/com/netopssolutions/berea_interlineal/UpdateReminderWorker.kt",
    "android/app/src/main/kotlin/com/netopssolutions/berea_interlineal/BereaInstallResultReceiver.kt",
    "android/app/src/main/kotlin/com/netopssolutions/berea_interlineal/BereaPackageReplacedReceiver.kt",
    "assets/images/berea_interlineal_icon.jpg",
    "lib/core/theme.dart",
    "lib/core/update/update_model.dart",
    "lib/core/update/update_dialog.dart",
    "lib/core/update/whats_new_dialog.dart",
    "lib/features/splash/splash_screen.dart",
]

V130_PUBSPEC = """name: berea_interlineal
description: "Berea Interlineal - Estudio bíblico interlineal Hebreo-Griego-Español (Hechos 17:11)"
publish_to: 'none'
version: 1.3.0+4

environment:
  sdk: '>=3.4.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter
  sqflite: ^2.3.3
  path: ^1.9.0
  shared_preferences: ^2.5.6

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^4.0.0

flutter:
  uses-material-design: true
  assets:
    - assets/data/logos_k_logos.db
    - assets/data/sample.json
    - assets/images/berea_interlineal_icon.jpg
"""

V130_HOME_SHELL = r"""import 'dart:async';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import '../core/theme.dart';
import '../core/update/update_dialog.dart';
import '../core/update/update_model.dart';
import '../core/update/update_service.dart';
import '../core/update/whats_new_dialog.dart';
import '../features/bible/bible_screen.dart';
import '../features/dictionary/dictionary_screen.dart';
import '../features/search/global_search_screen.dart';
import '../features/settings/settings_screen.dart';
import '../features/study/study_screen.dart';

class HomeShell extends StatefulWidget {
  final ThemeMode themeMode;
  final VoidCallback onToggleTheme;
  const HomeShell({super.key, required this.themeMode, required this.onToggleTheme});

  @override
  State<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends State<HomeShell> with WidgetsBindingObserver {
  int _index = 0;
  final GlobalKey<BibleScreenState> _bibleKey = GlobalKey<BibleScreenState>();
  Timer? _updateTimer;
  Timer? _periodicUpdateTimer;
  Timer? _preloadWatchTimer;
  StreamSubscription<AppReleaseInfo>? _notificationTapSub;
  String? _lastInAppPromptTag;
  String? _watchingPreloadVersion;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _setupUpdateNotifications();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _updateTimer?.cancel();
    _periodicUpdateTimer?.cancel();
    _preloadWatchTimer?.cancel();
    _notificationTapSub?.cancel();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      _enforcePendingMandatoryIfAny();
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
      }
    } catch (_) {}
  }

  void _setupUpdateNotifications() {
    if (!kIsWeb && Platform.environment.containsKey('FLUTTER_TEST')) {
      return;
    }

    UpdateService.instance.initializeNotificationBridge();
    UpdateService.instance.ensureFcmSubscribed();
    UpdateService.instance.ensurePeriodicReminderScheduled();

    _notificationTapSub = UpdateService.instance.onNotificationTapStream.listen((release) {
      if (!mounted) return;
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

      // 1. Verificar si la app fue abierta pulsando la notificación amigable / push FCM / recordatorio 12h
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

      // 2. Verificar si existe una actualización obligatoria pendiente guardada en segundo plano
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

      // 3. Solicitar permiso de notificaciones en Android 13+
      await UpdateService.instance.requestNotificationPermissionIfNeeded();
      if (!mounted) return;

      // 4. Si el usuario acaba de actualizar desde una versión previa, mostrar «🎉 Novedades»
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
      }
    });

    // Comprobación automática a los 4 segundos del inicio y luego cada 15 minutos
    _updateTimer = Timer(const Duration(seconds: 4), () {
      if (mounted) {
        _checkUpdateSilently();
      }
      _periodicUpdateTimer = Timer.periodic(const Duration(minutes: 15), (_) {
        if (mounted) {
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

        // 1. Si ya está descargada y verificada (SHA-256), avisar e invitar a instalar en 1 toque
        final preloaded = await UpdateService.instance.getPreloadedApkForVersion(release.version);
        if (!mounted) return;
        if (preloaded != null) {
          await UpdateService.instance.showSystemUpdateNotification(release);
          if (!mounted) return;
          if (isMandatory) {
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

        // 2. Si la app está abierta y hay Wi-Fi: mostrar únicamente el aviso de descarga
        //    en segundo plano, y al concluir mostrar la notificación y el modal de instalar.
        final onWifi = await UpdateService.instance.isOnUnmeteredWifi();
        if (!mounted) return;
        if (onWifi) {
          await UpdateService.instance.triggerWifiPreloadIfAvailable();
          if (!mounted) return;
          _watchBackgroundPreloadAndNotify(release, isMandatory: isMandatory);
          return;
        }

        // 3. Fallback en datos móviles (sin Wi-Fi): avisar al usuario para que decida descargar
        await UpdateService.instance.showSystemUpdateNotification(release);
        if (!mounted) return;

        if (isMandatory) {
          showUpdateDialog(context, release, forceMandatory: true);
          return;
        }

        if (_lastInAppPromptTag != release.tagName) {
          _lastInAppPromptTag = release.tagName;
          AppSnackBar.show(
            context,
            icon: Icons.system_update_rounded,
            tone: AppSnackBarTone.update,
            message: '¡No te pierdas las novedades de Berea Interlineal (${release.tagName})!',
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
    setState(() => _index = 0);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _bibleKey.currentState?.goToVerse(bookId, chapter, verse);
    });
  }

  @override
  Widget build(BuildContext context) {
    final screens = [
      BibleScreen(key: _bibleKey),
      GlobalSearchScreen(onOpenVerse: _navigateToVerse),
      const DictionaryScreen(initialLanguage: 'greek'),
      StudyScreen(onOpenVerse: _navigateToVerse),
      SettingsScreen(
        themeMode: widget.themeMode,
        onToggleTheme: widget.onToggleTheme,
        onOpenVerse: _navigateToVerse,
      ),
    ];

    return Scaffold(
      body: IndexedStack(index: _index, children: screens),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (v) => setState(() => _index = v),
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.menu_book_outlined),
            selectedIcon: Icon(Icons.menu_book),
            label: 'Biblia',
          ),
          NavigationDestination(
            icon: Icon(Icons.search_outlined),
            selectedIcon: Icon(Icons.search),
            label: 'Búsqueda',
          ),
          NavigationDestination(
            icon: Icon(Icons.translate_outlined),
            selectedIcon: Icon(Icons.translate),
            label: 'Diccionario',
          ),
          NavigationDestination(
            icon: Icon(Icons.bookmark_outline),
            selectedIcon: Icon(Icons.bookmark),
            label: 'Mi Estudio',
          ),
          NavigationDestination(
            icon: Icon(Icons.settings_outlined),
            selectedIcon: Icon(Icons.settings),
            label: 'Ajustes',
          ),
        ],
      ),
    );
  }
}
"""


def run_cmd(cmd: list[str], cwd: Path) -> None:
    print(f"  $ {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=str(cwd), shell=(os.name == "nt"))
    if res.returncode != 0:
        raise RuntimeError(f"Comando falló ({res.returncode}): {' '.join(cmd)}")


def find_apksigner() -> Path:
    local_app = Path(os.environ.get("LOCALAPPDATA", ""))
    bt = local_app / "Android" / "Sdk" / "build-tools"
    if bt.exists():
        candidates = sorted(bt.glob("*/apksigner.bat"), reverse=True)
        if candidates:
            return candidates[0]
    found = shutil.which("apksigner") or shutil.which("apksigner.bat")
    if found:
        return Path(found)
    raise FileNotFoundError("No se encontró apksigner en el SDK de Android.")


def verify_apk_signature(apksigner: Path, apk_path: Path) -> None:
    res = subprocess.run(
        [str(apksigner), "verify", "--print-certs", str(apk_path)],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Firma inválida en {apk_path.name}:\n{res.stderr}")
    if "Android Debug" in res.stdout or EXPECTED_SHA256_PREFIX not in res.stdout.lower():
        raise RuntimeError(f"Firma inesperada en {apk_path.name}:\n{res.stdout}")
    print(f"  [SIGN OK] {apk_path.name} firmado con CN=NetOps Solutions")


def sha256_file(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    x86_only = "--x86-only" in sys.argv
    apksigner = find_apksigner()
    wt_dir = Path(tempfile.gettempdir()) / "berea_v130_fcm_wt"

    if wt_dir.exists():
        subprocess.run(["git", "worktree", "remove", "--force", str(wt_dir)], cwd=str(ROOT), capture_output=True)
        shutil.rmtree(wt_dir, ignore_errors=True)

    print("==================================================================")
    print(f" Compilando Berea Interlineal v1.3.0+4 con FCM + Recordatorio 12h")
    print("==================================================================")
    run_cmd(["git", "worktree", "add", "--detach", str(wt_dir), "1.3.0"], cwd=ROOT)

    try:
        # 1. Limpiar paquete legacy y carpetas desktop
        old_kt = wt_dir / "android/app/src/main/kotlin/com/example"
        if old_kt.exists():
            shutil.rmtree(old_kt)
        for d in ("windows", "linux", "macos"):
            dd = wt_dir / d
            if dd.exists():
                shutil.rmtree(dd)

        # 2. Recursos Android oficiales
        wt_res = wt_dir / "android/app/src/main/res"
        if wt_res.exists():
            shutil.rmtree(wt_res)
        shutil.copytree(ROOT / "android/app/src/main/res", wt_res)

        # 3. Copiar archivos modernos de OTA, FCM, WorkManager y branding desde master
        for rel in DIRECT_COPY_FILES:
            src = ROOT / rel
            dst = wt_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

        # 4. Escribir pubspec.yaml oficial v1.3.0+4
        (wt_dir / "pubspec.yaml").write_text(V130_PUBSPEC, encoding="utf-8")

        # 5. Parchear update_service.dart con versión 1.3.0+4
        us_src = (ROOT / "lib/core/update/update_service.dart").read_text(encoding="utf-8")
        us_patched = re.sub(
            r"static const String fallbackVersion = '[^']+';",
            "static const String fallbackVersion = '1.3.0';",
            us_src,
        )
        us_patched = re.sub(
            r"static const int fallbackBuildNumber = \d+;",
            "static const int fallbackBuildNumber = 4;",
            us_patched,
        )
        (wt_dir / "lib/core/update/update_service.dart").write_text(us_patched, encoding="utf-8")

        # 6. Actualizar main.dart de 1.3.0 con el nombre oficial Berea Interlineal
        main_path = wt_dir / "lib/main.dart"
        main_txt = main_path.read_text(encoding="utf-8").replace("'Logos K Logos'", "'Berea Interlineal'")
        main_path.write_text(main_txt, encoding="utf-8")

        # 7. Actualizar home_shell.dart de 1.3.0 con FCM + WorkManager 12h + Modal Obligatorio
        (wt_dir / "lib/shell/home_shell.dart").write_text(V130_HOME_SHELL, encoding="utf-8")

        # 8. Limpiar settings_screen.dart de 1.3.0 (nombre Berea Interlineal y sin simulador)
        settings_path = wt_dir / "lib/features/settings/settings_screen.dart"
        sd = settings_path.read_text(encoding="utf-8")
        sd = sd.replace("Logos K Logos", "Berea Interlineal")
        sd = re.sub(r"const\s+Divider\([^)]*\),\s*ListTile\([\s\S]*?onTap:\s*_openDemo,\s*\),", "", sd)
        sd = re.sub(r"void\s+_openDemo\(\)\s*\{[^}]*\}", "", sd, flags=re.DOTALL)
        settings_path.write_text(sd, encoding="utf-8")

        # 9. Eliminar tests legacy que referencian package:logos_k_logos
        wt_test = wt_dir / "test"
        if wt_test.exists():
            shutil.rmtree(wt_test)

        # 10. Dependencias y análisis estático
        run_cmd(["flutter", "pub", "get"], cwd=wt_dir)
        run_cmd(["flutter", "analyze"], cwd=wt_dir)

        dest_dir = ROOT / "release_builds" / "v1.3.0"
        dest_dir.mkdir(parents=True, exist_ok=True)
        apk_out = wt_dir / "build/app/outputs/flutter-apk"

        if x86_only:
            print("\n[BUILD] Compilando APK x86_64 firmado para pruebas rápidas en emulador...")
            run_cmd(["flutter", "build", "apk", "--release", "--target-platform", "android-x64"], cwd=wt_dir)
            src = apk_out / "app-release.apk"
            dst = dest_dir / "berea_interlineal_1.3.0_x86_64.apk"
            shutil.copy2(src, dst)
            verify_apk_signature(apksigner, dst)
            print(f"[OK] APK de prueba listo: {dst} ({dst.stat().st_size / (1024*1024):.2f} MB)")
        else:
            print("\n[BUILD] Compilando Split ABIs + Universal para v1.3.0...")
            run_cmd(["flutter", "build", "apk", "--release", "--split-per-abi"], cwd=wt_dir)
            run_cmd(["flutter", "build", "apk", "--release"], cwd=wt_dir)
            mappings = [
                ("app-arm64-v8a-release.apk", "berea_interlineal_1.3.0_arm64-v8a.apk"),
                ("app-armeabi-v7a-release.apk", "berea_interlineal_1.3.0_armeabi-v7a.apk"),
                ("app-x86_64-release.apk", "berea_interlineal_1.3.0_x86_64.apk"),
                ("app-release.apk", "berea_interlineal_1.3.0_universal.apk"),
            ]
            checksums = []
            for src_name, dst_name in mappings:
                dst = dest_dir / dst_name
                shutil.copy2(apk_out / src_name, dst)
                verify_apk_signature(apksigner, dst)
                checksums.append(f"{sha256_file(dst)}  {dst_name}")
            (dest_dir / "checksums.txt").write_text("\n".join(checksums) + "\n", encoding="utf-8")
            print(f"[OK] Todos los APKs v1.3.0 generados en {dest_dir}")

    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt_dir)], cwd=str(ROOT), capture_output=True)
        shutil.rmtree(wt_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
