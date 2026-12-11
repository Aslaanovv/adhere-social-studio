"""
Render three candidate LinkedIn cover directions (2256x382) into build/directions/.

Standalone: reads only the committed .ttf fonts, writes only to build/directions/.
Copy is taken verbatim from launch/00-ALL-PLATFORMS-LAUNCH-COPYBOOK.md.

    python3 generator/render_directions.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(STUDIO, "assets", "fonts")
OUT_DIR = os.path.join(STUDIO, "build", "directions")

W, H = 2256, 382
SAFE_X = 392  # LinkedIn overlays the company logo bottom-left; keep this clear

# Real copy, from the launch copybook
EYEBROW = "ADHERE FOR DIGITAL SOLUTIONS"
HEAD_A = "Transform Your"
HEAD_B = "Digital Presence."
SUB = "Custom Shopify & React Engineering   ·   UX/UI Systems   ·   Brand Identity"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def tracked(draw, x, y, text, f, fill, tracking=3.0):
    """Draw letter-spaced text; returns the x cursor after the last glyph."""
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + tracking
    return x


def tracked_width(draw, text, f, tracking=3.0):
    return sum(draw.textlength(c, font=f) + tracking for c in text) - tracking


def grid(draw, step_x, step_y, fill, width=1):
    for x in range(0, W + 1, step_x):
        draw.line([(x, 0), (x, H)], fill=fill, width=width)
    for y in range(0, H + 1, step_y):
        draw.line([(0, y), (W, y)], fill=fill, width=width)


def crosshair(draw, cx, cy, r, fill, width=1):
    draw.line([(cx - r, cy), (cx + r, cy)], fill=fill, width=width)
    draw.line([(cx, cy - r), (cx, cy + r)], fill=fill, width=width)


# ------------------------------------------------------------------------------
# DIRECTION 1 — INSTRUMENT PANEL
# Dark graphite, measured grid, monospace readouts, one industrial signal colour.
# ------------------------------------------------------------------------------
def direction_instrument():
    bg = (10, 12, 13)
    hairline = (26, 31, 34)
    bone = (232, 230, 225)
    muted = (110, 122, 128)
    signal = (216, 97, 60)

    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)

    # 12 columns at 188px, 4 rows at 95.5px
    grid(d, 188, 95, hairline, 1)

    f_eye = font("JetBrainsMono-Medium.ttf", 19)
    f_head = font("SpaceGrotesk-Bold.ttf", 58)
    f_sub = font("Jakarta-Medium.ttf", 21)
    f_read = font("JetBrainsMono-Medium.ttf", 15)

    # registration marks at panel corners
    for cx, cy in ((94, 48), (W - 94, 48), (94, H - 48), (W - 94, H - 48)):
        crosshair(d, cx, cy, 11, muted)

    # eyebrow: signal block + tracked mono
    d.rectangle((SAFE_X, 63, SAFE_X + 9, 63 + 18), fill=signal)
    tracked(d, SAFE_X + 26, 62, EYEBROW, f_eye, muted, 3.4)

    # headline
    d.text((SAFE_X, 108), HEAD_A, font=f_head, fill=bone)
    d.text((SAFE_X, 172), HEAD_B, font=f_head, fill=bone)
    # baseline rule under headline, signal only at the head of it
    d.line([(SAFE_X, 258), (SAFE_X + 96, 258)], fill=signal, width=2)
    d.line([(SAFE_X + 96, 258), (SAFE_X + 980, 258)], fill=hairline, width=1)

    d.text((SAFE_X, 286), SUB, font=f_sub, fill=muted)

    # right-hand data column: capability index
    rows = [("01", "STRATEGY"), ("02", "DESIGN"), ("03", "CODE")]
    xr = W - 96
    y = 96
    for num, label in rows:
        d.text((xr - 150, y), num, font=f_read, fill=signal)
        wlab = d.textlength(label, font=f_read)
        d.text((xr - wlab, y), label, font=f_read, fill=bone)
        y += 30
        if num != "03":
            d.line([(xr - 150, y - 8), (xr, y - 8)], fill=hairline, width=1)
        y += 8

    # tick scale, bottom right
    for i in range(28):
        x = xr - 150 + i * 5.4
        hgt = 9 if i % 7 else 16
        d.line([(x, H - 62), (x, H - 62 + hgt)], fill=muted, width=1)

    _grain(im, 7)
    return im, "INSTRUMENT", "Measured and engineered — a studio that shows its workings."


# ------------------------------------------------------------------------------
# DIRECTION 2 — DRAFTING TABLE
# Paper ground, blueprint annotation, dimension lines. Precise and unhurried.
# ------------------------------------------------------------------------------
def direction_drafting():
    paper = (242, 241, 236)
    fine = (226, 231, 233)
    ink = (22, 48, 61)
    blue = (31, 111, 178)

    im = Image.new("RGB", (W, H), paper)
    d = ImageDraw.Draw(im)

    grid(d, 24, 24, fine, 1)

    f_ann = font("JetBrainsMono-Medium.ttf", 15)
    f_head = font("SpaceGrotesk-Bold.ttf", 56)
    f_sub = font("Jakarta-Medium.ttf", 20)

    # crop marks at the corners
    m, ln = 26, 22
    for cx, cy, dx, dy in (
        (m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)
    ):
        d.line([(cx, cy), (cx + dx * ln, cy)], fill=blue, width=1)
        d.line([(cx, cy), (cx, cy + dy * ln)], fill=blue, width=1)

    # dimension line along the bottom
    dy = H - 44
    d.line([(SAFE_X, dy), (W - 96, dy)], fill=blue, width=1)
    for x in (SAFE_X, W - 96):
        d.line([(x, dy - 6), (x, dy + 6)], fill=blue, width=1)
    tracked(d, SAFE_X, dy + 12, "2256 × 382", f_ann, blue, 1.6)

    # eyebrow
    tracked(d, SAFE_X, 66, EYEBROW, f_ann, blue, 3.2)
    d.line([(SAFE_X, 88), (SAFE_X + 300, 88)], fill=blue, width=1)

    # headline, ink; second line in blueprint blue
    d.text((SAFE_X, 106), HEAD_A, font=f_head, fill=ink)
    d.text((SAFE_X, 168), HEAD_B, font=f_head, fill=blue)

    d.text((SAFE_X, 244), SUB, font=f_sub, fill=(88, 104, 112))

    # annotation callout pointing at the headline
    ax, ay = W - 560, 150
    d.line([(ax, ay), (ax + 210, ay)], fill=blue, width=1)
    d.ellipse((ax - 3, ay - 3, ax + 3, ay + 3), fill=blue)
    tracked(d, ax + 14, ay - 24, "HEADLINE / 56PT", f_ann, blue, 1.4)

    return im, "DRAFTING TABLE", "Specified before it is built — blueprint discipline, no decoration."


# ------------------------------------------------------------------------------
# DIRECTION 3 — SWISS INDEX
# Warm white, heavy grotesk, one structural colour block. Loud through order.
# ------------------------------------------------------------------------------
def direction_swiss():
    bg = (244, 242, 237)
    black = (17, 17, 17)
    red = (230, 51, 41)
    grey = (128, 126, 120)

    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)

    # structural colour block: first column, full bleed
    d.rectangle((0, 0, 188, H), fill=red)

    # column ticks along the top
    for i in range(13):
        d.line([(i * 188, 0), (i * 188, 12)], fill=black, width=1)

    f_mark = font("JetBrainsMono-Bold.ttf", 17)
    f_eye = font("JetBrainsMono-Medium.ttf", 17)
    f_head = font("SpaceGrotesk-Bold.ttf", 66)
    f_sub = font("Jakarta-Medium.ttf", 20)

    # vertical lockup inside the red block
    d.text((34, 44), "ADHERE", font=f_mark, fill=bg)
    d.text((34, 68), "DIGITAL", font=f_mark, fill=bg)
    d.text((34, H - 62), "01", font=font("SpaceGrotesk-Bold.ttf", 34), fill=bg)

    x = 248
    tracked(d, x, 62, EYEBROW, f_eye, grey, 3.0)

    d.text((x, 100), HEAD_A, font=f_head, fill=black)
    hw = d.textlength(HEAD_A, font=f_head)
    d.text((x + hw + 18, 100), HEAD_B, font=f_head, fill=red)

    d.line([(x, 210), (W - 96, 210)], fill=black, width=3)

    d.text((x, 236), SUB, font=f_sub, fill=(70, 68, 63))

    d.text((W - 96 - d.textlength("NEAR-BLACK / GOLD SUITE", font=f_eye), 300),
           "STRATEGY  •  DESIGN  •  ENGINEERING", font=f_eye, fill=black)

    return im, "SWISS INDEX", "Systematic and confident — order as the loudest statement."


# ------------------------------------------------------------------------------
def _grain(im, strength):
    """Subtle deterministic film grain so the dark ground is not a flat fill."""
    import random

    rnd = random.Random(20261209)
    px = im.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            n = rnd.randint(-strength, strength)
            r, g, b = px[x, y]
            px[x, y] = (
                max(0, min(255, r + n)),
                max(0, min(255, g + n)),
                max(0, min(255, b + n)),
            )
    return im


def build_sheet(items):
    """Stack the three covers with labels for one-glance comparison."""
    pad, label_h = 72, 118
    sw = W + pad * 2
    sh = pad + 96 + len(items) * (label_h + H + 46) + pad

    sheet = Image.new("RGB", (sw, sh), (250, 250, 247))
    d = ImageDraw.Draw(sheet)
    d.text((pad, pad - 20), "ADHERE — THREE DIRECTIONS",
           font=font("SpaceGrotesk-Bold.ttf", 46), fill=(17, 17, 17))
    d.text((pad, pad + 36), "LinkedIn company cover  ·  2256 × 382  ·  copy from the launch copybook",
           font=font("JetBrainsMono-Medium.ttf", 17), fill=(130, 128, 122))

    y = pad + 96
    for im, name, line in items:
        d.text((pad, y), name, font=font("SpaceGrotesk-Bold.ttf", 30), fill=(17, 17, 17))
        d.text((pad, y + 40), line, font=font("Jakarta-Regular.ttf", 21), fill=(96, 94, 88))
        sheet.paste(im, (pad, y + label_h))
        y += label_h + H + 46

    return sheet


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    items = []
    for fn, slug in (
        (direction_instrument, "01-instrument"),
        (direction_drafting, "02-drafting-table"),
        (direction_swiss, "03-swiss-index"),
    ):
        im, name, line = fn()
        path = os.path.join(OUT_DIR, f"linkedin-{slug}.png")
        im.save(path, "PNG", optimize=True)
        print(f"  {name:16s} -> build/directions/{os.path.basename(path)}")
        items.append((im, name, line))

    sheet = build_sheet(items)
    sheet.save(os.path.join(OUT_DIR, "_three-directions.png"), "PNG", optimize=True)
    print(f"  comparison sheet -> build/directions/_three-directions.png ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
