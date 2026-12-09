#!/usr/bin/env python3
"""
Render Adhere's Flagship Agency Launch Promo Video in TWO native aspect ratios:
1. adhere-brand-promo-9x16.mp4 (1080x1920 — TikTok, IG Reels, FB Reels)
2. adhere-brand-promo-4x5.mp4  (1080x1350 — LinkedIn Feed, IG Feed, FB Feed)
Duration: 18.0s (540 frames @ 30fps) with 118 BPM modern minimalist tech-house beat + UI transitions.
"""
import tempfile
import os
import math
import wave
import subprocess
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageOps

import art
from palette import get_theme, out_dir, asset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = asset("assets", "fonts")
BRAND_DIR = asset("brand-assets")
OUT_DIR = out_dir("launch", "post-03-promo-videos")

FPS = 30
DURATION = 18.0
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
YELLOW_MUTED_1 = CA("accent_muted_1")
YELLOW_MUTED_2 = CA("accent_muted_2")
WHITE = C("text")
MUTED = C("text_muted")
INK = C("ink")
RED_DIM = C("danger_bg")
RED_ACCENT = C("danger")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def prog(t: float, t0: float, dur: float) -> float:
    if dur <= 0:
        return 1.0 if t >= t0 else 0.0
    return max(0.0, min(1.0, (t - t0) / dur))


def rounded_rgba(img_path: str, size: tuple[int, int], radius: int) -> Image.Image:
    im = Image.open(img_path).convert("RGBA")
    fitted = ImageOps.fit(im, size, method=Image.Resampling.LANCZOS)
    tw, th = size
    mask_hi = Image.new("L", (tw * 2, th * 2), 0)
    ImageDraw.Draw(mask_hi).rounded_rectangle((0, 0, tw * 2 - 1, th * 2 - 1), radius=radius * 2, fill=255)
    mask = mask_hi.resize((tw, th), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    out.paste(fitted, (0, 0), mask)
    return out


ADHERE_LOGO = art.logo(THEME)
AVATAR_SM = rounded_rgba(os.path.join(ROOT, "assets", "profile", "profile.webp"), (76, 76), 38)


def draw_arrow(draw: ImageDraw.ImageDraw, x: int, y: int, length: int = 22, color=(*INK, 255), width: int = 4):
    draw.line([(x, y), (x + length, y)], fill=color, width=width)
    draw.line([(x + length - 8, y - 7), (x + length, y), (x + length - 8, y + 7)], fill=color, width=width)


def draw_brackets(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], length: int = 24, thickness: int = 5):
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


def generate_promo_audio(wav_path: str):
    """
    18.0s 118-BPM sleek studio showreel beat:
    warm deep sub-pulse + crisp hi-hat ticks + tactile scene-transition accents.
    """
    sr = 44100
    n = int(sr * DURATION)
    t = np.linspace(0.0, DURATION, n, endpoint=False)

    # Warm lush chord bed (Fmaj7 / Dm9 agency vibe)
    freqs = [146.83, 220.0, 261.63, 349.23]
    pad = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    pad *= 0.05 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t))

    beat = 60.0 / 118.0
    bp = np.mod(t, beat)
    kick = 0.18 * np.exp(-bp * 15.0) * np.sin(2 * np.pi * (56.0 + 44.0 * np.exp(-bp * 30.0)) * bp)

    # Subtle off-beat soft shaker/tick
    hp = np.mod(t + beat / 2.0, beat)
    rng = np.random.default_rng(42)
    noise = rng.normal(0.0, 1.0, n)
    hat = 0.025 * np.exp(-hp * 55.0) * noise

    # Scene cut chimes (0.0, 3.4, 6.6, 8.0, 9.4, 10.8, 12.2, 15.2)
    cues = [0.02, 3.40, 6.60, 8.00, 9.40, 10.80, 12.20, 15.20]
    accents = np.zeros_like(t)

    if THEME.name == "v3_emerald":
        # Same hits, exact decay — no residual tail across the scene boundary.
        for c in cues:
            n0 = int(round(c * sr))
            span = int(0.14 * sr)
            k = np.arange(span, dtype=np.float64) / sr
            accents[n0:n0 + span] += 0.10 * np.exp(-k * 38.0) * np.sin(2 * np.pi * 784.0 * k)
    else:
        for c in cues:
            dt = t - c
            m = (dt >= 0) & (dt < 0.14)
            accents[m] += 0.10 * np.exp(-dt[m] * 38.0) * np.sin(2 * np.pi * 784.0 * dt[m])

    env = np.ones_like(t)
    fi, fo = int(0.2 * sr), int(0.45 * sr)
    env[:fi] = np.linspace(0.0, 1.0, fi)
    env[-fo:] = np.linspace(1.0, 0.0, fo)

    mix = np.clip((pad + kick + hat + accents) * env, -0.95, 0.95)
    pcm = (mix * 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).ravel()
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


