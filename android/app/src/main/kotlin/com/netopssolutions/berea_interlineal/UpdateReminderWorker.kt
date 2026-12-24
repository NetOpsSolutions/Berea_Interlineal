package com.netopssolutions.berea_interlineal

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.File
import java.io.FileOutputStream
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

/**
 * Helper unificado para construir y mostrar las notificaciones amigables de actualización
 * de Berea Interlineal desde:
 *   1. Comprobación en primer plano (MainActivity)
 *   2. Notificación Push instantánea (BereaFirebaseMessagingService / FCM)
 *   3. Recordatorio periódico en segundo plano cada 12h + pre-descarga silenciosa Wi-Fi (UpdateReminderWorker)
 */
object BereaUpdateNotificationHelper {
    const val NOTIFICATION_CHANNEL_ID = "berea_ota_updates"
    const val NOTIFICATION_ID_OTA = 1001
    const val ACTION_OPEN_OTA_UPDATE = "com.netopssolutions.berea_interlineal.ACTION_OPEN_OTA_UPDATE"
    const val EXTRA_OTA_PAYLOAD = "ota_payload"

    fun hasNotificationPermission(context: Context): Boolean {
        val enabled = NotificationManagerCompat.from(context).areNotificationsEnabled()
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            enabled && ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.POST_NOTIFICATIONS
            ) == PackageManager.PERMISSION_GRANTED
        } else {
            enabled
        }
    }

    fun isOnUnmeteredWifi(context: Context): Boolean {
        return try {
            val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                val net = cm.activeNetwork ?: return false
                val caps = cm.getNetworkCapabilities(net) ?: return false
                val hasInternet = caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                val notMetered = caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED)
                val isWifiOrEthernet = caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) ||
                    caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET)
                hasInternet && (notMetered || isWifiOrEthernet)
            } else {
                @Suppress("DEPRECATION")
                val info = cm.activeNetworkInfo
                @Suppress("DEPRECATION")
                info != null && info.isConnected && info.type == ConnectivityManager.TYPE_WIFI
            }
        } catch (e: Exception) {
            Log.w("BereaReminder", "No se pudo verificar estado Wi-Fi: ${e.message}")
            false
        }
    }

    fun ensureNotificationChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            val channel = NotificationChannel(
                NOTIFICATION_CHANNEL_ID,
                "Actualizaciones de Berea Interlineal",
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = "Avisa sobre nuevas versiones y recordatorios amigables de actualización"
                enableVibration(true)
            }
            manager.createNotificationChannel(channel)
        }
    }

    fun showNotification(
        context: Context,
        tagName: String,
        version: String,
        notesPreview: String,
        isMandatory: Boolean,
        payloadJson: String,
        abi: String = "",
        size: String = "",
        customTitle: String? = null,
        isPreloaded: Boolean = false,
    ): Boolean {
        if (!hasNotificationPermission(context)) {
            return false
        }
        ensureNotificationChannel(context)

        val tapIntent = Intent(context, MainActivity::class.java).apply {
            action = ACTION_OPEN_OTA_UPDATE
            putExtra(EXTRA_OTA_PAYLOAD, payloadJson)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or
                Intent.FLAG_ACTIVITY_SINGLE_TOP or
                Intent.FLAG_ACTIVITY_CLEAR_TOP
        }

        val pendingFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        } else {
            PendingIntent.FLAG_UPDATE_CURRENT
        }

        val pendingIntent = PendingIntent.getActivity(
            context,
            NOTIFICATION_ID_OTA,
            tapIntent,
            pendingFlags
        )

        val cleanTag = tagName.trim().ifEmpty {
            if (version.isNotEmpty()) "v$version" else "nueva versión"
        }
        val cleanNotes = notesPreview.trim().ifEmpty {
            "Incluye mejoras de estudio bíblico, rendimiento y nuevas herramientas."
        }
        val sizePart = if (size.isNotEmpty()) " ($size)" else ""

        val notifTitle = if (isPreloaded) {
            "✨ ¡Berea Interlineal $cleanTag lista para instalar!"
        } else {
            customTitle?.trim()?.takeIf { it.isNotEmpty() }
                ?: "✨ ¡No te pierdas las novedades de Berea Interlineal!"
        }

        val shortSummary = when {
            isPreloaded && isMandatory ->
                "¡Descarga lista$sizePart! Pulsa para instalar en 1 toque (obligatoria, tus datos están 100% seguros)."
            isPreloaded ->
                "¡No te pierdas las novedades! Descarga lista$sizePart. Pulsa para instalar en 1 toque."
            isMandatory ->
                "Por favor actualiza a $cleanTag (actualización obligatoria). Tus datos están 100% seguros."
            else ->
                "Por favor actualiza a $cleanTag. Pulsa para ver las notas y novedades."
        }

        val expandedBody = when {
            isPreloaded && isMandatory ->
                "¡No te pierdas las novedades de Berea Interlineal! Ya descargamos y verificamos en segundo plano la versión $cleanTag$sizePart.\n\n$cleanNotes\n\n⚡ Lista para instalar en 1 toque (actualización obligatoria). Tus notas, marcadores y resaltados permanecerán 100% intactos."
            isPreloaded ->
                "¡No te pierdas las novedades de Berea Interlineal! Ya descargamos y verificamos en segundo plano la versión $cleanTag$sizePart.\n\n$cleanNotes\n\n⚡ Pulsa para ver las notas e instalar en 1 toque."
            isMandatory ->
                "¡No te pierdas las novedades de Berea Interlineal! Por favor actualiza a la versión $cleanTag.\n\n$cleanNotes\n\n⚠️ Esta actualización es obligatoria para continuar. Tus notas, marcadores y resaltados permanecerán 100% intactos."
            else ->
                "¡No te pierdas las novedades de Berea Interlineal! Por favor actualiza a la versión $cleanTag.\n\n$cleanNotes\n\nPulsa para revisar las notas de la versión y descargar."
        }

        val accentColor = if (isPreloaded) 0xFF059669.toInt()
        else if (isMandatory) 0xFFB45309.toInt()
        else 0xFF1F3A93.toInt()

        val actionLabel = if (isPreloaded) "Instalar ahora" else "Ver notas y actualizar"

        return try {
            val notification = NotificationCompat.Builder(context, NOTIFICATION_CHANNEL_ID)
                .setSmallIcon(R.drawable.ic_stat_update)
                .setColor(accentColor)
                .setContentTitle(notifTitle)
                .setContentText(shortSummary)
                .setStyle(NotificationCompat.BigTextStyle().bigText(expandedBody))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(
                    if (isMandatory) NotificationCompat.CATEGORY_STATUS
                    else NotificationCompat.CATEGORY_RECOMMENDATION
                )
                .setAutoCancel(true)
                .setContentIntent(pendingIntent)
                .addAction(
                    R.drawable.ic_stat_update,
                    actionLabel,
                    pendingIntent
                )
                .build()

            NotificationManagerCompat.from(context).notify(NOTIFICATION_ID_OTA, notification)
            true
        } catch (e: SecurityException) {
            Log.w("BereaReminder", "SecurityException mostrando notificación: ${e.message}")
            false
        }
    }

    fun cancelNotification(context: Context) {
        try {
            NotificationManagerCompat.from(context).cancel(NOTIFICATION_ID_OTA)
        } catch (_: Exception) {
        }
    }
}

