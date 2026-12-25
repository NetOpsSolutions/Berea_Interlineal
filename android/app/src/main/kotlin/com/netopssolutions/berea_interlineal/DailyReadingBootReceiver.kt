package com.netopssolutions.berea_interlineal

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.util.Log

/**
 * Reprograma automáticamente las alarmas del Plan de Lectura Anual tras:
 *  • Reinicio del dispositivo (`ACTION_BOOT_COMPLETED`)
 *  • Cambio de zona horaria o de hora del sistema (`ACTION_TIMEZONE_CHANGED`, `ACTION_TIME_CHANGED`)
 *  • Actualización OTA de la aplicación (`ACTION_MY_PACKAGE_REPLACED`)
 */
class DailyReadingBootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        val action = intent?.action ?: return
        if (action == Intent.ACTION_BOOT_COMPLETED ||
            action == Intent.ACTION_TIMEZONE_CHANGED ||
            action == Intent.ACTION_TIME_CHANGED ||
            action == Intent.ACTION_MY_PACKAGE_REPLACED
        ) {
            Log.d("BereaDailyReading", "Reprogramando recordatorios tras evento del sistema: $action")
            DailyReadingScheduler.rescheduleFromPrefs(context)
            DailyReadingRescheduleWorker.ensureScheduled(context)
        }
    }
}
