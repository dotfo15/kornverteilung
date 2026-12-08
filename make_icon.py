"""Erzeugt das Programmsymbol (assets/icon.png, assets/icon.ico).

Motiv: Laborsieb schräg von oben – Metallrahmen, Siebgewebe, grobe Körner
bleiben liegen, feine Körner fallen durch.

    uv run make_icon.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

S = 1024                      # Zeichengröße, wird für Kantenglättung verkleinert
BG_TOP, BG_BOT = (38, 72, 138), (20, 40, 86)
METAL_DARK, METAL_LIGHT = (120, 130, 145), (236, 240, 245)
MESH_BG = (34, 44, 62)
MESH = (196, 204, 216)
GRAIN = (238, 160, 48)
GRAIN_DARK = (190, 112, 24)
OUT = Path(__file__).resolve().parent / "assets"

CX, TOP, BOT, RX, RY = 512, 330, 540, 410, 140   # Sieb: Mitte, Oberkante, Unterkante, Halbachsen


def _ellipse(cx, cy, rx, ry):
    return [cx - rx, cy - ry, cx + rx, cy + ry]


def _metal(size) -> Image.Image:
    """Waagerechter Metallverlauf (dunkel – hell – dunkel) für den Rahmen."""
    g = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(g)
    x0, x1 = CX - RX, CX + RX
    for x in range(size):
        t = min(max((x - x0) / (x1 - x0), 0), 1)
        u = 1 - abs(t - 0.38) / 0.62          # Glanzlicht etwas links der Mitte
        u = max(0.0, min(1.0, u)) ** 1.4
        d.line([(x, 0), (x, size)], fill=tuple(round(a + (b - a) * u) for a, b in zip(METAL_DARK, METAL_LIGHT)))
    return g


def _grain(d, x, y, r):
    d.ellipse(_ellipse(x, y, r, r * 0.85), fill=GRAIN_DARK)
    d.ellipse(_ellipse(x - r * 0.08, y - r * 0.1, r * 0.86, r * 0.7), fill=GRAIN)


def draw() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # Hintergrund: abgerundetes Quadrat mit senkrechtem Verlauf
    bg = Image.new("RGB", (S, S))
    bd = ImageDraw.Draw(bg)
    for y in range(S):
        t = y / (S - 1)
        bd.line([(0, y), (S, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=200, fill=255)
    img.paste(bg, (0, 0), m)

    # fallende Feinkörner unter dem Sieb (zuerst, damit der Rahmen sie oben überdeckt)
    d = ImageDraw.Draw(img)
    for x, y, r in [(400, 735, 30), (600, 750, 26), (500, 820, 26), (690, 840, 20), (330, 870, 20),
                    (580, 905, 20)]:
        _grain(d, x, y, r)

    # Rahmen (Zylindermantel + Unterkante) mit Metallverlauf
    body = Image.new("L", (S, S), 0)
    bdm = ImageDraw.Draw(body)
    bdm.rectangle([CX - RX, TOP, CX + RX, BOT], fill=255)
    bdm.ellipse(_ellipse(CX, BOT, RX, RY), fill=255)
    img.paste(_metal(S), (0, 0), body)
    d = ImageDraw.Draw(img)
    d.arc(_ellipse(CX, BOT, RX, RY), 0, 180, fill=(90, 98, 112), width=8)   # Unterkante betonen

    # Oberseite: Rand und Siebgewebe
    d.ellipse(_ellipse(CX, TOP, RX, RY), fill=METAL_LIGHT)
    irx, iry = RX - 40, RY - 26
    mesh = Image.new("RGB", (S, S), MESH_BG)
    md = ImageDraw.Draw(mesh)
    step = 74
    for x in range(CX - irx, CX + irx + 1, step):
        md.line([(x, TOP - iry), (x, TOP + iry)], fill=MESH, width=12)
    ystep = step * iry / irx * 1.25            # perspektivisch gestaucht
    y = TOP - iry
    while y <= TOP + iry:
        md.line([(CX - irx, y), (CX + irx, y)], fill=MESH, width=10)
        y += ystep
    mm = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mm).ellipse(_ellipse(CX, TOP, irx, iry), fill=255)
    img.paste(mesh, (0, 0), mm)
    d = ImageDraw.Draw(img)
    d.arc(_ellipse(CX, TOP, irx, iry), 180, 360, fill=METAL_DARK, width=10)  # Innenkante (Schatten)

    # grobe Körner bleiben auf dem Gewebe liegen
    for x, y, r in [(370, 320, 58), (520, 295, 50), (640, 345, 64), (470, 380, 40), (760, 300, 38)]:
        _grain(d, x, y, r)
    return img


def main() -> None:
    OUT.mkdir(exist_ok=True)
    big = draw()
    png = big.resize((256, 256), Image.LANCZOS)
    png.save(OUT / "icon.png")
    png.save(OUT / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    # Vorschau aller Größen nebeneinander
    sizes = [16, 24, 32, 48, 64, 128, 256]
    sheet = Image.new("RGBA", (sum(sizes) + 10 * len(sizes) + 10, 276), (240, 240, 240, 255))
    x = 10
    for s in sizes:
        sheet.alpha_composite(big.resize((s, s), Image.LANCZOS), (x, 266 - s))
        x += s + 10
    sheet.save(OUT / "icon_preview.png")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
