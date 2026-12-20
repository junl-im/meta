package dev.jarvis.voicelite
import org.junit.Test
import org.junit.Assert.*
class OAuthCallbackTest {
    @Test fun firstRegistrationUsesReturnedClient() {
        assertEquals("oaiapp_example",JarvisBrain.resolveCallbackClient(null,"oaiapp_example"))
        assertNull(JarvisBrain.resolveCallbackClient(null,null))
        assertNull(JarvisBrain.resolveCallbackClient(null,"dynamic_agent_client"))
        assertNull(JarvisBrain.resolveCallbackClient(null,"oaiapp_/injected"))
    }
    @Test fun returningRegistrationMustStayBound() {
        assertEquals("oaiapp_example",JarvisBrain.resolveCallbackClient("oaiapp_example",null))
        assertEquals("oaiapp_example",JarvisBrain.resolveCallbackClient("oaiapp_example","oaiapp_example"))
        assertNull(JarvisBrain.resolveCallbackClient("oaiapp_example","oaiapp_other"))
    }
}
