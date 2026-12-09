#!/usr/bin/env python3
"""
Render a 16.0-second (480 frames @ 30fps) 1080x1920 H.264 MP4 TikTok Motion Showcase Reel
for Showcase #1: YUCHIIE — featuring Yuchiie's signature 2-panel curtain split,
eased parallax device reveals, Adhere Bauhaus #FCDA00 motion graphics, and clean ambient beat/UI audio.
"""
import os
import math
import wave
import struct
import subprocess
import tempfile
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageOps

import art
from palette import get_theme, out_dir, asset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = asset("assets", "fonts")
BRAND_DIR = asset("brand-assets")
YUCHIIE_DIR = asset("assets", "projects", "yuchiie")
OUT_VIDEO_DIR = out_dir("tiktok", "showcase-01-yuchiie", "video")

W, H = 1080, 1920
FPS = 30
DURATION = 16.0
TOTAL_FRAMES = int(FPS * DURATION)

# ---------------------------------------------------------------------------
# Palette — every colour comes from generator/palette.py (single source).
# ---------------------------------------------------------------------------
THEME = get_theme()


def C(key: str) -> tuple:
    return THEME.rgb(key)


def CA(key: str, alpha: int = 255) -> tuple:
    return THEME.rgba(key, alpha)


BG_DARK = C("bg")
GRID_LINE = C("grid")
BG_CARD = C("card")
BG_CARD_ALT = C("card_alt")
BORDER_SUBTLE = C("border")
DIVIDER = C("divider")
TRACK = C("track")
BLOB_1 = CA("blob_1")
BLOB_3 = CA("blob_3")
BORDER_GOLD_DIM = C("border_gold")
BG_EYEBROW = C("eyebrow_bg")
YELLOW = C("accent")
YELLOW_MUTED_1 = C("accent_muted_1")
YELLOW_MUTED_2 = C("accent_muted_2")
WHITE = C("text")
MUTED = C("text_muted")
INK = C("ink")
DOT_1 = C("dot_1")
DOT_2 = C("dot_2")
PHONE_3 = C("phone_3")

LEFT = 68
RIGHT_SAFE = 906
RIGHT_FULL = 1012


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_DISP_LG = font("SpaceGrotesk-Bold.ttf", 62)
F_DISP_MD = font("SpaceGrotesk-Bold.ttf", 44)
F_DISP_SM = font("SpaceGrotesk-Bold.ttf", 29)
F_BODY = font("Jakarta-Medium.ttf", 25)
F_BODY_SM = font("Jakarta-Regular.ttf", 22)
F_BOLD_SM = font("Jakarta-Bold.ttf", 23)
F_MONO = font("JetBrainsMono-Bold.ttf", 19)
F_MONO_SM = font("JetBrainsMono-Medium.ttf", 17)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def prog(t: float, t0: float, dur: float) -> float:
    if dur <= 0:
        return 1.0 if t >= t0 else 0.0
    return max(0.0, min(1.0, (t - t0) / dur))


