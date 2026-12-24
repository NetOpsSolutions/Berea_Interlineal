import 'dart:async';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import '../theme.dart';
import 'update_model.dart';
import 'update_service.dart';

bool _isUpdateModalActive = false;

/// Muestra la hoja modal / diálogo interactivo de actualización OTA con soporte multi-arquitectura
/// y modo bloqueante cuando la actualización es obligatoria.
Future<void> showUpdateDialog(
  BuildContext context,
  AppReleaseInfo release, {
  bool isDemo = false,
  bool forceMandatory = false,
}) async {
  if (_isUpdateModalActive) return;
  _isUpdateModalActive = true;
  final effectiveDemo = isDemo || release.isDemo;
  final effectiveMandatory = forceMandatory ||
      (!effectiveDemo &&
          release.isMandatoryForVersion(
            UpdateService.instance.currentVersion,
            UpdateService.isRemoteVersionNewer,
          ));
  try {
    await showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      isDismissible: !effectiveMandatory,
      enableDrag: !effectiveMandatory,
      backgroundColor: Colors.transparent,
      builder: (ctx) => UpdateModalSheet(
        release: release,
        isDemo: effectiveDemo,
        forceMandatory: effectiveMandatory,
      ),
    );
  } finally {
    _isUpdateModalActive = false;
  }
}

class UpdateModalSheet extends StatefulWidget {
  final AppReleaseInfo release;
  final bool isDemo;
  final bool forceMandatory;

  const UpdateModalSheet({
    super.key,
    required this.release,
    this.isDemo = false,
    this.forceMandatory = false,
  });

  @override
  State<UpdateModalSheet> createState() => _UpdateModalSheetState();
}

class _UpdateModalSheetState extends State<UpdateModalSheet> {
  late AppReleaseInfo _release;
  UpdateStatus _status = UpdateStatus.idle;
  DownloadProgress? _progress;
  CancellationToken? _cancelToken;
  String? _downloadedApkPath;
  String? _errorMessage;
  bool _isRefreshingRelease = false;
  bool _isPreloadedVerified = false;
  Timer? _preloadPollTimer;

  bool get _isMandatory =>
      widget.forceMandatory ||
      (!widget.isDemo &&
          _release.isMandatoryForVersion(
            UpdateService.instance.currentVersion,
            UpdateService.isRemoteVersionNewer,
          ));

  @override
  void initState() {
    super.initState();
    _release = widget.release;
    if (!widget.isDemo) {
      _checkPreloadedApk();
      // Si la pre-descarga silenciosa en Wi-Fi termina mientras el usuario lee las notas,
      // cambiamos en tiempo real el botón a «⚡ Instalar Ahora (Sin esperar)».
      int ticks = 0;
      _preloadPollTimer = Timer.periodic(const Duration(seconds: 2), (timer) {
        ticks++;
        if (!mounted || _status != UpdateStatus.idle || ticks >= 30) {
          timer.cancel();
          return;
        }
        _checkPreloadedApk();
      });
    }
  }

  Future<void> _checkPreloadedApk() async {
    if (_status != UpdateStatus.idle) return;
    final preloaded = await UpdateService.instance.getPreloadedApkForVersion(_release.version);
    if (!mounted || preloaded == null || _status != UpdateStatus.idle) return;
    final path = preloaded['path']?.toString() ?? '';
    if (path.isEmpty) return;
    _preloadPollTimer?.cancel();
    setState(() {
      _downloadedApkPath = path;
      _isPreloadedVerified = true;
      _status = UpdateStatus.downloadCompleted;
    });
  }

  @override
  void dispose() {
    _preloadPollTimer?.cancel();
    _cancelToken?.cancel();
    super.dispose();
  }