/**
 * Almacenamiento local de metadatos del APK pre-descargado y verificado con SHA-256 en segundo plano.
 */
object BereaPreloadStore {
    private const val PREFS_NAME = BereaFirebaseMessagingService.PREFS_NAME
    private const val KEY_PATH = "preloaded_apk_path"
    private const val KEY_VERSION = "preloaded_apk_version"
    private const val KEY_TAG = "preloaded_apk_tag"
    private const val KEY_FILENAME = "preloaded_apk_filename"
    private const val KEY_SIZE = "preloaded_apk_size"
    private const val KEY_SHA256 = "preloaded_apk_sha256"
    private const val KEY_NOTES = "preloaded_release_notes"
    private const val KEY_TITLE = "preloaded_release_title"

    fun savePreloaded(
        context: Context,
        path: String,
        version: String,
        tagName: String,
        fileName: String,
        sizeBytes: Long,
        sha256: String,
        releaseNotes: String,
        title: String,
    ) {
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            .edit()
            .putString(KEY_PATH, path)
            .putString(KEY_VERSION, version)
            .putString(KEY_TAG, tagName)
            .putString(KEY_FILENAME, fileName)
            .putLong(KEY_SIZE, sizeBytes)
            .putString(KEY_SHA256, sha256)
            .putString(KEY_NOTES, releaseNotes)
            .putString(KEY_TITLE, title)
            .apply()
    }

