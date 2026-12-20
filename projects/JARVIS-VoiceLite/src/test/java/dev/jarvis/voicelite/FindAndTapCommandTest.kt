package dev.jarvis.voicelite

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class FindAndTapCommandTest {
    @Test fun acceptsExplicitSearchAndTap() {
        assertEquals("뮤즈", FindAndTapCommand.parse("뮤즈 찾아서 눌러줘"))
        assertEquals("설정", FindAndTapCommand.parse("설정을 찾을 때까지 스크롤해서 눌러줘"))
    }

    @Test fun rejectsUnrequestedOrSensitiveActions() {
        assertNull(FindAndTapCommand.parse("설정 눌러줘"))
        assertNull(FindAndTapCommand.parse("결제 찾아서 눌러줘"))
        assertNull(FindAndTapCommand.parse("확인 찾아서 눌러줘"))
        assertNull(FindAndTapCommand.parse("설정 찾아서 눌러줘 하지 마"))
    }
}