def rounded_rgba(img_path: str, size: tuple[int, int], radius: int, centering=(0.5, 0.5)) -> Image.Image:
    im = Image.open(img_path).convert("RGBA")
    fitted = ImageOps.fit(im, size, method=Image.Resampling.LANCZOS, centering=centering)
    tw, th = size
    mask_hi = Image.new("L", (tw * 2, th * 2), 0)
    ImageDraw.Draw(mask_hi).rounded_rectangle((0, 0, tw * 2 - 1, th * 2 - 1), radius=radius * 2, fill=255)
    mask = mask_hi.resize((tw, th), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    out.paste(fitted, (0, 0), mask)
    return out


# Pre-load & pre-process assets once so 480-frame render flies in ~8 seconds!
ADHERE_LOGO = art.logo(THEME)
LOGO_SM_H = 48
LOGO_SM = ADHERE_LOGO.resize((int(ADHERE_LOGO.width * LOGO_SM_H / ADHERE_LOGO.height), LOGO_SM_H), Image.Resampling.LANCZOS)
LOGO_LG_W = 340
LOGO_LG = ADHERE_LOGO.resize((LOGO_LG_W, int(ADHERE_LOGO.height * LOGO_LG_W / ADHERE_LOGO.width)), Image.Resampling.LANCZOS)

AVATAR_SM = rounded_rgba(os.path.join(ROOT, "assets", "profile", "profile.webp"), (78, 78), 39)
INTRO_CARD = rounded_rgba(os.path.join(YUCHIIE_DIR, "intro-screenshot.webp"), (838, 760), 28)
MOCKUP_CARD = rounded_rgba(os.path.join(YUCHIIE_DIR, "screenshot-mockup.webp"), (838, 524), 24)
DESK_WIDE = Image.open(os.path.join(YUCHIIE_DIR, "desktop-screenshot.webp")).convert("RGBA").resize((1020, 470), Image.Resampling.LANCZOS)
CAMP_CARD = rounded_rgba(os.path.join(YUCHIIE_DIR, "campaign-02.webp"), (396, 540), 24)
COLL_CARD = rounded_rgba(os.path.join(YUCHIIE_DIR, "collection-mockup.webp"), (838, 390), 22, centering=(0.5, 0.0))
MOBILE_CARD = rounded_rgba(os.path.join(YUCHIIE_DIR, "mobile-screenshot.webp"), (386, 616), 34)


# Pre-build static background grid layer
BASE_BG = Image.new("RGBA", (W, H), (*BG_DARK, 255))
_bdraw = ImageDraw.Draw(BASE_BG)
for gx in range(68, W, 236):
    _bdraw.line([(gx, 0), (gx, H)], fill=(*GRID_LINE, 255), width=1)
for gy in range(160, H, 240):
    _bdraw.line([(0, gy), (W, gy)], fill=(*GRID_LINE, 255), width=1)
_bdraw.pieslice((720, -140, 1320, 460), start=90, end=270, fill=BLOB_1)
_bdraw.pieslice((680, 1460, 1280, 2060), start=180, end=360, fill=BLOB_3)


def draw_arrow(draw: ImageDraw.ImageDraw, x: int, y: int, length: int = 22, color=INK, width: int = 3):
    draw.line([(x, y), (x + length, y)], fill=color, width=width)
    draw.line([(x + length - 8, y - 7), (x + length, y), (x + length - 8, y + 7)], fill=color, width=width)


def draw_brackets(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], length: int = 26, thickness: int = 5):
    x1, y1, x2, y2 = box
    c = (*YELLOW, 255)
    draw.rectangle((x1, y1, x1 + length, y1 + thickness), fill=c)
    draw.rectangle((x1, y1, x1 + thickness, y1 + length), fill=c)
    draw.rectangle((x2 - length, y1, x2, y1 + thickness), fill=c)
    draw.rectangle((x2 - thickness, y1, x2, y1 + length), fill=c)
    draw.rectangle((x1, y2 - thickness, x1 + length, y2), fill=c)
    draw.rectangle((x1, y2 - length, x1 + thickness, y2), fill=c)
    draw.rectangle((x2 - length, y2 - thickness, x2, y2), fill=c)
    draw.rectangle((x2 - thickness, y2 - length, x2, y2), fill=c)


def draw_top_chrome(frame: Image.Image, draw: ImageDraw.ImageDraw, t: float, phase_label: str):
    frame.alpha_composite(LOGO_SM, (LEFT, 164))
    div_x = LEFT + LOGO_SM.width + 18
    draw.line([(div_x, 172), (div_x, 206)], fill=(*DIVIDER, 255), width=2)
    draw.text((div_x + 16, 178), phase_label, font=F_MONO_SM, fill=(*MUTED, 255))

    # Live timeline progress bar (top safe zone y=230)
    draw.rectangle((LEFT, 230, RIGHT_FULL, 234), fill=(*TRACK, 255))
    pw = int((RIGHT_FULL - LEFT) * (t / DURATION))
    draw.rectangle((LEFT, 230, LEFT + pw, 234), fill=(*YELLOW, 255))


def draw_eyebrow(draw: ImageDraw.ImageDraw, x: int, y: int, text: str):
    art.draw_eyebrow(draw, x, y, text, F_MONO, THEME, pad=20, ph=42, text_dy=9, radius=10, bar_inset=8)


