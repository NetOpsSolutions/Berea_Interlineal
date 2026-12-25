import Flutter
import UIKit
import UserNotifications

@main
@objc class AppDelegate: FlutterAppDelegate, FlutterImplicitEngineDelegate {
  private var readingPlanChannel: FlutterMethodChannel?
  private var pendingDailyReadingPayload: [String: Any]?

  override func application(
    _ application: UIApplication,
    didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    let result = super.application(application, didFinishLaunchingWithOptions: launchOptions)
    UNUserNotificationCenter.current().delegate = self
    setupMethodChannel()
    return result
  }

  func didInitializeImplicitFlutterEngine(_ engineBridge: FlutterImplicitEngineBridge) {
    GeneratedPluginRegistrant.register(with: engineBridge.pluginRegistry)
  }

  override func userNotificationCenter(
    _ center: UNUserNotificationCenter,
    willPresent notification: UNNotification,
    withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void
  ) {
    if #available(iOS 14.0, *) {
      completionHandler([.banner, .sound, .list])
    } else {
      completionHandler([.alert, .sound])
    }
  }

  override func userNotificationCenter(
    _ center: UNUserNotificationCenter,
    didReceive response: UNNotificationResponse,
    withCompletionHandler completionHandler: @escaping () -> Void
  ) {
    let userInfo = response.notification.request.content.userInfo
    if let type = userInfo["type"] as? String, type == "daily_reading" {
      let dayNumber = (userInfo["dayNumber"] as? Int) ?? 0
      let passages = (userInfo["passagesLabel"] as? String) ?? ""
      let payload: [String: Any] = [
        "dayNumber": dayNumber,
        "passagesLabel": passages,
      ]
      pendingDailyReadingPayload = payload
      readingPlanChannel?.invokeMethod("onDailyReadingNotificationTapped", arguments: payload)
    }
    completionHandler()
  }

  private func setupMethodChannel() {
    guard let controller = window?.rootViewController as? FlutterViewController else { return }
    let channel = FlutterMethodChannel(
      name: "com.netopssolutions.berea_interlineal/updater",
      binaryMessenger: controller.binaryMessenger
    )

    channel.setMethodCallHandler { (call: FlutterMethodCall, result: @escaping FlutterResult) in
      switch call.method {
      case "openUrl":
        guard let args = call.arguments as? [String: Any],
              let urlString = args["url"] as? String,
              let url = URL(string: urlString) else {
          result(FlutterError(code: "INVALID_URL", message: "URL no válida", details: nil))
          return
        }
        UIApplication.shared.open(url, options: [:]) { success in
          result(success)
        }
      case "getDeviceArchitecture":
        var systemInfo = utsname()
        uname(&systemInfo)
        let machineMirror = Mirror(reflecting: systemInfo.machine)
        let identifier = machineMirror.children.reduce("") { identifier, element in
          guard let value = element.value as? Int8, value != 0 else { return identifier }
          return identifier + String(UnicodeScalar(UInt8(value)))
        }
        result([
          "primaryAbi": "arm64",
          "supportedAbis": ["arm64"],
          "manufacturer": "Apple",
          "model": identifier.isEmpty ? UIDevice.current.model : identifier,
          "sdkInt": 0
        ])
      case "getAppVersion":
        let versionName = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.6.0"
        let versionCode = Int(Bundle.main.infoDictionary?["CFBundleVersion"] as? String ?? "13") ?? 13
        result([
          "versionName": versionName,
          "versionCode": versionCode
        ])
      default:
        result(FlutterMethodNotImplemented)
      }
    }

    let rpChannel = FlutterMethodChannel(
      name: "com.netopssolutions.berea_interlineal/reading_plan",
      binaryMessenger: controller.binaryMessenger
    )
    readingPlanChannel = rpChannel

    rpChannel.setMethodCallHandler { [weak self] (call: FlutterMethodCall, result: @escaping FlutterResult) in
      guard let self = self else { return }
      let center = UNUserNotificationCenter.current()

      switch call.method {
      case "syncDailyReadingSchedule":
        guard let args = call.arguments as? [String: Any] else {
          result(false)
          return
        }
        let enabled = (args["enabled"] as? Bool) ?? false
        let hour = (args["hour"] as? Int) ?? 7
        let minute = (args["minute"] as? Int) ?? 0
        let eveningEnabled = (args["eveningEnabled"] as? Bool) ?? false
        let eveningHour = (args["eveningHour"] as? Int) ?? 20
        let eveningMinute = (args["eveningMinute"] as? Int) ?? 30
        let todayDay = (args["todayDayNumber"] as? Int) ?? 1

        center.removePendingNotificationRequests(withIdentifiers: [
          "berea_daily_reading_primary",
          "berea_daily_reading_evening",
        ])

        guard enabled else {
          result(true)
          return
        }

        center.requestAuthorization(options: [.alert, .sound, .badge]) { granted, _ in
          guard granted else {
            DispatchQueue.main.async { result(false) }
            return
          }
          let primaryContent = UNMutableNotificationContent()
          primaryContent.title = "Lectura Anual — Día \(todayDay) de 365"
          primaryContent.body = "Es momento de leer tu porción bíblica de hoy y responder ¿Qué entendiste?"
          primaryContent.sound = .default
          primaryContent.userInfo = ["type": "daily_reading", "dayNumber": todayDay]

          var primaryDate = DateComponents()
          primaryDate.hour = hour
          primaryDate.minute = minute
          let primaryTrigger = UNCalendarNotificationTrigger(dateMatching: primaryDate, repeats: true)
          let primaryReq = UNNotificationRequest(
            identifier: "berea_daily_reading_primary",
            content: primaryContent,
            trigger: primaryTrigger
          )
          center.add(primaryReq, withCompletionHandler: nil)

          if eveningEnabled {
            let evContent = UNMutableNotificationContent()
            evContent.title = "🌙 Lectura Anual — Recordatorio nocturno"
            evContent.body = "Si aún no completas tu lectura de hoy, tómate unos minutos en la Palabra."
            evContent.sound = .default
            evContent.userInfo = ["type": "daily_reading", "dayNumber": todayDay]

            var evDate = DateComponents()
            evDate.hour = eveningHour
            evDate.minute = eveningMinute
            let evTrigger = UNCalendarNotificationTrigger(dateMatching: evDate, repeats: true)
            let evReq = UNNotificationRequest(
              identifier: "berea_daily_reading_evening",
              content: evContent,
              trigger: evTrigger
            )
            center.add(evReq, withCompletionHandler: nil)
          }

          DispatchQueue.main.async { result(true) }
        }

      case "showTestDailyNotification", "scheduleVerificationNotification":
        let args = call.arguments as? [String: Any]
        let dayNum = (args?["dayNumber"] as? Int) ?? 1
        let passages = (args?["passagesLabel"] as? String) ?? "Génesis 1–3"
        let estMin = (args?["estimatedMinutes"] as? Int) ?? 11
        let delay = call.method == "scheduleVerificationNotification"
          ? Double((args?["delaySeconds"] as? Int) ?? 15)
          : 1.0

        center.requestAuthorization(options: [.alert, .sound, .badge]) { granted, _ in
          guard granted else {
            DispatchQueue.main.async { result(false) }
            return
          }
          let content = UNMutableNotificationContent()
          content.title = "Lectura Anual — Día \(dayNum) de 365"
          content.body = "Hoy te corresponde: \(passages) (≈ \(estMin) min). Toca para leer y responder ¿Qué entendiste?"
          content.sound = .default
          content.userInfo = ["type": "daily_reading", "dayNumber": dayNum, "passagesLabel": passages]

          let trigger = UNTimeIntervalNotificationTrigger(timeInterval: max(1.0, delay), repeats: false)
          let req = UNNotificationRequest(
            identifier: "berea_daily_reading_test",
            content: content,
            trigger: trigger
          )
          center.add(req, withCompletionHandler: nil)
          DispatchQueue.main.async { result(true) }
        }

      case "consumePendingDeepLink":
        let current = self.pendingDailyReadingPayload
        self.pendingDailyReadingPayload = nil
        result(current)

      case "cancelDailyNotifications":
        center.removeDeliveredNotifications(withIdentifiers: [
          "berea_daily_reading_primary",
          "berea_daily_reading_evening",
        ])
        result(true)

      default:
        result(FlutterMethodNotImplemented)
      }
    }
  }
}
