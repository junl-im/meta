package dev.jarvis.voicelite

import android.media.AudioManager

/** Keeps temporary voice-session volume changes from outliving the session. */
internal class VoiceVolumeController(
    private val read: () -> Int,
    private val maxVolume: () -> Int,
    private val write: (Int) -> Unit
) {
    constructor(audio: AudioManager) : this(
        { audio.getStreamVolume(AudioManager.STREAM_MUSIC) },
        { audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC) },
        { audio.setStreamVolume(AudioManager.STREAM_MUSIC, it, 0) }
    )
    private var original: Int? = null
    private var applied: Int? = null

    fun waiting() = change { baseline, _ -> (baseline - 2).coerceAtLeast(0) }

    fun speaking() = change { baseline, max ->
        maxOf(baseline, (max * 0.55f).toInt()).coerceIn(0, max)
    }

    private fun change(target: (Int, Int) -> Int) {
        runCatching {
            val current = read()
            if (original == null || current != applied) original = current
            val max = maxVolume()
            val next = target(original ?: current, max)
            if (next != current) write(next)
            applied = next
        }
    }

    fun restore() {
        runCatching {
            val baseline = original ?: return@runCatching
            val current = read()
            if (current == applied && current != baseline) {
                write(baseline)
            }
        }
        original = null
        applied = null
    }
}
