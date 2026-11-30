"""Procedural drawing: a tiny ginger kitten squeezed into a too-small
cardboard box, yawning, one paw draped over the edge.

Drawn entirely with PIL primitives on a 2x supersampled canvas, then
downscaled for smooth edges. Deterministic: no randomness, no time,
no network, no external assets.

Layer order (back to front): background -> flaps -> box interior ->
kitten body (mostly hidden behind the front panel) -> box front face
-> head -> paws over the rim.
"""
from PIL import Image, ImageDraw, ImageFilter

SS = 2            # supersampling factor
W, H = 1024, 1024
CW, CH = W * SS, H * SS

# ---- palette (warm, soft) ----
CREAM_TOP = (253, 246, 234)
CREAM_BOT = (243, 229, 208)
FLOOR = (238, 220, 194)
GLOW = (255, 226, 178)
KRAFT = (198, 155, 98)
KRAFT_DARK = (178, 132, 76)
KRAFT_LIGHT = (214, 175, 120)
KRAFT_EDGE = (150, 108, 58)
BOX_INNER = (122, 84, 48)
FUR = (242, 178, 110)
FUR_LIGHT = (250, 203, 148)
FUR_DARK = (224, 148, 84)
STRIPE = (233, 162, 96)
PINK = (244, 164, 164)
NOSE = (226, 110, 110)
MOUTH_DARK = (122, 59, 46)
TONGUE = (240, 140, 140)
EYE = (96, 58, 38)
CREAM_FUR = (252, 236, 210)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, top, bottom):
    px = img.load()
    for y in range(img.height):
        c = lerp(top, bottom, y / max(1, img.height - 1))
        for x in range(img.width):
            px[x, y] = c


def rrect(d, box, rad, **kw):
    d.rounded_rectangle(box, radius=rad, **kw)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def poly(d, pts, **kw):
    d.polygon(pts, **kw)


def round_poly(d, pts, r, **kw):
    """Polygon with softly rounded corners (circles at each vertex)."""
    d.polygon(pts, **kw)
    for (x, y) in pts:
        d.ellipse([x - r, y - r, x + r, y + r], **kw)


