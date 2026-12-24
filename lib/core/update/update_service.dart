import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'update_model.dart';

/// Token para permitir cancelar descargas en curso
class CancellationToken {
  bool _isCancelled = false;
  bool get isCancelled => _isCancelled;

  void cancel() {
    _isCancelled = true;
  }
}

/// Servicio integral para actualización In-App (OTA Updater) desde GitHub Releases
/// con autodetección de arquitectura de procesador (ABIs).
class UpdateService extends ChangeNotifier {
  static final UpdateService instance = UpdateService._();
  UpdateService._();

  static const String githubOwner = 'NetOpsSolutions';
  static const String githubRepo = 'Berea_Interlineal';
  static const String fallbackVersion = '1.5.0';
  static const int fallbackBuildNumber = 11;
  static const String fcmUpdateTopic = 'berea_updates';
  static const String _prefMandatoryReleaseKey = 'logos_cached_mandatory_release_v1';
  static const String _prefLastLaunchedVersionKey = 'logos_last_launched_version_v1';
  static const String _prefWhatsNewShownVersionKey = 'logos_whats_new_shown_version_v1';
  static const String _prefPendingWhatsNewKey = 'logos_pending_whats_new_notes_v1';

  /// Token opcional de GitHub para repositorios privados o rate limits ampliados.
  /// Se puede suministrar por variable de compilación (--dart-define=GITHUB_TOKEN=...)
  /// o asignando directamente `UpdateService.instance.githubToken = '...'`.
  String? githubToken = const String.fromEnvironment('GITHUB_TOKEN', defaultValue: '');

  static const MethodChannel _channel = MethodChannel('com.netopssolutions.berea_interlineal/updater');

  final StreamController<AppReleaseInfo> _notificationTapController =
      StreamController<AppReleaseInfo>.broadcast();
  bool _bridgeInitialized = false;
  String? _lastNotifiedTag;

  Stream<AppReleaseInfo> get onNotificationTapStream => _notificationTapController.stream;

  /// Inicializa el puente bidireccional con Android para capturar pulsaciones
  /// en la notificación del Centro de Notificaciones del sistema operativo.
  void initializeNotificationBridge() {
    if (_bridgeInitialized || kIsWeb || !Platform.isAndroid) return;
    _bridgeInitialized = true;
    _channel.setMethodCallHandler((call) async {
      if (call.method == 'onUpdateNotificationTapped') {
        final rawPayload = call.arguments?.toString() ?? '';
        // Consumir también el pendiente nativo para evitar duplicados
        try {
          await _channel.invokeMethod<String>('consumePendingUpdatePayload');
        } catch (_) {}
        final release = await _decodeNotificationPayload(rawPayload);
        if (release != null) {
          _notificationTapController.add(release);
        }
      }
    });
  }

  Future<AppReleaseInfo?> _decodeNotificationPayload(String? rawPayload) async {
    if (rawPayload != null && rawPayload.trim().isNotEmpty) {
      try {
        final decoded = jsonDecode(rawPayload);
        if (decoded is Map) {
          final map = Map<String, dynamic>.from(decoded);
          final arch = await getDeviceArchitecture();

          if (map['fromPush'] == true) {
            return await _hydratePushRelease(map, arch);
          }

          return AppReleaseInfo.fromPersistedMap(
            map,
            deviceArch: arch,
          );
        }
      } catch (e) {
        debugPrint('[UpdateService] Error decodificando payload OTA: $e');
      }
    }
    return _lastResult?.releaseInfo;
  }

  /// Cuando el usuario pulsa una notificación Push de Firebase (FCM), consulta
  /// la release real en GitHub para resolver los instaladores APK exactos para la ABI,
  /// preservando la política obligatoria anunciada por el push.
  Future<AppReleaseInfo> _hydratePushRelease(
    Map<String, dynamic> pushMap,
    DeviceArchitecture arch,
  ) async {
    final rawTag = pushMap['tagName']?.toString().trim() ?? '';
    final rawVer = pushMap['version']?.toString().trim() ??
        rawTag.replaceFirst(RegExp(r'^[vV]'), '');
    final pushMandatory = pushMap['isMandatory'] == true ||
        pushMap['mandatory'] == true ||
        pushMap['mandatory']?.toString().toLowerCase() == 'true';
    final pushMinVer = pushMap['minSupportedVersion']?.toString().trim() ??
        pushMap['minVersion']?.toString().trim();

    try {
      final checkRes = await checkForUpdates(isManual: true);
      final ghRelease = checkRes.releaseInfo;
      // Solo adoptar la release de GitHub si corresponde a la versión anunciada por el push
      // (o una aún más nueva) y es más reciente que la instalada, evitando que el caché
      // de GitHub sobrescriba un push recién publicado con una versión anterior.
      final ghMatchesOrExceedsPush = ghRelease != null &&
          isRemoteVersionNewer(_cachedVersion, ghRelease.version) &&
          (rawVer.isEmpty || !isRemoteVersionNewer(ghRelease.version, rawVer));
      if (ghMatchesOrExceedsPush) {
        final merged = ghRelease.copyWithPolicy(
          isMandatory: ghRelease.isMandatory || pushMandatory,
          minSupportedVersion: ghRelease.minSupportedVersion ??
              ((pushMinVer != null && pushMinVer.isNotEmpty) ? pushMinVer : null),
        );
        await cacheMandatoryReleaseIfNeeded(merged);
        return merged;
      }
    } catch (e) {
      debugPrint('[UpdateService] No se pudo hidratar push desde GitHub: $e');
    }

    // Fallback si está offline o si el CDN de GitHub aún no propagó el release del push
    final cleanTag = rawTag.isNotEmpty ? rawTag : (rawVer.isNotEmpty ? 'v$rawVer' : 'Nueva versión');
    final notes = pushMap['notesPreview']?.toString().trim() ??
        pushMap['releaseNotes']?.toString().trim() ??
        'Hay una actualización disponible en GitHub Releases.';
    final fallback = AppReleaseInfo(
      tagName: cleanTag,
      version: rawVer.isNotEmpty ? rawVer : cleanTag.replaceFirst(RegExp(r'^[vV]'), ''),
      title: pushMap['title']?.toString().trim().isNotEmpty == true
          ? pushMap['title'].toString().trim()
          : 'Berea Interlineal $cleanTag',
      releaseNotes: notes,
      publishedAt: DateTime.now(),
      htmlUrl: 'https://github.com/$githubOwner/$githubRepo/releases/latest',
      isPrerelease: false,
      isMandatory: pushMandatory,
      minSupportedVersion: (pushMinVer != null && pushMinVer.isNotEmpty) ? pushMinVer : null,
      apkAssets: const [],
      targetArchitecture: arch,
    );
    await cacheMandatoryReleaseIfNeeded(fallback);
    return fallback;
  }

