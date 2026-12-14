"""Create the studio's small, high-contrast PNG icons without SVG assets."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[1] / "src" / "web" / "assets"
INK = "#184f59"
TEAL = "#159aa0"
PALE = "#effaf7"
ORANGE = "#f6a74f"
CORAL = "#e78274"
S = 4


def icon(name, paint):
    canvas = Image.new("RGBA", (96 * S, 96 * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    paint(draw)
    canvas.resize((96, 96), Image.Resampling.LANCZOS).save(ASSETS / name)


def box(draw, xy, fill, outline=INK, width=9, radius=10):
    draw.rounded_rectangle(tuple(int(v * S) for v in xy), radius * S,
                           fill=fill, outline=outline, width=width * S)


def line(draw, points, fill=INK, width=9, joint="curve"):
    draw.line([(int(x * S), int(y * S)) for x, y in points],
              fill=fill, width=width * S, joint=joint)


def poly(draw, points, fill, outline=INK, width=8):
    vertices = [(int(x * S), int(y * S)) for x, y in points]
    draw.polygon(vertices, fill=fill)
    draw.line(vertices + [vertices[0]], fill=outline, width=width * S, joint="curve")


def panel(draw):
    box(draw, (10, 11, 86, 85), "#ffffff", radius=9)
    draw.ellipse((66*S, 25*S, 77*S, 36*S), fill=ORANGE)
    line(draw, [(17, 72), (38, 49), (51, 61), (67, 43), (82, 60)], TEAL, 9)


def bubble(draw):
    box(draw, (9, 13, 86, 70), "#ffffff", radius=20)
    poly(draw, [(54, 68), (48, 88), (73, 69)], "#ffffff", width=7)
    line(draw, [(31, 41), (61, 41)], TEAL, 8)


def text(draw):
    box(draw, (17, 9, 79, 88), "#ffffff", radius=6)
    line(draw, [(30, 31), (66, 31)], CORAL, 10)
    line(draw, [(48, 31), (48, 58)], INK, 9)
    line(draw, [(37, 60), (59, 60)], INK, 7)


def pen(draw):
    poly(draw, [(16, 71), (62, 17), (80, 34), (34, 86)], PALE, width=8)
    poly(draw, [(16, 71), (34, 86), (12, 91)], ORANGE, width=5)
    line(draw, [(57, 22), (74, 39)], TEAL, 9)


def eraser(draw):
    poly(draw, [(14, 62), (48, 23), (81, 52), (47, 83)], "#ffffff", width=8)
    poly(draw, [(14, 62), (48, 23), (65, 38), (31, 78)], CORAL, width=6)
    line(draw, [(48, 83), (84, 83)], INK, 7)


def soft_eraser(draw):
    for start in range(5, 360, 45):
        draw.arc((11*S, 11*S, 85*S, 85*S), start, start+25, fill=TEAL, width=6*S)
    box(draw, (27, 32, 68, 64), "#fff7f4", radius=7, width=7)
    line(draw, [(30, 48), (45, 62)], CORAL, 8)


def restore(draw):
    draw.arc((17*S, 17*S, 79*S, 79*S), 40, 325, fill=INK, width=10*S)
    poly(draw, [(13, 23), (14, 52), (41, 38)], TEAL, width=5)


def paste(draw):
    box(draw, (21, 17, 77, 86), "#ffffff", radius=6)
    box(draw, (34, 10, 64, 28), PALE, radius=4, width=6)
    for y in (45, 59, 73):
        line(draw, [(33, y), (65, y)], TEAL, 6)


if __name__ == "__main__":
    fox = Image.open(sys.argv[1] if len(sys.argv) == 2 else ASSETS / "studio-brand-master.png").convert("RGBA")
    fox = fox.crop((25, 25, fox.width - 25, fox.height - 25))
    for size, name in ((512, "home-icon-webtoon.png"), (48, "studio-favicon-48.png"), (32, "studio-favicon-32.png"), (16, "studio-favicon-16.png")):
        fox.resize((size, size), Image.Resampling.LANCZOS).save(ASSETS / name, optimize=True)
    for name, paint in (("layer-panel.png", panel), ("layer-bubble.png", bubble),
                        ("layer-text.png", text), ("layer-drawing.png", pen),
                        ("tool-eraser.png", eraser), ("tool-soft-eraser.png", soft_eraser),
                        ("tool-restore.png", restore),
                        ("tool-paste.png", paste)):
        icon(name, paint)