    fun getPreloadedMap(context: Context): Map<String, Any>? {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val path = prefs.getString(KEY_PATH, null) ?: return null
        val version = prefs.getString(KEY_VERSION, null) ?: return null
        val file = File(path)
        if (!file.exists() || file.length() <= 0L) {
            return null
        }
        return mapOf(
            "path" to path,
            "version" to version,
            "tagName" to (prefs.getString(KEY_TAG, "v$version") ?: "v$version"),
            "fileName" to (prefs.getString(KEY_FILENAME, file.name) ?: file.name),
            "sizeBytes" to file.length(),
            "sha256" to (prefs.getString(KEY_SHA256, "") ?: ""),
            "releaseNotes" to (prefs.getString(KEY_NOTES, "") ?: ""),
            "title" to (prefs.getString(KEY_TITLE, "") ?: ""),
        )
    }

    fun getPreloadedReleaseNotes(context: Context, version: String): Map<String, String>? {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val storedVer = prefs.getString(KEY_VERSION, null)?.trim()?.removePrefix("v")?.removePrefix("V")
        val targetVer = version.trim().removePrefix("v").removePrefix("V")
        if (storedVer.isNullOrEmpty() || storedVer != targetVer) return null
        val notes = prefs.getString(KEY_NOTES, null) ?: return null
        if (notes.isBlank()) return null
        return mapOf(
            "version" to storedVer,
            "tagName" to (prefs.getString(KEY_TAG, "v$storedVer") ?: "v$storedVer"),
            "title" to (prefs.getString(KEY_TITLE, "Berea Interlineal v$storedVer") ?: "Berea Interlineal v$storedVer"),
            "releaseNotes" to notes,
        )
    }

    fun clearPreloaded(context: Context, deleteFile: Boolean = true) {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        if (deleteFile) {
            val path = prefs.getString(KEY_PATH, null)
            if (!path.isNullOrEmpty()) {
                try {
                    File(path).delete()
                } catch (_: Exception) {
                }
            }
        }
        prefs.edit()
            .remove(KEY_PATH)
            .remove(KEY_VERSION)
            .remove(KEY_TAG)
            .remove(KEY_FILENAME)
            .remove(KEY_SIZE)
            .remove(KEY_SHA256)
            .apply()
    }
}

/**
 * Worker nativo de Android WorkManager que realiza dos tareas clave en segundo plano:
 *   1. Recordatorio periódico cada ~12 horas (sobrevive cierres de app y reinicios).
 *   2. Pre-descarga silenciosa del APK exacto para la CPU del teléfono cuando hay Wi-Fi
 *      (sin medición de datos) con validación criptográfica SHA-256 contra `checksums.txt`,
 *      dejando la actualización lista para instalar en 1 toque.
 */
