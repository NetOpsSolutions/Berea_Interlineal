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
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import org.json.JSONObject

/**
 * Servicio nativo de Firebase Cloud Messaging (FCM) para Berea Interlineal.
 *
 * Recibe notificaciones push de nuevas actualizaciones (opcionales u obligatorias)
 * incluso cuando la aplicación está cerrada o en segundo plano, las muestra en la
 * bandeja nativa de Android y persiste el estado de actualización obligatoria para
 * que la app lo haga cumplir de inmediato al abrirse.
 */
class BereaFirebaseMessagingService : FirebaseMessagingService() {

    companion object {
        private const val TAG = "BereaFCM"
        const val PREFS_NAME = "berea_fcm_ota_prefs"
        const val KEY_PENDING_PUSH_JSON = "pending_push_json"
        const val NOTIFICATION_CHANNEL_ID = "berea_ota_updates"
        const val NOTIFICATION_ID_OTA = 1001
        const val ACTION_OPEN_OTA_UPDATE = "com.netopssolutions.berea_interlineal.ACTION_OPEN_OTA_UPDATE"
        const val EXTRA_OTA_PAYLOAD = "ota_payload"
    }

    override fun onNewToken(token: String) {
        super.onNewToken(token)
        Log.d(TAG, "FCM token actualizado (${token.take(12)}...)")
    }

    override fun onMessageReceived(remoteMessage: RemoteMessage) {
        super.onMessageReceived(remoteMessage)
        val data = remoteMessage.data
        val notifTitle = remoteMessage.notification?.title
        val notifBody = remoteMessage.notification?.body

        val msgType = data["type"] ?: "ota_update"
        if (msgType != "ota_update" && data["tagName"].isNullOrBlank() && notifTitle.isNullOrBlank()) {
            return
        }

        val tagName = data["tagName"]?.trim().orEmpty().ifEmpty {
            data["version"]?.trim()?.let { if (it.startsWith("v", true)) it else "v$it" } ?: "Nueva versión"
        }
        val version = data["version"]?.trim().orEmpty().ifEmpty {
            tagName.removePrefix("v").removePrefix("V")
        }
        val isMandatory = data["mandatory"]?.equals("true", ignoreCase = true) == true ||
            data["isMandatory"]?.equals("true", ignoreCase = true) == true
        val minVersion = data["minVersion"]?.trim().orEmpty()
        val notesPreview = data["notesPreview"]?.trim().orEmpty().ifEmpty {
            notifBody?.trim().orEmpty().ifEmpty {
                if (isMandatory) {
                    "Actualización obligatoria requerida para continuar. Tus notas, marcadores y resaltados están 100% seguros."
                } else {
                    "Nueva versión disponible con mejoras de estudio bíblico e interlineal."
                }
            }
        }
        val title = data["title"]?.trim().orEmpty().ifEmpty {
            notifTitle?.trim().orEmpty().ifEmpty {
                if (isMandatory) {
                    "⚠️ Actualización obligatoria $tagName"
                } else {
                    "Nueva actualización $tagName disponible"
                }
            }
        }

        // Construir payload estructurado para Flutter (MainActivity -> UpdateService)
        val payloadObj = JSONObject().apply {
            put("fromPush", true)
            put("tagName", tagName)
            put("version", version)
            put("title", title)
            put("notesPreview", notesPreview)
            put("isMandatory", isMandatory)
            if (minVersion.isNotEmpty()) {
                put("minSupportedVersion", minVersion)
            }
        }
        val payloadJson = payloadObj.toString()

        // Guardar en SharedPreferences si es obligatoria para hacerla cumplir al abrir la app
        // incluso si el usuario entra desde el icono en lugar de pulsar la notificación.
        if (isMandatory) {
            getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
                .edit()
                .putString(KEY_PENDING_PUSH_JSON, payloadJson)
                .apply()
        }

        showPushNotification(
            title = title,
            tagName = tagName,
            version = version,
            notesPreview = notesPreview,
            isMandatory = isMandatory,
            payloadJson = payloadJson,
        )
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

    private fun ensureNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            val channel = NotificationChannel(
                NOTIFICATION_CHANNEL_ID,
                "Actualizaciones de Berea Interlineal",
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = "Notifica cuando hay nuevas versiones obligatorias u opcionales"
                enableVibration(true)
            }
            manager.createNotificationChannel(channel)
        }
    }

    private fun showPushNotification(
        title: String,
        tagName: String,
        version: String,
        notesPreview: String,
        isMandatory: Boolean,
        payloadJson: String,
    ) {
        if (!hasNotificationPermission()) {
            Log.w(TAG, "Permiso POST_NOTIFICATIONS no concedido; se omitió la notificación visual.")
            return
        }
        ensureNotificationChannel()

        val tapIntent = Intent(this, MainActivity::class.java).apply {
            action = ACTION_OPEN_OTA_UPDATE
            putExtra(EXTRA_OTA_PAYLOAD, payloadJson)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP
        }

        val pendingFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        } else {
            PendingIntent.FLAG_UPDATE_CURRENT
        }

        val pendingIntent = PendingIntent.getActivity(
            this,
            NOTIFICATION_ID_OTA,
            tapIntent,
            pendingFlags
        )

        val shortSummary = if (isMandatory) {
            "Actualización obligatoria $tagName. Pulsa para descargar sin perder tus datos."
        } else {
            "Versión $version lista. Pulsa para ver novedades y descargar."
        }

        val expandedBody = if (isMandatory) {
            "$notesPreview\n\n⚠️ Esta actualización es obligatoria para continuar. Tus notas, marcadores y resaltados permanecerán intactos."
        } else {
            "$notesPreview\n\nPulsa para revisar las notas de la versión y descargar."
        }

        val accentColor = if (isMandatory) 0xFFB45309.toInt() else 0xFF1F3A93.toInt()
        val actionText = if (isMandatory) "Actualizar ahora" else "Revisar y descargar"

        try {
            val notification = NotificationCompat.Builder(this, NOTIFICATION_CHANNEL_ID)
                .setSmallIcon(R.drawable.ic_stat_update)
                .setColor(accentColor)
                .setContentTitle(title)
                .setContentText(shortSummary)
                .setStyle(NotificationCompat.BigTextStyle().bigText(expandedBody))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(
                    if (isMandatory) NotificationCompat.CATEGORY_STATUS
                    else NotificationCompat.CATEGORY_RECOMMENDATION
                )
                .setAutoCancel(true)
                .setContentIntent(pendingIntent)
                .addAction(R.drawable.ic_stat_update, actionText, pendingIntent)
                .build()

            NotificationManagerCompat.from(this).notify(NOTIFICATION_ID_OTA, notification)
        } catch (e: SecurityException) {
            Log.w(TAG, "SecurityException mostrando notificación FCM: ${e.message}")
        }
    }
}
