#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/build_all_releases_fcm_ota.py

Compilador unificado para aplicar la arquitectura completa de actualizaciones automáticas
de Berea Interlineal a TODAS las versiones del repositorio:
  1.3.0 (+4), 1.3.1 (+5), 1.3.2 (+7), 1.3.3 (+8), 1.3.5 (+9), 1.3.7 (+10), 1.4.0 (+11), 1.5.0 (+12)

Cada versión conserva 100% de su interfaz, base de datos SQLite y funcionalidades propias,
e incorpora:
  - Firebase Cloud Messaging (FCM, tópico `berea_updates`)
  - Recordatorio automático cada ~12h en segundo plano (Android WorkManager)
  - Pre-descarga silenciosa en Wi-Fi con validación SHA-256 contra `checksums.txt`
  - Aviso discreto «Descargando en segundo plano...» cuando la app está abierta
  - Modal obligatorio con instalación en 1 toque vía `PackageInstaller.Session` (Android 7–16)
  - Receptor post-actualización `MY_PACKAGE_REPLACED` (reapertura + banner «🎉 Actualizada»)
  - Pantalla automática «🎉 Novedades» tras cada actualización (`WhatsNewSheet`)
  - Firma oficial de producción `berea-release.jks` (`CN=NetOps Solutions`) verificada con `apksigner`

Uso:
  python tools/build_all_releases_fcm_ota.py --analyze-only
  python tools/build_all_releases_fcm_ota.py --versions 1.3.0 1.3.1
  python tools/build_all_releases_fcm_ota.py
