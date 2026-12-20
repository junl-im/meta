package dev.jarvis.voicelite
import org.junit.Test
import org.junit.Assert.*
import org.json.JSONObject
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
    @Test fun tokenRefreshCanOmitOptionalIdentityToken() {
        val saved = JSONObject("""{"scope":"resource.invoke chatgpt.tokens.use.direct","client_id":"oaiapp_example","subject":"user","identity_verified":true,"refresh_token":"old"}""")
        val renewed = JSONObject("""{"access_token":"new","refresh_token":"new-refresh"}""")
        JarvisBrain.mergeRenewedTokens(saved, renewed)
        assertEquals("oaiapp_example", renewed.getString("client_id"))
        assertEquals("new-refresh", renewed.getString("refresh_token"))
        assertFalse(renewed.has("id_token"))
    }
}
