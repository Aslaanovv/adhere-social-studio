#!/usr/bin/env python3
"""
Generate Adhere's Multi-Platform Brand Launch Graphics (Full English):
1. LinkedIn Company Cover (2256x382) + Facebook Page Cover (1640x924) + 5 IG Highlight Covers (1080x1080)
2. Launch Post #01: "Who Is Adhere?" — 6 slides in 4:5 (1080x1350) + LinkedIn PDF + 6 slides in 9:16 (1080x1920)
3. Launch Post #02: "What We Build" — 7 slides in 4:5 (1080x1350) + LinkedIn PDF + 7 slides in 9:16 (1080x1920)
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

import art
from palette import get_theme, out_dir, asset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = asset("assets", "fonts")
BRAND_DIR = asset("brand-assets")
LAUNCH_DIR = out_dir("launch")

COVERS_DIR = out_dir("launch", "page-covers")
P1_4X5_DIR = out_dir("launch", "post-01-who-is-adhere", "carousel-4x5")
P1_9X16_DIR = out_dir("launch", "post-01-who-is-adhere", "carousel-9x16")
P2_4X5_DIR = out_dir("launch", "post-02-what-we-do", "carousel-4x5")
P2_9X16_DIR = out_dir("launch", "post-02-what-we-do", "carousel-9x16")

# ---------------------------------------------------------------------------
# Palette — every colour comes from generator/palette.py (single source).
# The local aliases keep the layout code below readable and untouched.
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
HIGHLIGHT_BG = CA("highlight_bg")
RING_TRACK = CA("ring_track")
BLOB_1 = CA("blob_1")
BLOB_2 = CA("blob_2")
BLOB_3 = CA("blob_3")
BLOB_4 = CA("blob_4")
BORDER_GOLD_DIM = CA("border_gold")
BG_EYEBROW = CA("eyebrow_bg")
YELLOW = CA("accent")
YELLOW_MUTED_1 = CA("accent_muted_1")
YELLOW_MUTED_2 = CA("accent_muted_2")
YELLOW_DEEP_1 = CA("accent_deep_1")
WHITE = CA("text")
MUTED = CA("text_muted")
INK = CA("ink")
FOOTNOTE = CA("footnote")
NEUTRAL_CAP = CA("neutral_cap")
NODE_LINE = CA("node_line")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


ADHERE_LOGO = art.logo(THEME)
PROFILE_IMG = Image.open(os.path.join(ROOT, "assets", "profile", "profile.webp")).convert("RGBA")

PROJ_IMGS = {
    "zero": Image.open(os.path.join(ROOT, "assets/projects/zero-guilt/card-mockup.webp")).convert("RGBA"),
    "yuchiie": Image.open(os.path.join(ROOT, "assets/projects/yuchiie/screenshot-mockup.webp")).convert("RGBA"),
    "malmoum": Image.open(os.path.join(ROOT, "assets/projects/malmoum/core-experience.webp")).convert("RGBA"),
    "ehtwaa": Image.open(os.path.join(ROOT, "assets/projects/ehtwaa/responsive.webp")).convert("RGBA"),
    "lacamille": Image.open(os.path.join(ROOT, "assets/projects/la-camille/responsive.webp")).convert("RGBA"),
    "rabtek": Image.open(os.path.join(ROOT, "assets/projects/rabtek/homepage.webp")).convert("RGBA"),
}


def rounded_image(img: Image.Image, size: tuple[int, int], radius: int, centering=(0.5, 0.5)) -> Image.Image:
    tw, th = size
    fitted = ImageOps.fit(img, (tw, th), method=Image.Resampling.LANCZOS, centering=centering)
    mask_hi = Image.new("L", (tw * 2, th * 2), 0)
    ImageDraw.Draw(mask_hi).rounded_rectangle((0, 0, tw * 2 - 1, th * 2 - 1), radius=radius * 2, fill=255)
    mask = mask_hi.resize((tw, th), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    out.paste(fitted, (0, 0), mask)
    return out


def add_shadow(canvas: Image.Image, box: tuple[int, int, int, int], radius: int = 24, blur: int = 28, alpha: int = 120):
    x1, y1, x2, y2 = box
    pad = blur * 2
    sw, sh = (x2 - x1) + pad * 2, (y2 - y1) + pad * 2
    sh_img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ImageDraw.Draw(sh_img).rounded_rectangle((pad, pad + 8, sw - pad, sh - pad + 8), radius=radius, fill=(0, 0, 0, alpha))
    sh_img = sh_img.filter(ImageFilter.GaussianBlur(radius=blur))
    canvas.alpha_composite(sh_img, (x1 - pad, y1 - pad))


def draw_arrow(draw: ImageDraw.ImageDraw, x: int, y: int, length: int = 22, color=YELLOW, width: int = 3):
    draw.line([(x, y), (x + length, y)], fill=color, width=width)
    draw.line([(x + length - 7, y - 6), (x + length, y), (x + length - 7, y + 6)], fill=color, width=width)


def draw_brackets(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], length: int = 24, thickness: int = 4, color=YELLOW):
    x1, y1, x2, y2 = box
    draw.rectangle((x1, y1, x1 + length, y1 + thickness), fill=color)
    draw.rectangle((x1, y1, x1 + thickness, y1 + length), fill=color)
    draw.rectangle((x2 - length, y1, x2, y1 + thickness), fill=color)
    draw.rectangle((x2 - thickness, y1, x2, y1 + length), fill=color)
    draw.rectangle((x1, y2 - thickness, x1 + length, y2), fill=color)
    draw.rectangle((x1, y2 - length, x1 + thickness, y2), fill=color)
    draw.rectangle((x2 - length, y2 - thickness, x2, y2), fill=color)
    draw.rectangle((x2 - thickness, y2 - length, x2, y2), fill=color)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font_obj: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        tb = draw.textbbox((0, 0), cand, font=font_obj)
        if tb[2] - tb[0] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, font_obj: ImageFont.FreeTypeFont, max_w: int, fill=MUTED, line_h: int = 34) -> int:
    for ln in wrap_text(draw, text, font_obj, max_w):
        draw.text((x, y), ln, font=font_obj, fill=fill)
        y += line_h
    return y


def draw_eyebrow(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, f_mono: ImageFont.FreeTypeFont):
    art.draw_eyebrow(draw, x, y, text, f_mono, THEME, pad=20, ph=40, text_dy=9)


def draw_lines(draw: ImageDraw.ImageDraw, x: int, y: int, lines: list[list[tuple[str, tuple]]], font_obj: ImageFont.FreeTypeFont, lh: int) -> int:
    cy = y
    for segs in lines:
        cx = x
        for txt, col in segs:
            draw.text((cx, cy), txt, font=font_obj, fill=col)
            tb = draw.textbbox((0, 0), txt, font=font_obj)
            cx += tb[2] - tb[0]
        cy += lh
    return cy


# ==============================================================================
# 1. COVERS & INSTAGRAM STORY HIGHLIGHTS
# ==============================================================================
def build_covers_and_highlights():
    # --- A. LinkedIn Company Banner (2256 x 382 — 2x Retina of 1128x191) ---
    lw, lh = 2256, 382
    li = Image.new("RGBA", (lw, lh), BG_DARK)
    ldraw = ImageDraw.Draw(li)
    for gx in range(0, lw, 160):
        ldraw.line([(gx, 0), (gx, lh)], fill=GRID_LINE, width=1)
    for gy in range(0, lh, 96):
        ldraw.line([(0, gy), (lw, gy)], fill=GRID_LINE, width=1)

    # Bauhaus geometric right composition
    ldraw.pieslice((1650, -140, 2280, 490), start=90, end=270, fill=BLOB_4)
    ldraw.pieslice((1880, 20, 2220, 360), start=270, end=90, fill=YELLOW_MUTED_1)
    ldraw.pieslice((1980, 20, 2320, 360), start=270, end=90, fill=YELLOW_MUTED_2)
    ldraw.rectangle((2160, 44, 2196, 80), fill=YELLOW)
    ldraw.rectangle((2124, 80, 2160, 116), fill=YELLOW_DEEP_1)

    # Keep x < 360 clear on bottom-left for LinkedIn company logo overlay!
    f_li_tag = font("JetBrainsMono-Bold.ttf", 22)
    f_li_h1 = font("SpaceGrotesk-Bold.ttf", 62)
    f_li_sub = font("Jakarta-Medium.ttf", 26)

    draw_eyebrow(ldraw, 410, 56, "ADHERE FOR DIGITAL SOLUTIONS  •  PRECISION • INNOVATION • RELIABILITY", f_li_tag)
    draw_lines(
        ldraw, 410, 118,
        [[("Transform Your ", WHITE), ("Digital Presence.", YELLOW)]],
        f_li_h1, 74,
    )
    ldraw.text((410, 212), "Product UX/UI  •  Custom Shopify & React Engineering  •  Brand Identity  •  SEO & Creative Media", font=f_li_sub, fill=MUTED)

    # Right brand lockup
    logo_h = 148
    logo_w = int(ADHERE_LOGO.width * (logo_h / ADHERE_LOGO.height))
    li.alpha_composite(ADHERE_LOGO.resize((logo_w, logo_h), Image.Resampling.LANCZOS), (1790, 116))
    art.apply_paper(li, THEME).convert("RGB").save(os.path.join(COVERS_DIR, "linkedin-company-cover.png"), "PNG", optimize=True)

    # --- B. Facebook Page Cover (1640 x 924, safe zone x=180..1460, y=100..820) ---
    fw, fh = 1640, 924
    fb = Image.new("RGBA", (fw, fh), BG_DARK)
    fdraw = ImageDraw.Draw(fb)
    for gx in range(80, fw, 180):
        fdraw.line([(gx, 0), (gx, fh)], fill=GRID_LINE, width=1)
    for gy in range(80, fh, 180):
        fdraw.line([(0, gy), (fw, gy)], fill=GRID_LINE, width=1)

    fdraw.pieslice((1080, -120, 1820, 620), start=90, end=270, fill=BLOB_2)
    fdraw.pieslice((1180, 440, 1780, 1040), start=180, end=360, fill=BLOB_3)

    glow = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((100, 80, 760, 640), fill=CA("glow", 22))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=120))
    fb = Image.alpha_composite(fb, glow)
    fdraw = ImageDraw.Draw(fb)

    # Left column inside safe zone (x=200..940)
    fl_w = 250
    fl_h = int(ADHERE_LOGO.height * (fl_w / ADHERE_LOGO.width))
    fb.alpha_composite(ADHERE_LOGO.resize((fl_w, fl_h), Image.Resampling.LANCZOS), (200, 148))
    fdraw = ImageDraw.Draw(fb)

    f_fb_h1 = font("SpaceGrotesk-Bold.ttf", 64)
    f_fb_sub = font("Jakarta-Medium.ttf", 26)
    f_fb_mono = font("JetBrainsMono-Bold.ttf", 19)

    draw_lines(
        fdraw, 200, 352,
        [
            [("Your Trusted", WHITE)],
            [("Digital Partner.", YELLOW)],
        ],
        f_fb_h1, 74,
    )
    draw_paragraph(
        fdraw, 200, 522,
        "Web Design  •  Custom Shopify & React  •  UX/UI  •  Branding & Media",
        f_fb_sub, 720, fill=MUTED, line_h=36,
    )

    # Service chips in 2 clean rows (3 + 2) inside x=200..930
    chip_rows = [
        ["Product UX/UI", "Shopify OS 2.0", "React & Web Apps"],
        ["Brand Systems", "SEO & Content Production"],
    ]
    for r_idx, row_chips in enumerate(chip_rows):
        cx = 200
        cy_chip = 616 + r_idx * 58
        for ch in row_chips:
            tb = fdraw.textbbox((0, 0), ch, font=f_fb_mono)
            pw = (tb[2] - tb[0]) + 28
            fdraw.rounded_rectangle((cx, cy_chip, cx + pw, cy_chip + 44), radius=12, fill=BG_CARD, outline=BORDER_GOLD_DIM, width=2)
            fdraw.text((cx + 14, cy_chip + 10), ch, font=f_fb_mono, fill=YELLOW)
            cx += pw + 12

    # Right showcase stack inside safe zone (x=990..1450)
    p1 = rounded_image(PROJ_IMGS["zero"], (440, 275), 20)
    p2 = rounded_image(PROJ_IMGS["yuchiie"], (440, 275), 20)
    add_shadow(fb, (990, 155, 1430, 430), radius=20, blur=24)
    fb.alpha_composite(p1, (990, 155))
    add_shadow(fb, (990, 462, 1430, 737), radius=20, blur=24)
    fb.alpha_composite(p2, (990, 462))
    fdraw = ImageDraw.Draw(fb)
    draw_brackets(fdraw, (982, 147, 1438, 745), length=26, thickness=5)

    art.apply_paper(fb, THEME).convert("RGB").save(os.path.join(COVERS_DIR, "facebook-page-cover.png"), "PNG", optimize=True)

    # --- C. 5 Instagram Story Highlight Covers (1080 x 1080) ---
    highlights = [
        ("01-about", "ABOUT"),
        ("02-services", "SERVICES"),
        ("03-work", "WORK"),
        ("04-process", "PROCESS"),
        ("05-contact", "CONTACT"),
    ]
    for slug, label in highlights:
        S = 1080
        hc = Image.new("RGBA", (S, S), HIGHLIGHT_BG)
        hd = ImageDraw.Draw(hc)
        hd.arc((56, 56, S - 56, S - 56), start=0, end=360, fill=RING_TRACK, width=12)
        hd.arc((56, 56, S - 56, S - 56), start=210, end=330, fill=YELLOW, width=16)
        hd.arc((56, 56, S - 56, S - 56), start=30, end=150, fill=YELLOW, width=16)

        cx, cy = S // 2, S // 2 - 20
        if "about" in slug:
            # Bauhaus Adhere ICON-ONLY geometric mark (from Brand Guidelines Page 4!)
            r, g = 135, 10
            hd.pieslice((cx - g - r, cy - g - r, cx - g + r, cy - g + r), start=180, end=270, fill=WHITE)
            hd.pieslice((cx + g - r, cy - g - r, cx + g + r, cy - g + r), start=270, end=360, fill=YELLOW)
            hd.pieslice((cx - g - r, cy + g - r, cx - g + r, cy + g + r), start=90, end=180, fill=YELLOW)
            hd.pieslice((cx + g - r, cy + g - r, cx + g + r, cy + g + r), start=0, end=90, fill=YELLOW)
        elif "services" in slug:
            # Code + Design geometric brackets < / >
            hd.line([(cx - 65, cy - 95), (cx - 145, cy), (cx - 65, cy + 95)], fill=YELLOW, width=22)
            hd.line([(cx + 65, cy - 95), (cx + 145, cy), (cx + 65, cy + 95)], fill=YELLOW, width=22)
            hd.line([(cx + 28, cy - 115), (cx - 28, cy + 115)], fill=WHITE, width=18)
        elif "work" in slug:
            # Storefront / Browser frame + yellow pixel
            hd.rounded_rectangle((cx - 150, cy - 115, cx + 150, cy + 115), radius=26, outline=WHITE, width=16)
            hd.line([(cx - 150, cy - 48), (cx + 150, cy - 48)], fill=WHITE, width=12)
            hd.rectangle((cx + 78, cy + 32, cx + 122, cy + 76), fill=YELLOW)
            hd.ellipse((cx - 112, cy - 92, cx - 90, cy - 70), fill=YELLOW)
        elif "process" in slug:
            # 4 connected geometric nodes
            pts = [(cx - 105, cy - 85), (cx + 105, cy - 85), (cx - 105, cy + 85), (cx + 105, cy + 85)]
            hd.line([pts[0], pts[1], pts[2], pts[3]], fill=NODE_LINE, width=12)
            for idx_p, (px, py) in enumerate(pts):
                col = YELLOW if idx_p in (0, 3) else WHITE
                hd.ellipse((px - 36, py - 36, px + 36, py + 36), fill=col)
        else:
            # Direct Launch / Contact Northeast Arrow
            hd.rounded_rectangle((cx - 135, cy - 135, cx + 135, cy + 135), radius=34, outline=WHITE, width=14)
            hd.line([(cx - 55, cy + 55), (cx + 58, cy - 58)], fill=YELLOW, width=20)
            hd.line([(cx - 10, cy - 58), (cx + 58, cy - 58), (cx + 58, cy + 10)], fill=YELLOW, width=20)

        f_hl = font("JetBrainsMono-Bold.ttf", 28)
        tb = hd.textbbox((0, 0), label, font=f_hl)
        hd.text(((S - (tb[2] - tb[0])) // 2, S - 210), label, font=f_hl, fill=YELLOW)
        art.apply_paper(hc, THEME).convert("RGB").save(os.path.join(COVERS_DIR, f"ig-highlight-{slug}.png"), "PNG", optimize=True)


# ==============================================================================
# ADAPTIVE SLIDE TEMPLATE (Supports 4:5 [1080x1350] AND 9:16 [1080x1920])
# ==============================================================================
class SlideSpec:
    def __init__(self, ratio: str):
        self.ratio = ratio
        self.w = 1080
        self.h = 1350 if ratio == "4x5" else 1920
        self.is_tall = ratio == "9x16"
        self.left = 68
        # On 9:16 TikTok, keep lower half clear of right icon rail (x <= 906); on 4:5 IG/LI/FB, full symmetric margin!
        self.right = 906 if self.is_tall else 1012
        self.right_hdr = 1012
        self.top_y = 162 if self.is_tall else 64
        self.bottom_cta_y = 1456 if self.is_tall else 1244


def make_adaptive_canvas(spec: SlideSpec, slide_num: int, total_slides: int, series_label: str, variant: int = 0) -> Image.Image:
    W, H = spec.w, spec.h
    canvas = Image.new("RGBA", (W, H), BG_DARK)
    draw = ImageDraw.Draw(canvas)

    for gx in range(68, W, 236):
        draw.line([(gx, 0), (gx, H)], fill=GRID_LINE, width=1)
    for gy in range(spec.top_y, H, 220):
        draw.line([(0, gy), (W, gy)], fill=GRID_LINE, width=1)

    if variant % 2 == 0:
        art.draw_plate(draw, (W, H), THEME, v2_boxes=((740, -160, 1340, 440), (700, H - 420, 1300, H + 180)))
    else:
        draw.pieslice((-220, H - 460, 380, H + 140), start=270, end=90, fill=BLOB_3)
        draw.pieslice((780, 220, 1320, 760), start=90, end=270, fill=BLOB_3)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((-180, spec.top_y - 80, 440, spec.top_y + 420), fill=CA("glow", 18))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=115))
    canvas = Image.alpha_composite(canvas, glow)
    draw = ImageDraw.Draw(canvas)

    f_mono_sm = font("JetBrainsMono-Medium.ttf", 18)
    f_body_sm = font("Jakarta-Regular.ttf", 21)

    # Header
    ty = spec.top_y
    logo_h = 48
    logo_w = int(ADHERE_LOGO.width * (logo_h / ADHERE_LOGO.height))
    canvas.alpha_composite(ADHERE_LOGO.resize((logo_w, logo_h), Image.Resampling.LANCZOS), (spec.left, ty))

    div_x = spec.left + logo_w + 18
    draw.line([(div_x, ty + 8), (div_x, ty + 42)], fill=DIVIDER, width=2)
    draw.text((div_x + 16, ty + 13), series_label, font=f_mono_sm, fill=MUTED)

    pill_w, pill_h = 128, 40
    px = spec.right_hdr - pill_w
    draw.rounded_rectangle((px, ty + 4, px + pill_w, ty + 4 + pill_h), radius=20, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
    ct = f"0{slide_num} / 0{total_slides}"
    tb = draw.textbbox((0, 0), ct, font=f_mono_sm)
    draw.text((px + (pill_w - (tb[2] - tb[0])) // 2, ty + 13), ct, font=f_mono_sm, fill=YELLOW)

    bar_y = ty + 66
    draw.rectangle((spec.left, bar_y, spec.right_hdr, bar_y + 3), fill=TRACK)
    prog_w = int((spec.right_hdr - spec.left) * (slide_num / total_slides))
    draw.rectangle((spec.left, bar_y, spec.left + prog_w, bar_y + 3), fill=YELLOW)

    if slide_num < total_slides:
        sy = spec.bottom_cta_y
        draw.rounded_rectangle((spec.left, sy, spec.left + 252, sy + 44), radius=22, fill=BG_CARD, outline=BORDER_GOLD_DIM, width=2)
        draw.text((spec.left + 22, sy + 10), "SWIPE NEXT", font=f_mono_sm, fill=YELLOW)
        draw_arrow(draw, spec.left + 194, sy + 22, length=24, color=YELLOW, width=2)
        draw.text((spec.left + 274, sy + 11), "ADHERE FOR DIGITAL SOLUTIONS", font=f_body_sm, fill=FOOTNOTE)

    return canvas


def save_pdf_from_pngs(png_paths: list[str], pdf_path: str):
    imgs = [Image.open(p).convert("RGB") for p in png_paths]
    imgs[0].save(pdf_path, "PDF", resolution=144.0, save_all=True, append_images=imgs[1:])


# ==============================================================================
# 2. POST #01: "WHO IS ADHERE?" (6 SLIDES in 4:5 & 9:16 + LinkedIn PDF)
# ==============================================================================
def build_post_01_for_ratio(ratio: str, out_dir: str) -> list[str]:
    spec = SlideSpec(ratio)
    L, R = spec.left, spec.right
    W_BOX = R - L
    y0 = spec.top_y + 94

    f_disp_lg = font("SpaceGrotesk-Bold.ttf", 62 if spec.is_tall else 58)
    f_disp_sm = font("SpaceGrotesk-Bold.ttf", 29 if spec.is_tall else 27)
    f_body = font("Jakarta-Medium.ttf", 25 if spec.is_tall else 23)
    f_body_sm = font("Jakarta-Regular.ttf", 22 if spec.is_tall else 20)
    f_bold_sm = font("Jakarta-Bold.ttf", 23 if spec.is_tall else 21)
    f_mono = font("JetBrainsMono-Bold.ttf", 19)
    f_mono_sm = font("JetBrainsMono-Medium.ttf", 17)
    lh = 74 if spec.is_tall else 68

    saved = []

    # --- SLIDE 1: COVER ---
    c = make_adaptive_canvas(spec, 1, 6, "MEET ADHERE // BRAND MANIFESTO", 0)
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, L, y0, "INTRODUCING ADHERE  •  DIGITAL PRODUCT STUDIO", f_mono)

    # Big Adhere Logo Lockup + Bauhaus D-waves
    lw = 350 if spec.is_tall else 310
    lh_logo = int(ADHERE_LOGO.height * (lw / ADHERE_LOGO.width))
    logo_y = y0 + (78 if spec.is_tall else 64)
    c.alpha_composite(ADHERE_LOGO.resize((lw, lh_logo), Image.Resampling.LANCZOS), (L, logo_y))
    d = ImageDraw.Draw(c)
    d.pieslice((R - 270, logo_y - 10, R - 20, logo_y + 240), start=270, end=90, fill=YELLOW_MUTED_1)
    d.pieslice((R - 195, logo_y - 10, R + 55, logo_y + 240), start=270, end=90, fill=YELLOW_MUTED_2)

    hy = logo_y + lh_logo + (48 if spec.is_tall else 34)
    cy = draw_lines(
        d, L, hy,
        [
            [("Where strategy,", WHITE)],
            [("design & code", WHITE)],
            [("truly adhere.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )
    py = draw_paragraph(
        d, L, cy + 20,
        "We partner with ambitious brands and founders to design, engineer, and launch websites, custom Shopify stores, and digital products that stand apart.",
        f_body, W_BOX, fill=MUTED, line_h=35 if spec.is_tall else 32,
    )

    # Bottom value strip
    strip_y = py + (38 if spec.is_tall else 26)
    vals = ["PRECISION", "INNOVATION", "RELIABILITY", "TECH-SAVVY"]
    vw = (W_BOX - 36) // 4
    for i, v in enumerate(vals):
        vx = L + i * (vw + 12)
        d.rounded_rectangle((vx, strip_y, vx + vw, strip_y + 62), radius=14, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        art.draw_rule_hit(d, vx, strip_y + 16, 5, 30, THEME)
        d.text((vx + 16, strip_y + 20), v, font=f_mono_sm, fill=WHITE)

    p = os.path.join(out_dir, "slide-01-meet-adhere.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    # --- SLIDE 2: WHY WE EXIST (THE BROKEN HANDOFF) ---
    c = make_adaptive_canvas(spec, 2, 6, "MEET ADHERE // WHY WE EXIST", 1)
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, L, y0, "01 // THE INDUSTRY PROBLEM", f_mono)
    cy = draw_lines(
        d, L, y0 + 62,
        [
            [("Why most digital", WHITE)],
            [("builds ", WHITE), ("fall flat.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )

    gaps = [
        ("THE DESIGN-ONLY TRAP", "Pretty Mockups That Break in Code", "Static Figma screens handed off to disconnected devs lose their motion, spacing, and soul in production."),
        ("THE TEMPLATE TRAP", "Cookie-Cutter Storefronts", "Bloated themes and 25+ plugins slow down mobile checkout and make luxury brands look generic."),
        ("THE ADHERE STANDARD", "Strategy × UX/UI × Shipped Code", "One cohesive studio owning the journey from positioning and visual identity to clean, production-ready code."),
    ]
    gy = cy + (28 if spec.is_tall else 20)
    card_h = 236 if spec.is_tall else 198
    card_gap = 24 if spec.is_tall else 16
    for idx, (tag, title, body) in enumerate(gaps):
        is_adhere = idx == 2
        outline_c = YELLOW if is_adhere else BORDER_SUBTLE
        bg_c = BG_EYEBROW if is_adhere else BG_CARD
        d.rounded_rectangle((L, gy, R, gy + card_h), radius=22, fill=bg_c, outline=outline_c, width=2)
        d.rectangle((L + W_BOX - 32, gy, L + W_BOX, gy + 32), fill=YELLOW if is_adhere else NEUTRAL_CAP)
        d.text((L + 26, gy + 22), tag, font=f_mono_sm, fill=YELLOW)
        d.text((L + 26, gy + 56), title, font=f_disp_sm, fill=WHITE)
        draw_paragraph(d, L + 26, gy + 102, body, f_body_sm, W_BOX - 52, fill=WHITE if is_adhere else MUTED, line_h=30 if spec.is_tall else 27)
        gy += card_h + card_gap

    p = os.path.join(out_dir, "slide-02-the-gap.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    # --- SLIDE 3: OUR 4 BRAND PILLARS ---
    c = make_adaptive_canvas(spec, 3, 6, "MEET ADHERE // OUR DNA", 0)
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, L, y0, "02 // BUILT ON GEOMETRIC PRECISION", f_mono)
    cy = draw_lines(
        d, L, y0 + 62,
        [
            [("Four principles", WHITE)],
            [("behind ", WHITE), ("every ship.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )

    dna = [
        ("01 // INNOVATIVE", "Forward-Thinking", "Modern product patterns, purposeful motion, and interfaces built for where the web is going—not 2019."),
        ("02 // PRECISE", "Exact & Meticulous", "Every typographic scale, mobile crop, state transition, and WCAG contrast ratio is intentional."),
        ("03 // RELIABLE", "Zero Agency Fluff", "Clear milestones, honest communication, and maintainable systems your team can actually run."),
        ("04 // TECH-SAVVY", "Modern Engineering", "Shopify OS 2.0 Liquid, React 18, TypeScript, Tailwind, and Odoo ERP—chosen to fit the business problem."),
    ]
    gap = 20
    cw = (W_BOX - gap) // 2
    ch = 330 if spec.is_tall else 290
    grid_y = cy + (34 if spec.is_tall else 22)
    for i, (code, title, desc) in enumerate(dna):
        col, row = i % 2, i // 2
        bx = L + col * (cw + gap)
        by = grid_y + row * (ch + gap)
        d.rounded_rectangle((bx, by, bx + cw, by + ch), radius=24, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        d.rectangle((bx + cw - 34, by, bx + cw, by + 34), fill=YELLOW)
        d.text((bx + 24, by + 26), code, font=f_mono_sm, fill=YELLOW)
        d.text((bx + 24, by + 64), title, font=f_disp_sm, fill=WHITE)
        draw_paragraph(d, bx + 24, by + 114, desc, f_body_sm, cw - 48, fill=MUTED, line_h=30 if spec.is_tall else 27)

    p = os.path.join(out_dir, "slide-03-our-dna.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    # --- SLIDE 4: REAL SHIPPED WORK PREVIEW (2x2 Bento) ---
    c = make_adaptive_canvas(spec, 4, 6, "MEET ADHERE // SELECTED PROOF", 1)
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, L, y0, "03 // EVIDENCE OVER CLAIMS", f_mono)
    cy = draw_lines(
        d, L, y0 + 62,
        [
            [("Real products.", WHITE)],
            [("Shipped ", WHITE), ("end-to-end.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )

    bento = [
        ("zero", "ZERO GUILT (US)", "Shopify Launch & Strategy"),
        ("yuchiie", "YUCHIIE", "Custom Fashion OS 2.0 Theme"),
        ("malmoum", "MALMOUM V1", "Home Services App & UX"),
        ("ehtwaa", "EHTWAA HEALTH", "Bilingual React Platform"),
    ]
    gap = 20
    cw = (W_BOX - gap) // 2
    ch = 355 if spec.is_tall else 300
    img_h = 235 if spec.is_tall else 190
    gy = cy + (28 if spec.is_tall else 18)
    for i, (key, name, role) in enumerate(bento):
        col, row = i % 2, i // 2
        bx = L + col * (cw + gap)
        by = gy + row * (ch + gap)
        d.rounded_rectangle((bx, by, bx + cw, by + ch), radius=22, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        im_r = rounded_image(PROJ_IMGS[key], (cw - 24, img_h), 14)
        c.alpha_composite(im_r, (bx + 12, by + 12))
        d = ImageDraw.Draw(c)
        d.text((bx + 18, by + img_h + 24), name, font=f_mono_sm, fill=YELLOW)
        d.text((bx + 18, by + img_h + 52), role, font=f_bold_sm, fill=WHITE)

    p = os.path.join(out_dir, "slide-04-shipped-proof.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    # --- SLIDE 5: FOUNDER-LED LEADERSHIP ---
    c = make_adaptive_canvas(spec, 5, 6, "MEET ADHERE // LEADERSHIP", 0)
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, L, y0, "04 // FOUNDER-LED CRAFT", f_mono)
    cy = draw_lines(
        d, L, y0 + 62,
        [
            [("Direct access to", WHITE)],
            [("the ", WHITE), ("builders.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )

    card_y = cy + (28 if spec.is_tall else 20)
    card_h = 420 if spec.is_tall else 350
    d.rounded_rectangle((L, card_y, R, card_y + card_h), radius=28, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
    av_sz = 260 if spec.is_tall else 230
    av = rounded_image(PROFILE_IMG, (av_sz, av_sz), 24)
    c.alpha_composite(av, (L + 28, card_y + (card_h - av_sz) // 2))
    d = ImageDraw.Draw(c)
    draw_brackets(d, (L + 22, card_y + (card_h - av_sz) // 2 - 6, L + 28 + av_sz + 6, card_y + (card_h + av_sz) // 2 + 6), length=22, thickness=4)

    tx = L + av_sz + 56
    tw_rem = R - tx - 28
    d.text((tx, card_y + 42), "FOUNDER & LEAD ARCHITECT", font=f_mono_sm, fill=YELLOW)
    d.text((tx, card_y + 76), "Muhammad Aslaan", font=f_disp_sm, fill=WHITE)
    d.text((tx, card_y + 116), "Product Designer & Frontend Engineer", font=f_bold_sm, fill=MUTED)
    draw_paragraph(
        d, tx, card_y + 162,
        "Years in commercial strategy, B2B sales, UX design, and production engineering—bridging business goals with products customers love using.",
        f_body_sm, tw_rem, fill=WHITE, line_h=30 if spec.is_tall else 27,
    )

    # 3 quick differentiator pills below founder card
    dy = card_y + card_h + (28 if spec.is_tall else 18)
    diffs = [
        "Business-first product thinking — problems before pixels",
        "Zero middleman account managers — work directly with makers",
        "Built for global brands across E-Commerce, SaaS & Healthcare",
    ]
    for df in diffs:
        ph = 72 if spec.is_tall else 60
        d.rounded_rectangle((L, dy, R, dy + ph), radius=16, fill=BG_CARD_ALT, outline=BORDER_SUBTLE, width=2)
        art.draw_rule_hit(d, L, dy + 16, 6, ph - 32, THEME)
        d.text((L + 24, dy + (ph - 24) // 2), df, font=f_bold_sm, fill=WHITE)
        dy += ph + (16 if spec.is_tall else 12)

    p = os.path.join(out_dir, "slide-05-founder-led.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    # --- SLIDE 6: CTA ---
    c = make_adaptive_canvas(spec, 6, 6, "MEET ADHERE // LET'S TALK", 1)
    d = ImageDraw.Draw(c)
    lw = 320 if spec.is_tall else 280
    lh_logo = int(ADHERE_LOGO.height * (lw / ADHERE_LOGO.width))
    c.alpha_composite(ADHERE_LOGO.resize((lw, lh_logo), Image.Resampling.LANCZOS), (L, y0 + 10))
    d = ImageDraw.Draw(c)

    hy = y0 + lh_logo + (46 if spec.is_tall else 32)
    cy = draw_lines(
        d, L, hy,
        [
            [("Launching or", WHITE)],
            [("rebuilding in ", WHITE), ("2026?", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )
    py = draw_paragraph(
        d, L, cy + 18,
        "Follow along as we break down real case studies, UX architecture, and custom builds—one project at a time. Or reach out today to start yours.",
        f_body, W_BOX, fill=MUTED, line_h=35 if spec.is_tall else 31,
    )

    channels = [
        ("WEB & E-COMMERCE", "Custom Shopify OS 2.0, React & Next.js"),
        ("PRODUCT & BRAND", "UX/UI Design Systems, Branding & Media"),
        ("PORTFOLIO & INQUIRIES", "aslaansportfolio.vercel.app"),
    ]
    cy2 = py + (34 if spec.is_tall else 22)
    for k, v in channels:
        ch_h = 88 if spec.is_tall else 74
        d.rounded_rectangle((L, cy2, R, cy2 + ch_h), radius=18, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        d.text((L + 24, cy2 + 14), k, font=f_mono_sm, fill=YELLOW)
        d.text((L + 24, cy2 + 42), v, font=f_bold_sm, fill=WHITE)
        cy2 += ch_h + (16 if spec.is_tall else 12)

    btn_y = spec.bottom_cta_y - (26 if spec.is_tall else 18)
    cta = 'DM "START" OR VISIT LINK IN BIO'
    tx, _ty, tw = art.draw_cta(d, (L, btn_y, R, btn_y + 78), cta, f_disp_sm, THEME)
    draw_arrow(d, tx + tw + 14, btn_y + 40, length=24, color=THEME.rgba("cta_arrow"), width=4)

    p = os.path.join(out_dir, "slide-06-cta.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    return saved


# ==============================================================================
# 3. POST #02: "WHAT WE BUILD AT ADHERE" (7 SLIDES in 4:5 & 9:16 + LinkedIn PDF)
# ==============================================================================
def build_post_02_for_ratio(ratio: str, out_dir: str) -> list[str]:
    spec = SlideSpec(ratio)
    L, R = spec.left, spec.right
    W_BOX = R - L
    y0 = spec.top_y + 94

    f_disp_lg = font("SpaceGrotesk-Bold.ttf", 60 if spec.is_tall else 56)
    f_disp_sm = font("SpaceGrotesk-Bold.ttf", 28 if spec.is_tall else 26)
    f_body = font("Jakarta-Medium.ttf", 24 if spec.is_tall else 22)
    f_body_sm = font("Jakarta-Regular.ttf", 21 if spec.is_tall else 19)
    f_bold_sm = font("Jakarta-Bold.ttf", 22 if spec.is_tall else 20)
    f_mono = font("JetBrainsMono-Bold.ttf", 19)
    f_mono_sm = font("JetBrainsMono-Medium.ttf", 17)
    lh = 72 if spec.is_tall else 66

    saved = []

    # --- SLIDE 1: CAPABILITIES COVER (8-Service Matrix from Brand Guidelines Page 3) ---
    c = make_adaptive_canvas(spec, 1, 7, "ADHERE SERVICES // CAPABILITIES", 0)
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, L, y0, "FULL-SPECTRUM DIGITAL STUDIO", f_mono)
    cy = draw_lines(
        d, L, y0 + 60,
        [
            [("Everything needed", WHITE)],
            [("to ", WHITE), ("launch & grow.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )
    py = draw_paragraph(
        d, L, cy + 14,
        "Eight integrated capabilities under one roof—so your brand identity, website, code, and content speak one cohesive language.",
        f_body, W_BOX, fill=MUTED, line_h=33 if spec.is_tall else 30,
    )

    eight = [
        ("01", "Web Design", "Conversion-ready layouts"),
        ("02", "Web Development", "React, TS & Shopify OS 2.0"),
        ("03", "Product UX/UI", "Intuitive journeys & systems"),
        ("04", "Graphic Design", "Logos & brand guidelines"),
        ("05", "Technical SEO", "Search visibility & speed"),
        ("06", "Photography", "Product & brand shoots"),
        ("07", "Videography", "Cinematic campaign reels"),
        ("08", "Post & Editing", "Polished social & ad cuts"),
    ]
    gap = 16
    cw = (W_BOX - gap) // 2
    ch = 152 if spec.is_tall else 124
    gy = py + (28 if spec.is_tall else 18)
    for idx, (num, title, sub) in enumerate(eight):
        col, row = idx % 2, idx // 2
        bx = L + col * (cw + gap)
        by = gy + row * (ch + gap)
        d.rounded_rectangle((bx, by, bx + cw, by + ch), radius=18, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        d.rectangle((bx + cw - 26, by, bx + cw, by + 26), fill=YELLOW)
        d.text((bx + 20, by + 16), f"{num} //", font=f_mono_sm, fill=YELLOW)
        d.text((bx + 20, by + (46 if spec.is_tall else 40)), title, font=f_disp_sm, fill=WHITE)
        d.text((bx + 20, by + (92 if spec.is_tall else 78)), sub, font=f_body_sm, fill=MUTED)

    p = os.path.join(out_dir, "slide-01-capabilities.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    # Helper for Service Deep-Dive Slides (Slides 2..5)
    def build_pillar_slide(s_num: int, series: str, eyebrow: str, h_lines: list, desc: str, img_key: str, deliverables: list[tuple[str, str]], filename: str):
        cv = make_adaptive_canvas(spec, s_num, 7, series, s_num % 2)
        dr = ImageDraw.Draw(cv)
        draw_eyebrow(dr, L, y0, eyebrow, f_mono)
        cy_h = draw_lines(dr, L, y0 + 60, h_lines, f_disp_lg, lh)
        py_d = draw_paragraph(dr, L, cy_h + 12, desc, f_body, W_BOX, fill=MUTED, line_h=33 if spec.is_tall else 29)

        img_h = 370 if spec.is_tall else 285
        iy = py_d + (24 if spec.is_tall else 16)
        add_shadow(cv, (L, iy, R, iy + img_h), radius=22, blur=24)
        im_r = rounded_image(PROJ_IMGS[img_key], (W_BOX, img_h), 22)
        cv.alpha_composite(im_r, (L, iy))
        dr = ImageDraw.Draw(cv)
        draw_brackets(dr, (L - 5, iy - 5, R + 5, iy + img_h + 5), length=22, thickness=4)

        dy = iy + img_h + (26 if spec.is_tall else 18)
        dw = (W_BOX - 18) // 2
        dh = 148 if spec.is_tall else 120
        for i, (dt, dd) in enumerate(deliverables):
            col, row = i % 2, i // 2
            bx = L + col * (dw + 18)
            by = dy + row * (dh + 14)
            dr.rounded_rectangle((bx, by, bx + dw, by + dh), radius=18, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
            art.draw_rule_hit(dr, bx, by + 20, 5, dh - 40, THEME)
            dr.text((bx + 20, by + 18), dt, font=f_bold_sm, fill=YELLOW)
            draw_paragraph(dr, bx + 20, by + 50, dd, f_body_sm, dw - 36, fill=WHITE, line_h=27 if spec.is_tall else 24)

        out_p = os.path.join(out_dir, filename)
        art.apply_paper(cv, THEME).convert("RGB").save(out_p, "PNG", optimize=True)
        saved.append(out_p)

    # --- SLIDE 2: PRODUCT UX/UI & WEB DESIGN ---
    build_pillar_slide(
        2, "ADHERE SERVICES // 01 DESIGN", "PILLAR 01 // WEB DESIGN & UX/UI",
        [[("Interfaces built for", WHITE)], [("clarity & ", WHITE), ("action.", CA("type_accent"))]],
        "We design intuitive user journeys, scalable Figma design systems, and responsive layouts that remove friction.",
        "malmoum",
        [
            ("UX Research & Flows", "Information architecture & wireframes"),
            ("Design Systems", "Reusable tokens & UI components"),
            ("Bilingual RTL / LTR", "Seamless English & Arabic interfaces"),
            ("Interactive Prototypes", "Testable journeys before writing code"),
        ],
        "slide-02-ux-web-design.png",
    )

    # --- SLIDE 3: WEB DEVELOPMENT & CUSTOM SHOPIFY ---
    build_pillar_slide(
        3, "ADHERE SERVICES // 02 ENGINEERING", "PILLAR 02 // SHOPIFY, REACT & ERP",
        [[("Clean code that", WHITE)], [("ships & ", WHITE), ("scales.", CA("type_accent"))]],
        "From bespoke Shopify Online Store 2.0 themes to full-stack React web apps and Odoo ERP implementations.",
        "zero",
        [
            ("Custom Shopify OS 2.0", "Bespoke Liquid themes & checkout flow"),
            ("React & TypeScript", "Fast, accessible modern web apps"),
            ("Performance & WCAG", "Core Web Vitals & semantic HTML"),
            ("Odoo ERP & Systems", "Connecting storefronts to operations"),
        ],
        "slide-03-engineering-shopify.png",
    )

    # --- SLIDE 4: BRAND IDENTITY & GRAPHIC DESIGN ---
    build_pillar_slide(
        4, "ADHERE SERVICES // 03 BRANDING", "PILLAR 03 // BRAND & ART DIRECTION",
        [[("Visual systems", WHITE)], [("people ", WHITE), ("remember.", CA("type_accent"))]],
        "Memorable logos, comprehensive brand guidelines, packaging merchandising, and campaign art direction.",
        "lacamille",
        [
            ("Logo & Visual Marks", "Distinctive bilingual & global marks"),
            ("Brand Guidelines", "Typography, color & geometric rules"),
            ("Merchandising Design", "Product storytelling & launch kits"),
            ("Social Design Kits", "Cohesive templates across channels"),
        ],
        "slide-04-branding-design.png",
    )

    # --- SLIDE 5: SEO, PHOTO, VIDEO & EDITING ---
    build_pillar_slide(
        5, "ADHERE SERVICES // 04 GROWTH & MEDIA", "PILLAR 04 // SEO & CONTENT PRODUCTION",
        [[("Visibility + media", WHITE)], [("that ", WHITE), ("converts.", CA("type_accent"))]],
        "Great websites fail with weak content or zero traffic. We pair technical SEO with photography, videography, and crisp editing.",
        "ehtwaa",
        [
            ("Technical & On-Page SEO", "Schema, metadata, sitemaps & speed"),
            ("Brand Photography", "High-impact product & studio imagery"),
            ("Cinematic Videography", "Commercial reels & brand stories"),
            ("Precision Editing", "Platform-native cuts for high retention"),
        ],
        "slide-05-seo-and-media.png",
    )

    # --- SLIDE 6: HOW WE WORK (4-STEP PROCESS) ---
    c = make_adaptive_canvas(spec, 6, 7, "ADHERE SERVICES // PROCESS", 0)
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, L, y0, "HOW WE WORK  •  4-STEP DELIVERY", f_mono)
    cy = draw_lines(
        d, L, y0 + 60,
        [
            [("From first call to", WHITE)],
            [("shipped ", WHITE), ("product.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )

    steps = [
        ("STEP 01 // DISCOVERY", "Goals, Users & Scope", "We audit your brand, understand business constraints, and define a clear roadmap before touching pixels."),
        ("STEP 02 // DESIGN", "Architecture & High-Craft UI", "Interactive wireframes, visual direction, and responsive prototypes reviewed openly with your team."),
        ("STEP 03 // ENGINEER", "Clean, Maintainable Build", "Production code in Shopify Liquid or React/TypeScript—tested across mobile, desktop, and real edge cases."),
        ("STEP 04 // LAUNCH", "QA, SEO & Handover", "Deployment, analytics, SEO wiring, merchant training, and post-launch support so everything runs smoothly."),
    ]
    sy = cy + (26 if spec.is_tall else 16)
    sh = 196 if spec.is_tall else 160
    sgap = 20 if spec.is_tall else 14
    for code, title, body in steps:
        d.rounded_rectangle((L, sy, R, sy + sh), radius=20, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        art.draw_rule_hit(d, L, sy + 20, 6, sh - 40, THEME)
        d.text((L + 26, sy + 18), code, font=f_mono_sm, fill=YELLOW)
        d.text((L + 26, sy + 48), title, font=f_disp_sm, fill=WHITE)
        draw_paragraph(d, L + 26, sy + (92 if spec.is_tall else 84), body, f_body_sm, W_BOX - 52, fill=MUTED, line_h=28 if spec.is_tall else 25)
        sy += sh + sgap

    p = os.path.join(out_dir, "slide-06-how-we-work.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    # --- SLIDE 7: CTA ---
    c = make_adaptive_canvas(spec, 7, 7, "ADHERE SERVICES // START A PROJECT", 1)
    d = ImageDraw.Draw(c)
    lw = 320 if spec.is_tall else 280
    lh_logo = int(ADHERE_LOGO.height * (lw / ADHERE_LOGO.width))
    c.alpha_composite(ADHERE_LOGO.resize((lw, lh_logo), Image.Resampling.LANCZOS), (L, y0 + 10))
    d = ImageDraw.Draw(c)

    hy = y0 + lh_logo + (46 if spec.is_tall else 32)
    cy = draw_lines(
        d, L, hy,
        [
            [("One partner.", WHITE)],
            [("Zero handoff ", WHITE), ("friction.", CA("type_accent"))],
        ],
        f_disp_lg, lh,
    )
    py = draw_paragraph(
        d, L, cy + 18,
        "Tell us what you are building—whether it is a new Shopify brand, a custom web platform, or a complete digital rebrand.",
        f_body, W_BOX, fill=MUTED, line_h=35 if spec.is_tall else 31,
    )

    engagements = [
        "Full Brand + Storefront Launch (Strategy → Design → Shipped Store)",
        "Custom Web Application / Bilingual Platform (UX/UI → React & TS)",
        "Storefront Redesign, UX Audit, SEO & Creative Content Production",
    ]
    ey = py + (34 if spec.is_tall else 22)
    for eng in engagements:
        eh = 78 if spec.is_tall else 66
        d.rounded_rectangle((L, ey, R, ey + eh), radius=16, fill=BG_CARD, outline=BORDER_SUBTLE, width=2)
        art.draw_rule_hit(d, L, ey + 16, 6, eh - 32, THEME)
        d.text((L + 24, ey + (eh - 24) // 2), eng, font=f_bold_sm, fill=WHITE)
        ey += eh + (16 if spec.is_tall else 12)

    btn_y = spec.bottom_cta_y - (26 if spec.is_tall else 18)
    cta = 'DM "BUILD" TO BOOK A DISCOVERY CALL'
    tx, _ty, tw = art.draw_cta(d, (L, btn_y, R, btn_y + 78), cta, f_disp_sm, THEME)
    draw_arrow(d, tx + tw + 14, btn_y + 40, length=24, color=THEME.rgba("cta_arrow"), width=4)

    p = os.path.join(out_dir, "slide-07-cta.png")
    art.apply_paper(c, THEME).convert("RGB").save(p, "PNG", optimize=True)
    saved.append(p)

    return saved


if __name__ == "__main__":
    print("Building LinkedIn, Facebook & IG Highlight covers...")
    build_covers_and_highlights()

    print("Building Post 01 (Who Is Adhere) in 4:5 + LinkedIn PDF + 9:16...")
    p1_4x5 = build_post_01_for_ratio("4x5", P1_4X5_DIR)
    save_pdf_from_pngs(p1_4x5, os.path.join(LAUNCH_DIR, "post-01-who-is-adhere", "adhere-01-who-is-adhere-linkedin.pdf"))
    build_post_01_for_ratio("9x16", P1_9X16_DIR)

    print("Building Post 02 (What We Build) in 4:5 + LinkedIn PDF + 9:16...")
    p2_4x5 = build_post_02_for_ratio("4x5", P2_4X5_DIR)
    save_pdf_from_pngs(p2_4x5, os.path.join(LAUNCH_DIR, "post-02-what-we-do", "adhere-02-what-we-do-linkedin.pdf"))
    build_post_02_for_ratio("9x16", P2_9X16_DIR)

    print("All launch graphics & LinkedIn PDFs generated successfully!")
