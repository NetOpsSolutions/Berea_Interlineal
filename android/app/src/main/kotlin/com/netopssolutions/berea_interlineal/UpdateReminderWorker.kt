package com.netopssolutions.berea_interlineal

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.TimeUnit

/**
 * Helper unificado para construir y mostrar las notificaciones amigables de actualización
 * de Berea Interlineal desde:
 *   1. Comprobación en primer plano (MainActivity)
 *   2. Notificación Push instantánea (BereaFirebaseMessagingService / FCM)
 *   3. Recordatorio periódico en segundo plano cada 12 horas (UpdateReminderWorker / WorkManager)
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
        val detailsSuffix = buildString {
            if (abi.isNotEmpty() || size.isNotEmpty()) {
                append(" (")
                if (abi.isNotEmpty()) append(abi)
                if (abi.isNotEmpty() && size.isNotEmpty()) append(" • ")
                if (size.isNotEmpty()) append(size)
                append(")")
            }
        }

        val notifTitle = customTitle?.trim()?.takeIf { it.isNotEmpty() }
            ?: "✨ ¡No te pierdas las novedades de Berea Interlineal!"

        val shortSummary = if (isMandatory) {
            "Por favor actualiza a $cleanTag (actualización obligatoria). Tus datos están 100% seguros."
        } else {
            "Por favor actualiza a $cleanTag$detailsSuffix. Pulsa para ver las notas y novedades."
        }

        val expandedBody = if (isMandatory) {
            "¡No te pierdas las novedades de Berea Interlineal! Por favor actualiza a la versión $cleanTag.\n\n$cleanNotes\n\n⚠️ Esta actualización es obligatoria para continuar. Tus notas, marcadores y resaltados permanecerán 100% intactos."
        } else {
            "¡No te pierdas las novedades de Berea Interlineal! Por favor actualiza a la versión $cleanTag.\n\n$cleanNotes\n\nPulsa para revisar las notas de la versión y descargar."
        }

        val accentColor = if (isMandatory) 0xFFB45309.toInt() else 0xFF1F3A93.toInt()
        val actionLabel = "Ver notas y actualizar"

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
 * Worker nativo de Android WorkManager que se ejecuta en segundo plano cada ~12 horas
 * (incluso con la app cerrada o tras reiniciar el teléfono).
 *
 * Comprueba si existe una versión más nueva publicada en GitHub Releases (o un push
 * obligatorio pendiente) y muestra un recordatorio amigable para que el usuario revise
 * las notas de la versión y actualice sin perder sus datos.
 */
class UpdateReminderWorker(
    appContext: Context,
    workerParams: WorkerParameters
) : Worker(appContext, workerParams) {

    companion object {
        private const val TAG = "BereaReminder"
        const val UNIQUE_WORK_NAME = "berea_ota_12h_reminder"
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
    }

    override fun doWork(): Result {
        val installedVersion = getInstalledVersionName()
        Log.d(TAG, "Ejecutando comprobación periódica 12h (versión instalada: $installedVersion)")

        var candidateTag = ""
        var candidateVersion = ""
        var candidateNotes = ""
        var candidateMandatory = false
        var candidateMinVersion = ""

        // 1. Consultar GitHub Releases si hay conexión disponible
        val ghRelease = fetchLatestGitHubRelease(installedVersion)
        if (ghRelease != null) {
            candidateTag = ghRelease.optString("tagName", "")
            candidateVersion = ghRelease.optString("version", "")
            candidateNotes = ghRelease.optString("notesPreview", "")
            candidateMandatory = ghRelease.optBoolean("isMandatory", false)
            candidateMinVersion = ghRelease.optString("minSupportedVersion", "")
        }

        // 2. Combinar con cualquier push FCM obligatorio guardado previamente (soporte offline o caché)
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
                        candidateNotes = pending.optString("notesPreview", candidateNotes)
                        candidateMandatory = pending.optBoolean("isMandatory", false) || candidateMandatory
                        candidateMinVersion = pending.optString("minSupportedVersion", candidateMinVersion)
                    } else if (pending.optBoolean("isMandatory", false)) {
                        candidateMandatory = true
                    }
                } else if (pVer.isNotEmpty()) {
                    // Ya actualizado -> limpiar bloqueo antiguo
                    prefs.edit().remove(BereaFirebaseMessagingService.KEY_PENDING_PUSH_JSON).apply()
                }
            } catch (e: Exception) {
                Log.w(TAG, "Error leyendo push pendiente: ${e.message}")
            }
        }

        // 3. Si hay una versión más nueva que la instalada, mostrar el recordatorio amigable
        if (candidateVersion.isNotEmpty() && isRemoteVersionNewer(installedVersion, candidateVersion)) {
            val effectiveMandatory = candidateMandatory ||
                (candidateMinVersion.isNotEmpty() && isRemoteVersionNewer(installedVersion, candidateMinVersion))

            val payloadJson = JSONObject().apply {
                put("fromPush", true)
                put("fromReminder", true)
                put("tagName", candidateTag.ifEmpty { "v$candidateVersion" })
                put("version", candidateVersion)
                put("notesPreview", candidateNotes)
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
                notesPreview = candidateNotes,
                isMandatory = effectiveMandatory,
                payloadJson = payloadJson,
            )
            Log.d(TAG, "Recordatorio 12h mostrado para $candidateTag (mandatory=$effectiveMandatory)")
        } else {
            BereaUpdateNotificationHelper.cancelNotification(applicationContext)
            Log.d(TAG, "App al día (v$installedVersion); sin recordatorio pendiente.")
        }

        return Result.success()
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

            JSONObject().apply {
                put("tagName", tag)
                put("version", bestVer)
                put("notesPreview", notesPreview)
                put("isMandatory", isMandatory)
                if (minVer.isNotEmpty()) put("minSupportedVersion", minVer)
            }
        } catch (e: Exception) {
            Log.w(TAG, "Sin acceso a GitHub en verificación 12h: ${e.message}")
            null
        } finally {
            conn?.disconnect()
        }
    }
}
