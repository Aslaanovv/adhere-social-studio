#!/usr/bin/env python3
"""
Generate 7 pixel-perfect 1080x1920 (9:16) TikTok Photo Mode Carousel slides
for Showcase #1: YUCHIIE — styled in ADHERE's brand identity (#12141B, #20232D, #FCDA00, #FFFFFF)
with Founder x Agency (Muhammad Aslaan | Adhere) positioning and strict TikTok Safe-Zone layout.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

import art
from palette import get_theme, out_dir, asset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = asset("assets", "fonts")
BRAND_DIR = asset("brand-assets")
YUCHIIE_DIR = asset("assets", "projects", "yuchiie")
OUT_DIR = out_dir("tiktok", "showcase-01-yuchiie", "carousel")

W, H = 1080, 1920

# ---------------------------------------------------------------------------
# Palette — every colour comes from generator/palette.py (single source).
# All tuples stay opaque RGBA so ImageDraw never overwrites canvas alpha < 255!
# ---------------------------------------------------------------------------
THEME = get_theme()


def C(key: str) -> tuple:
    return THEME.rgb(key)


def CA(key: str, alpha: int = 255) -> tuple:
    return THEME.rgba(key, alpha)


BG_DARK = CA("bg")
GRID_LINE = CA("grid")
BG_CARD = CA("card")
BG_CARD_ALT = CA("card_alt")
BORDER_SUBTLE = CA("border")
DIVIDER = CA("divider")
TRACK = CA("track")
BLOB_1 = CA("blob_1")
BLOB_2 = CA("blob_2")
BLOB_3 = CA("blob_3")
BORDER_GOLD_DIM = CA("border_gold")
BG_EYEBROW = CA("eyebrow_bg")
YELLOW = CA("accent")                  # primary accent
YELLOW_MUTED_1 = CA("accent_muted_1")
YELLOW_MUTED_2 = CA("accent_muted_2")
YELLOW_DEEP_1 = CA("accent_deep_1")
YELLOW_DEEP_2 = CA("accent_deep_2")
YELLOW_DEEP_3 = CA("accent_deep_3")
WHITE = CA("text")
MUTED = CA("text_muted")
INK = CA("ink")
HANDLE = CA("handle")
IMG_FILL = CA("img_fill")
DOT_1 = CA("dot_1")
DOT_2 = CA("dot_2")
PHONE_1 = CA("phone_1")
PHONE_2 = CA("phone_2")

# Yuchiie is the case study's own brand, not ours — its paper/ink swatches are
# content and deliberately stay outside the theme.
CLIENT_PAPER = (245, 242, 235, 255)
CLIENT_INK = (80, 76, 70, 255)
CLIENT_INK_2 = (65, 62, 58, 255)
CLIENT_SWATCHES = [
    ("#171717", (23, 23, 23, 255)),
    ("#F5F2EB", (236, 231, 220, 255)),
    ("#D7D0C5", (215, 208, 197, 255)),
]
CLIENT_SWATCH_OUTLINE = (180, 175, 166, 255)
CLIENT_SWATCH_LABEL = (45, 45, 45, 255)

# Safe Zone Horizontal Bounds
LEFT = 68
RIGHT_FULL = 1012
RIGHT_SAFE = 906


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_DISPLAY_LG = font("SpaceGrotesk-Bold.ttf", 64)
F_DISPLAY_SM = font("SpaceGrotesk-Bold.ttf", 30)
F_SUB_MD = font("Jakarta-SemiBold.ttf", 28)
F_BODY = font("Jakarta-Medium.ttf", 25)
F_BODY_SM = font("Jakarta-Regular.ttf", 22)
F_BOLD_SM = font("Jakarta-Bold.ttf", 23)
F_MONO = font("JetBrainsMono-Bold.ttf", 20)
F_MONO_SM = font("JetBrainsMono-Medium.ttf", 18)


def load_rgba(path: str) -> Image.Image:
    return Image.open(path).convert("RGBA")


ADHERE_LOGO = art.logo(THEME)
PROFILE_IMG = load_rgba(os.path.join(ROOT, "assets", "profile", "profile.webp"))


def rounded_image(
    img: Image.Image,
    size: tuple[int, int],
    radius: int,
    fit_mode: str = "cover",
    centering: tuple[float, float] = (0.5, 0.5),
    bg_fill=None,
) -> Image.Image:
    tw, th = size
    if bg_fill is None:
        bg_fill = IMG_FILL
    if fit_mode == "cover":
        fitted = ImageOps.fit(img, (tw, th), method=Image.Resampling.LANCZOS, centering=centering)
    else:
        fitted = Image.new("RGBA", (tw, th), bg_fill)
        scale = min(tw / img.width, th / img.height)
        nw, nh = int(img.width * scale), int(img.height * scale)
        resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
        fitted.alpha_composite(resized, ((tw - nw) // 2, (th - nh) // 2))

    mask_hi = Image.new("L", (tw * 2, th * 2), 0)
    mdraw = ImageDraw.Draw(mask_hi)
    mdraw.rounded_rectangle((0, 0, tw * 2 - 1, th * 2 - 1), radius=radius * 2, fill=255)
    mask = mask_hi.resize((tw, th), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    out.paste(fitted, (0, 0), mask)
    return out


def add_shadow(canvas: Image.Image, box: tuple[int, int, int, int], radius: int = 28, blur: int = 32, alpha: int = 120):
    x1, y1, x2, y2 = box
    pad = blur * 2
    sw, sh = (x2 - x1) + pad * 2, (y2 - y1) + pad * 2
    sh_img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sh_img)
    sdraw.rounded_rectangle((pad, pad + 10, sw - pad, sh - pad + 10), radius=radius, fill=(0, 0, 0, alpha))
    sh_img = sh_img.filter(ImageFilter.GaussianBlur(radius=blur))
    canvas.alpha_composite(sh_img, (x1 - pad, y1 - pad))


def draw_corner_brackets(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], length: int = 26, thickness: int = 5, color=YELLOW):
    x1, y1, x2, y2 = box
    draw.rectangle((x1, y1, x1 + length, y1 + thickness), fill=color)
    draw.rectangle((x1, y1, x1 + thickness, y1 + length), fill=color)
    draw.rectangle((x2 - length, y1, x2, y1 + thickness), fill=color)
    draw.rectangle((x2 - thickness, y1, x2, y1 + length), fill=color)
    draw.rectangle((x1, y2 - thickness, x1 + length, y2), fill=color)
    draw.rectangle((x1, y2 - length, x1 + thickness, y2), fill=color)
    draw.rectangle((x2 - length, y2 - thickness, x2, y2), fill=color)
    draw.rectangle((x2 - thickness, y2 - length, x2, y2), fill=color)


def make_base_canvas(slide_num: int, total_slides: int = 7, variant: int = 0) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)

    # Whisper-subtle architectural grid hairlines
    for gx in range(68, W, 236):
        draw.line([(gx, 0), (gx, H)], fill=GRID_LINE, width=1)
    for gy in range(160, H, 240):
        draw.line([(0, gy), (W, gy)], fill=GRID_LINE, width=1)

    # Bauhaus geometric background shapes
    if variant % 2 == 0:
        art.draw_plate(draw, (W, H), THEME, v2_boxes=((720, -140, 1320, 460), (680, 1460, 1280, 2060)))
        draw.rectangle((68, 1555, 86, 1573), fill=YELLOW_DEEP_1)
        draw.rectangle((86, 1537, 104, 1555), fill=YELLOW_DEEP_2)
    else:
        draw.pieslice((-220, 1420, 380, 2020), start=270, end=90, fill=BLOB_3)
        draw.pieslice((760, 260, 1320, 820), start=90, end=270, fill=BLOB_3)
        draw.rectangle((868, 1545, 888, 1565), fill=YELLOW_DEEP_3)

    # Ambient top-left yellow glow (composited cleanly via alpha_composite)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((-180, 60, 440, 560), fill=CA("glow", 20))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=120))
    canvas = Image.alpha_composite(canvas, glow)
    draw = ImageDraw.Draw(canvas)

    # Top Safe Header (y = 162..228)
    logo_h = 52
    logo_w = int(ADHERE_LOGO.width * (logo_h / ADHERE_LOGO.height))
    logo_sm = ADHERE_LOGO.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo_sm, (LEFT, 162))

    div_x = LEFT + logo_w + 20
    draw.line([(div_x, 170), (div_x, 208)], fill=DIVIDER, width=2)
    draw.text((div_x + 18, 177), "SHOWCASE 01 // YUCHIIE", font=F_MONO_SM, fill=MUTED)

    # Slide Counter Pill
    pill_w, pill_h = 132, 42
    px = RIGHT_FULL - pill_w
    py = 168
    draw.rounded_rectangle((px, py, px + pill_w, py + pill_h), radius=21, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
    counter_txt = f"0{slide_num} / 0{total_slides}"
    tb = draw.textbbox((0, 0), counter_txt, font=F_MONO_SM)
    draw.text((px + (pill_w - (tb[2] - tb[0])) // 2, py + 10), counter_txt, font=F_MONO_SM, fill=YELLOW)

    # Thin progress bar below header
    draw.rectangle((LEFT, 234, RIGHT_FULL, 237), fill=TRACK)
    prog_w = int((RIGHT_FULL - LEFT) * (slide_num / total_slides))
    draw.rectangle((LEFT, 234, LEFT + prog_w, 237), fill=YELLOW)

    # Swipe prompt pill at bottom-left safe zone (slides 1..6)
    if slide_num < total_slides:
        sy = 1456
        draw.rounded_rectangle((LEFT, sy, LEFT + 258, sy + 46), radius=23, fill=BG_CARD, outline=BORDER_GOLD_DIM, width=2)
        draw.text((LEFT + 22, sy + 11), "SWIPE FOR MORE", font=F_MONO_SM, fill=YELLOW)
        # Crisp geometric vector arrow
        ax, ay = LEFT + 210, sy + 23
        draw.line([(ax, ay), (ax + 22, ay)], fill=YELLOW, width=2)
        draw.line([(ax + 15, ay - 6), (ax + 22, ay), (ax + 15, ay + 6)], fill=YELLOW, width=2)
        draw.text((LEFT + 282, sy + 12), "@adhere.digital  •  Muhammad Aslaan", font=F_BODY_SM, fill=HANDLE)

    return canvas


def draw_eyebrow(draw: ImageDraw.ImageDraw, x: int, y: int, text: str):
    art.draw_eyebrow(draw, x, y, text, F_MONO, THEME, pad=21, ph=44, text_dy=10, radius=10, bar_inset=8)


def draw_highlighted_lines(draw: ImageDraw.ImageDraw, x: int, y: int, lines: list[list[tuple[str, tuple]]], font_obj: ImageFont.FreeTypeFont, line_height: int):
    cy = y
    for segments in lines:
        cx = x
        for txt, col in segments:
            draw.text((cx, cy), txt, font=font_obj, fill=col)
            tb = draw.textbbox((0, 0), txt, font=font_obj)
            cx += (tb[2] - tb[0])
        cy += line_height
    return cy


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font_obj: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        tb = draw.textbbox((0, 0), test, font=font_obj)
        if tb[2] - tb[0] <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font_obj: ImageFont.FreeTypeFont, max_width: int, fill=MUTED, line_h: int = 36) -> int:
    for ln in wrap_text(draw, text, font_obj, max_width):
        draw.text((x, y), ln, font=font_obj, fill=fill)
        y += line_h
    return y


# ==============================================================================
# SLIDE 1: SCROLL-STOPPING HOOK
# ==============================================================================
def build_slide_01():
    canvas = make_base_canvas(1, 7, variant=0)
    draw = ImageDraw.Draw(canvas)

    draw_eyebrow(draw, LEFT, 266, "CUSTOM SHOPIFY OS 2.0  •  CASE STUDY")

    draw_highlighted_lines(
        draw, LEFT, 336,
        [
            [("Most Shopify stores", WHITE)],
            [("look like templates.", WHITE)],
            [("We built a ", WHITE), ("fashion", CA("type_accent"))],
            [("world", CA("type_accent")), (" instead.", WHITE)],
        ],
        F_DISPLAY_LG, 78,
    )

    card_box = (LEFT, 678, RIGHT_SAFE, 1266)
    add_shadow(canvas, card_box, radius=28, blur=30, alpha=140)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(card_box, radius=28, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)

    mockup = load_rgba(os.path.join(YUCHIIE_DIR, "screenshot-mockup.webp"))
    img_w = (RIGHT_SAFE - LEFT) - 36
    img_h = 472
    mockup_rnd = rounded_image(mockup, (img_w, img_h), radius=18, fit_mode="cover")
    canvas.alpha_composite(mockup_rnd, (LEFT + 18, 696))
    draw = ImageDraw.Draw(canvas)

    meta_y = 1188
    specs = [("CLIENT", "Yuchiie Fashion"), ("PLATFORM", "Shopify OS 2.0"), ("STACK", "Liquid • CSS • JS")]
    col_w = img_w // 3
    for i, (k, v) in enumerate(specs):
        sx = LEFT + 26 + i * col_w
        draw.text((sx, meta_y), k, font=F_MONO_SM, fill=YELLOW)
        draw.text((sx, meta_y + 26), v, font=F_BOLD_SM, fill=WHITE)

    draw_corner_brackets(draw, (LEFT - 6, 672, RIGHT_SAFE + 6, 1272), length=28, thickness=5)

    fbox = (LEFT, 1306, RIGHT_SAFE, 1422)
    draw.rounded_rectangle(fbox, radius=24, fill=BG_CARD_ALT, outline=BORDER_SUBTLE, width=2)
    av = rounded_image(PROFILE_IMG, (80, 80), radius=40, fit_mode="cover")
    canvas.alpha_composite(av, (LEFT + 20, 1324))
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((LEFT + 18, 1322, LEFT + 102, 1406), outline=YELLOW, width=3)
    draw.text((LEFT + 120, 1330), "Muhammad Aslaan", font=F_SUB_MD, fill=WHITE)
    draw.text((LEFT + 120, 1366), "Founder @ Adhere  •  Product Design & Code", font=F_BODY_SM, fill=MUTED)

    art.apply_paper(canvas, THEME).convert("RGB").save(os.path.join(OUT_DIR, "slide-01-hook.png"), "PNG", optimize=True)


# ==============================================================================
# SLIDE 2: THE BRIEF & ART DIRECTION
# ==============================================================================
def build_slide_02():
    canvas = make_base_canvas(2, 7, variant=1)
    draw = ImageDraw.Draw(canvas)

    draw_eyebrow(draw, LEFT, 266, "01 // THE BRIEF & ART DIRECTION")

    draw_highlighted_lines(
        draw, LEFT, 336,
        [
            [("Loud interfaces", WHITE)],
            [("kill ", WHITE), ("luxury fashion.", CA("type_accent"))],
        ],
        F_DISPLAY_LG, 78,
    )

    draw_paragraph(
        draw, LEFT, 512,
        "Rigid themes drown editorial campaigns in popups and noisy grids. Yuchiie needed a quiet frame where photography leads—and commerce works seamlessly underneath.",
        F_BODY, RIGHT_SAFE - LEFT, fill=MUTED, line_h=36,
    )

    col_gap = 22
    left_w = 398
    right_w = (RIGHT_SAFE - LEFT) - left_w - col_gap

    camp = load_rgba(os.path.join(YUCHIIE_DIR, "campaign-02.webp"))
    camp_rnd = rounded_image(camp, (left_w, 556), radius=24, fit_mode="cover")
    add_shadow(canvas, (LEFT, 668, LEFT + left_w, 668 + 556), radius=24, blur=24)
    canvas.alpha_composite(camp_rnd, (LEFT, 668))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((LEFT, 668, LEFT + left_w, 668 + 556), radius=24, outline=BORDER_SUBTLE, width=2)

    rx = LEFT + left_w + col_gap
    rbox = (rx, 668, rx + right_w, 668 + 556)
    add_shadow(canvas, rbox, radius=24, blur=24)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(rbox, radius=24, fill=CLIENT_PAPER)

    draw.text((rx + 28, 696), "VISUAL SYSTEM", font=F_MONO_SM, fill=CLIENT_INK)
    ylogo = load_rgba(os.path.join(YUCHIIE_DIR, "logo-yuchiie.webp"))
    ylw = right_w - 64
    ylh = int(ylogo.height * (ylw / ylogo.width))
    canvas.alpha_composite(ylogo.resize((ylw, ylh), Image.Resampling.LANCZOS), (rx + 32, 744))

    ysig = load_rgba(os.path.join(YUCHIIE_DIR, "signature-yuchiie.webp"))
    ysw = int((right_w - 84) * 0.74)
    ysh = int(ysig.height * (ysw / ysig.width))
    canvas.alpha_composite(ysig.resize((ysw, ysh), Image.Resampling.LANCZOS), (rx + (right_w - ysw) // 2, 834))

    draw = ImageDraw.Draw(canvas)
    draw_paragraph(
        draw, rx + 28, 1022,
        "Clear wordmark + gestural brand signature.",
        F_BODY_SM, right_w - 56, fill=CLIENT_INK_2, line_h=28,
    )

    swatches = CLIENT_SWATCHES
    sw_w = (right_w - 56 - 24) // 3
    for i, (hex_code, scol) in enumerate(swatches):
        sx = rx + 28 + i * (sw_w + 12)
        draw.rounded_rectangle((sx, 1098, sx + sw_w, 1160), radius=12, fill=scol, outline=CLIENT_SWATCH_OUTLINE, width=2)
        draw.text((sx + 6, 1170), hex_code, font=F_MONO_SM, fill=CLIENT_SWATCH_LABEL)

    pillars = [
        ("01", "Imagery Leads", "Full-bleed frames"),
        ("02", "Legible Flow", "Clear bag & sizes"),
        ("03", "Editable OS 2.0", "Merchant-friendly"),
    ]
    pw = (RIGHT_SAFE - LEFT - 28) // 3
    for i, (num, title, sub) in enumerate(pillars):
        px = LEFT + i * (pw + 14)
        pbox = (px, 1256, px + pw, 1422)
        draw.rounded_rectangle(pbox, radius=20, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        draw.text((px + 20, 1278), num, font=F_MONO, fill=YELLOW)
        draw.text((px + 20, 1320), title, font=F_BOLD_SM, fill=WHITE)
        draw.text((px + 20, 1356), sub, font=F_BODY_SM, fill=MUTED)

    art.apply_paper(canvas, THEME).convert("RGB").save(os.path.join(OUT_DIR, "slide-02-brief.png"), "PNG", optimize=True)


# ==============================================================================
# SLIDE 3: CINEMATIC 0.1s INTRO
# ==============================================================================
def build_slide_03():
    canvas = make_base_canvas(3, 7, variant=0)
    draw = ImageDraw.Draw(canvas)

    draw_eyebrow(draw, LEFT, 266, "02 // SIGNATURE MOTION")

    draw_highlighted_lines(
        draw, LEFT, 336,
        [
            [("A cinematic reveal", WHITE)],
            [("before a single", WHITE)],
            [("price tag.", CA("type_accent"))],
        ],
        F_DISPLAY_LG, 76,
    )

    phone_w, phone_h = 384, 610
    phone_x, phone_y = LEFT, 616
    add_shadow(canvas, (phone_x, phone_y, phone_x + phone_w, phone_y + phone_h), radius=38, blur=32, alpha=160)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((phone_x - 8, phone_y - 8, phone_x + phone_w + 8, phone_y + phone_h + 8), radius=42, fill=PHONE_1, outline=YELLOW, width=3)

    intro_img = load_rgba(os.path.join(YUCHIIE_DIR, "intro-screenshot.webp"))
    intro_rnd = rounded_image(intro_img, (phone_w, phone_h), radius=34, fit_mode="cover")
    canvas.alpha_composite(intro_rnd, (phone_x, phone_y))
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle((phone_x, phone_y + phone_h + 26, phone_x + phone_w, phone_y + phone_h + 190), radius=22, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
    draw.text((phone_x + 22, phone_y + phone_h + 48), "TWO-PANEL CURTAIN", font=F_MONO_SM, fill=YELLOW)
    draw_paragraph(
        draw, phone_x + 22, phone_y + phone_h + 84,
        "Opens like a fashion film, then parts smoothly into the live storefront.",
        F_BODY_SM, phone_w - 44, fill=MUTED, line_h=30,
    )

    rx = 480
    rw = RIGHT_SAFE - rx
    cards = [
        ("VISITOR IN CONTROL", "Instant Skip Intro", "Skippable anytime via button or Escape key—atmosphere never blocks shopping."),
        ("ACCESSIBILITY FIRST", "Reduced-Motion Ready", "Automatically serves a calm, still fade when OS reduced-motion is enabled."),
        ("ZERO LIBRARY BLOAT", "Pure CSS + Vanilla JS", "No heavy animation frameworks slowing down Largest Contentful Paint."),
    ]
    cy = 616
    for tag, heading, desc in cards:
        ch = 250
        cbox = (rx, cy, rx + rw, cy + ch)
        draw.rounded_rectangle(cbox, radius=22, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        art.draw_rule_hit(draw, rx, cy + 26, 6, 46, THEME)
        draw.text((rx + 24, cy + 26), tag, font=F_MONO_SM, fill=YELLOW)
        draw.text((rx + 24, cy + 62), heading, font=F_DISPLAY_SM, fill=WHITE)
        draw_paragraph(draw, rx + 24, cy + 112, desc, F_BODY_SM, rw - 48, fill=MUTED, line_h=30)
        cy += ch + 25

    art.apply_paper(canvas, THEME).convert("RGB").save(os.path.join(OUT_DIR, "slide-03-cinematic-intro.png"), "PNG", optimize=True)


# ==============================================================================
# SLIDE 4: CAMPAIGN TO COLLECTION
# ==============================================================================
def build_slide_04():
    canvas = make_base_canvas(4, 7, variant=1)
    draw = ImageDraw.Draw(canvas)

    draw_eyebrow(draw, LEFT, 266, "03 // STOREFRONT ARCHITECTURE")

    draw_highlighted_lines(
        draw, LEFT, 336,
        [
            [("Campaign mood", WHITE)],
            [("on top. ", WHITE), ("Commerce", CA("type_accent"))],
            [("underneath.", CA("type_accent"))],
        ],
        F_DISPLAY_LG, 76,
    )

    card_w = RIGHT_SAFE - LEFT

    # Top Browser Card: Desktop Homepage (preserve top header!)
    b1 = (LEFT, 600, RIGHT_SAFE, 992)
    add_shadow(canvas, b1, radius=24, blur=26)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(b1, radius=24, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
    for i, col in enumerate([YELLOW, DOT_1, DOT_2]):
        draw.ellipse((LEFT + 22 + i * 20, 618, LEFT + 34 + i * 20, 630), fill=col)
    draw.text((LEFT + 98, 614), "HOMEPAGE // TRANSPARENT EDITORIAL HEADER", font=F_MONO_SM, fill=YELLOW)

    desk = load_rgba(os.path.join(YUCHIIE_DIR, "desktop-screenshot.webp"))
    desk_rnd = rounded_image(desk, (card_w - 28, 330), radius=16, fit_mode="cover", centering=(0.5, 0.0))
    canvas.alpha_composite(desk_rnd, (LEFT + 14, 648))

    # Bottom Browser Card: Collection Grid
    b2 = (LEFT, 1022, RIGHT_SAFE, 1422)
    add_shadow(canvas, b2, radius=24, blur=26)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(b2, radius=24, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
    for i, col in enumerate([YELLOW, DOT_1, DOT_2]):
        draw.ellipse((LEFT + 22 + i * 20, 1040, LEFT + 34 + i * 20, 1052), fill=col)
    draw.text((LEFT + 98, 1036), "COLLECTION // NATIVE OS 2.0 FILTERS & SIZES", font=F_MONO_SM, fill=YELLOW)

    coll = load_rgba(os.path.join(YUCHIIE_DIR, "collection-mockup.webp"))
    coll_rnd = rounded_image(coll, (card_w - 28, 336), radius=16, fit_mode="cover", centering=(0.5, 0.0))
    canvas.alpha_composite(coll_rnd, (LEFT + 14, 1070))
    draw = ImageDraw.Draw(canvas)
    draw_corner_brackets(draw, (LEFT - 6, 1016, RIGHT_SAFE + 6, 1428), length=24, thickness=4)

    art.apply_paper(canvas, THEME).convert("RGB").save(os.path.join(OUT_DIR, "slide-04-storefront.png"), "PNG", optimize=True)


# ==============================================================================
# SLIDE 5: MOBILE-FIRST CRAFT
# ==============================================================================
def build_slide_05():
    canvas = make_base_canvas(5, 7, variant=0)
    draw = ImageDraw.Draw(canvas)

    draw_eyebrow(draw, LEFT, 266, "04 // MOBILE-FIRST COMMERCE")

    draw_highlighted_lines(
        draw, LEFT, 336,
        [
            [("Built for thumbs,", WHITE)],
            [("not just ", WHITE), ("shrunk", CA("type_accent"))],
            [("down.", CA("type_accent"))],
        ],
        F_DISPLAY_LG, 76,
    )

    mw, mh = 392, 624
    mx, my = LEFT, 614
    add_shadow(canvas, (mx, my, mx + mw, my + mh), radius=40, blur=32, alpha=160)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((mx - 8, my - 8, mx + mw + 8, my + mh + 8), radius=44, fill=PHONE_2, outline=BORDER_SUBTLE, width=3)

    mob = load_rgba(os.path.join(YUCHIIE_DIR, "mobile-screenshot.webp"))
    mob_rnd = rounded_image(mob, (mw, mh), radius=36, fit_mode="cover")
    canvas.alpha_composite(mob_rnd, (mx, my))
    draw = ImageDraw.Draw(canvas)
    draw_corner_brackets(draw, (mx - 14, my - 14, mx + mw + 14, my + mh + 14), length=26, thickness=5)

    draw.rounded_rectangle((mx, my + mh + 26, mx + mw, 1422), radius=20, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
    draw.text((mx + 22, my + mh + 46), "PORTRAIT ART DIRECTION", font=F_MONO_SM, fill=YELLOW)
    draw_paragraph(
        draw, mx + 22, my + mh + 80,
        "Dedicated mobile crops keep every silhouette framed intentionally.",
        F_BODY_SM, mw - 44, fill=MUTED, line_h=29,
    )

    rx = 490
    rw = RIGHT_SAFE - rx
    items = [
        ("01 // DEDICATED CROPS", "Separate Mobile Framing", "Merchants upload portrait-specific campaign crops right inside Shopify."),
        ("02 // OVERLAY NAV", "Zero Header Clutter", "Compact hamburger, search, and live bag count float cleanly over imagery."),
        ("03 // AJAX BAG DRAWER", "1-Tap Add to Bag", "Variant selection and slide-out cart update instantly without page reloads."),
    ]
    cy = 614
    for code, title, body in items:
        ch = 252
        draw.rounded_rectangle((rx, cy, rx + rw, cy + ch), radius=22, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        draw.text((rx + 24, cy + 26), code, font=F_MONO_SM, fill=YELLOW)
        draw.text((rx + 24, cy + 64), title, font=F_DISPLAY_SM, fill=WHITE)
        draw_paragraph(draw, rx + 24, cy + 114, body, F_BODY_SM, rw - 44, fill=MUTED, line_h=30)
        cy += ch + 26

    art.apply_paper(canvas, THEME).convert("RGB").save(os.path.join(OUT_DIR, "slide-05-mobile-ux.png"), "PNG", optimize=True)


# ==============================================================================
# SLIDE 6: UNDER THE HOOD / ENGINEERING
# ==============================================================================
def build_slide_06():
    canvas = make_base_canvas(6, 7, variant=1)
    draw = ImageDraw.Draw(canvas)

    draw_eyebrow(draw, LEFT, 266, "05 // SHOPIFY ENGINEERING")

    draw_highlighted_lines(
        draw, LEFT, 336,
        [
            [("Custom on surface.", WHITE)],
            [("Native Shopify", CA("type_accent"))],
            [("at the core.", WHITE)],
        ],
        F_DISPLAY_LG, 76,
    )

    gap = 22
    cw = (RIGHT_SAFE - LEFT - gap) // 2
    ch = 324
    specs = [
        ("01 // LIQUID OS 2.0", "Modular Sections", "Reusable JSON templates let merchants reorder campaigns, story blocks, and rails with zero code."),
        ("02 // ZERO BLOAT", "Dependency-Free JS", "Pure ES6 handles the curtain intro, AJAX cart drawer, variant state, and local-storage wishlist."),
        ("03 // FULL ECOSYSTEM", "10+ Brand Templates", "Lookbook, Stockists, Journal, About, FAQ, Contact, and Size Guide built into one cohesive system."),
        ("04 // RESILIENT UX", "Progressive Fallback", "Semantic HTML, keyboard Escape/Tab support, and visible content even if JS is disabled."),
    ]
    for idx, (tag, title, desc) in enumerate(specs):
        col = idx % 2
        row = idx // 2
        cx = LEFT + col * (cw + gap)
        cy = 610 + row * (ch + gap)
        draw.rounded_rectangle((cx, cy, cx + cw, cy + ch), radius=24, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        draw.rectangle((cx + cw - 36, cy, cx + cw, cy + 36), fill=YELLOW)
        draw.text((cx + 26, cy + 30), tag, font=F_MONO_SM, fill=YELLOW)
        draw.text((cx + 26, cy + 72), title, font=F_DISPLAY_SM, fill=WHITE)
        draw_paragraph(draw, cx + 26, cy + 126, desc, F_BODY_SM, cw - 52, fill=MUTED, line_h=31)

    sbox = (LEFT, 1312, RIGHT_SAFE, 1422)
    draw.rounded_rectangle(sbox, radius=22, fill=BG_CARD_ALT, outline=BORDER_GOLD_DIM, width=2)
    draw.text((LEFT + 26, 1330), "SHIPPED ARCHITECTURE", font=F_MONO_SM, fill=YELLOW)
    chips = ["Shopify Liquid", "Online Store 2.0", "Vanilla JS", "Custom CSS", "WCAG AA"]
    cx = LEFT + 26
    for ch_txt in chips:
        tb = draw.textbbox((0, 0), ch_txt, font=F_MONO_SM)
        pw = (tb[2] - tb[0]) + 26
        draw.rounded_rectangle((cx, 1364, cx + pw, 1404), radius=10, fill=BG_CARD, outline=BORDER_SUBTLE, width=1)
        draw.text((cx + 13, 1373), ch_txt, font=F_MONO_SM, fill=WHITE)
        cx += pw + 10

    art.apply_paper(canvas, THEME).convert("RGB").save(os.path.join(OUT_DIR, "slide-06-engineering.png"), "PNG", optimize=True)


# ==============================================================================
# SLIDE 7: FOUNDER x ADHERE CTA
# ==============================================================================
def build_slide_07():
    canvas = make_base_canvas(7, 7, variant=0)
    draw = ImageDraw.Draw(canvas)

    # Subtle Bauhaus echoing D-waves on top-right (opaque pre-blended gold-charcoal)
    draw.pieslice((620, 260, 890, 530), start=270, end=90, fill=YELLOW_MUTED_1)
    draw.pieslice((695, 260, 965, 530), start=270, end=90, fill=YELLOW_MUTED_2)

    lw = 350
    lh = int(ADHERE_LOGO.height * (lw / ADHERE_LOGO.width))
    canvas.alpha_composite(ADHERE_LOGO.resize((lw, lh), Image.Resampling.LANCZOS), (LEFT, 274))
    draw = ImageDraw.Draw(canvas)

    draw.text((LEFT, 534), "YOUR TRUSTED DIGITAL PARTNER", font=F_MONO, fill=YELLOW)

    draw_highlighted_lines(
        draw, LEFT, 582,
        [
            [("Want a storefront", WHITE)],
            [("that feels like a", WHITE)],
            [("campaign", CA("type_accent")), (" & sells?", WHITE)],
        ],
        F_DISPLAY_LG, 78,
    )

    draw_paragraph(
        draw, LEFT, 838,
        "From product strategy and UX/UI to custom Shopify themes and full-stack React web apps—we craft digital products people actually use.",
        F_BODY, RIGHT_SAFE - LEFT, fill=MUTED, line_h=37,
    )

    services = [
        "01  Custom Shopify & E-Commerce",
        "02  Product UX/UI & Design Systems",
        "03  React & TypeScript Web Apps",
        "04  Brand Identity & Creative Direction",
    ]
    sy = 1004
    for s in services:
        draw.rounded_rectangle((LEFT, sy, RIGHT_SAFE, sy + 56), radius=14, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        art.draw_rule_hit(draw, LEFT, sy + 14, 6, 28, THEME)
        draw.text((LEFT + 24, sy + 15), s, font=F_BOLD_SM, fill=WHITE)
        sy += 68

    fbox = (LEFT, 1290, RIGHT_SAFE, 1404)
    draw.rounded_rectangle(fbox, radius=22, fill=BG_CARD_ALT, outline=BORDER_SUBTLE, width=2)
    av = rounded_image(PROFILE_IMG, (78, 78), radius=39, fit_mode="cover")
    canvas.alpha_composite(av, (LEFT + 18, 1308))
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((LEFT + 16, 1306, LEFT + 98, 1388), outline=YELLOW, width=3)
    draw.text((LEFT + 116, 1314), "Muhammad Aslaan  •  Founder @ Adhere", font=F_BOLD_SM, fill=WHITE)
    draw.text((LEFT + 116, 1350), "aslaansportfolio.vercel.app", font=F_MONO_SM, fill=YELLOW)

    cbox = (LEFT, 1422, RIGHT_SAFE, 1502)
    add_shadow(canvas, cbox, radius=20, blur=22, alpha=120)
    draw = ImageDraw.Draw(canvas)
    cta_txt = 'DM "SHOPIFY" OR TAP LINK IN BIO'
    tx, _ty, tw_txt = art.draw_cta(draw, cbox, cta_txt, F_DISPLAY_SM, THEME, pad_right=42)
    # Crisp bold geometric vector arrow
    ax = tx + tw_txt + 14
    ay = 1463
    ink_arrow = THEME.rgba("cta_arrow")
    draw.line([(ax, ay), (ax + 24, ay)], fill=ink_arrow, width=4)
    draw.line([(ax + 15, ay - 8), (ax + 24, ay), (ax + 15, ay + 8)], fill=ink_arrow, width=4)

    art.apply_paper(canvas, THEME).convert("RGB").save(os.path.join(OUT_DIR, "slide-07-cta.png"), "PNG", optimize=True)


if __name__ == "__main__":
    build_slide_01()
    build_slide_02()
    build_slide_03()
    build_slide_04()
    build_slide_05()
    build_slide_06()
    build_slide_07()
    print("Regenerated all 7 Yuchiie TikTok Carousel slides cleanly!")
