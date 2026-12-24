package com.netopssolutions.berea_interlineal

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

/**
 * Receptor del sistema (`MY_PACKAGE_REPLACED`) que se ejecuta en la NUEVA versión
 * en el mismo instante en que Android termina de instalar la actualización.
 *
 * 1. Limpia la caché del APK ya instalado y asegura el recordatorio de 12h.
 * 2. Muestra al instante una notificación emergente «🎉 ¡Berea Interlineal actualizada!»
 *    con botón «Abrir ahora» (garantizada en Android 14/15/HONOR).
 * 3. Intenta reabrir `MainActivity` automáticamente en dispositivos que permiten
 *    el relanzamiento inmediato tras la instalación.
 */
class BereaPackageReplacedReceiver : BroadcastReceiver() {

    companion object {
        private const val TAG = "BereaPostUpdate"
        const val NOTIFICATION_ID_UPDATED = 1002
    }

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_MY_PACKAGE_REPLACED) return

        val versionName = getInstalledVersionName(context)
        Log.d(TAG, "MY_PACKAGE_REPLACED recibido en versión v$versionName")

        // 1. Limpiar caché de APK pre-descargado y re-asegurar recordatorio periódico 12h
        BereaPreloadStore.clearPreloaded(context, deleteFile = true)
        BereaUpdateNotificationHelper.cancelNotification(context)
        UpdateReminderWorker.schedulePeriodic12h(context)

        val launchIntent = Intent(context, MainActivity::class.java).apply {
            action = Intent.ACTION_MAIN
            addCategory(Intent.CATEGORY_LAUNCHER)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or
                Intent.FLAG_ACTIVITY_CLEAR_TOP or
                Intent.FLAG_ACTIVITY_SINGLE_TOP
        }

        // 2. Publicar notificación emergente garantizada para Android 14/15/HONOR
        showUpdatedReadyNotification(context, versionName, launchIntent)

        // 3. Intentar reapertura automática directa (si el sistema operativo lo permite)
        try {
            context.startActivity(launchIntent)
            Log.d(TAG, "Intento de reapertura automática de MainActivity enviado.")
        } catch (e: Exception) {
            Log.w(TAG, "Android bloqueó la reapertura automática en 2.º plano (notificación activa): ${e.message}")
        }
    }

    private fun showUpdatedReadyNotification(
        context: Context,
        versionName: String,
        launchIntent: Intent,
    ) {
        if (!BereaUpdateNotificationHelper.hasNotificationPermission(context)) {
            Log.w(TAG, "Sin permiso POST_NOTIFICATIONS para mostrar aviso post-actualización.")
            return
        }
        BereaUpdateNotificationHelper.ensureNotificationChannel(context)

        val pendingFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        } else {
            PendingIntent.FLAG_UPDATE_CURRENT
        }
        val pendingIntent = PendingIntent.getActivity(
            context,
            NOTIFICATION_ID_UPDATED,
            launchIntent,
            pendingFlags
        )

        val title = "🎉 ¡Berea Interlineal v$versionName actualizada!"
        val shortText = "Actualización completada. Pulsa para abrir y ver las novedades."
        val expandedText =
            "Berea Interlineal se actualizó a la versión v$versionName con éxito. " +
                "Tus notas, marcadores y resaltados permanecen 100% intactos. " +
                "Pulsa para abrir y ver las novedades."

        try {
            val notification = NotificationCompat.Builder(
                context,
                BereaUpdateNotificationHelper.NOTIFICATION_CHANNEL_ID
            )
                .setSmallIcon(R.drawable.ic_stat_update)
                .setColor(0xFF059669.toInt())
                .setContentTitle(title)
                .setContentText(shortText)
                .setStyle(NotificationCompat.BigTextStyle().bigText(expandedText))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_STATUS)
                .setAutoCancel(true)
                .setContentIntent(pendingIntent)
                .addAction(R.drawable.ic_stat_update, "Abrir ahora", pendingIntent)
                .build()

            NotificationManagerCompat.from(context).notify(NOTIFICATION_ID_UPDATED, notification)
        } catch (e: SecurityException) {
            Log.w(TAG, "SecurityException en notificación post-actualización: ${e.message}")
        }
    }

    private fun getInstalledVersionName(context: Context): String {
        return try {
            val pInfo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                context.packageManager.getPackageInfo(
                    context.packageName,
                    PackageManager.PackageInfoFlags.of(0)
                )
            } else {
                @Suppress("DEPRECATION")
                context.packageManager.getPackageInfo(context.packageName, 0)
            }
            pInfo.versionName ?: "1.3.0"
        } catch (_: Exception) {
            "1.3.0"
        }
    }
}
