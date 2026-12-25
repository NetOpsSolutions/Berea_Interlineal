package com.netopssolutions.berea_interlineal

import android.Manifest
import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale
import java.util.concurrent.TimeUnit

/**
 * Motor nativo de recordatorios diarios del Plan de Lectura Anual (v1.6.0).
 *
 * Características:
 *  • Canal dedicado `berea_daily_reading` con `IMPORTANCE_HIGH` y `VISIBILITY_PUBLIC`
 *    para mostrarse con claridad en la bandeja y en la pantalla bloqueada.
 *  • AlarmManager con `setExactAndAllowWhileIdle` (si hay permiso) o fallback seguro
 *    `setAndAllowWhileIdle` sin excepciones en Android 12–16.
 *  • Supresión inteligente: si la porción de hoy ya fue completada, no molesta al usuario.
 *  • Recordatorio nocturno opcional independiente ("solo si falta leer hoy").
 *  • Acción rápida "Recordar en 1 h" y Deep Link `ACTION_OPEN_DAILY_READING`.
 */
object DailyReadingScheduler {
    private const val TAG = "BereaDailyReading"
    const val CHANNEL_ID = "berea_daily_reading"
    const val NOTIFICATION_ID_DAILY = 1601
    const val NOTIFICATION_ID_EVENING = 1602

    const val PREFS_NAME = "berea_daily_reading_prefs"
    private const val KEY_ENABLED = "enabled"
    private const val KEY_HOUR = "hour"
    private const val KEY_MINUTE = "minute"
    private const val KEY_EVENING_ENABLED = "evening_enabled"
    private const val KEY_EVENING_HOUR = "evening_hour"
    private const val KEY_EVENING_MINUTE = "evening_minute"
    private const val KEY_PLAN_ID = "plan_id"
    private const val KEY_TODAY_DATE_ISO = "today_date_iso"
    private const val KEY_TODAY_DAY_NUMBER = "today_day_number"
    private const val KEY_TODAY_COMPLETED = "today_completed"
    private const val KEY_UPCOMING_JSON = "upcoming_json"

    const val ACTION_FIRE_PRIMARY =
        "com.netopssolutions.berea_interlineal.ACTION_DAILY_READING_PRIMARY"
    const val ACTION_FIRE_EVENING =
        "com.netopssolutions.berea_interlineal.ACTION_DAILY_READING_EVENING"
    const val ACTION_SNOOZE_1H =
        "com.netopssolutions.berea_interlineal.ACTION_DAILY_READING_SNOOZE_1H"
    const val ACTION_TEST_DELAYED =
        "com.netopssolutions.berea_interlineal.ACTION_DAILY_READING_TEST_DELAYED"
    const val ACTION_OPEN_DAILY_READING =
        "com.netopssolutions.berea_interlineal.ACTION_OPEN_DAILY_READING"

    const val EXTRA_DAY_NUMBER = "day_number"
    const val EXTRA_TITLE = "day_title"
    const val EXTRA_PASSAGES_LABEL = "passages_label"
    const val EXTRA_ESTIMATED_MINUTES = "estimated_minutes"
    const val EXTRA_IS_EVENING = "is_evening"
    const val EXTRA_FROM_SNOOZE = "from_snooze"

    private const val REQ_PRIMARY = 1610
    private const val REQ_EVENING = 1611
    private const val REQ_SNOOZE = 1612
    private const val REQ_TEST = 1613
    private const val REQ_OPEN_APP = 1614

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

