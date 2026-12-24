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
        val rawTitle = data["title"]?.trim().orEmpty().ifEmpty {
            notifTitle?.trim().orEmpty()
        }

        // Construir payload estructurado para Flutter (MainActivity -> UpdateService)
        val payloadObj = JSONObject().apply {
            put("fromPush", true)
            put("tagName", tagName)
            put("version", version)
            if (rawTitle.isNotEmpty()) put("title", rawTitle)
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

        // Disparar de inmediato la pre-descarga silenciosa condicionada a Wi-Fi.
        UpdateReminderWorker.enqueueWifiPreloadNow(this)

        // Si el teléfono ya está en Wi-Fi, no interrumpimos con un aviso prematuro de "descargar":
        // el worker descargará el APK silenciosamente y mostrará la notificación únicamente cuando
        // esté 100% descargado y verificado ("¡Berea Interlineal lista para instalar!").
        // Si está en datos móviles (sin Wi-Fi), sí avisamos de inmediato.
        if (!BereaUpdateNotificationHelper.isOnUnmeteredWifi(this)) {
            BereaUpdateNotificationHelper.showNotification(
                context = this,
                tagName = tagName,
                version = version,
                notesPreview = notesPreview,
                isMandatory = isMandatory,
                payloadJson = payloadJson,
                customTitle = rawTitle.takeIf { it.isNotEmpty() },
            )
        } else {
            Log.d(TAG, "En Wi-Fi: descarga silenciosa iniciada; se notificará cuando el APK esté listo para instalar.")
        }
    }
}