def render_frame(f_idx: int) -> bytes:
    t = f_idx / FPS
    frame = BASE_BG.copy()
    draw = ImageDraw.Draw(frame)

    # ==========================================================================
    # SCENE 1 (0.0s - 3.3s): HOOK + TWO-PANEL CURTAIN SPLIT REVEAL
    # ==========================================================================
    if t < 3.3:
        draw_top_chrome(frame, draw, t, "SHOWCASE 01 // YUCHIIE")
        p_in = ease_out_cubic(prog(t, 0.0, 0.55))
        y_off = int((1.0 - p_in) * 45)

        draw_eyebrow(draw, LEFT, 264 + y_off, "CUSTOM SHOPIFY OS 2.0  •  SHOWCASE")

        lines = [
            ("Most Shopify stores", WHITE, 0.05),
            ("look like templates.", WHITE, 0.20),
            ("We built a fashion", THEME.rgb("type_accent"), 0.38),
            ("world instead.", WHITE, 0.50),
        ]
        cy = 334
        for txt, col, delay in lines:
            lp = ease_out_cubic(prog(t, delay, 0.45))
            if lp > 0.02:
                ly = cy + int((1.0 - lp) * 32)
                draw.text((LEFT, ly), txt, font=F_DISP_LG, fill=(*col, 255))
            cy += 74

        # Stage box (y = 668..1430): Underneath sits MOCKUP_CARD, on top sits 2-panel curtain INTRO_CARD!
        stage_x, stage_y = LEFT, 676
        stage_w, stage_h = 838, 760
        draw.rounded_rectangle((stage_x - 4, stage_y - 4, stage_x + stage_w + 4, stage_y + stage_h + 4), radius=30, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)

        # Underneath layer: Storefront mockup + specs
        frame.alpha_composite(MOCKUP_CARD, (stage_x, stage_y + 24))
        draw = ImageDraw.Draw(frame)
        draw.text((stage_x + 28, stage_y + 585), "LIVE STOREFRONT REVEAL", font=F_MONO, fill=(*YELLOW, 255))
        draw.text((stage_x + 28, stage_y + 622), "Editorial atmosphere + native Shopify bag underneath.", font=F_BODY, fill=(*WHITE, 255))

        # Curtain Split Animation (starts at t = 1.85s, completes at t = 3.05s)
        split_p = ease_in_out_cubic(prog(t, 1.85, 1.15))
        half_w = stage_w // 2
        slide_dist = int(split_p * (half_w + 20))

        if slide_dist < half_w:
            left_panel = INTRO_CARD.crop((0, 0, half_w - slide_dist, stage_h))
            right_panel = INTRO_CARD.crop((half_w + slide_dist, 0, stage_w, stage_h))
            frame.alpha_composite(left_panel, (stage_x, stage_y))
            frame.alpha_composite(right_panel, (stage_x + half_w + slide_dist, stage_y))
            draw = ImageDraw.Draw(frame)
            # Yellow glowing curtain seam lines
            seam_l = stage_x + half_w - slide_dist
            seam_r = stage_x + half_w + slide_dist
            draw.line([(seam_l, stage_y), (seam_l, stage_y + stage_h)], fill=(*YELLOW, 255), width=3)
            draw.line([(seam_r, stage_y), (seam_r, stage_y + stage_h)], fill=(*YELLOW, 255), width=3)

        draw_brackets(draw, (stage_x - 10, stage_y - 10, stage_x + stage_w + 10, stage_y + stage_h + 10))

    # ==========================================================================
    # SCENE 2 (3.3s - 6.8s): DESKTOP CAMPAIGN PARALLAX & TRANSPARENT HEADER
    # ==========================================================================
    elif t < 6.8:
        st = t - 3.3
        draw_top_chrome(frame, draw, t, "01 // EDITORIAL HOMEPAGE")
        p_in = ease_out_cubic(prog(st, 0.0, 0.5))

        draw_eyebrow(draw, LEFT, 264, "QUIET INTERFACE  •  STRONGER IMAGERY")
        draw.text((LEFT, 334 + int((1 - p_in) * 26)), "Transparent nav.", font=F_DISP_LG, fill=(*WHITE, 255))
        draw.text((LEFT, 410 + int((1 - p_in) * 36)), "Full-bleed campaigns.", font=F_DISP_LG, fill=THEME.rgba("type_accent"))

        # Panning browser window
        b_box = (LEFT, 534, RIGHT_SAFE, 1068)
        draw.rounded_rectangle(b_box, radius=26, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)
        for i, col in enumerate([YELLOW, DOT_1, DOT_2]):
            draw.ellipse((LEFT + 22 + i * 20, 554, LEFT + 34 + i * 20, 566), fill=(*col, 255))
        draw.text((LEFT + 96, 550), "yuchiie.myshopify.com  //  OS 2.0", font=F_MONO_SM, fill=(*YELLOW, 255))

        # Smooth horizontal pan across DESK_WIDE inside viewport (810 x 460)
        pan_p = ease_in_out_cubic(prog(st, 0.2, 3.0))
        view_w, view_h = 810, 460
        max_dx = DESK_WIDE.width - view_w
        crop_x = int(pan_p * max_dx)
        desk_crop = DESK_WIDE.crop((crop_x, 0, crop_x + view_w, view_h))
        frame.alpha_composite(desk_crop, (LEFT + 14, 588))
        draw = ImageDraw.Draw(frame)
        draw_brackets(draw, (LEFT - 6, 528, RIGHT_SAFE + 6, 1074))

        # Staggered Feature Pills below browser (y = 1110..1460)
        feats = [
            ("01 // RESTRAINED FRAME", "Warm #F5F2EB paper palette lets photography lead", 0.35),
            ("02 // SKIPPABLE MOTION", "Curtain intro + reduced-motion OS accessibility", 0.65),
            ("03 // MERCHANT EDITABLE", "Every campaign & story block configurable in Shopify", 0.95),
        ]
        fy = 1112
        for code, desc, dly in feats:
            fp = ease_out_cubic(prog(st, dly, 0.45))
            if fp > 0.02:
                fx = LEFT + int((1.0 - fp) * 60)
                draw.rounded_rectangle((fx, fy, RIGHT_SAFE + int((1.0 - fp) * 60), fy + 104), radius=20, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)
                art.draw_rule_hit(draw, fx, fy + 20, 6, 64, THEME)
                draw.text((fx + 26, fy + 18), code, font=F_MONO_SM, fill=(*YELLOW, 255))
                draw.text((fx + 26, fy + 52), desc, font=F_BOLD_SM, fill=(*WHITE, 255))
            fy += 120

    # ==========================================================================
    # SCENE 3 (6.8s - 10.3s): CAMPAIGN TO COLLECTION ARCHITECTURE
    # ==========================================================================
    elif t < 10.3:
        st = t - 6.8
        draw_top_chrome(frame, draw, t, "02 // COLLECTION & DISCOVERY")
        p_in = ease_out_cubic(prog(st, 0.0, 0.5))

        draw_eyebrow(draw, LEFT, 264, "ART DIRECTION  •  SHOPPING RAIL")
        draw.text((LEFT, 334 + int((1 - p_in) * 28)), "From moodboard", font=F_DISP_LG, fill=(*WHITE, 255))
        draw.text((LEFT, 410 + int((1 - p_in) * 38)), "to native checkout.", font=F_DISP_LG, fill=THEME.rgba("type_accent"))

        # Top row: Editorial campaign card + Palette specs
        p1 = ease_out_cubic(prog(st, 0.15, 0.55))
        cy1 = 524 + int((1 - p1) * 50)
        frame.alpha_composite(CAMP_CARD, (LEFT, cy1))
        draw = ImageDraw.Draw(frame)
        draw.rounded_rectangle((LEFT, cy1, LEFT + 396, cy1 + 540), radius=24, outline=(*BORDER_SUBTLE, 255), width=2)

        rx = LEFT + 418
        rw = RIGHT_SAFE - rx
        draw.rounded_rectangle((rx, cy1, RIGHT_SAFE, cy1 + 540), radius=24, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)
        draw.text((rx + 26, cy1 + 30), "COLLECTION UX", font=F_MONO, fill=(*YELLOW, 255))
        bullets = [
            ("Native OS 2.0 Filters", "Sort by availability, price, & category."),
            ("Quick Size Matrix", "XS / S / M / L labels right on the grid."),
            ("10+ Brand Pages", "Stockists, Lookbook, Journal & FAQ."),
        ]
        by = cy1 + 88
        for btitle, bsub in bullets:
            draw.rectangle((rx + 26, by + 8, rx + 38, by + 20), fill=(*YELLOW, 255))
            draw.text((rx + 52, by), btitle, font=F_BOLD_SM, fill=(*WHITE, 255))
            draw.text((rx + 52, by + 34), bsub, font=F_BODY_SM, fill=(*MUTED, 255))
            by += 138

        # Bottom wide collection card sliding up
        p2 = ease_out_cubic(prog(st, 0.45, 0.6))
        cy2 = 1090 + int((1 - p2) * 70)
        frame.alpha_composite(COLL_CARD, (LEFT, cy2))
        draw = ImageDraw.Draw(frame)
        draw.rounded_rectangle((LEFT, cy2, LEFT + 838, cy2 + 390), radius=22, outline=(*YELLOW, 255), width=2)

    # ==========================================================================
    # SCENE 4 (10.3s - 13.3s): MOBILE-FIRST + ZERO-BLOAT ENGINEERING
    # ==========================================================================
    elif t < 13.3:
        st = t - 10.3
        draw_top_chrome(frame, draw, t, "03 // MOBILE & LIQUID CODE")
        p_in = ease_out_cubic(prog(st, 0.0, 0.45))

        draw_eyebrow(draw, LEFT, 264, "MOBILE-FIRST  •  DEPENDENCY-FREE JS")
        draw.text((LEFT, 334 + int((1 - p_in) * 25)), "Built for thumbs.", font=F_DISP_LG, fill=(*WHITE, 255))
        draw.text((LEFT, 410 + int((1 - p_in) * 35)), "Zero JS bloat.", font=F_DISP_LG, fill=THEME.rgba("type_accent"))

        mp = ease_out_cubic(prog(st, 0.1, 0.55))
        mx, my = LEFT, 534 + int((1 - mp) * 70)
        draw.rounded_rectangle((mx - 8, my - 8, mx + 386 + 8, my + 616 + 8), radius=42, fill=(*PHONE_3, 255), outline=(*YELLOW, 255), width=3)
        frame.alpha_composite(MOBILE_CARD, (mx, my))
        draw = ImageDraw.Draw(frame)

        # Tech cards on right (x = 484..906)
        rx = 484
        cards = [
            ("DEDICATED CROPS", "Portrait-First", "Separate mobile campaign framing in editor.", 0.25),
            ("AJAX BAG + WISHLIST", "Instant State", "Slide-out cart & local wishlist, zero app bloat.", 0.50),
            ("PURE LIQUID + ES6", "Fast First Paint", "No external libraries slowing mobile LCP.", 0.75),
        ]
        cy = 534
        for tag, h_txt, sub, dly in cards:
            cp = ease_out_cubic(prog(st, dly, 0.45))
            if cp > 0.02:
                cx = rx + int((1 - cp) * 55)
                draw.rounded_rectangle((cx, cy, RIGHT_SAFE + int((1 - cp) * 55), cy + 190), radius=20, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)
                draw.text((cx + 22, cy + 22), tag, font=F_MONO_SM, fill=(*YELLOW, 255))
                draw.text((cx + 22, cy + 56), h_txt, font=F_DISP_SM, fill=(*WHITE, 255))
                words = sub.split()
                l1, l2 = "", ""
                for w_tok in words:
                    cand = f"{l1} {w_tok}".strip()
                    tb_c = draw.textbbox((0, 0), cand, font=F_BODY_SM)
                    if tb_c[2] - tb_c[0] <= (RIGHT_SAFE - rx - 44) and not l2:
                        l1 = cand
                    else:
                        l2 = f"{l2} {w_tok}".strip()
                draw.text((cx + 22, cy + 104), l1, font=F_BODY_SM, fill=(*MUTED, 255))
                if l2:
                    draw.text((cx + 22, cy + 134), l2, font=F_BODY_SM, fill=(*MUTED, 255))
            cy += 212

        # Bottom stack strip
        draw.rounded_rectangle((LEFT, 1200, RIGHT_SAFE, 1304), radius=20, fill=(*BG_CARD_ALT, 255), outline=(*BORDER_GOLD_DIM, 255), width=2)
        draw.text((LEFT + 26, 1220), "TECH STACK // SHOPIFY ONLINE STORE 2.0", font=F_MONO_SM, fill=(*YELLOW, 255))
        draw.text((LEFT + 26, 1254), "Custom Liquid  •  Vanilla ES6  •  Modular CSS  •  WCAG AA", font=F_BOLD_SM, fill=(*WHITE, 255))

    # ==========================================================================
    # SCENE 5 (13.3s - 16.0s): FOUNDER x ADHERE OUTRO LOCKUP
    # ==========================================================================
    else:
        st = t - 13.3
        draw_top_chrome(frame, draw, t, "ADHERE FOR DIGITAL SOLUTIONS")
        p_in = ease_out_cubic(prog(st, 0.0, 0.55))

        # Animated Bauhaus D-waves expanding on right
        wave_off = int(p_in * 45)
        draw.pieslice((600 + wave_off, 260, 870 + wave_off, 530), start=270, end=90, fill=(*YELLOW_MUTED_1, 255))
        draw.pieslice((665 + wave_off * 2, 260, 935 + wave_off * 2, 530), start=270, end=90, fill=(*YELLOW_MUTED_2, 255))

        ly_logo = 278 + int((1 - p_in) * 30)
        frame.alpha_composite(LOGO_LG, (LEFT, ly_logo))
        draw = ImageDraw.Draw(frame)

        draw.text((LEFT, 530), "YOUR TRUSTED DIGITAL PARTNER", font=F_MONO, fill=(*YELLOW, 255))
        draw.text((LEFT, 582), "Want a storefront", font=F_DISP_LG, fill=(*WHITE, 255))
        draw.text((LEFT, 658), "that feels like a", font=F_DISP_LG, fill=(*WHITE, 255))
        draw.text((LEFT, 734), "campaign & sells?", font=F_DISP_LG, fill=THEME.rgba("type_accent"))

        pillars = [
            "01  Custom Shopify & E-Commerce",
            "02  Product UX/UI & Design Systems",
            "03  React & TypeScript Web Apps",
        ]
        py = 860
        for i, pil in enumerate(pillars):
            pp = ease_out_cubic(prog(st, 0.18 + i * 0.12, 0.4))
            px = LEFT + int((1 - pp) * 40)
            draw.rounded_rectangle((px, py, RIGHT_SAFE, py + 62), radius=14, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)
            art.draw_rule_hit(draw, px, py + 14, 6, 34, THEME)
            draw.text((px + 24, py + 17), pil, font=F_BOLD_SM, fill=(*WHITE, 255))
            py += 76

        # Founder Card
        fbox = (LEFT, 1126, RIGHT_SAFE, 1244)
        draw.rounded_rectangle(fbox, radius=22, fill=(*BG_CARD_ALT, 255), outline=(*BORDER_SUBTLE, 255), width=2)
        frame.alpha_composite(AVATAR_SM, (LEFT + 20, 1146))
        draw = ImageDraw.Draw(frame)
        draw.ellipse((LEFT + 18, 1144, LEFT + 100, 1226), outline=(*YELLOW, 255), width=3)
        draw.text((LEFT + 118, 1152), "Muhammad Aslaan  •  Founder @ Adhere", font=F_BOLD_SM, fill=(*WHITE, 255))
        draw.text((LEFT + 118, 1188), "aslaansportfolio.vercel.app", font=F_MONO_SM, fill=(*YELLOW, 255))

        # CTA plate with a gentle pulse
        pulse = int(math.sin(st * 6.0) * 4)
        cbox = (LEFT - pulse, 1280 - pulse, RIGHT_SAFE + pulse, 1368 + pulse)
        cta = 'DM "SHOPIFY" OR LINK IN BIO'
        tx, _ty, tw_cta = art.draw_cta(draw, cbox, cta, F_DISP_SM, THEME, pad_right=40)
        draw_arrow(draw, tx + tw_cta + 14, 1325, length=24, color=THEME.rgb("cta_arrow"), width=4)

    return art.apply_paper(frame, THEME).convert("RGB").tobytes()


