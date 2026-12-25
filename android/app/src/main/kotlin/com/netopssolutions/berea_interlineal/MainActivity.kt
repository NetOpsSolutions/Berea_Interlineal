package com.netopssolutions.berea_interlineal

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInstaller
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.util.Log
import androidx.annotation.NonNull
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.google.firebase.messaging.FirebaseMessaging
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import org.json.JSONObject
import java.io.File
import java.io.FileInputStream

class MainActivity : FlutterActivity() {
    companion object {
        private const val CHANNEL = "com.netopssolutions.berea_interlineal/updater"
        private const val READING_PLAN_CHANNEL = "com.netopssolutions.berea_interlineal/reading_plan"
        private const val NOTIFICATION_CHANNEL_ID = "berea_ota_updates"
        private const val NOTIFICATION_ID_OTA = 1001
        private const val REQ_POST_NOTIFICATIONS = 2001
        private const val ACTION_OPEN_OTA_UPDATE = "com.netopssolutions.berea_interlineal.ACTION_OPEN_OTA_UPDATE"
        private const val EXTRA_OTA_PAYLOAD = "ota_payload"
        private const val FCM_UPDATES_TOPIC = "berea_updates"

        @Volatile
        private var activeChannel: MethodChannel? = null

        fun dispatchInstallResult(success: Boolean, cancelled: Boolean, message: String) {
            Handler(Looper.getMainLooper()).post {
                try {
                    activeChannel?.invokeMethod(
                        "onInstallResult",
                        mapOf(
                            "success" to success,
                            "cancelled" to cancelled,
                            "message" to message,
                        ),
                    )
                } catch (_: Exception) {
                }
            }
        }
    }

