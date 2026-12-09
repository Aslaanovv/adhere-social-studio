#!/usr/bin/env python3
"""
Extract crisp RGBA Adhere logos from IMG_2728.jpeg / IMG_2729.jpeg
and generate 1080x1080 circular-safe TikTok profile avatars.
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from palette import out_dir, asset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = out_dir("brand-assets")

# Source scan of the printed logo. It is not committed; when it is absent we
# keep the already-committed logo/avatar PNGs and skip this generator, so a
# clean checkout can still run `npm run build` end to end.
SRC_JPEG = os.environ.get("ADHERE_LOGO_SOURCE", asset("source-assets", "brand-scan.jpeg"))

# The logo mark is extracted from artwork and is brand output, not a themed
# surface — this generator deliberately does not read the colour theme.
STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def extract_dark_logo(src_path: str, scale: int = 4) -> Image.Image:
    """
    Color-unmix IMG_2728.jpeg (white + yellow logo on #0F172A navy)
    into a clean, zero-halo RGBA image cropped tightly around the logo.
    """
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    im_up = im.resize((w * scale, h * scale), Image.Resampling.LANCZOS)
    arr = np.asarray(im_up, dtype=np.float32)

    bg = np.array([15.0, 23.0, 42.0], dtype=np.float32)
    white = np.array([255.0, 255.0, 255.0], dtype=np.float32)
    yellow = np.array([252.0, 218.0, 0.0], dtype=np.float32)

    # Distance from background
    diff = arr - bg
    # Red & Green rise strongly for BOTH white and yellow; Blue rises only for white!
    rg_strength = np.maximum(diff[..., 0], diff[..., 1]) / (255.0 - 15.0)
    alpha = np.clip((rg_strength - 0.08) / 0.84, 0.0, 1.0)
    # Smooth step to eliminate JPEG ringing near 0 and 1
    alpha = alpha * alpha * (3.0 - 2.0 * alpha)

    # Determine yellow vs white ratio where alpha > 0
    # For white, B is high (~255); for yellow, B is low (~10-42) while R,G are high
    b_norm = np.clip((arr[..., 2] - bg[2]) / (255.0 - bg[2]), 0.0, 1.0)
    safe_alpha = np.maximum(alpha, 1e-4)
    whiteness = np.clip(b_norm / safe_alpha, 0.0, 1.0)
    whiteness = whiteness * whiteness * (3.0 - 2.0 * whiteness)

    rgb = whiteness[..., None] * white + (1.0 - whiteness[..., None]) * yellow
    rgba = np.zeros((arr.shape[0], arr.shape[1], 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)

    out = Image.fromarray(rgba, mode="RGBA")
    bbox = out.getbbox()
    if bbox:
        pad = 8 * scale
        bbox = (
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(out.width, bbox[2] + pad),
            min(out.height, bbox[3] + pad),
        )
        out = out.crop(bbox)
    return out


def extract_light_logo(dark_logo: Image.Image) -> Image.Image:
    """
    Create the light-background version (#0F172A navy + #FCDA00 yellow)
    directly from the clean alpha/color mask so both versions match pixel-for-pixel.
    """
    arr = np.asarray(dark_logo, dtype=np.float32)
    navy = np.array([15.0, 23.0, 42.0], dtype=np.float32)
    yellow = np.array([245.0, 204.0, 0.0], dtype=np.float32)
    # Wherever blue channel is high in dark_logo, it was white -> turn into navy
    whiteness = np.clip(arr[..., 2] / 255.0, 0.0, 1.0)
    rgb = whiteness[..., None] * navy + (1.0 - whiteness[..., None]) * yellow
    out = np.zeros_like(arr, dtype=np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[..., 3] = arr[..., 3].astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def make_founder_avatar(dark_logo: Image.Image, profile_path: str, out_path: str):
    """
    1080x1080 TikTok Avatar Option 1: Founder x Agency (Muhammad Aslaan | Adhere).
    Designed with a 2x supersampled canvas (2160x2160 -> 1080x1080) for razor-sharp edges.
    """
    S = 2160
    # Match exact dark backdrop of profile.webp (18, 18, 18) so edges never show a seam
    canvas = Image.new("RGBA", (S, S), (18, 18, 18, 255))

    prof = Image.open(profile_path).convert("RGBA")
    prof_size = S
    prof = prof.resize((prof_size, prof_size), Image.Resampling.LANCZOS)
    canvas.alpha_composite(prof, (0, -int(S * 0.03)))

    # Subtle golden ambient rim glow at top
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((int(S * 0.18), int(S * 0.02), int(S * 0.82), int(S * 0.34)), fill=(252, 218, 0, 26))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=150))
    canvas = Image.alpha_composite(canvas, glow)

    # Smooth bottom gradient vignette inside circle for crisp ADHERE lockup legibility
    vignette = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    v_arr = np.zeros((S, S, 4), dtype=np.uint8)
    y_coords = np.linspace(0.0, 1.0, S)[:, None]
    v_alpha = np.clip((y_coords - 0.62) / 0.26, 0.0, 1.0)
    v_alpha = (v_alpha * v_alpha * 242.0).astype(np.uint8)
    v_arr[..., 0] = 15
    v_arr[..., 1] = 20
    v_arr[..., 2] = 32
    v_arr[..., 3] = np.broadcast_to(v_alpha, (S, S))
    vignette = Image.fromarray(v_arr, mode="RGBA")
    canvas = Image.alpha_composite(canvas, vignette)

    # Outer circular Adhere Yellow ring (safe inside TikTok's circular avatar mask)
    draw = ImageDraw.Draw(canvas)
    margin = int(S * 0.035)
    ring_box = (margin, margin, S - margin, S - margin)
    # Subtle dark inner track
    draw.arc(ring_box, start=0, end=360, fill=(44, 46, 54, 255), width=26)
    # Primary yellow arc wrapping 300 degrees
    draw.arc(ring_box, start=125, end=415, fill=(252, 218, 0, 255), width=28)
    # Accent geometric yellow arc at bottom-right
    draw.arc(ring_box, start=65, end=112, fill=(252, 218, 0, 255), width=28)

    # Pill badge at bottom center inside circular safe area
    pill_w, pill_h = int(S * 0.48), int(S * 0.165)
    pill_x = (S - pill_w) // 2
    pill_y = int(S * 0.745)
    draw.rounded_rectangle(
        (pill_x, pill_y, pill_x + pill_w, pill_y + pill_h),
        radius=pill_h // 2,
        fill=(15, 23, 42, 245),
        outline=(252, 218, 0, 230),
        width=6,
    )

    # Place Adhere logo inside pill
    target_h = int(pill_h * 0.72)
    target_w = int(dark_logo.width * (target_h / dark_logo.height))
    logo_resized = dark_logo.resize((target_w, target_h), Image.Resampling.LANCZOS)
    lx = pill_x + (pill_w - target_w) // 2
    ly = pill_y + (pill_h - target_h) // 2 - 4
    canvas.alpha_composite(logo_resized, (lx, ly))

    final = canvas.resize((1080, 1080), Image.Resampling.LANCZOS).convert("RGB")
    final.save(out_path, "PNG", optimize=True)


def make_brand_avatar(dark_logo: Image.Image, out_path: str):
    """
    1080x1080 TikTok Avatar Option 2: Pure Adhere Brand Mark with Bauhaus geometric backdrop.
    """
    S = 2160
    canvas = Image.new("RGBA", (S, S), (15, 23, 42, 255))
    draw = ImageDraw.Draw(canvas)

    # Subtle Bauhaus geometric pattern inside dark navy
    draw.pieslice((int(S * 0.48), int(S * 0.08), int(S * 1.08), int(S * 0.68)), start=270, end=90, fill=(24, 34, 58, 255))
    draw.pieslice((int(S * -0.08), int(S * 0.36), int(S * 0.52), int(S * 0.96)), start=90, end=270, fill=(21, 30, 52, 255))

    # Circular frame
    margin = int(S * 0.04)
    ring_box = (margin, margin, S - margin, S - margin)
    draw.arc(ring_box, start=0, end=360, fill=(35, 46, 72, 255), width=20)
    draw.arc(ring_box, start=200, end=340, fill=(252, 218, 0, 255), width=24)
    draw.arc(ring_box, start=20, end=160, fill=(252, 218, 0, 255), width=24)

    # Center Adhere logo sized safely inside circular mask (max width ~64% of S)
    target_w = int(S * 0.64)
    target_h = int(dark_logo.height * (target_w / dark_logo.width))
    logo_resized = dark_logo.resize((target_w, target_h), Image.Resampling.LANCZOS)
    lx = (S - target_w) // 2 + int(S * 0.015)
    ly = (S - target_h) // 2 - int(S * 0.02)
    canvas.alpha_composite(logo_resized, (lx, ly))

    final = canvas.resize((1080, 1080), Image.Resampling.LANCZOS).convert("RGB")
    final.save(out_path, "PNG", optimize=True)


if __name__ == "__main__":
    if not os.path.isfile(SRC_JPEG):
        print(f"No logo scan at {os.path.relpath(SRC_JPEG, STUDIO)} — keeping committed brand assets.")
        raise SystemExit(0)

    dark_logo = extract_dark_logo(SRC_JPEG, scale=4)
    light_logo = extract_light_logo(dark_logo)

    dark_path = os.path.join(OUT_DIR, "adhere-logo-transparent-darkbg.png")
    light_path = os.path.join(OUT_DIR, "adhere-logo-transparent-lightbg.png")
    dark_logo.save(dark_path, "PNG", optimize=True)
    light_logo.save(light_path, "PNG", optimize=True)
    print("Saved transparent logos:", dark_logo.size)

    make_founder_avatar(
        dark_logo,
        os.path.join(ROOT, "assets", "profile", "profile.webp"),
        os.path.join(OUT_DIR, "tiktok-avatar-founder-x-adhere.png"),
    )
    make_brand_avatar(
        dark_logo,
        os.path.join(OUT_DIR, "tiktok-avatar-adhere-mark.png"),
    )
    print("Saved TikTok avatars!")