class UpdateReminderWorker(
    appContext: Context,
    workerParams: WorkerParameters
) : Worker(appContext, workerParams) {

    companion object {
        private const val TAG = "BereaReminder"
        const val UNIQUE_WORK_NAME = "berea_ota_12h_reminder"
        const val UNIQUE_WIFI_PRELOAD_NAME = "berea_ota_wifi_preload"
        private const val GITHUB_RELEASES_URL =
            "https://api.github.com/repos/NetOpsSolutions/Berea_Interlineal/releases?per_page=5"

        fun schedulePeriodic12h(context: Context) {
            try {
                val request = PeriodicWorkRequestBuilder<UpdateReminderWorker>(
                    12, TimeUnit.HOURS,
                    30, TimeUnit.MINUTES
                ).build()
                WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                    UNIQUE_WORK_NAME,
                    ExistingPeriodicWorkPolicy.KEEP,
                    request
                )
                Log.d(TAG, "Recordatorio periódico cada 12h programado ($UNIQUE_WORK_NAME)")
            } catch (e: Exception) {
                Log.w(TAG, "Error programando recordatorio WorkManager 12h: ${e.message}")
            }
        }

        /**
         * Encola una pre-descarga silenciosa inmediata condicionada a red Wi-Fi (UNMETERED).
         * Se llama al recibir un Push FCM recién publicada una release o al abrir la app.
         */
        fun enqueueWifiPreloadNow(context: Context) {
            try {
                val constraints = Constraints.Builder()
                    .setRequiredNetworkType(NetworkType.UNMETERED)
                    .setRequiresStorageNotLow(true)
                    .build()
                val oneTime = OneTimeWorkRequestBuilder<UpdateReminderWorker>()
                    .setConstraints(constraints)
                    .build()
                WorkManager.getInstance(context).enqueueUniqueWork(
                    UNIQUE_WIFI_PRELOAD_NAME,
                    ExistingWorkPolicy.KEEP,
                    oneTime
                )
                Log.d(TAG, "Pre-descarga silenciosa en Wi-Fi encolada ($UNIQUE_WIFI_PRELOAD_NAME)")
            } catch (e: Exception) {
                Log.w(TAG, "Error encolando pre-descarga Wi-Fi: ${e.message}")
            }
        }

        fun triggerImmediateCheck(context: Context) {
            try {
                val oneTime = OneTimeWorkRequestBuilder<UpdateReminderWorker>().build()
                WorkManager.getInstance(context).enqueue(oneTime)
                Log.d(TAG, "Verificación inmediata de recordatorio encolada")
            } catch (e: Exception) {
                Log.w(TAG, "Error encolando verificación inmediata: ${e.message}")
            }
        }

        fun isRemoteVersionNewer(current: String, remote: String): Boolean {
            val curParts = parseVersionParts(current)
            val remParts = parseVersionParts(remote)
            val maxLen = maxOf(curParts.size, remParts.size)
            for (i in 0 until maxLen) {
                val c = if (i < curParts.size) curParts[i] else 0
                val r = if (i < remParts.size) remParts[i] else 0
                if (r > c) return true
                if (r < c) return false
            }
            return false
        }

        private fun parseVersionParts(raw: String): List<Int> {
            val clean = raw.trim().removePrefix("v").removePrefix("V")
            val mainPart = clean.split('+', '-').firstOrNull().orEmpty()
            val parts = mainPart.split('.').map { it.toIntOrNull() ?: 0 }.toMutableList()
            if (clean.contains('+')) {
                clean.substringAfter('+').toIntOrNull()?.let { parts.add(it) }
            }
            return parts
        }

        fun formatBytes(bytes: Long): String {
            if (bytes <= 0L) return ""
            if (bytes < 1024L) return "$bytes B"
            if (bytes < 1024L * 1024L) return String.format("%.1f KB", bytes / 1024.0)
            return String.format("%.1f MB", bytes / (1024.0 * 1024.0))
        }
    }

    override fun doWork(): Result {
        val installedVersion = getInstalledVersionName()
        Log.d(TAG, "Ejecutando worker OTA/Pre-descarga (versión instalada: $installedVersion)")

        var candidateTag = ""
        var candidateVersion = ""
        var candidateTitle = ""
        var candidateNotesPreview = ""
        var candidateFullNotes = ""
        var candidateMandatory = false
        var candidateMinVersion = ""
        var apkFileName = ""
        var apkDownloadUrl = ""
        var apkSizeBytes = 0L
        var apkAbi = ""
        var checksumsUrl = ""

        // 1. Consultar GitHub Releases si hay conexión disponible
        val ghRelease = fetchLatestGitHubRelease(installedVersion)
        if (ghRelease != null) {
            candidateTag = ghRelease.optString("tagName", "")
            candidateVersion = ghRelease.optString("version", "")
            candidateTitle = ghRelease.optString("title", "")
            candidateNotesPreview = ghRelease.optString("notesPreview", "")
            candidateFullNotes = ghRelease.optString("fullNotes", "")
            candidateMandatory = ghRelease.optBoolean("isMandatory", false)
            candidateMinVersion = ghRelease.optString("minSupportedVersion", "")
            apkFileName = ghRelease.optString("apkFileName", "")
            apkDownloadUrl = ghRelease.optString("apkDownloadUrl", "")
            apkSizeBytes = ghRelease.optLong("apkSizeBytes", 0L)
            apkAbi = ghRelease.optString("apkAbi", "")
            checksumsUrl = ghRelease.optString("checksumsUrl", "")
        }

        // 2. Combinar con cualquier push FCM obligatorio guardado previamente
        val prefs = applicationContext.getSharedPreferences(
            BereaFirebaseMessagingService.PREFS_NAME,
            Context.MODE_PRIVATE
        )
        val rawPending = prefs.getString(BereaFirebaseMessagingService.KEY_PENDING_PUSH_JSON, null)
        if (!rawPending.isNullOrBlank()) {
            try {
                val pending = JSONObject(rawPending)
                val pVer = pending.optString("version", "")
                    .ifEmpty { pending.optString("tagName", "").removePrefix("v").removePrefix("V") }
                if (pVer.isNotEmpty() && isRemoteVersionNewer(installedVersion, pVer)) {
                    if (candidateVersion.isEmpty() || isRemoteVersionNewer(candidateVersion, pVer)) {
                        candidateTag = pending.optString("tagName", "v$pVer")
                        candidateVersion = pVer
                        candidateNotesPreview = pending.optString("notesPreview", candidateNotesPreview)
                        candidateMandatory = pending.optBoolean("isMandatory", false) || candidateMandatory
                        candidateMinVersion = pending.optString("minSupportedVersion", candidateMinVersion)
                    } else if (pending.optBoolean("isMandatory", false)) {
                        candidateMandatory = true
                    }
                } else if (pVer.isNotEmpty()) {
                    prefs.edit().remove(BereaFirebaseMessagingService.KEY_PENDING_PUSH_JSON).apply()
                }
            } catch (e: Exception) {
                Log.w(TAG, "Error leyendo push pendiente: ${e.message}")
            }
        }

        // 3. Si hay una versión más nueva que la instalada
        if (candidateVersion.isNotEmpty() && isRemoteVersionNewer(installedVersion, candidateVersion)) {
            val effectiveMandatory = candidateMandatory ||
                (candidateMinVersion.isNotEmpty() && isRemoteVersionNewer(installedVersion, candidateMinVersion))

            // 3a. Pre-descarga silenciosa en Wi-Fi (sin consumo de datos móviles)
            var isPreloaded = false
            var preloadedSizeStr = formatBytes(apkSizeBytes)
            val existingPreload = BereaPreloadStore.getPreloadedMap(applicationContext)
            val existingVer = (existingPreload?.get("version") as? String)?.trim().orEmpty()
            if (existingPreload != null && existingVer == candidateVersion) {
                isPreloaded = true
                val existingSize = (existingPreload["sizeBytes"] as? Long) ?: apkSizeBytes
                preloadedSizeStr = formatBytes(existingSize)
                Log.d(TAG, "APK v$candidateVersion ya estaba pre-descargado y verificado en caché.")
            } else if (apkDownloadUrl.isNotEmpty() && apkFileName.isNotEmpty() && BereaUpdateNotificationHelper.isOnUnmeteredWifi(applicationContext)) {
                Log.d(TAG, "Wi-Fi detectado: iniciando pre-descarga silenciosa de $apkFileName ($preloadedSizeStr)...")
                val downloaded = preloadApkSilently(
                    apkFileName = apkFileName,
                    apkUrl = apkDownloadUrl,
                    expectedSize = apkSizeBytes,
                    checksumsUrl = checksumsUrl,
                    version = candidateVersion,
                    tagName = candidateTag.ifEmpty { "v$candidateVersion" },
                    releaseNotes = candidateFullNotes.ifEmpty { candidateNotesPreview },
                    title = candidateTitle.ifEmpty { "Berea Interlineal $candidateTag" },
                )
                if (downloaded) {
                    isPreloaded = true
                    Log.d(TAG, "Pre-descarga silenciosa completada y verificada con SHA-256: $apkFileName")
                }
            } else if (apkDownloadUrl.isNotEmpty()) {
                Log.d(TAG, "Red medida (datos móviles) o sin Wi-Fi; se omite pre-descarga silenciosa hasta conectar a Wi-Fi.")
            }

            val payloadJson = JSONObject().apply {
                put("fromPush", true)
                put("fromReminder", true)
                put("isPreloaded", isPreloaded)
                put("tagName", candidateTag.ifEmpty { "v$candidateVersion" })
                put("version", candidateVersion)
                put("notesPreview", candidateNotesPreview)
                put("isMandatory", effectiveMandatory)
                if (candidateMinVersion.isNotEmpty()) {
                    put("minSupportedVersion", candidateMinVersion)
                }
            }.toString()

            if (effectiveMandatory) {
                prefs.edit()
                    .putString(BereaFirebaseMessagingService.KEY_PENDING_PUSH_JSON, payloadJson)
                    .apply()
            }

            BereaUpdateNotificationHelper.showNotification(
                context = applicationContext,
                tagName = candidateTag.ifEmpty { "v$candidateVersion" },
                version = candidateVersion,
                notesPreview = candidateNotesPreview,
                isMandatory = effectiveMandatory,
                payloadJson = payloadJson,
                abi = apkAbi,
                size = preloadedSizeStr,
                isPreloaded = isPreloaded,
            )
            Log.d(TAG, "Notificación OTA mostrada para $candidateTag (mandatory=$effectiveMandatory, preloaded=$isPreloaded)")
        } else {
            // App ya actualizada -> limpiar APK en caché y cancelar notificaciones viejas
            BereaPreloadStore.clearPreloaded(applicationContext, deleteFile = true)
            BereaUpdateNotificationHelper.cancelNotification(applicationContext)
            Log.d(TAG, "App al día (v$installedVersion); caché OTA limpia.")
        }

        return Result.success()
    }

    private fun isOnUnmeteredWifi(): Boolean {
        return try {
            val cm = applicationContext.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                val net = cm.activeNetwork ?: return false
                val caps = cm.getNetworkCapabilities(net) ?: return false
                val hasInternet = caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                val notMetered = caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_NOT_METERED)
                val isWifiOrEthernet = caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) ||
                    caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET)
                hasInternet && (notMetered || isWifiOrEthernet)
            } else {
                @Suppress("DEPRECATION")
                val info = cm.activeNetworkInfo
                @Suppress("DEPRECATION")
                info != null && info.isConnected && info.type == ConnectivityManager.TYPE_WIFI
            }
        } catch (e: Exception) {
            Log.w(TAG, "No se pudo verificar estado Wi-Fi: ${e.message}")
            false
        }
    }

    private fun preloadApkSilently(
        apkFileName: String,
        apkUrl: String,
        expectedSize: Long,
        checksumsUrl: String,
        version: String,
        tagName: String,
        releaseNotes: String,
        title: String,
    ): Boolean {
        val cacheDir = applicationContext.cacheDir
        val finalFile = File(cacheDir, apkFileName)
        val tmpFile = File(cacheDir, "$apkFileName.tmp")

        // 1. Si hay checksums.txt publicado, obtener el SHA-256 esperado para este APK
        val expectedSha256 = if (checksumsUrl.isNotEmpty()) {
            fetchExpectedSha256(checksumsUrl, apkFileName)
        } else {
            null
        }

        var conn: HttpURLConnection? = null
        return try {
            if (tmpFile.exists()) tmpFile.delete()
            conn = openFollowingRedirects(apkUrl, connectTimeoutMs = 15000, readTimeoutMs = 45000)
            if (conn.responseCode != 200) {
                Log.w(TAG, "Error HTTP ${conn.responseCode} pre-descargando $apkFileName")
                return false
            }

            val digest = MessageDigest.getInstance("SHA-256")
            var totalRead = 0L
            conn.inputStream.use { input ->
                FileOutputStream(tmpFile).use { output ->
                    val buffer = ByteArray(65536)
                    while (true) {
                        val read = input.read(buffer)
                        if (read == -1) break
                        output.write(buffer, 0, read)
                        digest.update(buffer, 0, read)
                        totalRead += read
                    }
                    output.flush()
                }
            }

            if (expectedSize > 0L && totalRead != expectedSize) {
                Log.w(TAG, "Tamaño incompleto ($totalRead vs $expectedSize bytes); descartando .tmp")
                tmpFile.delete()
                return false
            }

            val actualSha256 = digest.digest().joinToString("") { "%02x".format(it) }
            if (!expectedSha256.isNullOrEmpty() && !actualSha256.equals(expectedSha256, ignoreCase = true)) {
                Log.e(TAG, "SHA-256 NO coincide para $apkFileName! Esperado=$expectedSha256 Actual=$actualSha256")
                tmpFile.delete()
                return false
            }

            // Limpiar otros APKs obsoletos en caché antes de renombrar el nuevo
            cacheDir.listFiles()?.forEach { f ->
                if (f.isFile && f.name.endsWith(".apk") && f.name != apkFileName) {
                    try {
                        f.delete()
                    } catch (_: Exception) {
                    }
                }
            }

            if (finalFile.exists()) finalFile.delete()
            if (!tmpFile.renameTo(finalFile)) {
                tmpFile.copyTo(finalFile, overwrite = true)
                tmpFile.delete()
            }

            BereaPreloadStore.savePreloaded(
                context = applicationContext,
                path = finalFile.absolutePath,
                version = version,
                tagName = tagName,
                fileName = apkFileName,
                sizeBytes = totalRead,
                sha256 = actualSha256,
                releaseNotes = releaseNotes,
                title = title,
            )
            true
        } catch (e: Exception) {
            Log.w(TAG, "Error en pre-descarga silenciosa: ${e.message}")
            try {
                tmpFile.delete()
            } catch (_: Exception) {
            }
            false
        } finally {
            conn?.disconnect()
        }
    }

    private fun openFollowingRedirects(
        rawUrl: String,
        connectTimeoutMs: Int,
        readTimeoutMs: Int
    ): HttpURLConnection {
        var currentUrl = rawUrl
        var redirects = 0
        while (redirects < 8) {
            val conn = (URL(currentUrl).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                instanceFollowRedirects = false
                connectTimeout = connectTimeoutMs
                readTimeout = readTimeoutMs
                setRequestProperty("Accept", "application/octet-stream")
                setRequestProperty("User-Agent", "BereaInterlineal-MobileApp/1.0")
            }
            val code = conn.responseCode
            if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                val loc = conn.getHeaderField("Location")
                conn.disconnect()
                if (loc.isNullOrEmpty()) return conn
                currentUrl = loc
                redirects++
            } else {
                return conn
            }
        }
        throw IllegalStateException("Demasiadas redirecciones descargando APK")
    }

    private fun fetchExpectedSha256(checksumsUrl: String, targetFileName: String): String? {
        var conn: HttpURLConnection? = null
        return try {
            conn = openFollowingRedirects(checksumsUrl, connectTimeoutMs = 10000, readTimeoutMs = 10000)
            if (conn.responseCode != 200) return null
            val text = BufferedReader(InputStreamReader(conn.inputStream, Charsets.UTF_8)).use { it.readText() }
            for (line in text.lines()) {
                val trimmed = line.trim()
                if (trimmed.isEmpty()) continue
                val parts = trimmed.split(Regex("\\s+"))
                if (parts.size >= 2 && parts[1].equals(targetFileName, ignoreCase = true)) {
                    val hash = parts[0].trim()
                    if (hash.length == 64) return hash
                }
            }
            null
        } catch (e: Exception) {
            Log.w(TAG, "No se pudo leer checksums.txt: ${e.message}")
            null
        } finally {
            conn?.disconnect()
        }
    }

    private fun getInstalledVersionName(): String {
        return try {
            val pInfo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                applicationContext.packageManager.getPackageInfo(
                    applicationContext.packageName,
                    PackageManager.PackageInfoFlags.of(0)
                )
            } else {
                @Suppress("DEPRECATION")
                applicationContext.packageManager.getPackageInfo(applicationContext.packageName, 0)
            }
            pInfo.versionName ?: "1.3.0"
        } catch (_: Exception) {
            "1.3.0"
        }
    }

    private fun detectAbiFromFileName(fileName: String): String {
        val lower = fileName.lowercase()
        return when {
            lower.contains("x86_64") || lower.contains("x86-64") || lower.contains("amd64") -> "x86_64"
            lower.contains("x86") -> "x86"
            lower.contains("arm64-v8a") || lower.contains("arm64") || lower.contains("aarch64") -> "arm64-v8a"
            lower.contains("armeabi-v7a") || lower.contains("armeabi") || lower.contains("armv7") -> "armeabi-v7a"
            else -> "universal"
        }
    }

    private fun selectBestApkAsset(assets: JSONArray?): Triple<JSONObject?, String, String> {
        if (assets == null || assets.length() == 0) return Triple(null, "", "")
        val supportedAbis = if (Build.SUPPORTED_ABIS != null && Build.SUPPORTED_ABIS.isNotEmpty()) {
            Build.SUPPORTED_ABIS.map { it.lowercase().trim() }
        } else {
            listOf("arm64-v8a", "armeabi-v7a")
        }

        val apkItems = mutableListOf<Pair<JSONObject, String>>()
        var checksumsUrl = ""

        for (i in 0 until assets.length()) {
            val item = assets.optJSONObject(i) ?: continue
            val name = item.optString("name", "")
            val url = item.optString("browser_download_url", "")
            if (name.equals("checksums.txt", ignoreCase = true) && url.isNotEmpty()) {
                checksumsUrl = url
            } else if (name.lowercase().endsWith(".apk") && url.isNotEmpty()) {
                apkItems.add(item to detectAbiFromFileName(name))
            }
        }

        // 1. Coincidencia por prioridad de ABI soportada
        for (abi in supportedAbis) {
            val match = apkItems.firstOrNull { it.second == abi }
            if (match != null) return Triple(match.first, match.second, checksumsUrl)
        }
        // 2. Fallback a universal
        val uni = apkItems.firstOrNull { it.second == "universal" }
        if (uni != null) return Triple(uni.first, uni.second, checksumsUrl)

        return Triple(null, "", checksumsUrl)
    }

    private fun fetchLatestGitHubRelease(installedVersion: String): JSONObject? {
        var conn: HttpURLConnection? = null
        return try {
            conn = (URL(GITHUB_RELEASES_URL).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 10000
                readTimeout = 10000
                setRequestProperty("Accept", "application/vnd.github.v3+json")
                setRequestProperty("User-Agent", "BereaInterlineal-MobileApp/1.0")
            }
            if (conn.responseCode != 200) return null

            val bodyText = BufferedReader(InputStreamReader(conn.inputStream, Charsets.UTF_8)).use {
                it.readText()
            }
            val arr = JSONArray(bodyText)
            var bestObj: JSONObject? = null
            var bestVer = ""

            for (i in 0 until arr.length()) {
                val item = arr.optJSONObject(i) ?: continue
                if (item.optBoolean("draft", false)) continue
                if (item.optBoolean("prerelease", false)) continue
                val tag = item.optString("tag_name", "").trim()
                val ver = tag.removePrefix("v").removePrefix("V").trim()
                if (ver.isEmpty()) continue
                if (bestVer.isEmpty() || isRemoteVersionNewer(bestVer, ver)) {
                    bestVer = ver
                    bestObj = item
                }
            }

            if (bestObj == null || !isRemoteVersionNewer(installedVersion, bestVer)) {
                return null
            }

            val tag = bestObj.optString("tag_name", "v$bestVer").trim()
            val title = bestObj.optString("name", "Berea Interlineal $tag").trim()
            val body = bestObj.optString("body", "")
            val mandatoryRegex = Regex(
                """<!--\s*(?:UPDATE_POLICY\s*:\s*MANDATORY|MANDATORY\s*:\s*true)\s*-->""",
                RegexOption.IGNORE_CASE
            )
            val minVerRegex = Regex(
                """<!--\s*MIN_VERSION\s*:\s*([vV]?\d+(?:\.\d+)*(?:\+\d+)?)\s*-->""",
                RegexOption.IGNORE_CASE
            )
            val isMandatory = mandatoryRegex.containsMatchIn(body)
            val minVer = minVerRegex.find(body)?.groupValues?.getOrNull(1)
                ?.trim()?.removePrefix("v")?.removePrefix("V").orEmpty()

            val cleanedBody = body.replace(Regex("""<!--[\s\S]*?-->"""), "")
            val previewLines = cleanedBody.lines()
                .map { l ->
                    l.replace(Regex("""^#+\s*"""), "")
                        .replace("**", "")
                        .replace(Regex("""^[\-\*]\s+"""), "• ")
                        .trim()
                }
                .filter { it.isNotEmpty() && !it.startsWith(">") && !it.startsWith("---") && !it.startsWith("|") }
                .take(3)
            val notesPreview = if (previewLines.isNotEmpty()) {
                previewLines.joinToString("\n").take(260)
            } else {
                "Incluye mejoras de estudio bíblico, rendimiento y nuevas herramientas."
            }

            val (bestApk, bestAbi, checksumsUrl) = selectBestApkAsset(bestObj.optJSONArray("assets"))

            JSONObject().apply {
                put("tagName", tag)
                put("version", bestVer)
                put("title", title)
                put("notesPreview", notesPreview)
                put("fullNotes", body)
                put("isMandatory", isMandatory)
                if (minVer.isNotEmpty()) put("minSupportedVersion", minVer)
                if (bestApk != null) {
                    put("apkFileName", bestApk.optString("name", ""))
                    put("apkDownloadUrl", bestApk.optString("browser_download_url", ""))
                    put("apkSizeBytes", bestApk.optLong("size", 0L))
                    put("apkAbi", bestAbi)
                }
                if (checksumsUrl.isNotEmpty()) {
                    put("checksumsUrl", checksumsUrl)
                }
            }
        } catch (e: Exception) {
            Log.w(TAG, "Sin acceso a GitHub en worker OTA: ${e.message}")
            null
        } finally {
            conn?.disconnect()
        }
    }
}