class PromoRenderer:
    def __init__(self, ratio: str):
        self.ratio = ratio
        self.w = 1080
        self.h = 1920 if ratio == "9x16" else 1350
        self.is_tall = ratio == "9x16"
        self.left = 68
        self.right = 906 if self.is_tall else 1012
        self.right_hdr = 1012
        self.top_y = 162 if self.is_tall else 58
        self.w_box = self.right - self.left

        self.f_disp_xl = font("SpaceGrotesk-Bold.ttf", 68 if self.is_tall else 62)
        self.f_disp_lg = font("SpaceGrotesk-Bold.ttf", 60 if self.is_tall else 54)
        self.f_disp_sm = font("SpaceGrotesk-Bold.ttf", 28 if self.is_tall else 26)
        self.f_body = font("Jakarta-Medium.ttf", 25 if self.is_tall else 23)
        self.f_body_sm = font("Jakarta-Regular.ttf", 21 if self.is_tall else 19)
        self.f_bold_sm = font("Jakarta-Bold.ttf", 22 if self.is_tall else 20)
        self.f_mono = font("JetBrainsMono-Bold.ttf", 19)
        self.f_mono_sm = font("JetBrainsMono-Medium.ttf", 17)

        self.logo_sm = ADHERE_LOGO.resize((int(ADHERE_LOGO.width * 46 / ADHERE_LOGO.height), 46), Image.Resampling.LANCZOS)
        lw = 390 if self.is_tall else 330
        self.logo_lg = ADHERE_LOGO.resize((lw, int(ADHERE_LOGO.height * lw / ADHERE_LOGO.width)), Image.Resampling.LANCZOS)

        proj_h = 560 if self.is_tall else 440
        self.projects = [
            (
                "01 // US E-COMMERCE LAUNCH",
                "Zero Guilt Protein Bars",
                "Product positioning, custom Shopify build, 6-flavor upsell & live checkout.",
                rounded_rgba(os.path.join(ROOT, "assets/projects/zero-guilt/card-mockup.webp"), (self.w_box, proj_h), 24),
            ),
            (
                "02 // EDITORIAL SHOPIFY OS 2.0",
                "Yuchiie Fashion",
                "Two-panel curtain reveal, campaign frames & zero-dependency Liquid code.",
                rounded_rgba(os.path.join(ROOT, "assets/projects/yuchiie/screenshot-mockup.webp"), (self.w_box, proj_h), 24),
            ),
            (
                "03 // PRODUCT UX & ECOSYSTEM",
                "Malmoum V1 App",
                "End-to-end UX research, design system & MVP connecting home services.",
                rounded_rgba(os.path.join(ROOT, "assets/projects/malmoum/core-experience.webp"), (self.w_box, proj_h), 24),
            ),
            (
                "04 // BILINGUAL REACT PLATFORM",
                "Ehtwaa Mental Health",
                "Seamless RTL/LTR Arabic & English healthcare web app in React + TypeScript.",
                rounded_rgba(os.path.join(ROOT, "assets/projects/ehtwaa/responsive.webp"), (self.w_box, proj_h), 24),
            ),
        ]
        self.proj_h = proj_h

        self.base_bg = Image.new("RGBA", (self.w, self.h), (*BG_DARK, 255))
        bd = ImageDraw.Draw(self.base_bg)
        for gx in range(68, self.w, 236):
            bd.line([(gx, 0), (gx, self.h)], fill=(*GRID_LINE, 255), width=1)
        for gy in range(self.top_y, self.h, 220):
            bd.line([(0, gy), (self.w, gy)], fill=(*GRID_LINE, 255), width=1)
        art.draw_plate(bd, (self.w, self.h), THEME, v2_boxes=((740, -160, 1340, 440), (700, self.h - 420, 1300, self.h + 180)))

    def draw_header(self, frame: Image.Image, draw: ImageDraw.ImageDraw, t: float, label: str):
        ty = self.top_y
        frame.alpha_composite(self.logo_sm, (self.left, ty))
        dx = self.left + self.logo_sm.width + 18
        draw.line([(dx, ty + 8), (dx, ty + 40)], fill=(*DIVIDER, 255), width=2)
        draw.text((dx + 16, ty + 13), label, font=self.f_mono_sm, fill=(*MUTED, 255))
        by = ty + 64
        draw.rectangle((self.left, by, self.right_hdr, by + 3), fill=(*TRACK, 255))
        pw = int((self.right_hdr - self.left) * (t / DURATION))
        draw.rectangle((self.left, by, self.left + pw, by + 3), fill=(*YELLOW, 255))

    def draw_eyebrow(self, draw: ImageDraw.ImageDraw, x: int, y: int, text: str):
        art.draw_eyebrow(draw, x, y, text, self.f_mono, THEME, pad=20, ph=40, text_dy=9)

    def render_frame(self, f_idx: int) -> bytes:
        t = f_idx / FPS
        frame = self.base_bg.copy()
        draw = ImageDraw.Draw(frame)
        L, R, W_BOX = self.left, self.right, self.w_box
        y0 = self.top_y + 92
        lh = 76 if self.is_tall else 68

        # ----------------------------------------------------------------------
        # SCENE 1 (0.0s - 3.4s): BRAND REVEAL & MANIFESTO
        # ----------------------------------------------------------------------
        if t < 3.4:
            self.draw_header(frame, draw, t, "ADHERE FOR DIGITAL SOLUTIONS")
            p_in = ease_out_cubic(prog(t, 0.0, 0.6))

            # Animated Bauhaus D-waves sweeping in
            w_shift = int(p_in * 50)
            wy = y0 + (70 if self.is_tall else 50)
            draw.pieslice((R - 290 + w_shift, wy, R - 20 + w_shift, wy + 270), start=270, end=90, fill=YELLOW_MUTED_1)
            draw.pieslice((R - 210 + w_shift, wy, R + 60 + w_shift, wy + 270), start=270, end=90, fill=YELLOW_MUTED_2)

            self.draw_eyebrow(draw, L, y0, "MEET ADHERE  •  DESIGN × ENGINEERING × MEDIA")
            ly = y0 + (78 if self.is_tall else 62) + int((1 - p_in) * 35)
            frame.alpha_composite(self.logo_lg, (L, ly))
            draw = ImageDraw.Draw(frame)

            hy = ly + self.logo_lg.height + (48 if self.is_tall else 34)
            lines = [
                ("Transform Your", WHITE, 0.20),
                ("Digital Presence.", THEME.rgb("type_accent"), 0.38),
            ]
            for idx, (txt, col, dly) in enumerate(lines):
                lp = ease_out_cubic(prog(t, dly, 0.45))
                if lp > 0.02:
                    draw.text((L, hy + idx * lh + int((1 - lp) * 28)), txt, font=self.f_disp_xl, fill=(*col, 255))

            sp = ease_out_cubic(prog(t, 0.65, 0.5))
            if sp > 0.02:
                sy = hy + 2 * lh + (24 if self.is_tall else 16)
                draw.text((L, sy), "Web Design  •  Custom Shopify & React  •  UX/UI  •  Branding", font=self.f_body, fill=(*MUTED, 255))

                vy = sy + (72 if self.is_tall else 56)
                vals = ["PRECISION", "INNOVATION", "RELIABILITY", "TECH-SAVVY"]
                vw = (W_BOX - 36) // 4
                for i, v in enumerate(vals):
                    vx = L + i * (vw + 12)
                    draw.rounded_rectangle((vx, vy, vx + vw, vy + 62), radius=14, fill=(*BG_CARD, 255), outline=(*YELLOW, 255) if i == int(t * 3) % 4 else (*BORDER_SUBTLE, 255), width=2)
                    draw.text((vx + 16, vy + 20), v, font=self.f_mono_sm, fill=(*WHITE, 255))

        # ----------------------------------------------------------------------
        # SCENE 2 (3.4s - 6.6s): THE BROKEN HANDOFF -> THE ADHERE WAY
        # ----------------------------------------------------------------------
        elif t < 6.6:
            st = t - 3.4
            self.draw_header(frame, draw, t, "WHY BRANDS CHOOSE ADHERE")
            self.draw_eyebrow(draw, L, y0, "NO MORE BROKEN HANDOFFS")

            draw.text((L, y0 + 60), "Stop settling for", font=self.f_disp_lg, fill=(*WHITE, 255))
            draw.text((L, y0 + 60 + lh), "disconnected teams.", font=self.f_disp_lg, fill=THEME.rgba("type_accent"))

            cards = [
                ("DESIGN WITHOUT CODE", "Pretty Figma mockups that break in production", False, 0.15),
                ("CODE WITHOUT BRAND", "Cookie-cutter templates that kill luxury trust", False, 0.45),
                ("THE ADHERE STANDARD", "Strategy × UX/UI × Shipped Code under one roof", True, 0.85),
            ]
            cy = y0 + 60 + 2 * lh + (34 if self.is_tall else 22)
            ch = 186 if self.is_tall else 152
            gap = 22 if self.is_tall else 16
            for tag, desc, good, dly in cards:
                cp = ease_out_cubic(prog(st, dly, 0.45))
                if cp > 0.02:
                    cx = L + int((1 - cp) * 65)
                    bg = BG_EYEBROW if good else RED_DIM
                    bd = YELLOW if good else RED_ACCENT
                    draw.rounded_rectangle((cx, cy, R + int((1 - cp) * 65), cy + ch), radius=22, fill=(*bg, 255), outline=(*bd, 255), width=2)
                    draw.rectangle((cx, cy + 22, cx + 6, cy + ch - 22), fill=(*bd, 255))
                    draw.text((cx + 26, cy + 24), tag, font=self.f_mono_sm, fill=(*bd, 255))
                    draw.text((cx + 26, cy + (66 if self.is_tall else 58)), desc, font=self.f_bold_sm, fill=(*WHITE, 255))
                cy += ch + gap

        # ----------------------------------------------------------------------
        # SCENE 3 (6.6s - 12.2s): RAPID 4-PROJECT SHIPPED SHOWREEL (1.4s EACH)
        # ----------------------------------------------------------------------
        elif t < 12.2:
            st = t - 6.6
            idx = min(3, int(st / 1.4))
            local_t = st - idx * 1.4
            p_card = ease_out_cubic(prog(local_t, 0.0, 0.35))

            tag, title, sub, p_img = self.projects[idx]
            self.draw_header(frame, draw, t, f"SHIPPED WORK // 0{idx + 1} OF 04")
            self.draw_eyebrow(draw, L, y0, tag)

            draw.text((L, y0 + 60 + int((1 - p_card) * 22)), title, font=self.f_disp_lg, fill=(*WHITE, 255))
            draw.text((L, y0 + 60 + lh + int((1 - p_card) * 28)), "Shipped end-to-end.", font=self.f_disp_lg, fill=THEME.rgba("type_accent"))

            iy = y0 + 60 + 2 * lh + (28 if self.is_tall else 18) + int((1 - p_card) * 36)
            frame.alpha_composite(p_img, (L, iy))
            draw = ImageDraw.Draw(frame)
            draw_brackets(draw, (L - 6, iy - 6, R + 6, iy + self.proj_h + 6))

            # Project summary bar underneath (clean word wrap, never split mid-word!)
            by = iy + self.proj_h + (24 if self.is_tall else 16)
            bh = 104 if self.is_tall else 86
            draw.rounded_rectangle((L, by, R, by + bh), radius=18, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)
            l1, l2 = "", ""
            for w_tok in sub.split():
                cand = f"{l1} {w_tok}".strip()
                tb_c = draw.textbbox((0, 0), cand, font=self.f_bold_sm)
                if tb_c[2] - tb_c[0] <= (W_BOX - 48) and not l2:
                    l1 = cand
                else:
                    l2 = f"{l2} {w_tok}".strip()
            if l2:
                draw.text((L + 24, by + (18 if self.is_tall else 14)), l1, font=self.f_bold_sm, fill=(*WHITE, 255))
                draw.text((L + 24, by + (52 if self.is_tall else 44)), l2, font=self.f_body_sm, fill=(*MUTED, 255))
            else:
                draw.text((L + 24, by + (bh - 26) // 2), l1, font=self.f_bold_sm, fill=(*WHITE, 255))

        # ----------------------------------------------------------------------
        # SCENE 4 (12.2s - 15.2s): 8 CAPABILITIES MATRIX
        # ----------------------------------------------------------------------
        elif t < 15.2:
            st = t - 12.2
            self.draw_header(frame, draw, t, "WHAT WE OFFER // 8 PILLARS")
            self.draw_eyebrow(draw, L, y0, "FULL-SPECTRUM DIGITAL CAPABILITIES")
            draw.text((L, y0 + 58), "Everything to launch,", font=self.f_disp_lg, fill=(*WHITE, 255))
            draw.text((L, y0 + 58 + lh), "look sharp & scale.", font=self.f_disp_lg, fill=THEME.rgba("type_accent"))

            caps = [
                ("01", "Web Design", "Conversion-focused UI"),
                ("02", "Web Development", "React, TS & Clean Code"),
                ("03", "Custom Shopify", "Bespoke OS 2.0 Themes"),
                ("04", "Product UX/UI", "Flows & Design Systems"),
                ("05", "Brand Identity", "Logos & Guidelines"),
                ("06", "Technical SEO", "Visibility & Web Vitals"),
                ("07", "Photo & Video", "Studio & Campaign Media"),
                ("08", "Precision Editing", "High-Retention Cuts"),
            ]
            gap = 16
            cw = (W_BOX - gap) // 2
            ch = 154 if self.is_tall else 120
            gy = y0 + 58 + 2 * lh + (28 if self.is_tall else 16)
            for i, (num, ctitle, csub) in enumerate(caps):
                cp = ease_out_cubic(prog(st, 0.06 * i, 0.35))
                if cp > 0.02:
                    col, row = i % 2, i // 2
                    bx = L + col * (cw + gap)
                    by = gy + row * (ch + gap) + int((1 - cp) * 28)
                    draw.rounded_rectangle((bx, by, bx + cw, by + ch), radius=18, fill=(*BG_CARD, 255), outline=(*BORDER_SUBTLE, 255), width=2)
                    draw.rectangle((bx + cw - 24, by, bx + cw, by + 24), fill=(*YELLOW, 255))
                    draw.text((bx + 20, by + 14), f"{num} //", font=self.f_mono_sm, fill=(*YELLOW, 255))
                    draw.text((bx + 20, by + (44 if self.is_tall else 38)), ctitle, font=self.f_disp_sm, fill=(*WHITE, 255))
                    draw.text((bx + 20, by + (90 if self.is_tall else 74)), csub, font=self.f_body_sm, fill=(*MUTED, 255))

        # ----------------------------------------------------------------------
        # SCENE 5 (15.2s - 18.0s): OUTRO LOCKUP & CTA
        # ----------------------------------------------------------------------
        else:
            st = t - 15.2
            p_in = ease_out_cubic(prog(st, 0.0, 0.5))
            self.draw_header(frame, draw, t, "LET'S BUILD TOGETHER")

            ly = y0 + 10 + int((1 - p_in) * 24)
            frame.alpha_composite(self.logo_lg, (L, ly))
            draw = ImageDraw.Draw(frame)

            hy = ly + self.logo_lg.height + (36 if self.is_tall else 24)
            draw.text((L, hy), "Your Trusted", font=self.f_disp_xl, fill=(*WHITE, 255))
            draw.text((L, hy + lh), "Digital Partner.", font=self.f_disp_xl, fill=THEME.rgba("type_accent"))

            py = hy + 2 * lh + (22 if self.is_tall else 14)
            draw.text((L, py), "Custom Shopify  •  React Web Apps  •  Product UX/UI  •  Branding", font=self.f_body, fill=(*MUTED, 255))

            fy = py + (68 if self.is_tall else 50)
            fh = 112 if self.is_tall else 100
            draw.rounded_rectangle((L, fy, R, fy + fh), radius=22, fill=(*BG_CARD_ALT, 255), outline=(*BORDER_SUBTLE, 255), width=2)
            frame.alpha_composite(AVATAR_SM, (L + 20, fy + (fh - 76) // 2))
            draw = ImageDraw.Draw(frame)
            draw.ellipse((L + 18, fy + (fh - 76) // 2 - 2, L + 98, fy + (fh - 76) // 2 + 78), outline=(*YELLOW, 255), width=3)
            draw.text((L + 116, fy + 24), "Muhammad Aslaan  •  Founder @ Adhere", font=self.f_bold_sm, fill=(*WHITE, 255))
            draw.text((L + 116, fy + 58), "aslaansportfolio.vercel.app", font=self.f_mono_sm, fill=(*YELLOW, 255))

            pulse = int(math.sin(st * 6.5) * 4)
            cy_btn = fy + fh + (28 if self.is_tall else 20)
            cta = 'DM "START" OR BOOK DISCOVERY'
            tx, _ty, tw = art.draw_cta(draw, (L - pulse, cy_btn - pulse, R + pulse, cy_btn + 82 + pulse),
                                       cta, self.f_disp_sm, THEME)
            draw_arrow(draw, tx + tw + 14, cy_btn + 43, color=THEME.rgba("cta_arrow"))

        return art.apply_paper(frame, THEME).convert("RGB").tobytes()


def encode_ratio(ratio: str, wav_path: str):
    renderer = PromoRenderer(ratio)
    out_mp4 = os.path.join(OUT_DIR, f"adhere-brand-promo-{ratio}.mp4")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{renderer.w}x{renderer.h}",
        "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-crf", "20", "-preset", "fast",
        "-c:a", "aac", "-b:a", "160k",
        "-shortest", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"Encoding {ratio} ({renderer.w}x{renderer.h}, {TOTAL_FRAMES} frames)...")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for f in range(TOTAL_FRAMES):
        proc.stdin.write(renderer.render_frame(f))
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    if proc.wait() != 0:
        raise RuntimeError(err[-1200:])
    print(f"Saved {out_mp4} ({os.path.getsize(out_mp4)/(1024*1024):.2f} MB)")


if __name__ == "__main__":
    wav = os.path.join(tempfile.gettempdir(), "adhere_promo_audio.wav")
    generate_promo_audio(wav)
    encode_ratio("9x16", wav)
    encode_ratio("4x5", wav)
    print("Both Adhere Flagship Promo Videos rendered!")
