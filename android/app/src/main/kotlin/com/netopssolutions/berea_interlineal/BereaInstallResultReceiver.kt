package com.netopssolutions.berea_interlineal

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInstaller
import android.os.Build
import android.util.Log

/**
 * Receptor explícito (compatible con Android 14/15/16) para los resultados de
 * `PackageInstaller.Session.commit(...)`.
 *
 * Evita el bug de Android 15 en `Intent.ACTION_VIEW` (`Session was abandoned`) y
 * lanza directamente el diálogo nativo de confirmación de actualización.
 */
class BereaInstallResultReceiver : BroadcastReceiver() {

    companion object {
        private const val TAG = "BereaInstaller"
        const val ACTION_INSTALL_RESULT = "com.netopssolutions.berea_interlineal.ACTION_INSTALL_RESULT"
    }

    override fun onReceive(context: Context, intent: Intent) {
        val status = intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)
        val statusMessage = intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE) ?: ""
        Log.d(TAG, "PackageInstaller status=$status msg=$statusMessage")

        when (status) {
            PackageInstaller.STATUS_PENDING_USER_ACTION -> {
                val confirmIntent = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    intent.getParcelableExtra(Intent.EXTRA_INTENT, Intent::class.java)
                } else {
                    @Suppress("DEPRECATION")
                    intent.getParcelableExtra(Intent.EXTRA_INTENT)
                }
                if (confirmIntent != null) {
                    confirmIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    try {
                        context.startActivity(confirmIntent)
                    } catch (e: Exception) {
                        Log.e(TAG, "Error lanzando diálogo de confirmación de PackageInstaller: ${e.message}")
                        MainActivity.dispatchInstallResult(
                            success = false,
                            cancelled = false,
                            message = e.message ?: "No se pudo abrir el diálogo de instalación.",
                        )
                    }
                }
            }
            PackageInstaller.STATUS_SUCCESS -> {
                Log.d(TAG, "Actualización instalada correctamente vía PackageInstaller.Session")
                MainActivity.dispatchInstallResult(
                    success = true,
                    cancelled = false,
                    message = "Actualización instalada correctamente.",
                )
            }
            PackageInstaller.STATUS_FAILURE_ABORTED -> {
                Log.d(TAG, "Instalación cancelada por el usuario.")
                MainActivity.dispatchInstallResult(
                    success = false,
                    cancelled = true,
                    message = "Instalación cancelada por el usuario.",
                )
            }
            else -> {
                Log.e(TAG, "Error instalando APK (status=$status): $statusMessage")
                MainActivity.dispatchInstallResult(
                    success = false,
                    cancelled = false,
                    message = statusMessage.ifEmpty { "No se pudo completar la instalación (código $status)." },
                )
            }
        }
    }
}
