#!/usr/bin/env python3
"""
Shared art primitives for the ADHERE generators.

Everything here is theme-driven: the same call produces the v2 Bauhaus look or
the v3 Neo-Emerald look depending on the token set, so the two themes stay one
code path.

No absolute paths: all resolution goes through palette.asset().
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from palette import get_theme

# ---------------------------------------------------------------------------
# Paper: film grain + vignette so the near-black never reads as flat colour.
# ---------------------------------------------------------------------------
_GRAIN_CACHE: dict = {}


def _grain_field(w: int, h: int, strength: float) -> Image.Image:
    """
    One tileable monochrome grain field, cached per size.

    Built from gaussian noise, lightly blurred so it reads as film rather than
    digital hash, then median-centred so it neither lifts nor crushes the base.
    """
    key = (w, h, round(strength, 2))
    if key in _GRAIN_CACHE:
        return _GRAIN_CACHE[key]
    rng = np.random.default_rng(20261208)  # fixed seed: renders are repeatable
    noise = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    # soften the finest octave a touch
    soft = Image.fromarray(((noise * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8), "L")
    soft = soft.filter(ImageFilter.GaussianBlur(radius=0.6))
    field = (np.asarray(soft, dtype=np.float32) - 127.5) / 127.5
    field = field * strength
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    up = np.clip(field, 0, 255)
    dn = np.clip(-field, 0, 255)
    rgba[..., 0] = 255
    rgba[..., 1] = 255
    rgba[..., 2] = 255
    rgba[..., 3] = up.astype(np.uint8)
    dark = Image.fromarray(rgba, "RGBA")
    rgba[..., 0] = 0
    rgba[..., 1] = 0
    rgba[..., 2] = 0
    rgba[..., 3] = dn.astype(np.uint8)
    light = Image.fromarray(rgba, "RGBA")
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(dark)
    out.alpha_composite(light)
    _GRAIN_CACHE[key] = out
    return out


def apply_paper(canvas: Image.Image, theme=None) -> Image.Image:
    """
    Grain + vignette in one pass. No-op for themes with both switched off, so
    v2 renders stay byte-for-byte what they were.
    """
    t = theme or get_theme()
    w, h = canvas.size
    vig = float(t.get("vignette", 0.0))
    grain = float(t.get("grain_strength", 0.0))

    if vig > 0:
        # radial falloff: transparent centre, deep corners
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
        r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / np.sqrt(2.0)
        falloff = np.clip((r - 0.28) / 0.72, 0.0, 1.0) ** 1.6
        alpha = (falloff * 255 * vig).astype(np.uint8)
        shade = np.zeros((h, w, 4), dtype=np.uint8)
        shade[..., 3] = alpha
        canvas = Image.alpha_composite(canvas, Image.fromarray(shade, "RGBA"))

    if grain > 0:
        canvas = Image.alpha_composite(canvas, _grain_field(w, h, grain))

    return canvas


# ---------------------------------------------------------------------------
# Logo: the committed mark is drawn in #FCDA00. For emerald we re-tint the warm
# pixels to gold 400 / gold 200 in-engine, so no yellow survives and the brand
# mark keeps its two-tone construction. Nothing new is committed to the repo.
# ---------------------------------------------------------------------------
def retint_logo(logo: Image.Image, theme=None) -> Image.Image:
    """
    Map the logo's warm tones onto the theme accent ramp, leave neutrals alone.

    Detection is by hue/saturation rather than a single key colour, so the
    anti-aliased edges and the darker gold steps come along instead of leaving
    a yellow fringe.
    """
    t = theme or get_theme()
    if t.name == "v2_yellow":
        return logo

    arr = np.asarray(logo.convert("RGBA"), dtype=np.uint8)
    rgb = arr[..., :3].astype(np.float32)
    alpha = arr[..., 3]

    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1.0), 0.0)
    # yellow: red and green high, blue clearly lower
    warm = (sat > 0.30) & (rgb[..., 2] < rgb[..., 1] * 0.8)

    if not warm.any():
        return logo

    # luminance of the warm pixels drives where we sit on the gold ramp
    lum = (rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722) / 255.0
    gold_400 = np.array(t.rgb("accent"), dtype=np.float32)
    gold_200 = np.array(t.rgb("accent_hi"), dtype=np.float32)
    # brighter source -> gold 200; dimmer source -> gold 400
    mix = np.clip((lum - 0.45) / 0.45, 0.0, 1.0)[..., None]
    ramp = gold_400 * (1.0 - mix) + gold_200 * mix

    out = rgb.copy()
    out[warm] = ramp[warm]
    rgba = np.dstack([np.clip(out, 0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


# ---------------------------------------------------------------------------
# Layout primitives that differ between the two looks.
# ---------------------------------------------------------------------------
def draw_cta(draw: ImageDraw.ImageDraw, box: tuple, label: str, font_obj, theme=None,
             pad_right: int = 40):
    """
    The closing call-to-action.

    v2: solid yellow slab, ink type, ink arrow.
    v3: bone plate with a hairline gold rim, ink type, ink arrow — gold appears
        only in the rim, so the accent never becomes a flood fill.
    """
    t = theme or get_theme()
    x1, y1, x2, y2 = box
    radius = int(t.get("cta_radius", 20))
    draw.rounded_rectangle(box, radius=radius, fill=t.rgba("cta_fill"),
                           outline=t.rgba("cta_outline"), width=int(t.get("cta_border", 0)))
    tb = draw.textbbox((0, 0), label, font=font_obj)
    tw = tb[2] - tb[0]
    if t.name == "v2_yellow":
        # The original layout: x centred on (text + arrow), type at a fixed
        # offset from the cap. Kept verbatim so the v2 slides stay pixel-equal.
        tx = x1 + ((x2 - x1) - (tw + pad_right)) // 2
        ty = y1 + 21
    else:
        tx = x1 + ((x2 - x1) - (tw + pad_right)) // 2
        ty = y1 + ((y2 - y1) - (tb[3] - tb[1])) // 2 - tb[1]
    draw.text((tx, ty), label, font=font_obj, fill=t.rgba("cta_text"))
    return tx, ty, tw


def draw_rule_hit(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int,
                  theme=None, vertical: bool = True):
    """
    The little accent bar used beside eyebrows, list rows and values.

    v2: a 5-6px accent block.
    v3: a 2px hairline so it reads as a rule rather than a stroke of colour.
    """
    t = theme or get_theme()
    if t.flag("hairline_eyebrow"):
        if vertical:
            cx = x + w / 2.0
            draw.rectangle((cx - 1, y, cx + 1, y + h), fill=t.rgba("accent"))
        else:
            cy = y + h / 2.0
            draw.rectangle((x, cy - 1, x + w, cy + 1), fill=t.rgba("accent"))
        return
    draw.rectangle((x, y, x + w, y + h), fill=t.rgba("accent"))


def draw_eyebrow(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font_obj,
                 theme=None, pad: int = 20, ph: int = 40, text_dy: int = 9,
                 radius: int = 9, bar_inset: int = 7):
    """
    Eyebrow label.

    v2: rounded tinted pill with a gold rim and a solid accent bar.
    v3: no pill — a thin gold rule underneath mono caps, more editorial and
        quieter, with the same bounding box so no layout shifts.
    """
    t = theme or get_theme()
    tb = draw.textbbox((0, 0), text, font_obj)
    tw = tb[2] - tb[0]

    if t.flag("hairline_eyebrow"):
        draw.text((x, y + text_dy), text, font=font_obj, fill=t.rgba("accent"))
        uy = y + ph + 2
        draw.rectangle((x, uy, x + tw + 8, uy + 1), fill=t.rgba("accent"))
        return

    pw = tw + pad * 2
    draw.rounded_rectangle((x, y, x + pw, y + ph), radius=radius, fill=t.rgba("eyebrow_bg"),
                           outline=t.rgba("border_gold"), width=2)
    draw.rectangle((x, y + bar_inset, x + 5, y + ph - bar_inset), fill=t.rgba("accent"))
    draw.text((x + pad, y + text_dy), text, font=font_obj, fill=t.rgba("accent"))


def accent_ink(t, key_light: str = "accent_hi", key_dark: str = "accent"):
    """
    Pick the accent that stays legible on a deep panel: the highlight tint on
    emerald, the primary accent on the lighter v2 cards.
    """
    return t.rgba(key_light if t.flag("hairline_eyebrow") else key_dark)


# Load helper that caches the tinted logo per theme.
_LOGO_CACHE: dict = {}


def logo(theme=None) -> Image.Image:
    from palette import asset
    t = theme or get_theme()
    if t.name in _LOGO_CACHE:
        return _LOGO_CACHE[t.name]
    raw = Image.open(asset("brand-assets", "adhere-logo-transparent-darkbg.png")).convert("RGBA")
    out = retint_logo(raw, t)
    _LOGO_CACHE[t.name] = out
    return out


# ---------------------------------------------------------------------------
# Background plates
# ---------------------------------------------------------------------------
def draw_plate(draw: ImageDraw.ImageDraw, canvas_size: tuple, theme=None,
               v2_boxes=None):
    """
    The quiet background geometry.

    v2: two flat Bauhaus half-discs in yellow-charcoal. The exact boxes are
        passed in by each generator so the v2 output is untouched.
    v3: the same silhouettes as near-invisible emerald halos. Gold never
        appears here — it is reserved for rules, numerals and arrows.
    """
    t = theme or get_theme()
    w, h = canvas_size
    if t.flag("hairline_eyebrow"):  # emerald pacing
        draw.pieslice((w * 0.66, -h * 0.09, w * 1.22, h * 0.25), start=90, end=270,
                      fill=t.rgba("blob_1"))
        draw.pieslice((w * 0.63, h * 0.74, w * 1.19, h * 1.09), start=180, end=360,
                      fill=t.rgba("blob_3"))
    else:
        (a, b) = v2_boxes or (((740, -160, 1340, 440)),)
        draw.pieslice(a, start=90, end=270, fill=t.rgba("blob_1"))
        if b:
            draw.pieslice(b, start=180, end=360, fill=t.rgba("blob_3"))
