#!/usr/bin/env python3
"""Apply the JARVIS Full overlay to the pinned Freedive checkout.

The upstream directory must be a clean checkout at the reviewed commit.
This script refuses repeated application and changed anchor text.
"""
from pathlib import Path
import shutil
import subprocess
import sys

PIN = "33231ca05b46cc7ea52a3a6c2f59757785710fe6"
overlay = Path(__file__).resolve().parent
upstream = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else None
if upstream is None or not (upstream / ".git").exists():
    raise SystemExit("usage: integrate_full.py <clean pinned Freedive checkout>")
head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=upstream, text=True).strip()
status = subprocess.check_output(["git", "status", "--porcelain"], cwd=upstream, text=True).strip()
if head != PIN or status:
    raise SystemExit("Freedive checkout must be clean at pinned commit " + PIN)

source = overlay / "src/control/kotlin/dev/freedive"
target = upstream / "src/control/kotlin/dev/freedive"
for file in source.glob("*.kt"):
    if (target / file.name).exists():
        raise SystemExit("Refusing to overwrite upstream: " + file.name)
    shutil.copy2(file, target / file.name)

for patch, name in (("apply_voice_ui.py", "ControlService.kt"),
                    ("apply_provider_routes.py", "ModelSettings.kt")):
    subprocess.run([sys.executable, str(overlay / "patches" / patch), str(target / name)], check=True)

manifest = upstream / "src/control/AndroidManifest.xml"
text = manifest.read_text(encoding="utf-8")
marker = "    </application>"
if text.count(marker) != 1:
    raise SystemExit("Unexpected AndroidManifest application boundary")
additions = (overlay / "patches/AndroidManifest-additions.xml").read_text(encoding="utf-8")
additions = "\n".join(line for line in additions.splitlines() if not line.startswith("<!--"))
manifest.write_text(text.replace(marker, additions + "\n" + marker), encoding="utf-8")
print("JARVIS Full overlay integrated against", PIN)
