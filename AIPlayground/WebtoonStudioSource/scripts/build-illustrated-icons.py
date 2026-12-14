"""Slice the studio's original painted PNG icon atlases into runtime PNGs."""
from pathlib import Path
from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "src" / "web" / "assets"
SETS = (
    ("studio-tools-atlas-a.png", ("layer-panel.png", "layer-bubble.png", "layer-text.png", "layer-drawing.png")),
    ("studio-tools-atlas-b.png", ("tool-eraser.png", "tool-soft-eraser.png", "tool-restore.png", "tool-paste.png")),
)

for atlas_name, names in SETS:
    atlas = Image.open(ASSETS / atlas_name).convert("RGBA")
    half_x, half_y = atlas.width // 2, atlas.height // 2
    cells = ((0, 0, half_x, half_y), (half_x, 0, atlas.width, half_y),
             (0, half_y, half_x, atlas.height), (half_x, half_y, atlas.width, atlas.height))
    for name, cell in zip(names, cells):
        art = atlas.crop(cell)
        bounds = art.getchannel("A").point(lambda alpha: 255 if alpha > 8 else 0).getbbox()
        if not bounds:
            raise ValueError(f"Empty icon cell: {name}")
        art = art.crop(bounds)
        side = max(art.size)
        padded = Image.new("RGBA", (side + 48, side + 48), (0, 0, 0, 0))
        padded.alpha_composite(art, ((padded.width - art.width) // 2, (padded.height - art.height) // 2))
        padded.resize((192, 192), Image.Resampling.LANCZOS).save(ASSETS / name, optimize=True)

brand = Image.open(ASSETS / "studio-small-brand-master.png").convert("RGBA")
brand = brand.crop((24, 24, brand.width - 24, brand.height - 24))
brand.resize((256, 256), Image.Resampling.LANCZOS).save(ASSETS / "studio-small-brand.png", optimize=True)
for size in (16, 32, 48):
    brand.resize((size, size), Image.Resampling.LANCZOS).save(ASSETS / f"studio-favicon-{size}.png", optimize=True)

empty = Image.open(ASSETS / "studio-layer-empty-master.png").convert("RGBA")
empty.thumbnail((480, 280), Image.Resampling.LANCZOS)
canvas = Image.new("RGBA", (480, 280), (0, 0, 0, 0))
canvas.alpha_composite(empty, ((480 - empty.width) // 2, (280 - empty.height) // 2))
canvas.save(ASSETS / "layer-empty.png", optimize=True)