    fun ensureChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager =
                context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            val channel = NotificationChannel(
                CHANNEL_ID,
                "Lectura Anual Diaria",
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description =
                    "Recordatorio diario del Plan de Lectura Anual de la Biblia en 365 días (visible en pantalla bloqueada)"
                lockscreenVisibility = Notification.VISIBILITY_PUBLIC
                enableVibration(true)
                setShowBadge(true)
            }
            manager.createNotificationChannel(channel)
        }
    }

    fun saveConfigAndReschedule(
        context: Context,
        enabled: Boolean,
        hour: Int,
        minute: Int,
        eveningEnabled: Boolean,
        eveningHour: Int,
        eveningMinute: Int,
        planId: String,
        todayDateIso: String,
        todayDayNumber: Int,
        todayCompleted: Boolean,
        upcomingJson: String,
    ) {
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            .edit()
            .putBoolean(KEY_ENABLED, enabled)
            .putInt(KEY_HOUR, hour.coerceIn(0, 23))
            .putInt(KEY_MINUTE, minute.coerceIn(0, 59))
            .putBoolean(KEY_EVENING_ENABLED, eveningEnabled)
            .putInt(KEY_EVENING_HOUR, eveningHour.coerceIn(0, 23))
            .putInt(KEY_EVENING_MINUTE, eveningMinute.coerceIn(0, 59))
            .putString(KEY_PLAN_ID, planId)
            .putString(KEY_TODAY_DATE_ISO, todayDateIso)
            .putInt(KEY_TODAY_DAY_NUMBER, todayDayNumber)
            .putBoolean(KEY_TODAY_COMPLETED, todayCompleted)
            .putString(KEY_UPCOMING_JSON, upcomingJson)
            .apply()

        if (todayCompleted) {
            cancelActiveNotifications(context)
        }

        rescheduleFromPrefs(context)
        DailyReadingRescheduleWorker.ensureScheduled(context)
    }

    fun rescheduleFromPrefs(context: Context) {
        ensureChannel(context)
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val enabled = prefs.getBoolean(KEY_ENABLED, false)
        val hour = prefs.getInt(KEY_HOUR, 7)
        val minute = prefs.getInt(KEY_MINUTE, 0)
        val eveningEnabled = prefs.getBoolean(KEY_EVENING_ENABLED, false)
        val eveningHour = prefs.getInt(KEY_EVENING_HOUR, 20)
        val eveningMinute = prefs.getInt(KEY_EVENING_MINUTE, 30)

        if (enabled) {
            scheduleDailyAlarm(
                context = context,
                action = ACTION_FIRE_PRIMARY,
                requestCode = REQ_PRIMARY,
                hour = hour,
                minute = minute
            )
        } else {
            cancelAlarm(context, ACTION_FIRE_PRIMARY, REQ_PRIMARY)
        }

        if (enabled && eveningEnabled) {
            scheduleDailyAlarm(
                context = context,
                action = ACTION_FIRE_EVENING,
                requestCode = REQ_EVENING,
                hour = eveningHour,
                minute = eveningMinute
            )
        } else {
            cancelAlarm(context, ACTION_FIRE_EVENING, REQ_EVENING)
        }
    }

    private fun scheduleDailyAlarm(
        context: Context,
        action: String,
        requestCode: Int,
        hour: Int,
        minute: Int,
    ) {
        val now = Calendar.getInstance()
        val target = Calendar.getInstance().apply {
            set(Calendar.HOUR_OF_DAY, hour)
            set(Calendar.MINUTE, minute)
            set(Calendar.SECOND, 0)
            set(Calendar.MILLISECOND, 0)
            if (timeInMillis <= now.timeInMillis + 1500L) {
                add(Calendar.DAY_OF_YEAR, 1)
            }
        }
        val intent = Intent(context, DailyReadingAlarmReceiver::class.java).apply {
            this.action = action
        }
        scheduleAtMillis(context, target.timeInMillis, intent, requestCode)
        Log.d(
            TAG,
            "Alarma programada ($action) para ${String.format(Locale.US, "%02d:%02d", hour, minute)} -> ${target.time}"
        )
    }

    private fun scheduleAtMillis(
        context: Context,
        triggerAtMillis: Long,
        intent: Intent,
        requestCode: Int,
    ) {
        val alarmManager = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
        val flags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        } else {
            PendingIntent.FLAG_UPDATE_CURRENT
        }
        val pi = PendingIntent.getBroadcast(context, requestCode, intent, flags)

        try {
            val canExact = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                alarmManager.canScheduleExactAlarms()
            } else {
                true
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                if (canExact) {
                    alarmManager.setExactAndAllowWhileIdle(
                        AlarmManager.RTC_WAKEUP,
                        triggerAtMillis,
                        pi
                    )
                } else {
                    alarmManager.setAndAllowWhileIdle(
                        AlarmManager.RTC_WAKEUP,
                        triggerAtMillis,
                        pi
                    )
                }
            } else {
                alarmManager.setExact(AlarmManager.RTC_WAKEUP, triggerAtMillis, pi)
            }
        } catch (se: SecurityException) {
            Log.w(TAG, "Sin permiso exacto; usando setAndAllowWhileIdle: ${se.message}")
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                alarmManager.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAtMillis, pi)
            } else {
                alarmManager.set(AlarmManager.RTC_WAKEUP, triggerAtMillis, pi)
            }
        } catch (e: Exception) {
            Log.w(TAG, "Error programando alarma diaria: ${e.message}")
        }
    }

    private fun cancelAlarm(context: Context, action: String, requestCode: Int) {
        try {
            val alarmManager = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
            val intent = Intent(context, DailyReadingAlarmReceiver::class.java).apply {
                this.action = action
            }
            val flags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            } else {
                PendingIntent.FLAG_UPDATE_CURRENT
            }
            val pi = PendingIntent.getBroadcast(context, requestCode, intent, flags)
            alarmManager.cancel(pi)
            pi.cancel()
        } catch (_: Exception) {
        }
    }

    fun cancelActiveNotifications(context: Context) {
        try {
            val nm = NotificationManagerCompat.from(context)
            nm.cancel(NOTIFICATION_ID_DAILY)
            nm.cancel(NOTIFICATION_ID_EVENING)
        } catch (_: Exception) {
        }
    }

    fun scheduleSnooze1Hour(
        context: Context,
        dayNumber: Int,
        title: String,
        passagesLabel: String,
        estimatedMinutes: Int,
    ) {
        cancelActiveNotifications(context)
        val triggerMs = System.currentTimeMillis() + TimeUnit.HOURS.toMillis(1)
        val intent = Intent(context, DailyReadingAlarmReceiver::class.java).apply {
            action = ACTION_TEST_DELAYED
            putExtra(EXTRA_DAY_NUMBER, dayNumber)
            putExtra(EXTRA_TITLE, title)
            putExtra(EXTRA_PASSAGES_LABEL, passagesLabel)
            putExtra(EXTRA_ESTIMATED_MINUTES, estimatedMinutes)
            putExtra(EXTRA_FROM_SNOOZE, true)
        }
        scheduleAtMillis(context, triggerMs, intent, REQ_SNOOZE)
        Log.d(TAG, "Recordatorio pospuesto 1 hora para Día $dayNumber")
    }

    fun scheduleDelayedVerification(
        context: Context,
        delaySeconds: Int,
        dayNumber: Int,
        title: String,
        passagesLabel: String,
        estimatedMinutes: Int,
    ) {
        ensureChannel(context)
        val safeSec = delaySeconds.coerceIn(3, 3600)
        val triggerMs = System.currentTimeMillis() + safeSec * 1000L
        val intent = Intent(context, DailyReadingAlarmReceiver::class.java).apply {
            action = ACTION_TEST_DELAYED
            putExtra(EXTRA_DAY_NUMBER, dayNumber)
            putExtra(EXTRA_TITLE, title)
            putExtra(EXTRA_PASSAGES_LABEL, passagesLabel)
            putExtra(EXTRA_ESTIMATED_MINUTES, estimatedMinutes)
            putExtra(EXTRA_FROM_SNOOZE, false)
        }
        scheduleAtMillis(context, triggerMs, intent, REQ_TEST)
        Log.d(TAG, "Notificación de verificación programada en ${safeSec}s para Día $dayNumber")
    }

    data class TodayReadingPayload(
        val dayNumber: Int,
        val title: String,
        val passagesLabel: String,
        val estimatedMinutes: Int,
        val isCompleted: Boolean,
        val isLeapGraceDay: Boolean,
    )

    fun resolveTodayFromPrefs(context: Context): TodayReadingPayload {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val todayIso = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())
        val storedTodayIso = prefs.getString(KEY_TODAY_DATE_ISO, "") ?: ""
        val storedTodayCompleted = prefs.getBoolean(KEY_TODAY_COMPLETED, false)
        val fallbackDay = prefs.getInt(KEY_TODAY_DAY_NUMBER, 1)
        val rawUpcoming = prefs.getString(KEY_UPCOMING_JSON, null)

        if (!rawUpcoming.isNullOrBlank()) {
            try {
                val arr = JSONArray(rawUpcoming)
                for (i in 0 until arr.length()) {
                    val obj = arr.optJSONObject(i) ?: continue
                    if (obj.optString("dateIso") == todayIso) {
                        val isComp = obj.optBoolean("isCompleted", false) ||
                            (storedTodayIso == todayIso && storedTodayCompleted)
                        return TodayReadingPayload(
                            dayNumber = obj.optInt("dayNumber", fallbackDay),
                            title = obj.optString("title", "Lectura Anual"),
                            passagesLabel = obj.optString("passagesLabel", "Tu porción bíblica de hoy"),
                            estimatedMinutes = obj.optInt("estimatedMinutes", 11),
                            isCompleted = isComp,
                            isLeapGraceDay = obj.optBoolean("isLeapGraceDay", false),
                        )
                    }
                }
                // Si pasaron más de 14 días sin abrir la app, usar la última entrada conocida
                if (arr.length() > 0) {
                    val last = arr.optJSONObject(arr.length() - 1)
                    if (last != null) {
                        return TodayReadingPayload(
                            dayNumber = last.optInt("dayNumber", fallbackDay),
                            title = last.optString("title", "Lectura Anual"),
                            passagesLabel = last.optString("passagesLabel", "Retoma tu Plan de Lectura Anual"),
                            estimatedMinutes = last.optInt("estimatedMinutes", 11),
                            isCompleted = false,
                            isLeapGraceDay = false,
                        )
                    }
                }
            } catch (e: Exception) {
                Log.w(TAG, "Error leyendo upcoming_json: ${e.message}")
            }
        }

        return TodayReadingPayload(
            dayNumber = fallbackDay,
            title = "Lectura Anual",
            passagesLabel = "Abre Berea para continuar tu Plan de 365 Días",
            estimatedMinutes = 11,
            isCompleted = storedTodayIso == todayIso && storedTodayCompleted,
            isLeapGraceDay = false,
        )
    }

    fun showNotification(
        context: Context,
        dayNumber: Int,
        title: String,
        passagesLabel: String,
        estimatedMinutes: Int,
        isEvening: Boolean = false,
        isLeapGraceDay: Boolean = false,
    ): Boolean {
        if (!hasNotificationPermission(context)) {
            Log.w(TAG, "Permiso POST_NOTIFICATIONS no concedido; no se muestra recordatorio diario.")
            return false
        }
        ensureChannel(context)

        val openIntent = Intent(context, MainActivity::class.java).apply {
            action = ACTION_OPEN_DAILY_READING
            putExtra(EXTRA_DAY_NUMBER, dayNumber)
            putExtra(EXTRA_PASSAGES_LABEL, passagesLabel)
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or
                Intent.FLAG_ACTIVITY_SINGLE_TOP or
                Intent.FLAG_ACTIVITY_CLEAR_TOP
        }
        val piFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        } else {
            PendingIntent.FLAG_UPDATE_CURRENT
        }
        val openPendingIntent =
            PendingIntent.getActivity(context, REQ_OPEN_APP, openIntent, piFlags)

        val snoozeIntent = Intent(context, DailyReadingAlarmReceiver::class.java).apply {
            action = ACTION_SNOOZE_1H
            putExtra(EXTRA_DAY_NUMBER, dayNumber)
            putExtra(EXTRA_TITLE, title)
            putExtra(EXTRA_PASSAGES_LABEL, passagesLabel)
            putExtra(EXTRA_ESTIMATED_MINUTES, estimatedMinutes)
        }
        val snoozePendingIntent =
            PendingIntent.getBroadcast(context, REQ_SNOOZE, snoozeIntent, piFlags)

        val contentTitle = when {
            isLeapGraceDay -> "✨ Día de Gracia y Repaso (29 de febrero)"
            isEvening -> "🌙 Lectura Anual — Día $dayNumber de 365 pendiente"
            else -> "Lectura Anual — Día $dayNumber de 365"
        }

        val shortText = when {
            isLeapGraceDay -> "Aprovecha este día para ponerte al día o meditar en tu Diario."
            else -> "Hoy te corresponde: $passagesLabel (≈ $estimatedMinutes min)"
        }

        val bigText = when {
            isLeapGraceDay ->
                "Hoy es 29 de febrero, Día de Gracia y Repaso de tu Plan Anual.\nToca para ponerte al día con lecturas pendientes o repasar tu Diario «¿Qué entendiste?»."
            isEvening ->
                "Aún tienes pendiente tu lectura del Día $dayNumber: $passagesLabel (≈ $estimatedMinutes min).\nToca para completar tu porción de hoy y guardar tu reflexión."
            else ->
                "Hoy te corresponde: $passagesLabel (≈ $estimatedMinutes min)\nToca para leer tu porción diaria y responder ¿Qué entendiste?"
        }

        val notifId = if (isEvening) NOTIFICATION_ID_EVENING else NOTIFICATION_ID_DAILY

        return try {
            val builder = NotificationCompat.Builder(context, CHANNEL_ID)
                .setSmallIcon(R.drawable.ic_stat_update)
                .setColor(0xFFB45309.toInt())
                .setContentTitle(contentTitle)
                .setContentText(shortText)
                .setStyle(NotificationCompat.BigTextStyle().bigText(bigText))
                .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
                .setCategory(NotificationCompat.CATEGORY_REMINDER)
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setDefaults(NotificationCompat.DEFAULT_ALL)
                .setAutoCancel(true)
                .setContentIntent(openPendingIntent)
                .addAction(R.drawable.ic_stat_update, "📖 Leer ahora", openPendingIntent)
                .addAction(R.drawable.ic_stat_update, "⏰ Recordar en 1 h", snoozePendingIntent)

            NotificationManagerCompat.from(context).notify(notifId, builder.build())
            Log.d(TAG, "Notificación diaria mostrada (id=$notifId, Día $dayNumber, VISIBILITY_PUBLIC)")
            true
        } catch (se: SecurityException) {
            Log.w(TAG, "SecurityException al mostrar notificación diaria: ${se.message}")
            false
        }
    }
}

