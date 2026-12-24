import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:berea_interlineal/core/update/update_dialog.dart';
import 'package:berea_interlineal/core/update/update_model.dart';
import 'package:berea_interlineal/core/update/update_service.dart';
import 'package:berea_interlineal/core/update/whats_new_dialog.dart';

void main() {
  group('UpdateService Version Comparison', () {
    test('Correctly identifies newer patch versions', () {
      expect(UpdateService.isRemoteVersionNewer('1.3.0', '1.3.1'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('1.3.1', '1.3.2'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('1.3.1', 'v1.3.2'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('v1.3.1', '1.3.2'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('1.3.2', '1.3.2'), isFalse);
      expect(UpdateService.isRemoteVersionNewer('1.3.2', '1.3.1'), isFalse);
    });

    test('Correctly identifies minor and major version increments', () {
      expect(UpdateService.isRemoteVersionNewer('1.3.0', '1.4.0'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('1.3.5', '2.0.0'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('2.0.0', '1.9.9'), isFalse);
    });

    test('Correctly handles build numbers and suffixes', () {
      expect(UpdateService.isRemoteVersionNewer('1.3.0+4', '1.3.0+5'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('1.3.1+5', '1.3.2+6'), isTrue);
      expect(UpdateService.isRemoteVersionNewer('1.3.2+6', '1.3.2+5'), isFalse);
    });
  });

  group('DeviceArchitecture & ABI Matching', () {
    test('Deduces ABI accurately from file names', () {
      expect(ReleaseApkAsset.detectAbiFromFileName('app-arm64-v8a-release.apk'), equals('arm64-v8a'));
      expect(ReleaseApkAsset.detectAbiFromFileName('logos_k_logos_1.3.2_arm64.apk'), equals('arm64-v8a'));
      expect(ReleaseApkAsset.detectAbiFromFileName('app-armeabi-v7a-release.apk'), equals('armeabi-v7a'));
      expect(ReleaseApkAsset.detectAbiFromFileName('logos_k_logos_armv7.apk'), equals('armeabi-v7a'));
      expect(ReleaseApkAsset.detectAbiFromFileName('app-x86_64-release.apk'), equals('x86_64'));
      expect(ReleaseApkAsset.detectAbiFromFileName('logos_x86_64.apk'), equals('x86_64'));
      expect(ReleaseApkAsset.detectAbiFromFileName('app-x86-release.apk'), equals('x86'));
      expect(ReleaseApkAsset.detectAbiFromFileName('app-release.apk'), equals('universal'));
      expect(ReleaseApkAsset.detectAbiFromFileName('logos_k_logos_1.3.2.apk'), equals('universal'));
    });

    test('Device compatibility checks', () {
      const arm64Device = DeviceArchitecture(
        primaryAbi: 'arm64-v8a',
        supportedAbis: ['arm64-v8a', 'armeabi-v7a'],
      );

      expect(arm64Device.isCompatibleWith('arm64-v8a'), isTrue);
      expect(arm64Device.isCompatibleWith('armeabi-v7a'), isTrue);
      expect(arm64Device.isCompatibleWith('universal'), isTrue);
      expect(arm64Device.isCompatibleWith('x86_64'), isFalse);
      expect(arm64Device.isCompatibleWith('x86'), isFalse);

      const x86Device = DeviceArchitecture(
        primaryAbi: 'x86_64',
        supportedAbis: ['x86_64', 'x86'],
      );

      expect(x86Device.isCompatibleWith('x86_64'), isTrue);
      expect(x86Device.isCompatibleWith('x86'), isTrue);
      expect(x86Device.isCompatibleWith('arm64-v8a'), isFalse);
    });

    test('Autoselects exact matching APK for ARM 64-bit device', () {
      final assets = [
        const ReleaseApkAsset(
          fileName: 'app-armeabi-v7a-release.apk',
          downloadUrl: 'https://example.com/armv7.apk',
          sizeBytes: 39000000,
          abi: 'armeabi-v7a',
        ),
        const ReleaseApkAsset(
          fileName: 'app-x86_64-release.apk',
          downloadUrl: 'https://example.com/x86_64.apk',
          sizeBytes: 46000000,
          abi: 'x86_64',
        ),
        const ReleaseApkAsset(
          fileName: 'app-arm64-v8a-release.apk',
          downloadUrl: 'https://example.com/arm64.apk',
          sizeBytes: 42000000,
          abi: 'arm64-v8a',
        ),
      ];

      final release = AppReleaseInfo(
        tagName: 'v1.3.2',
        version: '1.3.2',
        title: 'Berea Interlineal v1.3.2',
        releaseNotes: 'Notas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        apkAssets: assets,
      );

      const arm64Device = DeviceArchitecture(
        primaryAbi: 'arm64-v8a',
        supportedAbis: ['arm64-v8a', 'armeabi-v7a'],
      );

      final selected = release.selectBestApk(arm64Device);
      expect(selected, isNotNull);
      expect(selected!.abi, equals('arm64-v8a'));
      expect(selected.fileName, equals('app-arm64-v8a-release.apk'));
    });

    test('Autoselects exact matching APK for x86_64 device (Emulator/PC)', () {
      final assets = [
        const ReleaseApkAsset(
          fileName: 'app-arm64-v8a-release.apk',
          downloadUrl: 'https://example.com/arm64.apk',
          sizeBytes: 42000000,
          abi: 'arm64-v8a',
        ),
        const ReleaseApkAsset(
          fileName: 'app-x86_64-release.apk',
          downloadUrl: 'https://example.com/x86_64.apk',
          sizeBytes: 46000000,
          abi: 'x86_64',
        ),
      ];

      final release = AppReleaseInfo(
        tagName: 'v1.3.2',
        version: '1.3.2',
        title: 'Berea Interlineal v1.3.2',
        releaseNotes: 'Notas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        apkAssets: assets,
      );

      const x86Device = DeviceArchitecture(
        primaryAbi: 'x86_64',
        supportedAbis: ['x86_64'],
      );

      final selected = release.selectBestApk(x86Device);
      expect(selected, isNotNull);
      expect(selected!.abi, equals('x86_64'));
      expect(selected.fileName, equals('app-x86_64-release.apk'));
    });

    test('Prevents downloading incompatible architecture (e.g. only ARM on x86)', () {
      final assets = [
        const ReleaseApkAsset(
          fileName: 'app-arm64-v8a-release.apk',
          downloadUrl: 'https://example.com/arm64.apk',
          sizeBytes: 42000000,
          abi: 'arm64-v8a',
        ),
      ];

      final release = AppReleaseInfo(
        tagName: 'v1.3.2',
        version: '1.3.2',
        title: 'Berea Interlineal v1.3.2',
        releaseNotes: 'Notas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        apkAssets: assets,
      );

      const x86Device = DeviceArchitecture(
        primaryAbi: 'x86_64',
        supportedAbis: ['x86_64'],
      );

      final selected = release.selectBestApk(x86Device);
      expect(selected, isNull);
      expect(release.hasCompatibleApk, isFalse);
    });

    test('Falls back to Universal APK when specific split is not present', () {
      final assets = [
        const ReleaseApkAsset(
          fileName: 'app-release.apk',
          downloadUrl: 'https://example.com/universal.apk',
          sizeBytes: 80000000,
          abi: 'universal',
        ),
      ];

      final release = AppReleaseInfo(
        tagName: 'v1.3.2',
        version: '1.3.2',
        title: 'Berea Interlineal v1.3.2',
        releaseNotes: 'Notas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        apkAssets: assets,
      );

      const armDevice = DeviceArchitecture(
        primaryAbi: 'arm64-v8a',
        supportedAbis: ['arm64-v8a'],
      );

      final selected = release.selectBestApk(armDevice);
      expect(selected, isNotNull);
      expect(selected!.abi, equals('universal'));
    });
  });

  group('Android Notification Payload & Formatters', () {
    test('formatBytes formats units accurately', () {
      expect(formatBytes(500), equals('500 B'));
      expect(formatBytes(1024 * 50), equals('50.0 KB'));
      expect(formatBytes(1024 * 1024 * 20), equals('20.0 MB'));
      expect(formatBytes(1024 * 1024 * 1024 * 2), equals('2.00 GB'));
    });

    test('DownloadProgress calculations', () {
      const p = DownloadProgress(
        receivedBytes: 25000000,
        totalBytes: 50000000,
        progress: 0.5,
        speedBytesPerSec: 2500000,
      );

      expect(p.percentFormatted, equals('50%'));
      expect(p.totalFormatted, contains('47.7 MB'));
      expect(p.speedFormatted, contains('/s'));
    });

    test('AppReleaseInfo serializes and deserializes cleanly for Android Notification tap intents', () {
      const arm64 = DeviceArchitecture(
        primaryAbi: 'arm64-v8a',
        supportedAbis: ['arm64-v8a', 'armeabi-v7a'],
      );
      final original = AppReleaseInfo(
        tagName: 'v1.3.2',
        version: '1.3.2',
        title: 'Berea Interlineal v1.3.2',
        releaseNotes: '## Novedades\n- **Lectura por capítulo completo**\n- Fuentes Ezra SIL y Cardo',
        publishedAt: DateTime.utc(2026, 10, 26, 12, 0),
        htmlUrl: 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/tag/v1.3.2',
        isPrerelease: false,
        apkAssets: const [
          ReleaseApkAsset(
            fileName: 'berea_interlineal_1.3.2_arm64-v8a.apk',
            downloadUrl: 'https://example.com/berea_interlineal_1.3.2_arm64-v8a.apk',
            sizeBytes: 43000000,
            abi: 'arm64-v8a',
          ),
        ],
      )..selectBestApk(arm64);

      expect(original.plainNotesPreview, contains('Novedades'));
      expect(original.plainNotesPreview, contains('• Lectura por capítulo completo'));

      final persisted = original.toMap();
      final restored = AppReleaseInfo.fromPersistedMap(persisted, deviceArch: arm64);

      expect(restored.tagName, equals('v1.3.2'));
      expect(restored.version, equals('1.3.2'));
      expect(restored.hasCompatibleApk, isTrue);
      expect(restored.apkAbi, equals('arm64-v8a'));
      expect(restored.apkFileName, equals('berea_interlineal_1.3.2_arm64-v8a.apk'));
    });

    test('Simulated demo release autoselects device architecture for v1.5.0', () {
      const arm64 = DeviceArchitecture(
        primaryAbi: 'arm64-v8a',
        supportedAbis: ['arm64-v8a', 'armeabi-v7a'],
      );
      final demo = UpdateService.instance.getSimulatedDemoRelease(arch: arm64);
      expect(demo.tagName, equals('v1.5.0'));
      expect(demo.apkAbi, equals('arm64-v8a'));
      expect(demo.apkFileName, contains('arm64'));
      expect(demo.releaseNotes, contains('arm64-v8a'));
    });
  });

  group('iOS IPA Asset & Compatibility', () {
    test('Parses .ipa asset from GitHub API payload', () {
      final json = {
        'tag_name': '1.3.1',
        'name': 'Logos K Logos 1.3.1',
        'body': 'Notes for iOS and Android',
        'published_at': '2026-10-23T17:55:31Z',
        'html_url': 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/tag/1.3.1',
        'assets': [
          {
            'name': 'logos_k_logos_1.3.1_arm64-v8a.apk',
            'browser_download_url': 'https://example.com/app.apk',
            'url': 'https://api.github.com/assets/1',
            'size': 40000000,
          },
          {
            'name': 'Berea_Interlineal_1.3.1.ipa',
            'browser_download_url': 'https://example.com/Berea_Interlineal_1.3.1.ipa',
            'url': 'https://api.github.com/assets/2',
            'size': 38000000,
          }
        ]
      };

      final info = AppReleaseInfo.fromGitHubJson(json);
      expect(info.hasCompatibleIpa, isTrue);
      expect(info.ipaFileName, equals('Berea_Interlineal_1.3.1.ipa'));
      expect(info.ipaDownloadUrl, equals('https://example.com/Berea_Interlineal_1.3.1.ipa'));
      expect(info.formattedIpaSize, contains('MB'));
    });

    test('Serializes and deserializes IPA asset cleanly', () {
      final info = AppReleaseInfo(
        tagName: '1.3.1',
        version: '1.3.1',
        title: 'Release 1.3.1',
        releaseNotes: 'Notas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        apkAssets: const [],
        ipaAsset: const ReleaseIpaAsset(
          fileName: 'Berea_Interlineal_1.3.1.ipa',
          downloadUrl: 'https://example.com/Berea_Interlineal_1.3.1.ipa',
          sizeBytes: 38500000,
        ),
      );

      final map = info.toMap();
      final restored = AppReleaseInfo.fromPersistedMap(map);

      expect(restored.hasCompatibleIpa, isTrue);
      expect(restored.ipaFileName, equals('Berea_Interlineal_1.3.1.ipa'));
      expect(restored.ipaSizeBytes, equals(38500000));
    });
  });

  group('Mandatory Update Policy & Blocking UI (FCM + GitHub)', () {
    test('Parses hidden HTML policy tags and strips them from plainNotesPreview', () {
      const notes = '''
<!-- UPDATE_POLICY: MANDATORY -->
<!-- MIN_VERSION: 1.5.0 -->
## Mejoras Críticas de Estudio
- Sincronización de referencias cruzadas TSK
- Corrección de estabilidad offline
''';
      expect(AppReleaseInfo.parseMandatoryPolicy(notes), isTrue);
      expect(AppReleaseInfo.parseMinSupportedVersion(notes), equals('1.5.0'));

      final release = AppReleaseInfo.fromGitHubJson({
        'tag_name': 'v1.6.0',
        'name': 'Berea Interlineal v1.6.0',
        'body': notes,
        'published_at': '2026-12-22T12:00:00Z',
        'html_url': 'https://github.com/NetOpsSolutions/Berea_Interlineal/releases/tag/v1.6.0',
        'assets': [],
      });

      expect(release.isMandatory, isTrue);
      expect(release.minSupportedVersion, equals('1.5.0'));
      expect(release.plainNotesPreview, isNot(contains('UPDATE_POLICY')));
      expect(release.plainNotesPreview, isNot(contains('MIN_VERSION')));
      expect(release.plainNotesPreview, contains('Mejoras Críticas de Estudio'));
    });

    test('Enforces mandatory policy only when installed version is older', () {
      final mandatoryRelease = AppReleaseInfo(
        tagName: 'v1.6.0',
        version: '1.6.0',
        title: 'v1.6.0',
        releaseNotes: 'Notas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        isMandatory: true,
        apkAssets: const [],
      );

      expect(
        mandatoryRelease.isMandatoryForVersion('1.5.0', UpdateService.isRemoteVersionNewer),
        isTrue,
      );
      expect(
        mandatoryRelease.isMandatoryForVersion('1.6.0', UpdateService.isRemoteVersionNewer),
        isFalse,
      );
      expect(
        mandatoryRelease.isMandatoryForVersion('1.7.0', UpdateService.isRemoteVersionNewer),
        isFalse,
      );

      final minVersionOnlyRelease = AppReleaseInfo(
        tagName: 'v1.6.1',
        version: '1.6.1',
        title: 'v1.6.1',
        releaseNotes: 'Notas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        isMandatory: false,
        minSupportedVersion: '1.5.0',
        apkAssets: const [],
      );

      expect(
        minVersionOnlyRelease.isMandatoryForVersion('1.4.5', UpdateService.isRemoteVersionNewer),
        isTrue,
      );
      expect(
        minVersionOnlyRelease.isMandatoryForVersion('1.5.0', UpdateService.isRemoteVersionNewer),
        isFalse,
      );
    });

    test('Persists and restores mandatory flags cleanly in toMap/fromPersistedMap', () {
      final release = AppReleaseInfo(
        tagName: 'v1.6.0',
        version: '1.6.0',
        title: 'v1.6.0',
        releaseNotes: 'Actualización obligatoria',
        publishedAt: DateTime.utc(2026, 12, 22),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        isMandatory: true,
        minSupportedVersion: '1.5.0',
        apkAssets: const [],
      );

      final restored = AppReleaseInfo.fromPersistedMap(release.toMap());
      expect(restored.isMandatory, isTrue);
      expect(restored.minSupportedVersion, equals('1.5.0'));
    });

    testWidgets('UpdateModalSheet hides close & dismiss buttons in mandatory mode', (tester) async {
      const arm64 = DeviceArchitecture(
        primaryAbi: 'arm64-v8a',
        supportedAbis: ['arm64-v8a'],
      );
      final mandatoryRelease = AppReleaseInfo(
        tagName: 'v1.6.0',
        version: '1.6.0',
        title: 'Berea Interlineal v1.6.0',
        releaseNotes: '<!-- UPDATE_POLICY: MANDATORY -->\n- Mejoras críticas',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        isMandatory: true,
        apkAssets: const [
          ReleaseApkAsset(
            fileName: 'berea_interlineal_1.6.0_arm64-v8a.apk',
            downloadUrl: 'https://example.com/app.apk',
            sizeBytes: 60000000,
            abi: 'arm64-v8a',
          ),
        ],
      )..selectBestApk(arm64);

      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: UpdateModalSheet(
              release: mandatoryRelease,
              forceMandatory: true,
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.text('OBLIGATORIA'), findsOneWidget);
      expect(find.textContaining('permanecerán 100% intactos'), findsOneWidget);
      expect(find.textContaining('Descargar e Instalar Ahora'), findsOneWidget);
      expect(find.text('Más tarde'), findsNothing);
      expect(find.byIcon(Icons.close), findsNothing);
      expect(find.textContaining('UPDATE_POLICY'), findsNothing);
    });

    test('checkAndConsumeWhatsNewAfterUpgrade detects version upgrade once and returns saved notes', () async {
      SharedPreferences.setMockInitialValues({
        'logos_last_launched_version_v1': '1.3.0',
      });
      final targetRelease = AppReleaseInfo(
        tagName: 'v1.4.0',
        version: '1.4.0',
        title: 'Berea Interlineal v1.4.0',
        releaseNotes: '<!-- UPDATE_POLICY: MANDATORY -->\n## Enciclopedia Bíblica\n- 66 resúmenes y 35 biografías',
        publishedAt: DateTime.now(),
        htmlUrl: 'https://example.com',
        isPrerelease: false,
        apkAssets: const [],
      );
      await UpdateService.instance.savePendingWhatsNewNotes(targetRelease);

      final firstOpen = await UpdateService.instance.checkAndConsumeWhatsNewAfterUpgrade(
        overrideCurrentVersion: '1.4.0',
      );
      expect(firstOpen, isNotNull);
      expect(firstOpen!['tagName'], equals('v1.4.0'));
      expect(firstOpen['releaseNotes'], contains('Enciclopedia Bíblica'));

      // La segunda apertura en la misma versión NO debe repetir la hoja de Novedades
      final secondOpen = await UpdateService.instance.checkAndConsumeWhatsNewAfterUpgrade(
        overrideCurrentVersion: '1.4.0',
      );
      expect(secondOpen, isNull);
    });

    testWidgets('WhatsNewSheet renders clean post-upgrade notes without HTML comments', (tester) async {
      await tester.pumpWidget(
        const MaterialApp(
          home: Scaffold(
            body: WhatsNewSheet(
              version: '1.4.0',
              tagName: 'v1.4.0',
              title: 'Berea Interlineal v1.4.0',
              releaseNotes: '<!-- UPDATE_POLICY: MANDATORY -->\n## Novedades v1.4.0\n- Enciclopedia Bíblica offline',
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();

      expect(find.text('¡Actualizado a v1.4.0!'), findsOneWidget);
      expect(find.text('NOVEDADES'), findsOneWidget);
      expect(find.textContaining('Enciclopedia Bíblica offline'), findsOneWidget);
      expect(find.text('Comenzar a estudiar'), findsOneWidget);
      expect(find.textContaining('UPDATE_POLICY'), findsNothing);
    });
  });
}