  /// Asegura la suscripción al tópico FCM `berea_updates` en Android.
  Future<bool> ensureFcmSubscribed() async {
    if (kIsWeb || !Platform.isAndroid) return false;
    try {
      final res = await _channel.invokeMethod<bool>('ensureFcmSubscribed');
      return res ?? false;
    } catch (e) {
      debugPrint('[UpdateService] Error asegurando suscripción FCM: $e');
      return false;
    }
  }

  /// Programa el recordatorio periódico en segundo plano cada ~12 horas (WorkManager).
  Future<bool> ensurePeriodicReminderScheduled() async {
    if (kIsWeb || !Platform.isAndroid) return false;
    try {
      final res = await _channel.invokeMethod<bool>('ensurePeriodicReminderScheduled');
      return res ?? false;
    } catch (e) {
      debugPrint('[UpdateService] Error programando recordatorio 12h: $e');
      return false;
    }
  }

  /// Dispara la pre-descarga silenciosa condicionada a Wi-Fi (sin consumir datos móviles).
  Future<bool> triggerWifiPreloadIfAvailable() async {
    if (kIsWeb || !Platform.isAndroid) return false;
    try {
      final res = await _channel.invokeMethod<bool>('enqueueWifiPreloadNow');
      return res ?? false;
    } catch (e) {
      debugPrint('[UpdateService] Error solicitando pre-descarga Wi-Fi: $e');
      return false;
    }
  }

  /// Indica si el teléfono está conectado actualmente a una red Wi-Fi sin medición.
  Future<bool> isOnUnmeteredWifi() async {
    if (kIsWeb || !Platform.isAndroid) return false;
    try {
      final res = await _channel.invokeMethod<bool>('isOnUnmeteredWifi');
      return res ?? false;
    } catch (_) {
      return false;
    }
  }

  /// Retorna la metadata del APK pre-descargado y verificado con SHA-256 en caché
  /// únicamente si coincide exactamente con [targetVersion] y el archivo existe en disco.
  Future<Map<String, dynamic>?> getPreloadedApkForVersion(String targetVersion) async {
    if (kIsWeb || !Platform.isAndroid) return null;
    try {
      final raw = await _channel.invokeMapMethod<String, dynamic>('getPreloadedApkInfo');
      if (raw == null) return null;
      final storedVer = (raw['version']?.toString() ?? '')
          .trim()
          .replaceFirst(RegExp(r'^[vV]'), '');
      final cleanTarget = targetVersion.trim().replaceFirst(RegExp(r'^[vV]'), '');
      final path = raw['path']?.toString() ?? '';
      if (storedVer.isEmpty || cleanTarget.isEmpty || storedVer != cleanTarget) {
        return null;
      }
      if (path.isEmpty || !await File(path).exists()) {
        return null;
      }
      return raw;
    } catch (e) {
      debugPrint('[UpdateService] Error consultando APK pre-descargado: $e');
      return null;
    }
  }

  /// Limpia la caché local del APK pre-descargado.
  Future<void> clearPreloadedApk({bool deleteFile = true}) async {
    if (kIsWeb || !Platform.isAndroid) return;
    try {
      await _channel.invokeMethod<bool>('clearPreloadedApkInfo', {'deleteFile': deleteFile});
    } catch (_) {}
  }