def generate_ambient_audio(wav_path: str):
    """
    Synthesize a warm, minimalist luxury tech-editorial ambient beat (112 BPM)
    with soft sub-bass pulses, warm pad chord (D minor 9), and crisp tactile scene-cut ticks.
    """
    sr = 44100
    n_samples = int(sr * DURATION)
    t = np.linspace(0.0, DURATION, n_samples, endpoint=False)

    # Warm lush D-minor-9 pad (very subtle, -22dB background bed)
    freqs = [146.83, 220.0, 261.63, 329.63]  # D3, A3, C4, E4
    pad = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    pad *= 0.055 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t))

    # Minimalist deep sub-kick pulse every 0.535s (~112 BPM)
    beat_interval = 60.0 / 112.0
    beat_phase = np.mod(t, beat_interval)
    kick_env = np.exp(-beat_phase * 14.0)
    kick_freq = 58.0 + 42.0 * np.exp(-beat_phase * 28.0)
    kick = 0.16 * kick_env * np.sin(2 * np.pi * kick_freq * beat_phase)

    # Tactile transition whoosh/clicks at scene cuts (0.0, 1.85 curtain, 3.3, 6.8, 10.3, 13.3)
    cues = [0.02, 1.85, 3.30, 6.80, 10.30, 13.30]
    clicks = np.zeros_like(t)

    if THEME.name == "v3_emerald":
        # v3 bed: the count-in click is dropped (nothing happens yet at 0.02s),
        # and each cue decays exactly instead of leaving a sub-audible tail.
        # Same rhythm, cleaner top end.
        for c in cues[1:]:
            n0 = int(round(c * sr))
            span = int(0.12 * sr)
            k = np.arange(span, dtype=np.float64) / sr
            clicks[n0:n0 + span] += 0.11 * np.exp(-k * 45.0) * np.sin(2 * np.pi * 880.0 * k)
    else:
        for c in cues:
            dt = t - c
            mask = (dt >= 0) & (dt < 0.12)
            clicks[mask] += 0.11 * np.exp(-dt[mask] * 45.0) * np.sin(2 * np.pi * 880.0 * dt[mask])

    # Smooth fade-in (0.25s) and loop-friendly fade-out (0.45s)
    env = np.ones_like(t)
    fade_in = int(0.25 * sr)
    fade_out = int(0.45 * sr)
    env[:fade_in] = np.linspace(0.0, 1.0, fade_in)
    env[-fade_out:] = np.linspace(1.0, 0.0, fade_out)

    mix = np.clip((pad + kick + clicks) * env, -0.95, 0.95)
    pcm = (mix * 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).ravel()

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def main():
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    wav_path = os.path.join(tempfile.gettempdir(), "yuchiie_audio.wav")
    out_mp4 = os.path.join(OUT_VIDEO_DIR, "yuchiie-tiktok-showcase.mp4")

    print("Synthesizing minimalist editorial audio bed...")
    generate_ambient_audio(wav_path)

    cmd = [
        ffmpeg,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{W}x{H}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-profile:v", "high",
        "-crf", "20",
        "-preset", "fast",
        "-c:a", "aac",
        "-b:a", "160k",
        "-shortest",
        "-movflags", "+faststart",
        out_mp4,
    ]
    print("Rendering 480 frames @ 30fps (1080x1920)...")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for f in range(TOTAL_FRAMES):
        proc.stdin.write(render_frame(f))
        if (f + 1) % 120 == 0:
            print(f"  rendered {f + 1}/{TOTAL_FRAMES} frames...")
    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret}):\n{stderr[-1500:]}")
    print("Saved MP4:", out_mp4, f"({os.path.getsize(out_mp4) / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
