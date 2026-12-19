#!/usr/bin/env python3
"""Apply JARVIS provider routing to a pinned Freedive ModelSettings.kt.

Fail closed if upstream source markers change. This avoids silently shipping
a provider UI whose buttons cannot open the expected model configuration.
"""
from pathlib import Path
import sys

assert len(sys.argv) == 2, "usage: apply_provider_routes.py ModelSettings.kt"
p = Path(sys.argv[1])
source = p.read_text(encoding="utf-8")

def replace_once(before: str, after: str) -> None:
    global source
    count = source.count(before)
    if count != 1:
        raise SystemExit(f"Expected one upstream anchor, found {count}: {before[:80]}")
    source = source.replace(before, after, 1)

replace_once(
    "        val previous = ModelSession.current\n",
    """        val previous = ModelSession.current
        // JARVIS explicit user-choice entry points; no provider is selected automatically.
        when (intent.getStringExtra("jarvis_mode")) {
            "chatgpt" -> {
                val account = previous?.config?.account?.takeIf {
                    it.provider == ModelProvider.CHATGPT
                }
                if (account != null) connected(account, previous?.config?.model)
                else signIn(ModelProvider.CHATGPT)
                return
            }
            "nano" -> return configure(ModelProvider.PHONE,
                previous?.takeIf { it.config.phone })
            "gguf" -> return configure(ModelProvider.CUSTOM,
                previous?.takeIf {
                    it.config.provider == ModelProvider.CUSTOM &&
                        it.config.baseUrl.startsWith("http://127.0.0.1:")
                })
        }
""")
replace_once(
    "                setText(previous?.config?.baseUrl ?: provider.url)\n",
    """                val localGGUF = intent.getStringExtra("jarvis_mode") == "gguf"
                setText(previous?.config?.baseUrl ?: if (localGGUF)
                    "http://127.0.0.1:8080/v1" else provider.url)
""")
replace_once(
    "            fun validServer(config: PlannerConfig): Boolean {\n",
    """            fun validServer(config: PlannerConfig): Boolean {
                // A local-only selection must never become a remote paid endpoint.
                if (intent.getStringExtra("jarvis_mode") == "gguf") {
                    val uri = android.net.Uri.parse(config.baseUrl)
                    if (uri.scheme != "http" || uri.host != "127.0.0.1" ||
                        uri.port !in 1..65535) {
                        note.text = "로컬 GGUF 서버는 http://127.0.0.1:포트/v1 주소만 허용합니다"
                        return false
                    }
                }
""")
p.write_text(source, encoding="utf-8")
print("JARVIS provider routing patch applied to", p)
