#!/usr/bin/env python3
"""Patch the pinned Freedive ControlService with safe JARVIS overlay hooks."""
from pathlib import Path
import sys

assert len(sys.argv) == 2
file = Path(sys.argv[1])
code = file.read_text(encoding="utf-8")

def once(before, after):
    global code
    count = code.count(before)
    if count != 1:
        raise SystemExit(f"Expected exactly one ControlService anchor, got {count}: {before!r}")
    code = code.replace(before, after, 1)

once(
    "    private var agent: AgentRun? = null\n",
    """    private var agent: AgentRun? = null
    private var jarvisOrb: JarvisOrbView? = null
    // Queried on the main thread by JARVIS before rearming the microphone.
    internal val jarvisBusy get() = panel != null || agent != null
"""
)

once(
    "    internal fun showHandle(): Boolean {\n",
    """    /** Temporary, non-touchable status orb; Freedive keeps its own Stop button. */
    internal fun showJarvisOrb() {
        if (jarvisOrb != null || connected !== this ||
            getSystemService(KeyguardManager::class.java).isKeyguardLocked) return
        val bounds = safeArea()
        val width = ui.dp(84)
        val params = layout(width).apply {
            height = width
            flags = flags or LayoutParams.FLAG_NOT_TOUCHABLE
            x = bounds.right - width - ui.dp(12)
            y = bounds.top + ui.dp(10)
        }
        val view = JarvisOrbView(this)
        try {
            manager.addView(view, params)
            jarvisOrb = view
        } catch (_: RuntimeException) {
            if (view.parent != null) manager.removeViewImmediate(view)
        }
    }

    internal fun hideJarvisOrb() {
        jarvisOrb?.let { if (it.parent != null) manager.removeViewImmediate(it) }
        jarvisOrb = null
    }

    internal fun showHandle(): Boolean {
"""
)

once(
    "    internal fun hide() {\n",
    """    internal fun hide() {
        hideJarvisOrb()
"""
)

file.write_text(code, encoding="utf-8")
print("JARVIS ControlService lifecycle hooks installed")
