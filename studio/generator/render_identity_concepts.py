"""
Concept explorer for an ADHERE icon + wordmark.

  - Five mark concepts, drawn from primitives at 4x resolution.
  - Five colour systems, none of them green or gold-on-black.
  - Three wordmark treatments.

Writes proofs to build/identity/. Reads only the committed .ttf fonts.

    python3 generator/render_identity_concepts.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(STUDIO, "assets", "fonts")
OUT = os.path.join(STUDIO, "build", "identity")

# ------------------------------------------------------------------------------
# Colour systems. Each is a complete set that can drive an entire brand.
# Deliberately none of them is emerald-and-gold.
# ------------------------------------------------------------------------------
SYSTEMS = {
    "cobalt": dict(
        hexes=dict(bg="#F2F4F7", panel="#E1E7EF", ink="#0F1620", muted="#68737F",
                   accent="#1F4FD8", second="#E0B14C"),
        name="COBALT / CHALK",
        note="Technical clarity. Blue reads as software and trust; amber keeps it human.",
    ),
    "oxide": dict(
        hexes=dict(bg="#F4F1EA", panel="#E7E1D4", ink="#1A1614", muted="#7A716A",
                   accent="#B4472E", second="#2E4A6B"),
        name="OXIDE / BONE",
        note="Editorial warmth. Rust is confident without shouting; navy does the detail work.",
    ),
    "midnight": dict(
        hexes=dict(bg="#0C1220", panel="#151D30", ink="#E8ECF4", muted="#7E8CA4",
                   accent="#E5A93C", second="#4E6C9B"),
        name="MIDNIGHT / SAFFRON",
        note="Premium and night-shifted. Saffron is warm and uncommon in this category.",
    ),
    "plum": dict(
        hexes=dict(bg="#16111A", panel="#211A26", ink="#F2EAEF", muted="#9A8CA0",
                   accent="#B07CA6", second="#D9C79B"),
        name="PLUM / CHAMPAGNE",
        note="Boutique and unexpected. Reads creative-first rather than engineering-first.",
    ),
    "mono": dict(
        hexes=dict(bg="#0B0C0D", panel="#16181A", ink="#EDEDEA", muted="#8A8F93",
                   accent="#EDEDEA", second="#8A8F93"),
        name="GRAPHITE / BONE",
        note="No accent colour at all. Pure contrast — the most confident, least decorated option.",
    ),
}


def hex_rgb(h):
    if isinstance(h, tuple):
        return h
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def pal(key):
    return {k: hex_rgb(v) for k, v in SYSTEMS[key]["hexes"].items()}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


# ------------------------------------------------------------------------------
# Mark concepts. Drawn into a square of side `s`, all measurements relative.
# ------------------------------------------------------------------------------
def concept_links(d, s, c):
    """Three rings in a triangle, overlapping into a knot. Things that hold."""
    r = s * 0.285
    dist = s * 0.245
    w = max(2, int(s * 0.052))
    for ang in (270, 30, 150):
        a = math.radians(ang)
        cx = s / 2 + math.cos(a) * dist
        cy = s / 2 + math.sin(a) * dist
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c["accent"], width=w)


def concept_clamp(d, s, c):
    """Two arcs with gaps, bridged by a bar. Two halves held together."""
    w = max(2, int(s * 0.085))
    pad = s * 0.22
    box = (pad, pad, s - pad, s - pad)
    d.arc(box, start=196, end=344, fill=c["accent"], width=w)
    d.arc(box, start=16, end=164, fill=c["accent"], width=w)
    bar_h = s * 0.06
    d.rectangle((s * 0.13, s / 2 - bar_h / 2, s * 0.87, s / 2 + bar_h / 2), fill=c["second"])


def concept_monogram(d, s, c):
    """An A of two strata meeting at the apex, crossbar in the second colour."""
    w = max(2, int(s * 0.105))
    apex = (s * 0.5, s * 0.17)
    d.line([(s * 0.17, s * 0.83), apex], fill=c["accent"], width=w)
    d.line([(s * 0.83, s * 0.83), apex], fill=c["accent"], width=w)
    for p in ((s * 0.17, s * 0.83), (s * 0.83, s * 0.83), apex):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=c["accent"])
    # crossbar, set high
    d.line([(s * 0.325, s * 0.575), (s * 0.675, s * 0.575)], fill=c["second"], width=int(w * 0.8))


def concept_offset(d, s, c):
    """Four quadrants aligned to a grid, the last one slipped out of register."""
    g = s * 0.035
    cell = (s - g) / 2
    slip = s * 0.045
    rects = [
        (0, 0, c["accent"]),
        (1, 0, c["accent"]),
        (0, 1, c["accent"]),
        (1, 1, c["second"]),
    ]
    for cx, cy, col in rects:
        x = cx * (cell + g)
        y = cy * (cell + g)
        if cx == 1 and cy == 1:
            x += slip
            y += slip
        d.rectangle((x, y, x + cell, y + cell), fill=col)


def concept_strata(d, s, c):
    """Three bars of descending length, left-aligned. A stack with a spine at left."""
    x = s * 0.16
    w_full = s * 0.68
    h = s * 0.105
    gap = s * 0.075
    top = (s - (h * 3 + gap * 2)) / 2
    widths = (1.0, 1.0, 0.55)
    for i, frac in enumerate(widths):
        y = top + i * (h + gap)
        col = c["accent"] if i < 2 else c["second"]
        d.rectangle((x, y, x + w_full * frac, y + h), fill=col)


CONCEPTS = [
    ("LINKS", concept_links, "Three overlapping rings. The name, drawn: things that hold together."),
    ("CLAMP", concept_clamp, "Two halves with a bar across the seam. Adhesion as a physical act."),
    ("MONOGRAM A", concept_monogram, "An A of two strata meeting at the apex, joined by a crossbar."),
    ("OFFSET", concept_offset, "Four blocks on a grid, one slipped out of register. Systems with a human hand."),
    ("STRATA", concept_strata, "Three bars, descending. Strategy, design, code stacked on one spine."),
]

WORDMARKS = [
    ("JetBrainsMono-Bold.ttf", 0.20, "MONO — tabular and technical"),
    ("SpaceGrotesk-Bold.ttf", 0.10, "GROTESK — geometric and neutral"),
    ("Jakarta-Bold.ttf", 0.06, "JAKARTA — humanist and softer"),
]


# ------------------------------------------------------------------------------
def draw_tile(fn, c, size, scale=4):
    im = Image.new("RGB", (size * scale, size * scale), c["bg"])
    fn(ImageDraw.Draw(im), size * scale, c)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def tracked(d, x, y, text, f, fill, tracking):
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking
    return x


def tracked_width(d, text, f, tracking):
    return sum(d.textlength(ch, font=f) + tracking for ch in text) - tracking


def render_lockup(fn, c, font_name, tracking_ratio=0.18, width=1400, height=380):
    im = Image.new("RGB", (width, height), c["bg"])
    d = ImageDraw.Draw(im)

    icon = int(height * 0.50)
    ix, iy = int(height * 0.28), (height - icon) // 2
    im.paste(draw_tile(fn, c, icon), (ix, iy))

    f = font(font_name, int(height * 0.26))
    track = int(height * tracking_ratio * 0.12)
    text_w = tracked_width(d, "ADHERE", f, track)
    tx = ix + icon + int(height * 0.30)
    # optically centre the wordmark against the mark
    bbox = f.getbbox("ADHERE")
    ty = (height - (bbox[3] - bbox[1])) // 2 - bbox[1]
    tracked(d, tx, ty, "ADHERE", f, c["ink"], track)

    # a hairline under the wordmark, accent-coloured
    d.line([(tx, ty + (bbox[3] - bbox[1]) + int(height * 0.10)),
            (tx + text_w, ty + (bbox[3] - bbox[1]) + int(height * 0.10))],
           fill=c["accent"], width=2)
    return im


def build():
    os.makedirs(OUT, exist_ok=True)
    tile, pad, label_h = 300, 30, 46

    # --- 1. mark concepts, each in the system it will be judged in -------------
    n = len(CONCEPTS)
    sheet = Image.new("RGB", (pad + n * (tile + pad), pad + 56 + tile + label_h + pad),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.text((pad, pad), "FIVE MARK CONCEPTS", font=font("SpaceGrotesk-Bold.ttf", 28),
           fill=(17, 17, 17))
    c = pal("mono")
    for i, (label, fn, _) in enumerate(CONCEPTS):
        x = pad + i * (tile + pad)
        y = pad + 56
        sheet.paste(draw_tile(fn, c, tile), (x, y))
        d.text((x, y + tile + 12), f"{i+1}  {label}",
               font=font("JetBrainsMono-Medium.ttf", 15), fill=(40, 40, 40))
    sheet.save(os.path.join(OUT, "_concepts.png"))
    print(f"  concepts  -> _concepts.png ({sheet.width}x{sheet.height})")

    # --- 2. colour systems on the LINKS mark --------------------------------
    lk_w, lk_h, gap_y = 1400, 300, 74
    rows = len(SYSTEMS)
    clr = Image.new("RGB", (lk_w + pad * 2, pad + 50 + rows * (lk_h + gap_y)), (255, 255, 255))
    cd = ImageDraw.Draw(clr)
    cd.text((pad, pad), "FIVE COLOUR SYSTEMS", font=font("SpaceGrotesk-Bold.ttf", 28),
            fill=(17, 17, 17))
    y = pad + 50
    for key, sysd in SYSTEMS.items():
        c = pal(key)
        cd.text((pad, y), sysd["name"], font=font("JetBrainsMono-Bold.ttf", 16), fill=(25, 25, 25))
        cd.text((pad, y + 21), sysd["note"], font=font("Jakarta-Regular.ttf", 16), fill=(118, 116, 110))
        clr.paste(render_lockup(concept_links, c, "JetBrainsMono-Bold.ttf", 0.20, lk_w, lk_h),
                  (pad, y + 46))
        y += lk_h + gap_y
    clr.save(os.path.join(OUT, "_colour-systems.png"))
    print(f"  colours   -> _colour-systems.png ({clr.width}x{clr.height})")

    # --- 3. wordmark treatments on the LINKS mark ---------------------------
    wm_h = 220
    wms = Image.new("RGB", (lk_w + pad * 2, pad + 46 + len(WORDMARKS) * (wm_h + 40)), (255, 255, 255))
    wd = ImageDraw.Draw(wms)
    wd.text((pad, pad), "THREE WORDMARK TREATMENTS", font=font("SpaceGrotesk-Bold.ttf", 28),
            fill=(17, 17, 17))
    y = pad + 46
    c = pal("mono")
    for fn_name, tr, note in WORDMARKS:
        wd.text((pad, y), note, font=font("JetBrainsMono-Medium.ttf", 14), fill=(110, 108, 102))
        wms.paste(render_lockup(concept_links, c, fn_name, tr * 1.0, lk_w, wm_h), (pad, y + 20))
        y += wm_h + 40
    wms.save(os.path.join(OUT, "_wordmarks.png"))
    print(f"  wordmarks -> _wordmarks.png ({wms.width}x{wms.height})")

    # --- 4. full-size shortlist proofs: every mark x every system ----------
    count = 0
    for label, fn, _ in CONCEPTS:
        for key in SYSTEMS:
            im = render_lockup(fn, pal(key), "JetBrainsMono-Bold.ttf", 0.20, 1400, 380)
            slug = label.lower().replace(" ", "-")
            im.resize((2800, 760), Image.Resampling.LANCZOS).save(
                os.path.join(OUT, f"lockup-{slug}--{key}.png"))
            count += 1
    print(f"  lockups   -> lockup-<concept>--<system>.png ({count})")


if __name__ == "__main__":
    build()
