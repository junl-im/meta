package dev.jarvis.voicelite

import org.junit.Assert.assertEquals
import org.junit.Test

class VoiceVolumeControllerTest {
    @Test fun waitingAndSpeakingReturnToOriginal() {
        var volume = 8
        val controller = VoiceVolumeController({ volume }, { 15 }, { volume = it })
        controller.waiting()
        assertEquals(6, volume)
        controller.speaking()
        assertEquals(8, volume)
        controller.waiting()
        assertEquals(6, volume)
        controller.restore()
        assertEquals(8, volume)
    }

    @Test fun explicitUserChangeIsPreserved() {
        var volume = 8
        val controller = VoiceVolumeController({ volume }, { 15 }, { volume = it })
        controller.waiting()
        volume = 4 // User presses a volume button while Jarvis is waiting.
        controller.restore()
        assertEquals(4, volume)
    }

    @Test fun zeroVolumeStaysZeroWhileWaiting() {
        var volume = 0
        val controller = VoiceVolumeController({ volume }, { 15 }, { volume = it })
        controller.waiting()
        assertEquals(0, volume)
        controller.restore()
        assertEquals(0, volume)
    }
}