def soft_shadow(base, cx, cy, rx, ry, blur, alpha=90):
    """Soft elliptical shadow on its own layer, composited back."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(120, 80, 40, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def draw():
    img = Image.new("RGB", (CW, CH), CREAM_TOP)
    vgrad(img, CREAM_TOP, CREAM_BOT)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm morning glow, upper left ----
    glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-500, -500, 1500, 1100], fill=GLOW + (70,))
    glow = glow.filter(ImageFilter.GaussianBlur(260))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- floor band (very subtle) ----
    d.rectangle([0, 1680, CW, CH], fill=FLOOR)
    d.line([0, 1680, CW, 1680], fill=(226, 202, 168), width=4)

    # ---- soft shadow under the box ----
    base = img.convert("RGBA")
    soft_shadow(base, 1024, 1900, 760, 70, 60, alpha=80)
    img = base.convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # ================= BOX =================
    box_top_y = 1180
    box_bot_y = 1860
    # side flaps, open and angled outward
    poly(d, [(330, 1180), (180, 1000), (430, 960), (560, 1180)],
         fill=KRAFT_LIGHT)
    poly(d, [(1718, 1180), (1868, 1000), (1618, 960), (1488, 1180)],
         fill=KRAFT_DARK)

    # interior opening (dark, behind kitten)
    ellipse(d, 1024, 1180, 700, 150, fill=BOX_INNER)

    # ================= KITTEN BODY (in the box, behind front panel) ====
    # Squished body mass; only its top cap shows above the rim.
    ellipse(d, 1024, 1330, 560, 330, fill=FUR)
    ellipse(d, 1024, 1400, 360, 200, fill=FUR_LIGHT)  # chest patch
    # soft side shading on the body cap
    ellipse(d, 620, 1240, 150, 90, fill=FUR_DARK + (70,))
    ellipse(d, 1428, 1240, 150, 90, fill=FUR_DARK + (70,))

    # ================= BOX FRONT FACE (covers the body) =================
    # smooth vertical gradient, row by row, clipped to the trapezoid
    for y in range(box_top_y, box_bot_y):
        t = (y - box_top_y) / (box_bot_y - box_top_y)
        c = lerp(KRAFT_LIGHT, KRAFT_DARK, t)
        xl = 330 + (408 - 330) * t
        xr = 1718 - (1718 - 1640) * t
        d.line([(xl, y), (xr, y)], fill=c)
    # soft shadow just under the rim
    d.rectangle([330, 1180, 1718, 1212], fill=(120, 84, 44, 55))
    # top rim highlight + edges
    d.line([(330, 1180), (1718, 1180)], fill=KRAFT_LIGHT, width=10)
    d.line([(330, 1180), (408, 1860)], fill=KRAFT_EDGE, width=5)
    d.line([(1718, 1180), (1640, 1860)], fill=KRAFT_EDGE, width=5)
    d.line([(408, 1860), (1640, 1860)], fill=KRAFT_EDGE, width=5)
    # tape strip down the middle of the front face
    d.polygon([(1004, 1180), (1048, 1180), (1042, 1860), (1010, 1860)],
              fill=(206, 164, 108))
    d.polygon([(1004, 1180), (1048, 1180), (1042, 1860), (1010, 1860)],
              outline=(170, 126, 72))
    # two faint vertical corrugation hints
    for x in (640, 1410):
        d.line([(x, 1230), (x - 16, 1830)], fill=(190, 146, 90), width=3)

    # ================= HEAD =================
    hx, hy, hr = 1024, 830, 360  # head centre / radius
    # ears as plain polygons (downscaling softens the corners; round_poly
    # left ball artefacts at the flat top vertices)
    poly(d, [(hx - 290, hy - 170), (hx - 355, hy - 450),
             (hx - 275, hy - 450), (hx - 95, hy - 315)], fill=FUR)
    poly(d, [(hx - 255, hy - 215), (hx - 305, hy - 410),
             (hx - 245, hy - 410), (hx - 150, hy - 315)], fill=PINK)
    poly(d, [(hx + 290, hy - 170), (hx + 355, hy - 450),
             (hx + 275, hy - 450), (hx + 95, hy - 315)], fill=FUR)
    poly(d, [(hx + 255, hy - 215), (hx + 305, hy - 410),
             (hx + 245, hy - 410), (hx + 150, hy - 315)], fill=PINK)

    # head circle
    ellipse(d, hx, hy, hr, hr, fill=FUR)
    # soft forehead stripes (short, light)
    for dx, wdt in ((-120, 18), (0, 20), (120, 18)):
        d.line([(hx + dx, hy - 285), (hx + dx, hy - 205)], fill=STRIPE,
               width=wdt)
    # cheek fluff: lighter side patches
    ellipse(d, hx - 250, hy + 90, 130, 110, fill=FUR_LIGHT)
    ellipse(d, hx + 250, hy + 90, 130, 110, fill=FUR_LIGHT)
    # muzzle patch (smaller than round 1)
    ellipse(d, hx, hy + 150, 175, 115, fill=CREAM_FUR)

    # ---- eyes: half-closed, content (upper lid covers top half) ----
    for ex in (hx - 165, hx + 165):
        ellipse(d, ex, hy - 20, 82, 64, fill=(255, 248, 238))
        ellipse(d, ex, hy + 8, 48, 42, fill=(150, 104, 62))
        ellipse(d, ex, hy + 8, 25, 27, fill=EYE)
        ellipse(d, ex - 13, hy - 6, 9, 9, fill=(255, 255, 255))
        # upper lid (fur coloured) covering top ~55%
        d.pieslice([ex - 86, hy - 88, ex + 86, hy + 48], 180, 360, fill=FUR)
        # lid crease line
        d.arc([ex - 86, hy - 88, ex + 86, hy + 48], 200, 340, fill=FUR_DARK,
              width=5)
        # happy curve under the lid
        d.arc([ex - 58, hy - 42, ex + 58, hy + 42], 20, 160, fill=EYE, width=6)

    # ---- nose: small soft triangle (downscaling rounds the corners) ----
    poly(d, [(hx - 42, hy + 105), (hx + 42, hy + 105), (hx, hy + 152)],
         fill=NOSE)
    d.line([(hx, hy + 152), (hx, hy + 198)], fill=(190, 120, 110), width=6)

    # ---- yawning mouth: small open oval ----
    ellipse(d, hx, hy + 258, 66, 56, fill=MOUTH_DARK)
    ellipse(d, hx, hy + 282, 42, 28, fill=TONGUE)
    d.arc([hx - 66, hy + 202, hx + 66, hy + 314], 0, 180,
          fill=(150, 90, 70), width=5)

    # ---- blush ----
    ellipse(d, hx - 270, hy + 120, 52, 34, fill=PINK + (110,))
    ellipse(d, hx + 270, hy + 120, 52, 34, fill=PINK + (110,))

    # ---- whiskers (thin, soft, two per side) ----
    for side in (-1, 1):
        for dy, ang in ((0, -12), (38, 8)):
            x0 = hx + side * 185
            y0 = hy + 150 + dy
            x1 = hx + side * 330
            y1 = y0 + ang
            d.line([(x0, y0), (x1, y1)], fill=(255, 244, 228, 200), width=4)

    # ================= PAWS OVER THE RIM =================
    # left paw resting on the rim
    ellipse(d, 640, 1165, 100, 55, fill=FUR)
    ellipse(d, 640, 1155, 58, 30, fill=FUR_LIGHT)
    # right paw draped over the front-top edge, dangling
    px = 1420
    rrect(d, [px - 95, 1165, px + 95, 1420], 85, fill=FUR)
    ellipse(d, px, 1400, 92, 68, fill=FUR)          # paw pad end
    ellipse(d, px, 1380, 60, 42, fill=FUR_LIGHT)    # inner pad
    for dx in (-40, 0, 40):                          # toe lines
        d.line([(px + dx, 1360), (px + dx, 1420)], fill=FUR_DARK, width=6)

    # downscale to final size
    img = img.resize((W, H), Image.LANCZOS)
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    draw().save(out, "PNG", optimize=True)
    print("wrote", out)