"""

from __future__ import annotations

import hashlib
import importlib.util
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

# Orden canónico estrictamente creciente en versionCode
VERSION_SPECS = [
    {"version": "1.3.0", "build": 4,  "ref": "1.3.0",   "mode": "legacy_5tab"},
    {"version": "1.3.1", "build": 5,  "ref": "1.3.1",   "mode": "legacy_5tab"},
    {"version": "1.3.2", "build": 7,  "ref": "873509c", "mode": "v132"},
    {"version": "1.3.3", "build": 8,  "ref": "873509c", "mode": "v133"},
    {"version": "1.3.5", "build": 9,  "ref": "2041517", "mode": "v135"},
    {"version": "1.3.7", "build": 10, "ref": "2041517", "mode": "v137"},
    {"version": "1.4.0", "build": 11, "ref": "2041517", "mode": "v140"},
    {"version": "1.5.0", "build": 12, "ref": "master",  "mode": "v150"},
]

MODERN_OTA_FILES = [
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
    "lib/core/update/update_model.dart",
    "lib/core/update/update_dialog.dart",
    "lib/core/update/whats_new_dialog.dart",
]


def load_module(script_name: str):
    path = ROOT / "tools" / script_name
    spec = importlib.util.spec_from_file_location(script_name.replace(".py", ""), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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


def sha256_file(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def inject_modern_ota_files(wt: Path, version: str, build_num: int) -> None:
    # 1. Eliminar paquete legacy com.example y carpetas desktop innecesarias
    old_kt = wt / "android/app/src/main/kotlin/com/example"
    if old_kt.exists():
        shutil.rmtree(old_kt, ignore_errors=True)
    for d in ("windows", "linux", "macos", "web"):
        dd = wt / d
        if dd.exists():
            shutil.rmtree(dd, ignore_errors=True)

    # 2. Copiar todos los archivos modernos OTA/FCM/WorkManager/PackageInstaller/WhatsNew
    for rel in MODERN_OTA_FILES:
        src = ROOT / rel
        dst = wt / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    # 3. Parchear update_service.dart con versión y build exactos
    us_src = (ROOT / "lib/core/update/update_service.dart").read_text(encoding="utf-8")
    us_patched = re.sub(
        r"static const String fallbackVersion = '[^']+';",
        f"static const String fallbackVersion = '{version}';",
        us_src,
    )
    us_patched = re.sub(
        r"static const int fallbackBuildNumber = \d+;",
        f"static const int fallbackBuildNumber = {build_num};",
        us_patched,
    )
    (wt / "lib/core/update/update_service.dart").write_text(us_patched, encoding="utf-8")

    # 4. Asegurar versión exacta en pubspec.yaml
    pub_path = wt / "pubspec.yaml"
    pub_txt = pub_path.read_text(encoding="utf-8")
    pub_txt = re.sub(r"^version:\s*.*$", f"version: {version}+{build_num}", pub_txt, flags=re.MULTILINE)
    pub_path.write_text(pub_txt, encoding="utf-8")

    # 5. Validar que la base de datos SQLite es real (no puntero Git LFS de 133 bytes)
    db_path = wt / "assets/data/logos_k_logos.db"
    if not db_path.exists() or db_path.stat().st_size < 1_000_000:
        raise RuntimeError(
            f"Base de datos SQLite inválida o puntero LFS sin materializar en {db_path} "
            f"({db_path.stat().st_size if db_path.exists() else 0} bytes)"
        )


def upgrade_home_shell_ota_hooks(hs_path: Path) -> None:
    """
    Actualiza el bloque OTA de `lib/shell/home_shell.dart` (en 1.3.2, 1.3.3, 1.3.5, 1.3.7 y 1.4.0)
    para conectar FCM, WorkManager 12h, pre-descarga silenciosa en Wi-Fi, aviso discreto
    «Descargando en segundo plano...», modal obligatorio en 1 toque y pantalla «🎉 Novedades».
    """
    text = hs_path.read_text(encoding="utf-8").replace("\r\n", "\n")

    # 1. Import de whats_new_dialog.dart
    if "whats_new_dialog.dart" not in text:
        text = text.replace(
            "import '../core/update/update_service.dart';",
            "import '../core/update/update_service.dart';\nimport '../core/update/whats_new_dialog.dart';",
            1,
        )

    # 2. Campos adicionales de estado para vigilancia de pre-descarga Wi-Fi
    if "_preloadWatchTimer" not in text:
        text = text.replace(
            "  String? _lastInAppPromptTag;",
            "  Timer? _preloadWatchTimer;\n  String? _lastInAppPromptTag;\n  String? _watchingPreloadVersion;",
            1,
        )

    # 3. Cancelar _preloadWatchTimer en dispose()
    if "_preloadWatchTimer?.cancel();" not in text:
        text = text.replace(
            "    _notificationTapSub?.cancel();",
            "    _preloadWatchTimer?.cancel();\n    _notificationTapSub?.cancel();",
            1,
        )

    # 4. Reemplazar didChangeAppLifecycleState para imponer actualizaciones obligatorias al reanudar
    old_lifecycle = """  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      // Al volver a la app o reconectar pantalla/red, verificar si venció la ventana de enfriamiento (5 min)
      if (UpdateService.instance.canCheckSilently(minCooldown: const Duration(minutes: 5))) {
        _checkUpdateSilently();
      }
    }
  }"""

    new_lifecycle = """  @override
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
  }"""

    assert old_lifecycle in text, f"No se encontró bloque didChangeAppLifecycleState en {hs_path}"
    text = text.replace(old_lifecycle, new_lifecycle, 1)

    # 5. Reemplazar _setupUpdateNotificationsAndTour y _checkUpdateSilently completos
    start_marker = "  void _setupUpdateNotificationsAndTour() {"
    end_marker = "  void _navigateToVerse(String bookId, int chapter, int verse) {"
    start_idx = text.find(start_marker)
    end_idx = text.find(end_marker)
    assert start_idx != -1 and end_idx != -1 and end_idx > start_idx, (
        f"No se encontraron delimitadores de _setupUpdateNotificationsAndTour en {hs_path}"
    )

    replacement_block = """  void _setupUpdateNotificationsAndTour() {
    if (!kIsWeb && Platform.environment.containsKey('FLUTTER_TEST')) {
      return;
    }

    UpdateService.instance.initializeNotificationBridge();
    UpdateService.instance.ensureFcmSubscribed();
    UpdateService.instance.ensurePeriodicReminderScheduled();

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
      // 1. Verificar si la app fue abierta pulsando la notificación OTA / FCM / recordatorio 12h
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

      // 2. Verificar si existe una actualización obligatoria pendiente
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

      // 4. Si el usuario acaba de actualizar desde una versión anterior, mostrar «🎉 Novedades»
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

      // 5. Mostrar la guía visual interactiva UNA SOLA VEZ tras cada instalación o actualización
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

    // Comprobación automática a los 5 segundos y luego cada 15 minutos
    _updateTimer = Timer(const Duration(seconds: 5), () {
      if (mounted && !_showInteractiveTour) {
        _checkUpdateSilently();
      }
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

        final preloaded = await UpdateService.instance.getPreloadedApkForVersion(release.version);
        if (!mounted) return;

        if (preloaded != null) {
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

        final onWifi = await UpdateService.instance.isOnUnmeteredWifi();
        if (!mounted) return;
        if (onWifi) {
          await UpdateService.instance.triggerWifiPreloadIfAvailable();
          if (!mounted) return;
          _watchBackgroundPreloadAndNotify(release, isMandatory: isMandatory);
          return;
        }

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
      if (ticks >= 90) {
        timer.cancel();
        _watchingPreloadVersion = null;
        if (isMandatory) {
          showUpdateDialog(context, release, forceMandatory: true);
        }
      }
    });
  }

"""

    text = text[:start_idx] + replacement_block + text[end_idx:]
    hs_path.write_text(text, encoding="utf-8")


def prepare_legacy_5tab(wt: Path, ver: str, build_num: int) -> None:
    """Prepara 1.3.0 y 1.3.1 preservando su interfaz de 5 botones y motor StudyService propio."""
    v130_mod = load_module("build_v130_ota_fcm.py")

    # Recursos Android oficiales (iconos Berea Interlineal)
    wt_res = wt / "android/app/src/main/res"
    if wt_res.exists():
        shutil.rmtree(wt_res)
    shutil.copytree(ROOT / "android/app/src/main/res", wt_res)

    # Branding oficial
    for rel in [
        "assets/images/berea_interlineal_icon.jpg",
        "lib/core/theme.dart",
        "lib/features/splash/splash_screen.dart",
    ]:
        dst = wt / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)

    # pubspec.yaml con imagen berea_interlineal_icon.jpg y versión exacta
    pub = v130_mod.V130_PUBSPEC.replace("version: 1.3.0+4", f"version: {ver}+{build_num}")
    (wt / "pubspec.yaml").write_text(pub, encoding="utf-8")

    # main.dart con título Berea Interlineal
    main_path = wt / "lib/main.dart"
    main_txt = main_path.read_text(encoding="utf-8").replace("'Logos K Logos'", "'Berea Interlineal'")
    main_path.write_text(main_txt, encoding="utf-8")

    # HomeShell de 5 botones con OTA/FCM/WorkManager/Wi-Fi-Preload/WhatsNew
    (wt / "lib/shell/home_shell.dart").write_text(v130_mod.V130_HOME_SHELL, encoding="utf-8")

    # Limpiar settings_screen.dart (sin simulador demo)
    settings_path = wt / "lib/features/settings/settings_screen.dart"
    sd = settings_path.read_text(encoding="utf-8")
    sd = sd.replace("Logos K Logos", "Berea Interlineal")
    sd = re.sub(r"const\s+Divider\([^)]*\),\s*ListTile\([\s\S]*?onTap:\s*_openDemo,\s*\),", "", sd)
    sd = re.sub(r"void\s+_openDemo\(\)\s*\{[^}]*\}", "", sd, flags=re.DOTALL)
    settings_path.write_text(sd, encoding="utf-8")

    # Eliminar tests legacy que referencian package:logos_k_logos
    wt_test = wt / "test"
    if wt_test.exists():
        shutil.rmtree(wt_test)

    inject_modern_ota_files(wt, ver, build_num)


def prepare_v132(wt: Path, ver: str, build_num: int) -> None:
    mod = load_module("build_and_deploy_v132.py")
    mod.WT = wt
    mod.patch_worktree()
    inject_modern_ota_files(wt, ver, build_num)
    upgrade_home_shell_ota_hooks(wt / "lib/shell/home_shell.dart")


def prepare_v133(wt: Path, ver: str, build_num: int) -> None:
    mod = load_module("build_and_deploy_v133.py")
    mod.WT = wt
    mod.patch_worktree()
    inject_modern_ota_files(wt, ver, build_num)
    upgrade_home_shell_ota_hooks(wt / "lib/shell/home_shell.dart")


def prepare_v135(wt: Path, ver: str, build_num: int) -> None:
    mod = load_module("build_and_deploy_v135.py")
    mod.WT = wt
    # Mantener la base de datos exacta del commit 2041517 (83.4 MB) en lugar de sobrescribir con v1.5.0
    orig_copy2 = shutil.copy2

    def guarded_copy2(src, dst, *args, **kwargs):
        if Path(src).name == "logos_k_logos.db":
            print("  [SKIP] Conservando logos_k_logos.db nativo de v1.3.5/v1.4.0 (commit 2041517).")
            return dst
        return orig_copy2(src, dst, *args, **kwargs)

    mod.shutil.copy2 = guarded_copy2
    try:
        mod.patch_worktree()
    finally:
        mod.shutil.copy2 = orig_copy2

    inject_modern_ota_files(wt, ver, build_num)
    upgrade_home_shell_ota_hooks(wt / "lib/shell/home_shell.dart")


def prepare_v137(wt: Path, ver: str, build_num: int) -> None:
    mod = load_module("build_and_deploy_v137.py")
    mod.WT = wt
    orig_copy2 = shutil.copy2

    def guarded_copy2(src, dst, *args, **kwargs):
        if Path(src).name == "logos_k_logos.db":
            print("  [SKIP] Conservando logos_k_logos.db nativo de v1.3.7/v1.4.0 (commit 2041517).")
            return dst
        return orig_copy2(src, dst, *args, **kwargs)

    mod.shutil.copy2 = guarded_copy2
    try:
        mod.patch_worktree()
    finally:
        mod.shutil.copy2 = orig_copy2

    inject_modern_ota_files(wt, ver, build_num)
    upgrade_home_shell_ota_hooks(wt / "lib/shell/home_shell.dart")


def prepare_v140(wt: Path, ver: str, build_num: int) -> None:
    inject_modern_ota_files(wt, ver, build_num)
    upgrade_home_shell_ota_hooks(wt / "lib/shell/home_shell.dart")


def compile_and_collect_4_apks(wt: Path, ver: str, apksigner: Path) -> None:
    print(f"  [BUILD] Compilando Split ABIs + Universal para v{ver}...")
    run_cmd(["flutter", "build", "apk", "--release", "--split-per-abi"], cwd=wt)
    run_cmd(["flutter", "build", "apk", "--release"], cwd=wt)

    apk_out = wt / "build/app/outputs/flutter-apk"
    dest_dir = ROOT / "release_builds" / f"v{ver}"
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Limpiar APKs/checksums anteriores de esta carpeta
    for old_item in dest_dir.iterdir():
        if old_item.is_file() and (
            old_item.suffix.lower() in {".apk", ".sha1"} or old_item.name == "checksums.txt"
        ):
            old_item.unlink()

    mappings = [
        ("app-arm64-v8a-release.apk", f"berea_interlineal_{ver}_arm64-v8a.apk"),
        ("app-armeabi-v7a-release.apk", f"berea_interlineal_{ver}_armeabi-v7a.apk"),
        ("app-x86_64-release.apk", f"berea_interlineal_{ver}_x86_64.apk"),
        ("app-release.apk", f"berea_interlineal_{ver}_universal.apk"),
    ]
    checksums = []
    for src_name, dst_name in mappings:
        src = apk_out / src_name
        if not src.exists():
            raise FileNotFoundError(f"APK esperado no encontrado: {src}")
        dst = dest_dir / dst_name
        shutil.copy2(src, dst)
        verify_apk_signature(apksigner, dst)
        csum = sha256_file(dst)
        size_mb = dst.stat().st_size / (1024 * 1024)
        checksums.append(f"{csum}  {dst_name}")
        print(f"    [OK] {dst_name} ({size_mb:.2f} MB, sha256={csum[:12]}..., CN=NetOps Solutions)")

    (dest_dir / "checksums.txt").write_text("\n".join(checksums) + "\n", encoding="utf-8")
    print(f"  [OK] checksums.txt actualizado en {dest_dir}")


def build_version(spec: dict, apksigner: Path, analyze_only: bool) -> None:
    ver = spec["version"]
    build_num = spec["build"]
    ref = spec["ref"]
    mode = spec["mode"]

    print(f"\n{'=' * 72}")
    print(f" PROCESANDO Berea Interlineal v{ver}+{build_num} (ref={ref}, mode={mode})")
    print(f"{'=' * 72}")

    if mode == "v150":
        run_cmd(["flutter", "analyze"], cwd=ROOT)
        if analyze_only:
            print(f"  [ANALYZE OK] v{ver}+{build_num}")
            return
        run_cmd(["python", "tools/build_v150_release.py"], cwd=ROOT)
        return

    wt_dir = Path(tempfile.gettempdir()) / f"berea_ota_wt_{ver.replace('.', '_')}"
    if wt_dir.exists():
        subprocess.run(["git", "worktree", "remove", "--force", str(wt_dir)], cwd=str(ROOT), capture_output=True)
        shutil.rmtree(wt_dir, ignore_errors=True)
        subprocess.run(["git", "worktree", "prune"], cwd=str(ROOT), capture_output=True)

    run_cmd(["git", "worktree", "add", "--detach", str(wt_dir), ref], cwd=ROOT)
    try:
        if mode == "legacy_5tab":
            prepare_legacy_5tab(wt_dir, ver, build_num)
        elif mode == "v132":
            prepare_v132(wt_dir, ver, build_num)
        elif mode == "v133":
            prepare_v133(wt_dir, ver, build_num)
        elif mode == "v135":
            prepare_v135(wt_dir, ver, build_num)
        elif mode == "v137":
            prepare_v137(wt_dir, ver, build_num)
        elif mode == "v140":
            prepare_v140(wt_dir, ver, build_num)
        else:
            raise ValueError(f"Modo desconocido: {mode}")

        # Eliminar tests en worktrees históricos (solo validamos app lib/)
        wt_test = wt_dir / "test"
        if wt_test.exists():
            shutil.rmtree(wt_test)

        run_cmd(["flutter", "pub", "get"], cwd=wt_dir)
        run_cmd(["flutter", "analyze"], cwd=wt_dir)

        if analyze_only:
            print(f"  [ANALYZE OK] v{ver}+{build_num} pasó 100% limpio.")
            return

        compile_and_collect_4_apks(wt_dir, ver, apksigner)
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt_dir)], cwd=str(ROOT), capture_output=True)
        shutil.rmtree(wt_dir, ignore_errors=True)


def main() -> None:
    analyze_only = "--analyze-only" in sys.argv
    selected: list[str] = []
    if "--versions" in sys.argv:
        idx = sys.argv.index("--versions")
        for arg in sys.argv[idx + 1:]:
            if arg.startswith("--"):
                break
            selected.append(arg.lstrip("vV"))

    apksigner = find_apksigner()
    targets = [s for s in VERSION_SPECS if not selected or s["version"] in selected]
    if not targets:
        print("[ERROR] Ninguna versión coincide con --versions.")
        sys.exit(1)

    for spec in targets:
        build_version(spec, apksigner, analyze_only=analyze_only)

    print("\n==================================================================")
    print(f" COMPLETADO: {len(targets)} versiones procesadas ({'ANALYZE ONLY' if analyze_only else 'BUILD + SIGN OK'}).")
    print("==================================================================")


if __name__ == "__main__":
    main()
