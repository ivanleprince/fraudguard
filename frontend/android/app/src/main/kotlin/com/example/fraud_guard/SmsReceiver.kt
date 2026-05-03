package com.example.fraud_guard

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.provider.Telephony
import android.util.Log
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import org.json.JSONObject
import java.io.OutputStream
import java.net.HttpURLConnection
import java.net.URL

/**
 * Receives incoming SMS messages in the background and calls the FraudGuard
 * backend to check whether each message looks like a MoMo scam.
 *
 * If the result is "suspicious" or "fake" a local notification is posted so
 * the user can review it even when the Flutter app is closed.
 *
 * The API base URL is read from SharedPreferences key "fg_api_url" (written
 * by the Flutter app on first launch). Falls back to the emulator loopback.
 */
class SmsReceiver : BroadcastReceiver() {

    companion object {
        private const val TAG = "FraudGuard/SMS"
        private const val DEFAULT_API_URL = "http://10.0.2.2:8000/api/v1/sms/check"
        private const val PREFS_NAME = "FlutterSharedPreferences"
        private const val PREFS_API_URL_KEY = "flutter.fg_api_url"
        private const val CHANNEL_ID = "fraudguard_sms_alerts"

        // Extra keys forwarded to MainActivity so Flutter can pre-fill the Check screen
        const val EXTRA_SMS_SENDER  = "fg_sms_sender"
        const val EXTRA_SMS_MESSAGE = "fg_sms_message"
    }

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Telephony.Sms.Intents.SMS_RECEIVED_ACTION) return

        val messages = Telephony.Sms.Intents.getMessagesFromIntent(intent)
        if (messages.isNullOrEmpty()) return

        // Group multi-part SMS messages by originating address
        val grouped = mutableMapOf<String, StringBuilder>()
        for (msg in messages) {
            val sender = msg.originatingAddress ?: continue
            grouped.getOrPut(sender) { StringBuilder() }.append(msg.messageBody)
        }

        for ((sender, bodyBuilder) in grouped) {
            val body = bodyBuilder.toString()
            Log.d(TAG, "SMS from $sender — sending to fraud check")
            CoroutineScope(Dispatchers.IO).launch {
                checkSms(context, sender, body)
            }
        }
    }

    private fun getApiUrl(context: Context): String {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        return prefs.getString(PREFS_API_URL_KEY, null)?.let { "$it/sms/check" }
            ?: DEFAULT_API_URL
    }

    private fun checkSms(context: Context, sender: String, message: String) {
        try {
            val url = URL(getApiUrl(context))
            val conn = url.openConnection() as HttpURLConnection
            conn.requestMethod = "POST"
            conn.setRequestProperty("Content-Type", "application/json")
            conn.doOutput = true
            conn.connectTimeout = 10_000
            conn.readTimeout = 15_000

            val payload = JSONObject().apply {
                put("sender", sender)
                put("message", message)
            }.toString()

            val out: OutputStream = conn.outputStream
            out.write(payload.toByteArray(Charsets.UTF_8))
            out.flush()

            if (conn.responseCode != 200) {
                Log.w(TAG, "Non-200 response: ${conn.responseCode}")
                return
            }

            val responseText = conn.inputStream.bufferedReader().readText()
            val json = JSONObject(responseText)
            val verdict = json.optString("verdict", "safe")
            val riskScore = json.optDouble("risk_score", 0.0)

            Log.i(TAG, "SMS check: verdict=$verdict risk=$riskScore sender=$sender")

            if (verdict == "suspicious" || verdict == "fake") {
                val explanation = json.optString("explanation", "This SMS may be a scam. Do not share your PIN.")
                postNotification(context, verdict, sender, message, explanation)
            }

        } catch (e: Exception) {
            Log.e(TAG, "SMS check failed: ${e.message}", e)
        }
    }

    private fun postNotification(
        context: Context,
        verdict: String,
        sender: String,
        message: String,
        explanation: String
    ) {
        try {
            val notificationManager = context.getSystemService(Context.NOTIFICATION_SERVICE)
                    as android.app.NotificationManager

            // Create notification channel (required for Android 8+)
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.O) {
                val channel = android.app.NotificationChannel(
                    CHANNEL_ID,
                    "FraudGuard SMS Alerts",
                    android.app.NotificationManager.IMPORTANCE_HIGH
                ).apply {
                    description = "Alerts when a suspicious MoMo SMS is detected"
                    enableVibration(true)
                }
                notificationManager.createNotificationChannel(channel)
            }

            // Tap opens the app pre-filled with the SMS for review
            val openIntent = Intent(context, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
                putExtra(EXTRA_SMS_SENDER, sender)
                putExtra(EXTRA_SMS_MESSAGE, message)
            }
            val pendingIntent = PendingIntent.getActivity(
                context,
                sender.hashCode(),
                openIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )

            val title = if (verdict == "fake") "⚠️ FAKE MoMo SMS Detected!" else "⚠️ Suspicious SMS Detected"
            val shortText = "From: $sender — Tap to review"

            val notification = androidx.core.app.NotificationCompat.Builder(context, CHANNEL_ID)
                .setSmallIcon(android.R.drawable.ic_dialog_alert)
                .setContentTitle(title)
                .setContentText(shortText)
                .setStyle(
                    androidx.core.app.NotificationCompat.BigTextStyle()
                        .bigText(explanation)
                )
                .setPriority(androidx.core.app.NotificationCompat.PRIORITY_HIGH)
                .setAutoCancel(true)
                .setContentIntent(pendingIntent)
                .build()

            notificationManager.notify(sender.hashCode(), notification)

        } catch (e: Exception) {
            Log.e(TAG, "Failed to post notification: ${e.message}", e)
        }
    }
}