    private var methodChannel: MethodChannel? = null
    private var readingPlanChannel: MethodChannel? = null
    private var pendingOtaPayload: String? = null
    private var pendingDailyReadingPayload: Map<String, Any>? = null
    private var pendingNotificationPermResult: MethodChannel.Result? = null
    private var fcmTopicSubscribed: Boolean = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        createUpdateNotificationChannel()
        DailyReadingScheduler.ensureChannel(this)
        try {
            NotificationManagerCompat.from(this)
                .cancel(BereaPackageReplacedReceiver.NOTIFICATION_ID_UPDATED)
        } catch (_: Exception) {
        }
        subscribeToFcmUpdatesTopic()
        UpdateReminderWorker.schedulePeriodic12h(this)
        UpdateReminderWorker.enqueueWifiPreloadNow(this)
        captureUpdateIntent(intent, dispatchImmediately = false)
        captureDailyReadingIntent(intent, dispatchImmediately = false)
    }

    private fun subscribeToFcmUpdatesTopic() {
        try {
            FirebaseMessaging.getInstance()
                .subscribeToTopic(FCM_UPDATES_TOPIC)
                .addOnCompleteListener { task ->
                    fcmTopicSubscribed = task.isSuccessful
                    if (task.isSuccessful) {
                        Log.d("BereaFCM", "Suscrito al tópico FCM: $FCM_UPDATES_TOPIC")
                    } else {
                        Log.w("BereaFCM", "No se pudo suscribir a $FCM_UPDATES_TOPIC: ${task.exception?.message}")
                    }
                }
        } catch (e: Exception) {
            Log.w("BereaFCM", "FCM no disponible en este dispositivo: ${e.message}")
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        captureUpdateIntent(intent, dispatchImmediately = true)
        captureDailyReadingIntent(intent, dispatchImmediately = true)
    }

    private fun captureDailyReadingIntent(incoming: Intent?, dispatchImmediately: Boolean) {
        if (incoming == null) return
        if (incoming.action == DailyReadingScheduler.ACTION_OPEN_DAILY_READING) {
            val dayNum = incoming.getIntExtra(DailyReadingScheduler.EXTRA_DAY_NUMBER, 0)
            val passages = incoming.getStringExtra(DailyReadingScheduler.EXTRA_PASSAGES_LABEL) ?: ""
            incoming.action = null
            val payload = mapOf<String, Any>(
                "dayNumber" to dayNum,
                "passagesLabel" to passages,
            )
            pendingDailyReadingPayload = payload
            if (dispatchImmediately && readingPlanChannel != null) {
                readingPlanChannel?.invokeMethod("onDailyReadingNotificationTapped", payload)
            }
        }
    }

    private fun createUpdateNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            val channel = NotificationChannel(
                NOTIFICATION_CHANNEL_ID,
                "Actualizaciones de Berea Interlineal",
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = "Notifica cuando hay nuevas versiones listas para revisar y descargar"
                enableVibration(true)
            }
            manager.createNotificationChannel(channel)
        }
    }

    private fun captureUpdateIntent(incoming: Intent?, dispatchImmediately: Boolean) {
        if (incoming == null) return
        if (incoming.action == ACTION_OPEN_OTA_UPDATE) {
            val payload = incoming.getStringExtra(EXTRA_OTA_PAYLOAD) ?: ""
            // Limpiar acción para evitar re-ejecución accidental tras rotación de pantalla
            incoming.action = null
            pendingOtaPayload = payload
            if (dispatchImmediately && methodChannel != null) {
                methodChannel?.invokeMethod("onUpdateNotificationTapped", payload)
            }
            return
        }

        // Soporte si el usuario pulsó una notificación enviada directamente desde Firebase Console (notification+data)
        val fcmTag = incoming.getStringExtra("tagName") ?: incoming.getStringExtra("version")
        val fcmType = incoming.getStringExtra("type")
        if (!fcmTag.isNullOrBlank() || fcmType == "ota_update") {
            val isMandatory = incoming.getStringExtra("mandatory")?.equals("true", ignoreCase = true) == true ||
                incoming.getStringExtra("isMandatory")?.equals("true", ignoreCase = true) == true
            val minVersion = incoming.getStringExtra("minVersion") ?: ""
            val payloadObj = JSONObject().apply {
                put("fromPush", true)
                put("tagName", fcmTag ?: "")
                put("version", (fcmTag ?: "").removePrefix("v").removePrefix("V"))
                put("isMandatory", isMandatory)
                if (minVersion.isNotEmpty()) put("minSupportedVersion", minVersion)
            }
            val payload = payloadObj.toString()
            incoming.removeExtra("tagName")
            incoming.removeExtra("version")
            incoming.removeExtra("type")
            pendingOtaPayload = payload
            if (dispatchImmediately && methodChannel != null) {
                methodChannel?.invokeMethod("onUpdateNotificationTapped", payload)
            }
        }
    }

    private fun hasNotificationPermission(): Boolean {
        val enabled = NotificationManagerCompat.from(this).areNotificationsEnabled()
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            enabled && ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.POST_NOTIFICATIONS
            ) == PackageManager.PERMISSION_GRANTED
        } else {
            enabled
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == REQ_POST_NOTIFICATIONS) {
            val granted = grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED
            pendingNotificationPermResult?.success(granted)
            pendingNotificationPermResult = null
        }
    }

    override fun configureFlutterEngine(@NonNull flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)

        val rpChannel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, READING_PLAN_CHANNEL)
        readingPlanChannel = rpChannel
        rpChannel.setMethodCallHandler { call, result ->
            when (call.method) {
                "syncDailyReadingSchedule" -> {
                    try {
                        val enabled = call.argument<Boolean>("enabled") ?: false
                        val hour = call.argument<Int>("hour") ?: 7
                        val minute = call.argument<Int>("minute") ?: 0
                        val eveningEnabled = call.argument<Boolean>("eveningEnabled") ?: false
                        val eveningHour = call.argument<Int>("eveningHour") ?: 20
                        val eveningMinute = call.argument<Int>("eveningMinute") ?: 30
                        val planId = call.argument<String>("planId") ?: "canonical_365"
                        val todayDateIso = call.argument<String>("todayDateIso") ?: ""
                        val todayDayNumber = call.argument<Int>("todayDayNumber") ?: 1
                        val todayCompleted = call.argument<Boolean>("todayCompleted") ?: false
                        val upcomingJson = call.argument<String>("upcomingJson") ?: "[]"

                        DailyReadingScheduler.saveConfigAndReschedule(
                            context = this,
                            enabled = enabled,
                            hour = hour,
                            minute = minute,
                            eveningEnabled = eveningEnabled,
                            eveningHour = eveningHour,
                            eveningMinute = eveningMinute,
                            planId = planId,
                            todayDateIso = todayDateIso,
                            todayDayNumber = todayDayNumber,
                            todayCompleted = todayCompleted,
                            upcomingJson = upcomingJson,
                        )
                        result.success(true)
                    } catch (e: Exception) {
                        result.error("DAILY_READING_SYNC_ERROR", e.message, null)
                    }
                }
                "showTestDailyNotification" -> {
                    try {
                        val dayNumber = call.argument<Int>("dayNumber") ?: 1
                        val title = call.argument<String>("title") ?: "Lectura Anual"
                        val passagesLabel = call.argument<String>("passagesLabel") ?: "Génesis 1–3"
                        val estimatedMinutes = call.argument<Int>("estimatedMinutes") ?: 11
                        val shown = DailyReadingScheduler.showNotification(
                            context = this,
                            dayNumber = dayNumber,
                            title = title,
                            passagesLabel = passagesLabel,
                            estimatedMinutes = estimatedMinutes,
                            isEvening = false,
                        )
                        result.success(shown)
                    } catch (e: Exception) {
                        result.error("DAILY_READING_TEST_ERROR", e.message, null)
                    }
                }
                "scheduleVerificationNotification" -> {
                    try {
                        val delaySeconds = call.argument<Int>("delaySeconds") ?: 15
                        val dayNumber = call.argument<Int>("dayNumber") ?: 1
                        val title = call.argument<String>("title") ?: "Lectura Anual"
                        val passagesLabel = call.argument<String>("passagesLabel") ?: "Génesis 1–3"
                        val estimatedMinutes = call.argument<Int>("estimatedMinutes") ?: 11
                        DailyReadingScheduler.scheduleDelayedVerification(
                            context = this,
                            delaySeconds = delaySeconds,
                            dayNumber = dayNumber,
                            title = title,
                            passagesLabel = passagesLabel,
                            estimatedMinutes = estimatedMinutes,
                        )
                        result.success(true)
                    } catch (e: Exception) {
                        result.error("DAILY_READING_VERIFY_ERROR", e.message, null)
                    }
                }
                "consumePendingDeepLink" -> {
                    val current = pendingDailyReadingPayload
                    pendingDailyReadingPayload = null
                    result.success(current)
                }
                "cancelDailyNotifications" -> {
                    DailyReadingScheduler.cancelActiveNotifications(this)
                    result.success(true)
                }
                else -> result.notImplemented()
            }
        }

        val channel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, CHANNEL)
        methodChannel = channel
        activeChannel = channel

        channel.setMethodCallHandler { call, result ->
            when (call.method) {
                "getAppVersion" -> {
                    try {
                        val pInfo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                            packageManager.getPackageInfo(
                                packageName,
                                PackageManager.PackageInfoFlags.of(0)
                            )
                        } else {
                            @Suppress("DEPRECATION")
                            packageManager.getPackageInfo(packageName, 0)
                        }
                        val versionName = pInfo.versionName ?: "1.3.2"
                        val versionCode = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                            pInfo.longVersionCode
                        } else {
                            @Suppress("DEPRECATION")
                            pInfo.versionCode.toLong()
                        }
                        result.success(
                            mapOf(
                                "versionName" to versionName,
                                "versionCode" to versionCode
                            )
                        )
                    } catch (e: Exception) {
                        result.error("VERSION_ERROR", e.message, null)
                    }
                }
                "getDeviceArchitecture" -> {
                    try {
                        val supportedAbis = if (Build.SUPPORTED_ABIS != null && Build.SUPPORTED_ABIS.isNotEmpty()) {
                            Build.SUPPORTED_ABIS.toList()
                        } else {
                            @Suppress("DEPRECATION")
                            listOfNotNull(Build.CPU_ABI, Build.CPU_ABI2).filter { it.isNotEmpty() }
                        }
                        val primaryAbi = if (supportedAbis.isNotEmpty()) supportedAbis[0] else "unknown"
                        result.success(
                            mapOf(
                                "primaryAbi" to primaryAbi,
                                "supportedAbis" to supportedAbis,
                                "manufacturer" to (Build.MANUFACTURER ?: ""),
                                "model" to (Build.MODEL ?: ""),
                                "sdkInt" to Build.VERSION.SDK_INT
                            )
                        )
                    } catch (e: Exception) {
                        result.error("ARCH_ERROR", e.message, null)
                    }
                }
                "getCacheDir" -> {
                    try {
                        result.success(cacheDir.absolutePath)
                    } catch (e: Exception) {
                        result.error("CACHE_ERROR", e.message, null)
                    }
                }
                "canRequestPackageInstalls" -> {
                    try {
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                            result.success(packageManager.canRequestPackageInstalls())
                        } else {
                            result.success(true)
                        }
                    } catch (e: Exception) {
                        result.error("PERMISSION_ERROR", e.message, null)
                    }
                }
                "openInstallPermissionSettings" -> {
                    try {
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                            val settingsIntent = Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES).apply {
                                data = Uri.parse("package:$packageName")
                                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                            }
                            startActivity(settingsIntent)
                            result.success(true)
                        } else {
                            result.success(false)
                        }
                    } catch (e: Exception) {
                        result.error("SETTINGS_ERROR", e.message, null)
                    }
                }
                "areNotificationsEnabled" -> {
                    result.success(hasNotificationPermission())
                }
                "requestNotificationPermission" -> {
                    try {
                        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                            val alreadyGranted = ContextCompat.checkSelfPermission(
                                this,
                                Manifest.permission.POST_NOTIFICATIONS
                            ) == PackageManager.PERMISSION_GRANTED
                            if (alreadyGranted) {
                                result.success(NotificationManagerCompat.from(this).areNotificationsEnabled())
                            } else if (pendingNotificationPermResult != null) {
                                result.success(false)
                            } else {
                                pendingNotificationPermResult = result
                                ActivityCompat.requestPermissions(
                                    this,
                                    arrayOf(Manifest.permission.POST_NOTIFICATIONS),
                                    REQ_POST_NOTIFICATIONS
                                )
                            }
                        } else {
                            result.success(NotificationManagerCompat.from(this).areNotificationsEnabled())
                        }
                    } catch (e: Exception) {
                        result.error("NOTIF_PERM_ERROR", e.message, null)
                    }
                }
                "showUpdateNotification" -> {
                    try {
                        val tagName = call.argument<String>("tagName") ?: "Nueva versión"
                        val version = call.argument<String>("version") ?: ""
                        val abi = call.argument<String>("abi") ?: ""
                        val size = call.argument<String>("size") ?: ""
                        val notesPreview = call.argument<String>("notesPreview")
                            ?: "Hay mejoras e integraciones listas para tu estudio bíblico."
                        val payloadJson = call.argument<String>("payloadJson") ?: ""
                        val isMandatory = call.argument<Boolean>("isMandatory") ?: false
                        val isPreloaded = call.argument<Boolean>("isPreloaded") ?: false

                        val shown = BereaUpdateNotificationHelper.showNotification(
                            context = this,
                            tagName = tagName,
                            version = version,
                            notesPreview = notesPreview,
                            isMandatory = isMandatory,
                            payloadJson = payloadJson,
                            abi = abi,
                            size = size,
                            isPreloaded = isPreloaded,
                        )
                        result.success(shown)
                    } catch (e: Exception) {
                        result.error("NOTIF_SHOW_ERROR", e.message, null)
                    }
                }
                "cancelUpdateNotification" -> {
                    try {
                        BereaUpdateNotificationHelper.cancelNotification(this)
                        result.success(true)
                    } catch (e: Exception) {
                        result.success(false)
                    }
                }
                "consumePendingUpdatePayload" -> {
                    val current = pendingOtaPayload
                    pendingOtaPayload = null
                    result.success(current)
                }
                "getPendingMandatoryPush" -> {
                    val prefs = getSharedPreferences(BereaFirebaseMessagingService.PREFS_NAME, Context.MODE_PRIVATE)
                    result.success(prefs.getString(BereaFirebaseMessagingService.KEY_PENDING_PUSH_JSON, null))
                }
                "clearPendingMandatoryPush" -> {
                    getSharedPreferences(BereaFirebaseMessagingService.PREFS_NAME, Context.MODE_PRIVATE)
                        .edit()
                        .remove(BereaFirebaseMessagingService.KEY_PENDING_PUSH_JSON)
                        .apply()
                    result.success(true)
                }
                "ensureFcmSubscribed" -> {
                    subscribeToFcmUpdatesTopic()
                    result.success(fcmTopicSubscribed)
                }
                "ensurePeriodicReminderScheduled" -> {
                    UpdateReminderWorker.schedulePeriodic12h(this)
                    result.success(true)
                }
                "enqueueWifiPreloadNow" -> {
                    UpdateReminderWorker.enqueueWifiPreloadNow(this)
                    result.success(true)
                }
                "isOnUnmeteredWifi" -> {
                    result.success(BereaUpdateNotificationHelper.isOnUnmeteredWifi(this))
                }
                "triggerReminderCheckNow" -> {
                    UpdateReminderWorker.triggerImmediateCheck(this)
                    result.success(true)
                }
                "getPreloadedApkInfo" -> {
                    result.success(BereaPreloadStore.getPreloadedMap(this))
                }
                "getPreloadedReleaseNotes" -> {
                    val ver = call.argument<String>("version") ?: ""
                    result.success(BereaPreloadStore.getPreloadedReleaseNotes(this, ver))
                }
                "clearPreloadedApkInfo" -> {
                    val deleteFile = call.argument<Boolean>("deleteFile") ?: true
                    BereaPreloadStore.clearPreloaded(this, deleteFile = deleteFile)
                    result.success(true)
                }
                "installApk" -> {
                    val filePath = call.argument<String>("filePath")
                    if (filePath.isNullOrEmpty()) {
                        result.error("INVALID_PATH", "Ruta de archivo no especificada", null)
                        return@setMethodCallHandler
                    }
                    val file = File(filePath)
                    if (!file.exists() || file.length() <= 0L) {
                        result.error("FILE_NOT_FOUND", "El instalador APK no existe en $filePath", null)
                        return@setMethodCallHandler
                    }

                    // Usar PackageInstaller.Session nativo en hilo secundario (compatible Android 7–16,
                    // evita el bug de Android 15 "Session was abandoned" de Intent.ACTION_VIEW).
                    Thread {
                        var session: PackageInstaller.Session? = null
                        try {
                            val installer = packageManager.packageInstaller
                            val params = PackageInstaller.SessionParams(
                                PackageInstaller.SessionParams.MODE_FULL_INSTALL
                            ).apply {
                                setSize(file.length())
                                setAppPackageName(packageName)
                            }
                            val sessionId = installer.createSession(params)
                            session = installer.openSession(sessionId)

                            FileInputStream(file).use { input ->
                                session.openWrite("berea_update.apk", 0, file.length()).use { out ->
                                    val buffer = ByteArray(65536)
                                    while (true) {
                                        val read = input.read(buffer)
                                        if (read == -1) break
                                        out.write(buffer, 0, read)
                                    }
                                    session.fsync(out)
                                }
                            }

                            val callbackIntent = Intent(this, BereaInstallResultReceiver::class.java).apply {
                                action = BereaInstallResultReceiver.ACTION_INSTALL_RESULT
                            }
                            val pendingFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_MUTABLE
                            } else {
                                PendingIntent.FLAG_UPDATE_CURRENT
                            }
                            val pendingIntent = PendingIntent.getBroadcast(
                                this,
                                sessionId,
                                callbackIntent,
                                pendingFlags
                            )

                            session.commit(pendingIntent.intentSender)
                            session.close()
                            session = null

                            Handler(Looper.getMainLooper()).post {
                                result.success(true)
                            }
                        } catch (e: Exception) {
                            try {
                                session?.abandon()
                                session?.close()
                            } catch (_: Exception) {
                            }
                            Log.e("BereaInstaller", "Error en PackageInstaller.Session: ${e.message}")
                            Handler(Looper.getMainLooper()).post {
                                result.error("INSTALL_ERROR", e.message, null)
                            }
                        }
                    }.start()
                }
                "openUrl" -> {
                    val url = call.argument<String>("url")
                    if (url.isNullOrEmpty()) {
                        result.error("INVALID_URL", "URL no especificada", null)
                        return@setMethodCallHandler
                    }
                    try {
                        val browserIntent = Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply {
                            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                        }
                        startActivity(browserIntent)
                        result.success(true)
                    } catch (e: Exception) {
                        result.error("OPEN_URL_ERROR", e.message, null)
                    }
                }
                else -> result.notImplemented()
            }
        }
    }
}