  Future<void> _refreshAndStartDownload() async {
    setState(() {
      _isRefreshingRelease = true;
      _errorMessage = null;
    });
    try {
      final res = await UpdateService.instance.checkForUpdates(isManual: true);
      if (!mounted) return;
      if (res.releaseInfo != null && res.releaseInfo!.hasCompatibleApk) {
        setState(() {
          _release = res.releaseInfo!.copyWithPolicy(
            isMandatory: res.releaseInfo!.isMandatory || _release.isMandatory,
            minSupportedVersion:
                res.releaseInfo!.minSupportedVersion ?? _release.minSupportedVersion,
          );
          _isRefreshingRelease = false;
        });
        await _startDownload();
      } else {
        setState(() {
          _isRefreshingRelease = false;
          _status = UpdateStatus.error;
          _errorMessage = res.message.isNotEmpty
              ? res.message
              : 'No se pudo obtener el paquete instalador desde GitHub. Verifica tu conexión a internet.';
        });
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _isRefreshingRelease = false;
        _status = UpdateStatus.error;
        _errorMessage = 'Error conectando con GitHub Releases: $e';
      });
    }
  }

  Future<void> _startDownload() async {
    // Si la pre-descarga silenciosa Wi-Fi ya terminó justo antes de pulsar, instalar en 1 toque
    if (!widget.isDemo) {
      final preloaded = await UpdateService.instance.getPreloadedApkForVersion(_release.version);
      if (!mounted) return;
      final preloadedPath = preloaded?['path']?.toString() ?? '';
      if (preloadedPath.isNotEmpty) {
        _preloadPollTimer?.cancel();
        _downloadedApkPath = preloadedPath;
        setState(() {
          _isPreloadedVerified = true;
          _status = UpdateStatus.downloadCompleted;
        });
        await _proceedToInstall();
        return;
      }
    }

    if (!_release.hasCompatibleApk) {
      if (_release.apkAssets.isEmpty) {
        await _refreshAndStartDownload();
      }
      return;
    }

    _preloadPollTimer?.cancel();
    UpdateService.instance.cancelSystemUpdateNotification();

    setState(() {
      _status = UpdateStatus.downloading;
      _errorMessage = null;
      _cancelToken = CancellationToken();
    });

    if (widget.isDemo) {
      // Simulación visual fluida para modo demostración
      for (int i = 1; i <= 100; i++) {
        if (_cancelToken?.isCancelled ?? false) return;
        await Future.delayed(const Duration(milliseconds: 25));
        if (!mounted) return;
        setState(() {
          _progress = DownloadProgress(
            receivedBytes: (_release.apkSizeBytes * (i / 100)).toInt(),
            totalBytes: _release.apkSizeBytes,
            progress: i / 100.0,
            speedBytesPerSec: 4.2 * 1024 * 1024,
          );
        });
      }
      if (!mounted) return;
      setState(() {
        _status = UpdateStatus.downloadCompleted;
      });
      return;
    }

    try {
      final file = await UpdateService.instance.downloadApk(
        release: _release,
        onProgress: (p) {
          if (mounted) {
            setState(() => _progress = p);
          }
        },
        cancelToken: _cancelToken!,
      );

      if (!mounted) return;

      if (file != null && await file.exists()) {
        _downloadedApkPath = file.path;
        setState(() {
          _status = UpdateStatus.downloadCompleted;
        });

        // Intentar instalación automática directa
        _proceedToInstall();
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _status = UpdateStatus.error;
        _errorMessage = e.toString().replaceFirst('Exception: ', '');
      });
    }
  }

  void _cancelDownload() {
    _cancelToken?.cancel();
    setState(() {
      _status = UpdateStatus.idle;
      _progress = null;
    });
  }

  Future<void> _proceedToInstall() async {
    if (widget.isDemo) {
      Navigator.pop(context);
      AppSnackBar.show(
        context,
        icon: Icons.check_circle_rounded,
        tone: AppSnackBarTone.success,
        message: 'Simulación completada: ${_release.apkFileName} (${_release.apkAbi}).',
      );
      return;
    }

    if (_downloadedApkPath == null) return;

    if (!kIsWeb && Platform.isAndroid) {
      final canInstall = await UpdateService.instance.canRequestPackageInstalls();
      if (!canInstall) {
        setState(() {
          _status = UpdateStatus.permissionRequired;
        });
        return;
      }
    }

    try {
      await UpdateService.instance.savePendingWhatsNewNotes(_release);
      if (!mounted) return;
      setState(() => _status = UpdateStatus.installing);
      await UpdateService.instance.installApk(_downloadedApkPath!);
      // Restaurar el botón a «Instalar Ahora» tras abrir el diálogo nativo para que,
      // si el usuario cancela el diálogo de Android, pueda volver a intentarlo sin quedar bloqueado.
      Future.delayed(const Duration(seconds: 2), () {
        if (mounted && _status == UpdateStatus.installing) {
          setState(() => _status = UpdateStatus.downloadCompleted);
        }
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _status = UpdateStatus.error;
        _errorMessage = 'Error al iniciar la instalación: $e';
      });
    }
  }

  Future<void> _openPermissionSettings() async {
    await UpdateService.instance.openInstallPermissionSettings();
    if (!mounted) return;

    final canInstall = await UpdateService.instance.canRequestPackageInstalls();
    if (canInstall) {
      setState(() {
        _status = UpdateStatus.downloadCompleted;
      });
      _proceedToInstall();
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final size = MediaQuery.of(context).size;
    final arch = _release.targetArchitecture;
    final isIOS = (!kIsWeb && Platform.isIOS) || theme.platform == TargetPlatform.iOS;
    final isMandatory = _isMandatory;
    final isPendingAssetLookup = !isIOS && _release.apkAssets.isEmpty;
    final isCompatible = isIOS
        ? (_release.hasCompatibleIpa || _release.htmlUrl.isNotEmpty)
        : (_release.hasCompatibleApk || isPendingAssetLookup);

    return PopScope(
      canPop: !isMandatory,
      child: Container(
        constraints: BoxConstraints(
          maxHeight: size.height * 0.90,
        ),
        decoration: BoxDecoration(
          color: theme.colorScheme.surface,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
          boxShadow: const [
            BoxShadow(
              color: Colors.black26,
              blurRadius: 20,
              offset: Offset(0, -5),
            ),
          ],
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // Píldora superior de arrastre (oculta cuando es obligatoria)
            const SizedBox(height: 12),
            if (!isMandatory)
              Container(
                width: 40,
                height: 4,
                decoration: BoxDecoration(
                  color: theme.colorScheme.outlineVariant.withAlpha(150),
                  borderRadius: BorderRadius.circular(2),
                ),
              ),
            SizedBox(height: isMandatory ? 6 : 12),

            // Encabezado con información de versión y arquitectura
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: isMandatory
                          ? (theme.brightness == Brightness.dark
                              ? const Color(0xFF78350F)
                              : const Color(0xFFFEF3C7))
                          : (isCompatible
                              ? theme.colorScheme.primaryContainer
                              : theme.colorScheme.errorContainer.withAlpha(150)),
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: Icon(
                      isMandatory
                          ? Icons.system_security_update_warning_rounded
                          : (isIOS
                              ? Icons.phone_iphone_rounded
                              : (isCompatible
                                  ? Icons.system_update_rounded
                                  : Icons.warning_amber_rounded)),
                      size: 30,
                      color: isMandatory
                          ? (theme.brightness == Brightness.dark
                              ? const Color(0xFFFDE68A)
                              : const Color(0xFFB45309))
                          : (isCompatible
                              ? theme.colorScheme.onPrimaryContainer
                              : theme.colorScheme.error),
                    ),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Wrap(
                          crossAxisAlignment: WrapCrossAlignment.center,
                          spacing: 6,
                          runSpacing: 4,
                          children: [
                            Text(
                              isMandatory
                                  ? 'Actualización Obligatoria ${_release.tagName}'
                                  : 'Nueva Versión ${_release.tagName}',
                              style: theme.textTheme.titleMedium?.copyWith(
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            if (isMandatory)
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                                decoration: BoxDecoration(
                                  color: theme.brightness == Brightness.dark
                                      ? const Color(0xFF92400E)
                                      : const Color(0xFFFEF3C7),
                                  borderRadius: BorderRadius.circular(6),
                                  border: Border.all(
                                    color: theme.brightness == Brightness.dark
                                        ? const Color(0xFFFBBF24)
                                        : const Color(0xFFD97706),
                                    width: 1.0,
                                  ),
                                ),
                                child: Text(
                                  'OBLIGATORIA',
                                  style: TextStyle(
                                    fontSize: 10,
                                    fontWeight: FontWeight.w800,
                                    letterSpacing: 0.4,
                                    color: theme.brightness == Brightness.dark
                                        ? const Color(0xFFFEF3C7)
                                        : const Color(0xFF92400E),
                                  ),
                                ),
                              ),
                            if (widget.isDemo)
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                                decoration: BoxDecoration(
                                  color: theme.brightness == Brightness.dark
                                      ? const Color(0xFF78350F)
                                      : const Color(0xFFFEF3C7),
                                  borderRadius: BorderRadius.circular(6),
                                  border: Border.all(
                                    color: theme.brightness == Brightness.dark
                                        ? const Color(0xFFFBBF24)
                                        : const Color(0xFFD97706),
                                    width: 0.9,
                                  ),
                                ),
                                child: Text(
                                  'DEMO',
                                  style: TextStyle(
                                    fontSize: 10,
                                    fontWeight: FontWeight.bold,
                                    color: theme.brightness == Brightness.dark
                                        ? const Color(0xFFFDE68A)
                                        : const Color(0xFF92400E),
                                  ),
                                ),
                              ),
                          ],
                        ),
                        const SizedBox(height: 4),

                        // Insignia de arquitectura detectada o plataforma iOS
                        Wrap(
                          spacing: 6,
                          runSpacing: 4,
                          children: [
                            Container(
                              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                              decoration: BoxDecoration(
                                color: theme.colorScheme.surfaceContainerHighest,
                                borderRadius: BorderRadius.circular(8),
                              ),
                              child: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  Icon(
                                    isIOS ? Icons.phone_iphone_rounded : Icons.memory_rounded,
                                    size: 13,
                                    color: theme.colorScheme.primary,
                                  ),
                                  const SizedBox(width: 4),
                                  Text(
                                    isIOS
                                        ? 'iOS (iPhone / iPad)'
                                        : (arch != null ? arch.shortTag : 'auto'),
                                    style: TextStyle(
                                      fontSize: 11,
                                      fontWeight: FontWeight.bold,
                                      color: theme.colorScheme.primary,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            if (isIOS && _release.hasCompatibleIpa)
                              Text(
                                _release.formattedIpaSize,
                                style: theme.textTheme.bodySmall?.copyWith(
                                  color: theme.colorScheme.onSurfaceVariant,
                                ),
                              )
                            else if (!isIOS && _release.hasCompatibleApk)
                              Text(
                                _release.formattedApkSize,
                                style: theme.textTheme.bodySmall?.copyWith(
                                  color: theme.colorScheme.onSurfaceVariant,
                                ),
                              ),
                          ],
                        ),
                        if (isIOS && _release.hasCompatibleIpa) ...[
                          const SizedBox(height: 2),
                          Text(
                            _release.ipaFileName,
                            style: theme.textTheme.bodySmall?.copyWith(
                              fontSize: 11,
                              color: theme.colorScheme.outline,
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ] else if (!isIOS && _release.hasCompatibleApk) ...[
                          const SizedBox(height: 2),
                          Text(
                            _release.apkFileName,
                            style: theme.textTheme.bodySmall?.copyWith(
                              fontSize: 11,
                              color: theme.colorScheme.outline,
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ],
                      ],
                    ),
                  ),
                  if (!isMandatory)
                    IconButton(
                      icon: const Icon(Icons.close),
                      onPressed: () => Navigator.pop(context),
                      tooltip: 'Cerrar',
                    ),
                ],
              ),
            ),

            const SizedBox(height: 12),
            const Divider(height: 1),

            // Banner de garantía de datos y carácter obligatorio
            if (isMandatory)
              Container(
                margin: const EdgeInsets.fromLTRB(16, 12, 16, 0),
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: theme.brightness == Brightness.dark
                      ? const Color(0xFF451A03).withAlpha(180)
                      : const Color(0xFFFFFBEB),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(
                    color: theme.brightness == Brightness.dark
                        ? const Color(0xFFF59E0B)
                        : const Color(0xFFD97706),
                    width: 1.0,
                  ),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(
                      Icons.verified_user_rounded,
                      color: theme.brightness == Brightness.dark
                          ? const Color(0xFFFCD34D)
                          : const Color(0xFFB45309),
                      size: 22,
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        'Esta actualización es obligatoria para continuar usando Berea Interlineal. Tus notas, marcadores, resaltados y posición de lectura permanecerán 100% intactos.',
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: theme.brightness == Brightness.dark
                              ? const Color(0xFFFEF3C7)
                              : const Color(0xFF78350F),
                          height: 1.35,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                  ],
                ),
              ),

            // Aviso de incompatibilidad si hay APKs publicados pero ninguno coincide con la CPU (sólo Android)
            if (!isIOS && !isCompatible)
              Container(
                margin: const EdgeInsets.fromLTRB(16, 12, 16, 4),
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: theme.colorScheme.errorContainer.withAlpha(80),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: theme.colorScheme.error.withAlpha(120)),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(Icons.phonelink_erase_rounded, color: theme.colorScheme.error, size: 22),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        'Esta actualización no contiene paquetes compilados para tu procesador (${arch?.readableName ?? "CPU no compatible"}). Para evitar daños o cierres inesperados, la instalación se ha bloqueado.',
                        style: theme.textTheme.bodySmall?.copyWith(
                          color: theme.colorScheme.onErrorContainer,
                          height: 1.35,
                        ),
                      ),
                    ),
                  ],
                ),
              ),

            // Cuerpo con notas de la versión (Scrollable)
            Flexible(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(20, 16, 20, 16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Notas de la versión',
                      style: theme.textTheme.titleSmall?.copyWith(
                        fontWeight: FontWeight.bold,
                        color: theme.colorScheme.primary,
                      ),
                    ),
                    const SizedBox(height: 10),
                    ReleaseNotesFormattedView(notes: _release.releaseNotes),
                  ],
                ),
              ),
            ),

            const Divider(height: 1),

            // Panel de acción según estado
            Padding(
              padding: EdgeInsets.fromLTRB(20, 16, 20, MediaQuery.of(context).padding.bottom + 16),
              child: _buildActionSection(context, theme, isCompatible, isMandatory),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildActionSection(
    BuildContext context,
    ThemeData theme,
    bool isCompatible,
    bool isMandatory,
  ) {
    final isIOS = (!kIsWeb && Platform.isIOS) || theme.platform == TargetPlatform.iOS;
    if (isIOS) {
      return _buildIosActionSection(context, theme, isMandatory);
    }

    if (!isCompatible) {
      return Row(
        children: [
          Expanded(
            child: FilledButton.tonal(
              onPressed: () => isMandatory
                  ? UpdateService.instance.openUrl(_release.htmlUrl)
                  : Navigator.pop(context),
              child: Text(isMandatory ? 'Abrir en GitHub Releases' : 'Entendido'),
            ),
          ),
        ],
      );
    }

    if (_isRefreshingRelease) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.symmetric(vertical: 8),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2.5)),
              SizedBox(width: 12),
              Text('Conectando con GitHub Releases...'),
            ],
          ),
        ),
      );
    }

    switch (_status) {
      case UpdateStatus.downloading:
        final prog = _progress;
        final percent = prog?.percentFormatted ?? '0%';
        final currentText = prog != null ? '${prog.receivedFormatted} / ${prog.totalFormatted}' : 'Conectando...';
        final speedText = prog?.speedFormatted ?? '';

        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Descargando actualización...',
                  style: theme.textTheme.bodyMedium?.copyWith(fontWeight: FontWeight.bold),
                ),
                Text(
                  percent,
                  style: theme.textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: theme.colorScheme.primary,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: LinearProgressIndicator(
                value: prog?.progress,
                minHeight: 8,
              ),
            ),
            const SizedBox(height: 6),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  currentText,
                  style: theme.textTheme.bodySmall?.copyWith(color: theme.colorScheme.onSurfaceVariant),
                ),
                if (speedText.isNotEmpty)
                  Text(
                    speedText,
                    style: theme.textTheme.bodySmall?.copyWith(color: theme.colorScheme.primary),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            OutlinedButton.icon(
              onPressed: _cancelDownload,
              icon: const Icon(Icons.cancel_outlined),
              label: const Text('Cancelar descarga'),
            ),
          ],
        );

      case UpdateStatus.permissionRequired:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: theme.colorScheme.errorContainer.withAlpha(80),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: theme.colorScheme.error.withAlpha(120)),
              ),
              child: Row(
                children: [
                  Icon(Icons.security, color: theme.colorScheme.error),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      'Android requiere que autorices la instalación de aplicaciones para Berea Interlineal.',
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: theme.colorScheme.onErrorContainer,
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            FilledButton.icon(
              onPressed: _openPermissionSettings,
              icon: const Icon(Icons.settings),
              label: const Text('Autorizar en Ajustes'),
            ),
            const SizedBox(height: 6),
            TextButton(
              onPressed: _proceedToInstall,
              child: const Text('Ya otorgué el permiso, continuar'),
            ),
          ],
        );

      case UpdateStatus.downloadCompleted:
        final isDark = theme.brightness == Brightness.dark;
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              margin: const EdgeInsets.only(bottom: 12),
              decoration: BoxDecoration(
                color: isDark ? const Color(0xFF064E3B) : const Color(0xFFECFDF5),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(
                  color: isDark ? const Color(0xFF34D399) : const Color(0xFF059669),
                  width: 0.9,
                ),
              ),
              child: Row(
                children: [
                  Icon(
                    Icons.check_circle_outline,
                    color: isDark ? const Color(0xFF6EE7B7) : const Color(0xFF047857),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      _isPreloadedVerified
                          ? 'Descargada automáticamente en segundo plano y verificada (SHA-256). Lista para instalar en 1 toque.'
                          : 'Descarga de ${_release.apkFileName} completada con éxito.',
                      style: TextStyle(
                        fontSize: 13,
                        color: isDark ? Colors.white : const Color(0xFF064E3B),
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ],
              ),
            ),
            FilledButton.icon(
              onPressed: _proceedToInstall,
              icon: Icon(_isPreloadedVerified ? Icons.bolt_rounded : Icons.install_mobile_rounded),
              label: Text(
                _isPreloadedVerified
                    ? 'Instalar Ahora (Sin esperar)'
                    : 'Instalar Actualización Ahora',
              ),
            ),
          ],
        );

      case UpdateStatus.installing:
        return const Center(
          child: Padding(
            padding: EdgeInsets.symmetric(vertical: 8),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2.5)),
                SizedBox(width: 12),
                Text('Lanzando instalador del sistema...'),
              ],
            ),
          ),
        );

      case UpdateStatus.error:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              margin: const EdgeInsets.only(bottom: 12),
              decoration: BoxDecoration(
                color: theme.colorScheme.errorContainer.withAlpha(100),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Row(
                children: [
                  Icon(Icons.error_outline, color: theme.colorScheme.error),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      _errorMessage ?? 'Ocurrió un error inesperado al actualizar.',
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: theme.colorScheme.onErrorContainer,
                      ),
                    ),
                  ),
                ],
              ),
            ),
            FilledButton.icon(
              onPressed: _startDownload,
              icon: const Icon(Icons.refresh),
              label: const Text('Reintentar descarga'),
            ),
          ],
        );

      case UpdateStatus.idle:
      default:
        final sizeSuffix = _release.hasCompatibleApk && _release.apkSizeBytes > 0
            ? ' (${_release.formattedApkSize})'
            : '';
        if (isMandatory) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              FilledButton.icon(
                onPressed: _startDownload,
                icon: const Icon(Icons.download_rounded),
                label: Text(
                  _release.hasCompatibleApk
                      ? 'Descargar e Instalar Ahora$sizeSuffix'
                      : 'Descargar Actualización Obligatoria',
                ),
              ),
            ],
          );
        }
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
              margin: const EdgeInsets.only(bottom: 12),
              decoration: BoxDecoration(
                color: theme.colorScheme.surfaceContainerHighest.withAlpha(180),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: theme.colorScheme.outlineVariant),
              ),
              child: Row(
                children: [
                  Icon(
                    Icons.help_outline_rounded,
                    size: 18,
                    color: theme.colorScheme.primary,
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      '¿Deseas descargar e instalar la versión ${_release.version}$sizeSuffix ahora?',
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: theme.colorScheme.onSurface,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ],
              ),
            ),
            Row(
              children: [
                Expanded(
                  child: OutlinedButton(
                    onPressed: () => Navigator.pop(context),
                    child: const Text('Más tarde'),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  flex: 2,
                  child: FilledButton.icon(
                    onPressed: _startDownload,
                    icon: const Icon(Icons.download_rounded),
                    label: const Text('Actualizar'),
                  ),
                ),
              ],
            ),
          ],
        );
    }
  }

  Widget _buildIosActionSection(BuildContext context, ThemeData theme, bool isMandatory) {
    final ipaUrl = _release.hasCompatibleIpa
        ? _release.ipaDownloadUrl
        : _release.htmlUrl;
    final hasIpa = _release.hasCompatibleIpa;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
          margin: const EdgeInsets.only(bottom: 12),
          decoration: BoxDecoration(
            color: theme.colorScheme.surfaceContainerHighest.withAlpha(180),
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: theme.colorScheme.outlineVariant),
          ),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(
                Icons.phone_iphone_rounded,
                size: 20,
                color: theme.colorScheme.primary,
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  hasIpa
                      ? 'Instalador .ipa (${_release.formattedIpaSize}) disponible. En iOS puedes instalarlo fácilmente usando AltStore, Sideloadly o TrollStore.'
                      : 'Puedes descargar la versión ${_release.version} directamente desde la página oficial de releases en GitHub.',
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: theme.colorScheme.onSurface,
                    height: 1.3,
                  ),
                ),
              ),
            ],
          ),
        ),
        Row(
          children: [
            if (!isMandatory) ...[
              Expanded(
                child: OutlinedButton(
                  onPressed: () => Navigator.pop(context),
                  child: const Text('Cerrar'),
                ),
              ),
              const SizedBox(width: 12),
            ],
            Expanded(
              flex: 2,
              child: FilledButton.icon(
                onPressed: () async {
                  if (widget.isDemo) {
                    Navigator.pop(context);
                    AppSnackBar.show(
                      context,
                      icon: Icons.check_circle_rounded,
                      tone: AppSnackBarTone.success,
                      message: 'Simulación iOS: Abriendo paquete ${_release.ipaFileName.isNotEmpty ? _release.ipaFileName : "Berea_Interlineal.ipa"}.',
                    );
                    return;
                  }
                  await UpdateService.instance.openUrl(ipaUrl);
                },
                icon: const Icon(Icons.open_in_browser_rounded),
                label: Text(
                  hasIpa ? 'Descargar .IPA iOS' : 'Ver Release en GitHub',
                ),
              ),
            ),
          ],
        ),
      ],
    );
  }
}

