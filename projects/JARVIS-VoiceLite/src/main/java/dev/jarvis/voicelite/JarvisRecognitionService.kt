package dev.jarvis.voicelite

import android.content.Intent
import android.os.Bundle
import android.speech.RecognitionService
import android.speech.RecognitionListener
import android.speech.SpeechRecognizer

/**
 * Framework-recognizer bridge required by Android's voice assistant registration.
 * Uses the device speech engine, never connects to any custom remote AI endpoint.
 */
class JarvisRecognitionService : RecognitionService() {
    private var client: SpeechRecognizer? = null

    override fun onStartListening(intent: Intent?, callback: Callback) {
        client?.cancel()
        client?.destroy()
        client = null
        if (!SpeechRecognizer.isOnDeviceRecognitionAvailable(this)) {
            callback.error(SpeechRecognizer.ERROR_CLIENT)
            return
        }
        try {
            client = SpeechRecognizer.createOnDeviceSpeechRecognizer(this).apply {
                setRecognitionListener(object : RecognitionListener {
                    override fun onReadyForSpeech(params: Bundle?) { callback.readyForSpeech(params) }
                    override fun onBeginningOfSpeech() { callback.beginningOfSpeech() }
                    override fun onRmsChanged(rmsdB: Float) { callback.rmsChanged(rmsdB) }
                    override fun onBufferReceived(buffer: ByteArray?) { callback.bufferReceived(buffer) }
                    override fun onEndOfSpeech() { callback.endOfSpeech() }
                    override fun onError(error: Int) { callback.error(error) }
                    override fun onResults(results: Bundle?) { callback.results(results) }
                    override fun onPartialResults(results: Bundle?) { callback.partialResults(results) }
                    override fun onEvent(eventType: Int, params: Bundle?) { callback.error(SpeechRecognizer.ERROR_CLIENT) }
                })
                startListening(intent ?: Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH))
            }
        } catch (_: RuntimeException) {
            callback.error(SpeechRecognizer.ERROR_CLIENT)
        }
    }

    override fun onStopListening(callback: Callback) {
        client?.stopListening()
    }

    override fun onCancel(callback: Callback) {
        client?.cancel()
        client?.destroy()
        client = null
    }

    override fun onDestroy() {
        client?.cancel()
        client?.destroy()
        client = null
        super.onDestroy()
    }
}