/**
 * BroadcastReceiver que atiende los disparos programados de la Lectura Anual
 * (mañana, noche, posponer 1h y prueba de verificación).
 */
class DailyReadingAlarmReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        val action = intent?.action ?: return
        when (action) {
            DailyReadingScheduler.ACTION_FIRE_PRIMARY -> {
                val today = DailyReadingScheduler.resolveTodayFromPrefs(context)
                if (!today.isCompleted) {
                    DailyReadingScheduler.showNotification(
                        context = context,
                        dayNumber = today.dayNumber,
                        title = today.title,
                        passagesLabel = today.passagesLabel,
                        estimatedMinutes = today.estimatedMinutes,
                        isEvening = false,
                        isLeapGraceDay = today.isLeapGraceDay,
                    )
                }
                // Reprogramar automáticamente para mañana
                DailyReadingScheduler.rescheduleFromPrefs(context)
            }
            DailyReadingScheduler.ACTION_FIRE_EVENING -> {
                val today = DailyReadingScheduler.resolveTodayFromPrefs(context)
                if (!today.isCompleted) {
                    DailyReadingScheduler.showNotification(
                        context = context,
                        dayNumber = today.dayNumber,
                        title = today.title,
                        passagesLabel = today.passagesLabel,
                        estimatedMinutes = today.estimatedMinutes,
                        isEvening = true,
                        isLeapGraceDay = today.isLeapGraceDay,
                    )
                }
                DailyReadingScheduler.rescheduleFromPrefs(context)
            }
            DailyReadingScheduler.ACTION_SNOOZE_1H -> {
                val dayNum = intent.getIntExtra(DailyReadingScheduler.EXTRA_DAY_NUMBER, 1)
                val title = intent.getStringExtra(DailyReadingScheduler.EXTRA_TITLE) ?: "Lectura Anual"
                val passages = intent.getStringExtra(DailyReadingScheduler.EXTRA_PASSAGES_LABEL)
                    ?: "Tu porción bíblica de hoy"
                val estMin = intent.getIntExtra(DailyReadingScheduler.EXTRA_ESTIMATED_MINUTES, 11)
                DailyReadingScheduler.scheduleSnooze1Hour(
                    context = context,
                    dayNumber = dayNum,
                    title = title,
                    passagesLabel = passages,
                    estimatedMinutes = estMin,
                )
            }
            DailyReadingScheduler.ACTION_TEST_DELAYED -> {
                val fromSnooze = intent.getBooleanExtra(DailyReadingScheduler.EXTRA_FROM_SNOOZE, false)
                if (fromSnooze) {
                    val today = DailyReadingScheduler.resolveTodayFromPrefs(context)
                    if (today.isCompleted) return
                }
                val dayNum = intent.getIntExtra(DailyReadingScheduler.EXTRA_DAY_NUMBER, 1)
                val title = intent.getStringExtra(DailyReadingScheduler.EXTRA_TITLE) ?: "Lectura Anual"
                val passages = intent.getStringExtra(DailyReadingScheduler.EXTRA_PASSAGES_LABEL)
                    ?: "Génesis 1–3"
                val estMin = intent.getIntExtra(DailyReadingScheduler.EXTRA_ESTIMATED_MINUTES, 11)
                DailyReadingScheduler.showNotification(
                    context = context,
                    dayNumber = dayNum,
                    title = title,
                    passagesLabel = passages,
                    estimatedMinutes = estMin,
                    isEvening = false,
                )
            }
        }
    }
}

/**
 * Respaldo ligero con WorkManager (cada 12h) que garantiza que la alarma diaria
 * permanezca siempre reprogramada aun tras políticas agresivas de ahorro de batería.
 */
class DailyReadingRescheduleWorker(
    appContext: Context,
    workerParams: WorkerParameters
) : Worker(appContext, workerParams) {

    companion object {
        private const val UNIQUE_WORK_NAME = "berea_daily_reading_safeguard"

        fun ensureScheduled(context: Context) {
            try {
                val req = PeriodicWorkRequestBuilder<DailyReadingRescheduleWorker>(
                    12, TimeUnit.HOURS,
                    30, TimeUnit.MINUTES
                ).build()
                WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                    UNIQUE_WORK_NAME,
                    ExistingPeriodicWorkPolicy.KEEP,
                    req
                )
            } catch (e: Exception) {
                Log.w("BereaDailyReading", "No se pudo programar safeguard WorkManager: ${e.message}")
            }
        }
    }

    override fun doWork(): Result {
        DailyReadingScheduler.rescheduleFromPrefs(applicationContext)
        return Result.success()
    }
}