/// Widget reutilizable para renderizar de manera elegante el texto Markdown de notas de la versión.
class ReleaseNotesFormattedView extends StatelessWidget {
  final String notes;

  const ReleaseNotesFormattedView({super.key, required this.notes});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final cleanedNotes = notes.replaceAll(RegExp(r'<!--[\s\S]*?-->'), '');
    final lines = cleanedNotes.split('\n');

    final widgets = <Widget>[];

    for (final rawLine in lines) {
      final line = rawLine.trimRight();
      final trimmed = line.trim();

      // Omitir tablas tecnicas de distribucion y bloques de checksums para el usuario
      if (trimmed.contains('¿Qué paquete descargar?') ||
          trimmed.contains('¿Qué paquete APK descargar?') ||
          trimmed.contains('Verificación de Integridad') ||
          trimmed.contains('SHA-256 Checksums') ||
          trimmed.startsWith('| Archivo') ||
          trimmed.startsWith('|---|') ||
          trimmed.startsWith('| `')) {
        break;
      }

      if (line.isEmpty) {
        widgets.add(const SizedBox(height: 6));
        continue;
      }

      if (line.startsWith('### ')) {
        widgets.add(
          Padding(
            padding: const EdgeInsets.only(top: 8, bottom: 4),
            child: Text(
              line.substring(4).trim(),
              style: theme.textTheme.titleSmall?.copyWith(
                fontWeight: FontWeight.bold,
                color: theme.colorScheme.primary,
              ),
            ),
          ),
        );
      } else if (line.startsWith('## ')) {
        widgets.add(
          Padding(
            padding: const EdgeInsets.only(top: 10, bottom: 6),
            child: Text(
              line.substring(3).trim(),
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        );
      } else if (line.startsWith('# ')) {
        widgets.add(
          Padding(
            padding: const EdgeInsets.only(top: 12, bottom: 6),
            child: Text(
              line.substring(2).trim(),
              style: theme.textTheme.headlineSmall?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        );
      } else if (line.startsWith('- ') || line.startsWith('* ')) {
        final content = line.substring(2).trim();
        widgets.add(
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 3),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  margin: const EdgeInsets.only(top: 6, right: 8),
                  width: 6,
                  height: 6,
                  decoration: BoxDecoration(
                    color: theme.colorScheme.primary,
                    shape: BoxShape.circle,
                  ),
                ),
                Expanded(
                  child: _buildRichInline(content, theme),
                ),
              ],
            ),
          ),
        );
      } else {
        widgets.add(
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 2),
            child: _buildRichInline(line, theme),
          ),
        );
      }
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: widgets,
    );
  }

  Widget _buildRichInline(String text, ThemeData theme) {
    final spans = <TextSpan>[];
    final parts = text.split('**');

    for (int i = 0; i < parts.length; i++) {
      final part = parts[i];
      if (part.isEmpty) continue;
      final isBold = i % 2 == 1;

      spans.add(
        TextSpan(
          text: part,
          style: TextStyle(
            fontWeight: isBold ? FontWeight.bold : FontWeight.normal,
            color: isBold ? theme.colorScheme.onSurface : theme.colorScheme.onSurfaceVariant,
            height: 1.4,
            fontSize: 13.5,
          ),
        ),
      );
    }

    return Text.rich(TextSpan(children: spans));
  }
}