  /// Guarda las notas de la versión a punto de instalarse para mostrarlas automáticamente
  /// en la pantalla de «🎉 Novedades» la primera vez que el usuario abra la nueva versión.
  Future<void> savePendingWhatsNewNotes(AppReleaseInfo release) async {
    if (release.isDemo) return;
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(
        _prefPendingWhatsNewKey,
        jsonEncode({
          'version': release.version.trim().replaceFirst(RegExp(r'^[vV]'), ''),
          'tagName': release.tagName,
          'title': release.title,
          'releaseNotes': release.releaseNotes,
        }),
      );
    } catch (e) {
      debugPrint('[UpdateService] Error guardando notas pendientes de Novedades: $e');
    }
  }

  /// Detecta si el usuario acaba de actualizar desde una versión anterior y retorna
  /// las notas de la nueva versión (una sola vez por versión) para mostrar la pantalla
  /// automática de «🎉 Novedades».
  Future<Map<String, String>?> checkAndConsumeWhatsNewAfterUpgrade({
    String? overrideCurrentVersion,
  }) async {
    final currentVer = (overrideCurrentVersion ?? await getAppVersion())
        .trim()
        .replaceFirst(RegExp(r'^[vV]'), '');
    if (currentVer.isEmpty) return null;

    try {
      final prefs = await SharedPreferences.getInstance();
      final lastLaunched = (prefs.getString(_prefLastLaunchedVersionKey) ?? '')
          .trim()
          .replaceFirst(RegExp(r'^[vV]'), '');
      final alreadyShownVer = (prefs.getString(_prefWhatsNewShownVersionKey) ?? '')
          .trim()
          .replaceFirst(RegExp(r'^[vV]'), '');

      await prefs.setString(_prefLastLaunchedVersionKey, currentVer);

      // Si es una instalación limpia inicial (no había versión previa) o ya se mostró, salir
      if (lastLaunched.isEmpty ||
          !isRemoteVersionNewer(lastLaunched, currentVer) ||
          alreadyShownVer == currentVer) {
        return null;
      }

      await prefs.setString(_prefWhatsNewShownVersionKey, currentVer);
      await clearCachedMandatoryRelease();
      await clearPreloadedApk(deleteFile: true);

      // 1. Buscar notas guardadas por Flutter justo antes de instalar
      final rawPending = prefs.getString(_prefPendingWhatsNewKey);
      if (rawPending != null && rawPending.trim().isNotEmpty) {
        try {
          final decoded = jsonDecode(rawPending);
          if (decoded is Map) {
            final pendingVer = (decoded['version']?.toString() ?? '')
                .trim()
                .replaceFirst(RegExp(r'^[vV]'), '');
            final pendingNotes = decoded['releaseNotes']?.toString().trim() ?? '';
            if (pendingVer == currentVer && pendingNotes.isNotEmpty) {
              await prefs.remove(_prefPendingWhatsNewKey);
              return {
                'version': currentVer,
                'tagName': decoded['tagName']?.toString().trim().isNotEmpty == true
                    ? decoded['tagName'].toString().trim()
                    : 'v$currentVer',
                'title': decoded['title']?.toString().trim().isNotEmpty == true
                    ? decoded['title'].toString().trim()
                    : 'Berea Interlineal v$currentVer',
                'releaseNotes': pendingNotes,
              };
            }
          }
        } catch (_) {}
      }

      // 2. Buscar notas guardadas por la pre-descarga nativa en segundo plano
      if (!kIsWeb && Platform.isAndroid) {
        try {
          final nativeNotes = await _channel.invokeMapMethod<String, dynamic>(
            'getPreloadedReleaseNotes',
            {'version': currentVer},
          );
          if (nativeNotes != null) {
            final notes = nativeNotes['releaseNotes']?.toString().trim() ?? '';
            if (notes.isNotEmpty) {
              return {
                'version': currentVer,
                'tagName': nativeNotes['tagName']?.toString() ?? 'v$currentVer',
                'title': nativeNotes['title']?.toString() ?? 'Berea Interlineal v$currentVer',
                'releaseNotes': notes,
              };
            }
          }
        } catch (_) {}
      }

      // 3. Fallback elegante offline
      return {
        'version': currentVer,
        'tagName': 'v$currentVer',
        'title': 'Berea Interlineal v$currentVer',
        'releaseNotes':
            '## ✨ Actualización completada con éxito\n- Berea Interlineal se ha actualizado a la versión **v$currentVer**.\n- Todas tus notas, marcadores, resaltados y posición de lectura se conservaron intactos.',
      };
    } catch (e) {
      debugPrint('[UpdateService] Error evaluando pantalla de Novedades: $e');
      return null;
    }
  }

  /// Persiste en caché local una actualización obligatoria para que no pueda evadirse
  /// cerrando o reiniciando la app hasta que el usuario instale la nueva versión.
  Future<void> cacheMandatoryReleaseIfNeeded(AppReleaseInfo release) async {
    await getAppVersion();
    if (release.isDemo) return;
    if (!release.isMandatoryForVersion(_cachedVersion, isRemoteVersionNewer)) {
      return;
    }
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_prefMandatoryReleaseKey, jsonEncode(release.toMap()));
    } catch (e) {
      debugPrint('[UpdateService] Error guardando caché de actualización obligatoria: $e');
    }
  }

  /// Limpia cualquier bloqueo pendiente de actualización obligatoria (nativo + Flutter).
  Future<void> clearCachedMandatoryRelease() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove(_prefMandatoryReleaseKey);
    } catch (_) {}
    if (!kIsWeb && Platform.isAndroid) {
      try {
        await _channel.invokeMethod<bool>('clearPendingMandatoryPush');
      } catch (_) {}
    }
  }

  /// Verifica si existe una actualización obligatoria pendiente (recibida por push FCM
  /// en segundo plano o detectada previamente por GitHub) que siga siendo más nueva
  /// que la versión instalada actualmente.
  Future<AppReleaseInfo?> getPendingMandatoryRelease() async {
    await getAppVersion();
    final arch = await getDeviceArchitecture();

    // 1. Revisar push FCM obligatorio recibido en segundo plano en SharedPreferences nativo
    if (!kIsWeb && Platform.isAndroid) {
      try {
        final rawNativePush = await _channel.invokeMethod<String>('getPendingMandatoryPush');
        if (rawNativePush != null && rawNativePush.trim().isNotEmpty) {
          final decoded = jsonDecode(rawNativePush);
          if (decoded is Map) {
            final map = Map<String, dynamic>.from(decoded);
            final pushVersion = map['version']?.toString().trim() ??
                (map['tagName']?.toString().trim() ?? '').replaceFirst(RegExp(r'^[vV]'), '');
            if (pushVersion.isNotEmpty && !isRemoteVersionNewer(_cachedVersion, pushVersion)) {
              // El usuario ya instaló la actualización obligatoria -> limpiar estado
              await clearCachedMandatoryRelease();
              return null;
            }
            final hydrated = await _hydratePushRelease(map, arch);
            if (hydrated.isMandatoryForVersion(_cachedVersion, isRemoteVersionNewer)) {
              return hydrated;
            } else {
              await clearCachedMandatoryRelease();
              return null;
            }
          }
        }
      } catch (e) {
        debugPrint('[UpdateService] Error leyendo push obligatorio nativo: $e');
      }
    }

    // 2. Revisar caché local de actualización obligatoria guardada por Flutter
    try {
      final prefs = await SharedPreferences.getInstance();
      final rawCached = prefs.getString(_prefMandatoryReleaseKey);
      if (rawCached != null && rawCached.trim().isNotEmpty) {
        final decoded = jsonDecode(rawCached);
        if (decoded is Map) {
          final cached = AppReleaseInfo.fromPersistedMap(
            Map<String, dynamic>.from(decoded),
            deviceArch: arch,
          );
          if (cached.isMandatoryForVersion(_cachedVersion, isRemoteVersionNewer)) {
            if (cached.apkAssets.isEmpty) {
              // Intentar refrescar assets desde GitHub si ahora hay red
              final res = await checkForUpdates(isManual: true);
              if (res.releaseInfo != null &&
                  res.releaseInfo!.isMandatoryForVersion(_cachedVersion, isRemoteVersionNewer)) {
                return res.releaseInfo!;
              }
            }
            return cached;
          } else {
            await clearCachedMandatoryRelease();
          }
        }
      }
    } catch (e) {
      debugPrint('[UpdateService] Error leyendo caché de actualización obligatoria: $e');
    }

    return null;
  }

  /// Consume cualquier intención pendiente cuando la app se abrió desde cero
  /// al pulsar la notificación de actualización en la barra de estado de Android.
  Future<AppReleaseInfo?> consumePendingNotificationRelease() async {
    initializeNotificationBridge();
    if (kIsWeb || !Platform.isAndroid) return null;
    try {
      final rawPayload = await _channel.invokeMethod<String>('consumePendingUpdatePayload');
      if (rawPayload != null && rawPayload.isNotEmpty) {
        return await _decodeNotificationPayload(rawPayload);
      }
    } catch (e) {
      debugPrint('[UpdateService] Error consumiendo payload OTA pendiente: $e');
    }
    return null;
  }

  /// Verifica si las notificaciones del sistema están activas en Android.
  Future<bool> areNotificationsEnabled() async {
    if (!kIsWeb && Platform.isAndroid) {
      try {
        final res = await _channel.invokeMethod<bool>('areNotificationsEnabled');
        return res ?? false;
      } catch (_) {}
    }
    return false;
  }

  /// Solicita permiso POST_NOTIFICATIONS en Android 13+ si aún no fue concedido.
  Future<bool> requestNotificationPermissionIfNeeded() async {
    if (!kIsWeb && Platform.isAndroid) {
      try {
        final enabled = await areNotificationsEnabled();
        if (enabled) return true;
        final res = await _channel.invokeMethod<bool>('requestNotificationPermission');
        return res ?? false;
      } catch (e) {
        debugPrint('[UpdateService] Error solicitando permiso de notificaciones: $e');
      }
    }
    return false;
  }

  /// Publica una notificación nativa en el Centro de Notificaciones de Android
  /// para que el usuario pueda pulsarla, ver las notas de la versión y confirmar descarga.
  Future<bool> showSystemUpdateNotification(
    AppReleaseInfo release, {
    bool force = false,
  }) async {
    initializeNotificationBridge();
    if (kIsWeb || !Platform.isAndroid) return false;
    if (!force && _lastNotifiedTag == release.tagName) return true;

    try {
      final hasPerm = await requestNotificationPermissionIfNeeded();
      if (!hasPerm) return false;

      final isMandatory = release.isMandatoryForVersion(_cachedVersion, isRemoteVersionNewer);
      final preloaded = await getPreloadedApkForVersion(release.version);
      final payloadJson = jsonEncode(release.toMap());
      final shown = await _channel.invokeMethod<bool>('showUpdateNotification', {
        'tagName': release.tagName,
        'version': release.version,
        'abi': release.apkAbi,
        'size': release.formattedApkSize,
        'notesPreview': release.plainNotesPreview,
        'payloadJson': payloadJson,
        'isMandatory': isMandatory,
        'isPreloaded': preloaded != null,
      });
      if (shown == true && !release.isDemo) {
        _lastNotifiedTag = release.tagName;
      }
      return shown ?? false;
    } catch (e) {
      debugPrint('[UpdateService] Error mostrando notificación del sistema: $e');
      return false;
    }
  }

  /// Limpia la notificación activa del Centro de Notificaciones de Android.
  Future<void> cancelSystemUpdateNotification() async {
    if (kIsWeb || !Platform.isAndroid) return;
    try {
      await _channel.invokeMethod<bool>('cancelUpdateNotification');
    } catch (_) {}
  }

  String _cachedVersion = fallbackVersion;
  int _cachedBuildNumber = fallbackBuildNumber;
  bool _versionQueried = false;

  DeviceArchitecture? _cachedArchitecture;

  String? _lastReleasesEtag;
  AppReleaseInfo? _cachedLatestRelease;
  DateTime? _lastCheckTime;

  DateTime? get lastCheckTime => _lastCheckTime;

  /// Indica si es seguro realizar una comprobación automática silenciosa
  /// respetando una ventana de enfriamiento (cooldown de 5 minutos por defecto)
  /// para evitar bloqueos por tasa de peticiones de GitHub (60 req/h).
  bool canCheckSilently({Duration minCooldown = const Duration(minutes: 5)}) {
    if (_lastCheckTime == null) return true;
    return DateTime.now().difference(_lastCheckTime!) >= minCooldown;
  }

  UpdateStatus _status = UpdateStatus.idle;
  UpdateCheckResult? _lastResult;
  DownloadProgress? _currentProgress;

  UpdateStatus get status => _status;
  UpdateCheckResult? get lastResult => _lastResult;
  DownloadProgress? get currentProgress => _currentProgress;
  String get currentVersion => _cachedVersion;
  int get currentBuildNumber => _cachedBuildNumber;
  DeviceArchitecture? get currentArchitecture => _cachedArchitecture;

  /// Detecta y obtiene la arquitectura nativa del procesador del dispositivo móvil
  Future<DeviceArchitecture> getDeviceArchitecture() async {
    if (_cachedArchitecture != null) return _cachedArchitecture!;

    if (!kIsWeb && Platform.isAndroid) {
      try {
        final res = await _channel.invokeMapMethod<String, dynamic>('getDeviceArchitecture');
        if (res != null) {
          _cachedArchitecture = DeviceArchitecture.fromMap(res);
          return _cachedArchitecture!;
        }
      } catch (e) {
        debugPrint('[UpdateService] Error consultando arquitectura nativa: $e');
      }
    }

    _cachedArchitecture = DeviceArchitecture.generic();
    return _cachedArchitecture!;
  }

  /// Obtiene la versión actual de la aplicación desde la plataforma nativa
  Future<String> getAppVersion() async {
    if (_versionQueried) return _cachedVersion;

    if (!kIsWeb && Platform.isAndroid) {
      try {
        final res = await _channel.invokeMapMethod<String, dynamic>('getAppVersion');
        if (res != null) {
          final vName = res['versionName'] as String?;
          final vCode = (res['versionCode'] as num?)?.toInt();
          if (vName != null && vName.isNotEmpty) {
            _cachedVersion = vName;
          }
          if (vCode != null && vCode > 0) {
            _cachedBuildNumber = vCode;
          }
          _versionQueried = true;
          return _cachedVersion;
        }
      } catch (e) {
        debugPrint('[UpdateService] Error consultando versión nativa: $e');
      }
    }

    _cachedVersion = fallbackVersion;
    _cachedBuildNumber = fallbackBuildNumber;
    _versionQueried = true;
    return _cachedVersion;
  }

  /// Consulta la API de GitHub Releases para verificar si hay una nueva versión
  /// y autoselecciona el paquete APK que coincide con la arquitectura de la CPU.
  Future<UpdateCheckResult> checkForUpdates({bool isManual = false}) async {
    // Si es comprobación automática silenciosa y no ha vencido el cooldown, retornar último resultado conocido
    if (!isManual && !canCheckSilently(minCooldown: const Duration(minutes: 5)) && _lastResult != null) {
      return _lastResult!;
    }

    _status = UpdateStatus.checking;
    notifyListeners();

    await getAppVersion();
    final deviceArch = await getDeviceArchitecture();
    _lastCheckTime = DateTime.now();

    final url = Uri.parse('https://api.github.com/repos/$githubOwner/$githubRepo/releases?per_page=5');

    try {
      final client = HttpClient();
      client.connectionTimeout = const Duration(seconds: 12);

      final request = await client.getUrl(url);
      request.headers.set(HttpHeaders.acceptHeader, 'application/vnd.github.v3+json');
      request.headers.set(HttpHeaders.userAgentHeader, 'BereaInterlineal-MobileApp/1.0');
      if (githubToken != null && githubToken!.isNotEmpty) {
        request.headers.set(HttpHeaders.authorizationHeader, 'Bearer $githubToken');
      }
      // Cabecera condicional ETag: si nada cambió en GitHub, responde HTTP 304 con coste 0 en el Rate Limit
      if (_lastReleasesEtag != null && _lastReleasesEtag!.isNotEmpty && !isManual) {
        request.headers.set(HttpHeaders.ifNoneMatchHeader, _lastReleasesEtag!);
      }

      final response = await request.close().timeout(const Duration(seconds: 12));
      final responseBody = await response.transform(utf8.decoder).join();

      if (response.statusCode == 304) {
        // HTTP 304 Not Modified: GitHub confirma que no hay releases nuevas.
        // ¡Esta respuesta NO cuenta contra el límite de 60 peticiones/hora de GitHub!
        final cached = _cachedLatestRelease;
        final res = UpdateCheckResult(
          status: UpdateStatus.upToDate,
          currentVersion: _cachedVersion,
          releaseInfo: cached,
          deviceArchitecture: deviceArch,
          message: 'Berea Interlineal está actualizado a la última versión disponible (v$_cachedVersion).',
        );
        _lastResult = res;
        _status = UpdateStatus.upToDate;
        notifyListeners();
        return res;
      } else if (response.statusCode == 200) {
        _lastReleasesEtag = response.headers.value(HttpHeaders.etagHeader);
        final dynamic decoded = jsonDecode(responseBody);
        AppReleaseInfo? release;

        if (decoded is List && decoded.isNotEmpty) {
          // Seleccionar la release de mayor versión semántica entre las publicaciones recientes
          for (final item in decoded) {
            if (item is Map<String, dynamic>) {
              final isDraft = item['draft'] as bool? ?? false;
              if (isDraft) continue;
              final isPrerelease = item['prerelease'] as bool? ?? false;
              if (isPrerelease) continue;

              final candidate = AppReleaseInfo.fromGitHubJson(item, deviceArch: deviceArch);
              if (release == null) {
                release = candidate;
              } else if (isRemoteVersionNewer(release.version, candidate.version)) {
                release = candidate;
              }
            }
          }
          _cachedLatestRelease = release;
        } else if (decoded is Map<String, dynamic>) {
          release = AppReleaseInfo.fromGitHubJson(decoded, deviceArch: deviceArch);
          _cachedLatestRelease = release;
        }

        if (release == null) {
          final res = UpdateCheckResult(
            status: UpdateStatus.noReleases,
            currentVersion: _cachedVersion,
            deviceArchitecture: deviceArch,
            message: 'No se encontraron publicaciones de versiones en el repositorio.',
          );
          _lastResult = res;
          _status = UpdateStatus.noReleases;
          notifyListeners();
          return res;
        }

        if (release.apkAssets.isEmpty) {
          final res = UpdateCheckResult(
            status: UpdateStatus.noReleases,
            currentVersion: _cachedVersion,
            releaseInfo: release,
            deviceArchitecture: deviceArch,
            message: 'Hay una versión publicada (${release.tagName}), pero no contiene instaladores APK adjuntos.',
          );
          _lastResult = res;
          _status = UpdateStatus.noReleases;
          notifyListeners();
          return res;
        }

        final isNewer = isRemoteVersionNewer(_cachedVersion, release.version);

        if (isNewer) {
          await cacheMandatoryReleaseIfNeeded(release);
          if (release.hasCompatibleApk) {
            final chosenApk = release.selectedApk!;
            final res = UpdateCheckResult(
              status: UpdateStatus.updateAvailable,
              currentVersion: _cachedVersion,
              releaseInfo: release,
              deviceArchitecture: deviceArch,
              message: '¡Nueva versión ${release.tagName} compatible con tu arquitectura (${chosenApk.abi})!',
            );
            _lastResult = res;
            _status = UpdateStatus.updateAvailable;
            notifyListeners();
            return res;
          } else {
            // Existe nueva versión, pero ninguno de sus APKs es compatible con el procesador del usuario
            final res = UpdateCheckResult(
              status: UpdateStatus.incompatibleArchitecture,
              currentVersion: _cachedVersion,
              releaseInfo: release,
              deviceArchitecture: deviceArch,
              message: 'Hay una versión ${release.tagName} disponible, pero ningún archivo publicado es compatible con tu procesador (${deviceArch.readableName}).',
            );
            _lastResult = res;
            _status = UpdateStatus.incompatibleArchitecture;
            notifyListeners();
            return res;
          }
        } else {
          // Solo limpiar un bloqueo obligatorio en caché si la versión instalada ya cumple
          // con la versión obligatoria pendiente (protege frente a retraso de propagación de GitHub).
          final res = UpdateCheckResult(
            status: UpdateStatus.upToDate,
            currentVersion: _cachedVersion,
            releaseInfo: release,
            deviceArchitecture: deviceArch,
            message: 'Berea Interlineal está actualizado a la última versión disponible (v$_cachedVersion).',
          );
          _lastResult = res;
          _status = UpdateStatus.upToDate;
          notifyListeners();
          return res;
        }
      } else if (response.statusCode == 404) {
        final res = UpdateCheckResult(
          status: UpdateStatus.noReleases,
          currentVersion: _cachedVersion,
          deviceArchitecture: deviceArch,
          message: 'No se encontraron actualizaciones en GitHub. Si el repositorio es Privado, configúralo como Público en GitHub para permitir la consulta a los usuarios.',
        );
        _lastResult = res;
        _status = UpdateStatus.noReleases;
        notifyListeners();
        return res;
      } else if (response.statusCode == 403) {
        final res = UpdateCheckResult(
          status: UpdateStatus.error,
          currentVersion: _cachedVersion,
          deviceArchitecture: deviceArch,
          message: 'Límite de solicitudes de la API de GitHub alcanzado temporalmente. Inténtalo más tarde.',
        );
        _lastResult = res;
        _status = UpdateStatus.error;
        notifyListeners();
        return res;
      } else {
        final res = UpdateCheckResult(
          status: UpdateStatus.error,
          currentVersion: _cachedVersion,
          deviceArchitecture: deviceArch,
          message: 'Respuesta inesperada del servidor de actualizaciones (${response.statusCode}).',
        );
        _lastResult = res;
        _status = UpdateStatus.error;
        notifyListeners();
        return res;
      }
    } on SocketException {
      final res = UpdateCheckResult(
        status: UpdateStatus.error,
        currentVersion: _cachedVersion,
        deviceArchitecture: deviceArch,
        message: 'Sin conexión a internet. Verifica tu red e inténtalo nuevamente.',
      );
      _lastResult = res;
      _status = UpdateStatus.error;
      notifyListeners();
      return res;
    } on TimeoutException {
      final res = UpdateCheckResult(
        status: UpdateStatus.error,
        currentVersion: _cachedVersion,
        deviceArchitecture: deviceArch,
        message: 'Tiempo de espera agotado al conectar con GitHub Releases.',
      );
      _lastResult = res;
      _status = UpdateStatus.error;
      notifyListeners();
      return res;
    } catch (e) {
      final res = UpdateCheckResult(
        status: UpdateStatus.error,
        currentVersion: _cachedVersion,
        deviceArchitecture: deviceArch,
        message: 'Error al comprobar actualizaciones: $e',
      );
      _lastResult = res;
      _status = UpdateStatus.error;
      notifyListeners();
      return res;
    }
  }

  /// Compara dos cadenas de versión semántica (ej. "1.3.0" vs "1.3.1").
  /// Retorna `true` si [remote] es estrictamente mayor que [current].
  static bool isRemoteVersionNewer(String current, String remote) {
    try {
      final cleanCurrent = current.replaceFirst(RegExp(r'^[vV]'), '').trim();
      final cleanRemote = remote.replaceFirst(RegExp(r'^[vV]'), '').trim();

      final currentParts = _parseVersionParts(cleanCurrent);
      final remoteParts = _parseVersionParts(cleanRemote);

      final maxLen = currentParts.length > remoteParts.length ? currentParts.length : remoteParts.length;

      for (int i = 0; i < maxLen; i++) {
        final c = i < currentParts.length ? currentParts[i] : 0;
        final r = i < remoteParts.length ? remoteParts[i] : 0;

        if (r > c) return true;
        if (r < c) return false;
      }
      return false;
    } catch (_) {
      return false;
    }
  }

  static List<int> _parseVersionParts(String version) {
    final mainPart = version.split(RegExp(r'[+\-]')).first;
    final parts = mainPart.split('.');
    final result = <int>[];
    for (final p in parts) {
      final parsed = int.tryParse(p) ?? 0;
      result.add(parsed);
    }
    if (version.contains('+')) {
      final buildStr = version.split('+').last;
      final buildNum = int.tryParse(buildStr);
      if (buildNum != null) {
        result.add(buildNum);
      }
    }
    return result;
  }

  /// Descarga el archivo APK en segundo plano con cálculo de progreso y velocidad en tiempo real.
  Future<File?> downloadApk({
    required AppReleaseInfo release,
    required void Function(DownloadProgress) onProgress,
    required CancellationToken cancelToken,
  }) async {
    _status = UpdateStatus.downloading;
    notifyListeners();

    try {
      String cacheDirPath = '';
      if (!kIsWeb && Platform.isAndroid) {
        try {
          final res = await _channel.invokeMethod<String>('getCacheDir');
          if (res != null && res.isNotEmpty) {
            cacheDirPath = res;
          }
        } catch (_) {}
      }

      if (cacheDirPath.isEmpty) {
        cacheDirPath = Directory.systemTemp.path;
      }

      final fileName = release.apkFileName.isNotEmpty
          ? release.apkFileName
          : 'berea_interlineal_${release.version}.apk';
      final file = File('$cacheDirPath/$fileName');

      // Si ya existía un archivo descargado previamente, borrarlo para evitar residuos
      if (await file.exists()) {
        try {
          await file.delete();
        } catch (_) {}
      }

      final client = HttpClient();
      client.connectionTimeout = const Duration(seconds: 15);

      final hasToken = githubToken != null && githubToken!.isNotEmpty;
      final selectedApk = release.selectedApk;
      final apiUrl = selectedApk?.apiUrl ?? '';

      Uri targetUri;
      if (hasToken && apiUrl.isNotEmpty) {
        final apiUri = Uri.parse(apiUrl);
        final initialReq = await client.getUrl(apiUri);
        initialReq.followRedirects = false;
        initialReq.headers.set(HttpHeaders.authorizationHeader, 'Bearer $githubToken');
        initialReq.headers.set(HttpHeaders.acceptHeader, 'application/octet-stream');
        initialReq.headers.set(HttpHeaders.userAgentHeader, 'BereaInterlineal-MobileApp/1.0');

        final initialRes = await initialReq.close();
        if (initialRes.statusCode == 302 || initialRes.statusCode == 301) {
          final redirectLocation = initialRes.headers.value(HttpHeaders.locationHeader);
          if (redirectLocation != null && redirectLocation.isNotEmpty) {
            targetUri = Uri.parse(redirectLocation);
          } else {
            targetUri = Uri.parse(release.apkDownloadUrl);
          }
        } else if (initialRes.statusCode == 200) {
          targetUri = apiUri;
        } else {
          throw Exception('Error del servidor de releases de GitHub (${initialRes.statusCode})');
        }
      } else {
        targetUri = Uri.parse(release.apkDownloadUrl);
      }

      final request = await client.getUrl(targetUri);
      request.followRedirects = true;
      request.maxRedirects = 8;
      request.headers.set(HttpHeaders.acceptHeader, 'application/octet-stream');
      request.headers.set(HttpHeaders.userAgentHeader, 'BereaInterlineal-MobileApp/1.0');

      final response = await request.close();
      if (response.statusCode != 200) {
        throw Exception('El servidor respondió con código HTTP ${response.statusCode}');
      }

      final totalBytes = response.contentLength;
      int receivedBytes = 0;

      final sink = file.openWrite();

      final stopwatch = Stopwatch()..start();
      int lastBytesSample = 0;
      double speed = 0.0;
      DateTime lastSampleTime = DateTime.now();

      await for (final chunk in response) {
        if (cancelToken.isCancelled) {
          await sink.close();
          if (await file.exists()) {
            await file.delete();
          }
          _status = UpdateStatus.idle;
          notifyListeners();
          return null;
        }

        sink.add(chunk);
        receivedBytes += chunk.length;

        final now = DateTime.now();
        final elapsedMs = now.difference(lastSampleTime).inMilliseconds;
        if (elapsedMs >= 400) {
          final bytesDiff = receivedBytes - lastBytesSample;
          speed = (bytesDiff / (elapsedMs / 1000.0));
          lastBytesSample = receivedBytes;
          lastSampleTime = now;
        }

        final double prog = totalBytes > 0 ? (receivedBytes / totalBytes).clamp(0.0, 1.0) : 0.0;
        final p = DownloadProgress(
          receivedBytes: receivedBytes,
          totalBytes: totalBytes,
          progress: prog,
          speedBytesPerSec: speed,
        );
        _currentProgress = p;
        onProgress(p);
      }

      await sink.close();
      stopwatch.stop();

      _status = UpdateStatus.downloadCompleted;
      notifyListeners();
      return file;
    } catch (e) {
      _status = UpdateStatus.error;
      notifyListeners();
      rethrow;
    }
  }

  /// Comprueba si la aplicación tiene permiso para instalar paquetes desconocidos en Android 8.0+.
  Future<bool> canRequestPackageInstalls() async {
    if (!kIsWeb && Platform.isAndroid) {
      try {
        final res = await _channel.invokeMethod<bool>('canRequestPackageInstalls');
        return res ?? true;
      } catch (e) {
        debugPrint('[UpdateService] Error comprobando permisos de instalación: $e');
        return true;
      }
    }
    return false;
  }

  /// Abre los Ajustes del sistema operativo para otorgar permiso de instalación desconocida.
  Future<bool> openInstallPermissionSettings() async {
    if (!kIsWeb && Platform.isAndroid) {
      try {
        final res = await _channel.invokeMethod<bool>('openInstallPermissionSettings');
        return res ?? false;
      } catch (e) {
        debugPrint('[UpdateService] Error abriendo ajustes de permisos: $e');
        return false;
      }
    }
    return false;
  }

  /// Invoca el instalador nativo del paquete APK descargado.
  Future<bool> installApk(String filePath) async {
    _status = UpdateStatus.installing;
    notifyListeners();

    if (!kIsWeb && Platform.isAndroid) {
      try {
        final res = await _channel.invokeMethod<bool>('installApk', {'filePath': filePath});
        _status = UpdateStatus.idle;
        notifyListeners();
        return res ?? false;
      } catch (e) {
        _status = UpdateStatus.error;
        notifyListeners();
        debugPrint('[UpdateService] Error invocando instalador nativo: $e');
        rethrow;
      }
    } else {
      _status = UpdateStatus.idle;
      notifyListeners();
      throw UnsupportedError('La instalación directa de APK solo es compatible con Android.');
    }
  }

  /// Abre una URL externa en el navegador del sistema o aplicación asociada (Android e iOS).
  Future<bool> openUrl(String url) async {
    if (url.trim().isEmpty) return false;
    try {
      if (!kIsWeb && (Platform.isAndroid || Platform.isIOS)) {
        final res = await _channel.invokeMethod<bool>('openUrl', {'url': url});
        if (res == true) return true;
      }
    } catch (e) {
      debugPrint('[UpdateService] Error abriendo enlace externo: $e');
    }
    return false;
  }

  /// Proporciona una release simulada multi-arquitectura para demostración y verificación de UI.
  AppReleaseInfo getSimulatedDemoRelease({DeviceArchitecture? arch}) {
    final targetArch = arch ?? _cachedArchitecture ?? DeviceArchitecture.generic();

    final assets = [
      const ReleaseApkAsset(
        fileName: 'berea_interlineal_1.5.0_arm64-v8a.apk',
        downloadUrl: 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/download/v1.5.0/berea_interlineal_1.5.0_arm64-v8a.apk',
        sizeBytes: 63200000, // ~60.3 MB
        abi: 'arm64-v8a',
      ),
      const ReleaseApkAsset(
        fileName: 'berea_interlineal_1.5.0_armeabi-v7a.apk',
        downloadUrl: 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/download/v1.5.0/berea_interlineal_1.5.0_armeabi-v7a.apk',
        sizeBytes: 60660000, // ~57.9 MB
        abi: 'armeabi-v7a',
      ),
      const ReleaseApkAsset(
        fileName: 'berea_interlineal_1.5.0_x86_64.apk',
        downloadUrl: 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/download/v1.5.0/berea_interlineal_1.5.0_x86_64.apk',
        sizeBytes: 64680000, // ~61.7 MB
        abi: 'x86_64',
      ),
      const ReleaseApkAsset(
        fileName: 'berea_interlineal_1.5.0_universal.apk',
        downloadUrl: 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/download/v1.5.0/berea_interlineal_1.5.0_universal.apk',
        sizeBytes: 100300000, // ~95.7 MB
        abi: 'universal',
      ),
    ];

    const ipa = ReleaseIpaAsset(
      fileName: 'Berea_Interlineal_1.5.0.ipa',
      downloadUrl: 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/download/v1.5.0/Berea_Interlineal_1.5.0.ipa',
      sizeBytes: 58000000, // ~55.3 MB
    );

    final release = AppReleaseInfo(
      tagName: 'v1.5.0',
      version: '1.5.0',
      title: 'Berea Interlineal v1.5.0 - Edición Exegética Avanzada (Fase 4)',
      releaseNotes: '''
## 🔍 Novedades de la Versión 1.5.0 (Fase 4)

### 🔗 Referencias Cruzadas TSK (~344.000 Vínculos Offline)
- Integración completa del *Treasury of Scripture Knowledge (TSK)* ordenada por relevancia teológica.
- Filtros rápidos (Todas, Más relevantes, AT, NT, AT ↔ NT) y lectura en `QuickVerseModalSheet` con rangos y navegación encadenada sin perder tu posición.

### ⚖️ Vistas Paralelas y Comparador Multi-Versión (9 Capas Offline)
- Contrasta **RV1960**, **Literal Interlineal**, **Original Hebreo/Griego**, **Biblia del Oso (1569)**, **RV1602 (del Cántaro)**, **RV1909**, **VBL**, **Septuaginta LXX (AT)** y **KJV**.
- Layout responsivo automático: vista sincronizada apilada en móvil vertical y **Split-Screen de 2 columnas** en horizontal/tablet (**${targetArch.readableName}**).
''',
      publishedAt: DateTime.now(),
      htmlUrl: 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/latest',
      isPrerelease: false,
      isDemo: true,
      apkAssets: assets,
      ipaAsset: ipa,
    );

    release.selectBestApk(targetArch);
    return release;
  }
}
