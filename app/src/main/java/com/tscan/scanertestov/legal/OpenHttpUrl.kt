package com.tscan.scanertestov.legal

/**
 * Описание: открытие https-ссылки во внешнем браузере (политика, репозиторий).
 */
import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.net.Uri
import android.widget.Toast

fun Context.openHttpUrl(url: String) {
    val uri = Uri.parse(url.trim())
    val scheme = uri.scheme?.lowercase()
    if (scheme != "http" && scheme != "https") {
        Toast.makeText(this, "Некорректная ссылка", Toast.LENGTH_SHORT).show()
        return
    }
    val viewIntent = Intent(Intent.ACTION_VIEW, uri)
    val launchContext = findActivity() ?: this
    applyLaunchFlags(launchContext, viewIntent)
    val chooser = Intent.createChooser(viewIntent, null)
    applyLaunchFlags(launchContext, chooser)
    try {
        launchContext.startActivity(chooser)
    } catch (_: ActivityNotFoundException) {
        try {
            launchContext.startActivity(viewIntent)
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(
                launchContext,
                "Не удалось открыть ссылку. Установите браузер или откройте: $url",
                Toast.LENGTH_LONG,
            ).show()
        }
    }
}

private fun applyLaunchFlags(launchContext: Context, intent: Intent) {
    if (launchContext !is Activity) {
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
}

private tailrec fun Context.findActivity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}