#!/usr/bin/env python3
"""
ADHERE — single source of truth for colour themes.

Every generator imports its colours from here. Nothing else should hard-code
an RGB literal that belongs to the brand surface, accent, or type ramp.

Themes
------
v2_yellow   The original yellow "Bauhaus" look (#FCDA00 on #12141B).
            Kept byte-for-byte identical to the values that were previously
            duplicated inside all four generators — it is the regression net.
v3_emerald  "Neo-Emerald": deep green + warm gold on near-black. Editorial,
            quieter, expensive. Gold is an accent (hairlines, numbers, small
            caps, arrows) — never a flood fill.

Selection
---------
    ADHERE_THEME=v3_emerald python generator/generate_launch_graphics.py

Defaults to DEFAULT_THEME below, which is now v3_emerald (the approved look).
Pass ADHERE_THEME=v2_yellow to reproduce the original yellow assets.

Output routing
--------------
    ADHERE_OUT_DIR=build/v3-preview python generator/generate_launch_graphics.py

Writes every asset under studio/build/v3-preview/... instead of overwriting the
committed folders. Paths are always relative to the studio root (never absolute,
never cwd-dependent).

No absolute paths live in this file: everything resolves from __file__.
"""
import os

STUDIO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_THEME = "v3_emerald"
THEME_ENV = "ADHERE_THEME"
OUT_ENV = "ADHERE_OUT_DIR"


# ---------------------------------------------------------------------------
# Tokens — plain RGB triples. Generators ask for .rgb() or .rgba() as needed.
# ---------------------------------------------------------------------------
V2_YELLOW = {
    # surfaces
    "bg":            (18, 20, 27),
    "grid":          (26, 29, 39),
    "card":          (31, 34, 44),
    "card_alt":      (24, 27, 36),
    "border":        (52, 57, 72),
    "divider":       (70, 76, 94),
    "track":         (42, 46, 58),
    "highlight_bg":  (15, 20, 34),
    "ring_track":    (38, 46, 68),
    "img_fill":      (24, 24, 28),
    # quiet background geometry
    "blob_1":        (24, 28, 38),
    "blob_2":        (25, 29, 40),
    "blob_3":        (23, 27, 37),
    "blob_4":        (28, 32, 44),
    # accent ramp
    "accent":        (252, 218, 0),
    "accent_hi":     (252, 218, 0),
    "accent_muted_1": (44, 42, 26),
    "accent_muted_2": (33, 33, 25),
    "accent_deep_1": (115, 102, 18),
    "accent_deep_2": (72, 66, 22),
    "accent_deep_3": (108, 96, 18),
    "border_gold":   (128, 112, 24),
    "eyebrow_bg":    (38, 36, 22),
    "glow":          (252, 218, 0),
    # type
    "text":          (255, 255, 255),
    "text_muted":    (172, 180, 198),
    "ink":           (17, 19, 24),
    "footnote":      (132, 140, 160),
    "handle":        (138, 146, 166),
    # hardware / chrome
    "neutral_cap":   (64, 70, 88),
    "dot_1":         (90, 96, 115),
    "dot_2":         (65, 70, 86),
    "node_line":     (90, 100, 128),
    "phone_1":       (38, 41, 52),
    "phone_2":       (34, 37, 48),
    "phone_3":       (36, 40, 52),
    # status
    "danger_bg":     (54, 26, 30),
    "danger":        (244, 92, 92),
    # type accents — headline colour hits. v2 uses the accent directly;
    # v3 keeps big type bone and uses gold 200 so gold stays a rule, not a block.
    "type_accent":   (252, 218, 0),
    # CTA button
    "cta_fill":      (252, 218, 0),
    "cta_text":      (17, 19, 24),
    "cta_outline":   (252, 218, 0),
    "cta_border":    0,
    "cta_radius":    20,
    "cta_arrow":     (17, 19, 24),
    # capabilities
    "accent_flood":  True,   # accent may fill large shapes / solid CTA buttons
    "grain":         False,  # no film grain or vignette on v2
    "grain_strength": 0.0,
    "vignette":      0.0,
    "hairline_eyebrow": False,
}

V3_EMERALD = {
    # surfaces — deepest black-green up to raised borders
    "bg":            (5, 16, 12),      # #05100C
    "grid":          (12, 32, 24),     # whisper hairline
    "card":          (16, 50, 39),     # #103227 emerald 800
    "card_alt":      (10, 32, 24),     # #0A2018 emerald 900
    "border":        (23, 69, 58),     # #17453A emerald 700
    "divider":       (34, 89, 74),
    "track":         (18, 59, 48),
    "highlight_bg":  (7, 26, 19),
    "ring_track":    (23, 69, 58),
    "img_fill":      (10, 32, 24),
    # quiet background geometry — tone on tone, no gold floods
    "blob_1":        (12, 36, 28),
    "blob_2":        (14, 42, 33),
    "blob_3":        (10, 34, 26),
    "blob_4":        (14, 42, 32),
    # accent ramp — gold is a line and a numeral, not a panel
    "accent":        (217, 178, 106),  # #D9B26A gold 400
    "accent_hi":     (240, 220, 168),  # #F0DCA8 gold 200
    "accent_muted_1": (22, 56, 44),
    "accent_muted_2": (16, 44, 35),
    "accent_deep_1": (110, 92, 56),
    "accent_deep_2": (74, 64, 40),
    "accent_deep_3": (92, 78, 50),
    "border_gold":   (110, 92, 56),
    "eyebrow_bg":    (16, 38, 29),
    "glow":          (23, 69, 58),     # ambient light is emerald; gold never floods
    # type
    "text":          (237, 234, 226),  # #EDEAE2 bone
    "text_muted":    (143, 167, 156),  # #8FA79C muted
    "ink":           (5, 16, 12),      # type sitting on a gold cap
    "footnote":      (124, 148, 136),
    "handle":        (124, 148, 136),
    # hardware / chrome
    "neutral_cap":   (29, 82, 69),
    "dot_1":         (46, 139, 111),   # emerald 500
    "dot_2":         (23, 69, 58),
    "node_line":     (46, 139, 111),
    "phone_1":       (23, 69, 58),
    "phone_2":       (16, 50, 39),
    "phone_3":       (18, 59, 48),
    # status — desaturated clay so it never fights the emerald
    "danger_bg":     (42, 21, 18),
    "danger":        (199, 123, 107),
    # type accents — big type stays bone; the accent word is gold 200
    "type_accent":   (240, 220, 168),
    # CTA button — bone plate, ink type, hairline gold rim (gold never floods)
    "cta_fill":      (237, 234, 226),
    "cta_text":      (5, 16, 12),
    "cta_outline":   (217, 178, 106),
    "cta_border":    1,
    "cta_radius":    20,
    "cta_arrow":     (5, 16, 12),
    # capabilities
    "accent_flood":  False,  # solid gold buttons/panels are forbidden
    "grain":         True,   # subtle film grain + vignette
    "grain_strength": 3.2,
    "vignette":      0.40,
    "hairline_eyebrow": True,
}

THEMES = {
    "v2_yellow": V2_YELLOW,
    "v3_emerald": V3_EMERALD,
}


class Theme:
    """Attribute access with explicit rgb/rgba conversion."""

    def __init__(self, name: str, tokens: dict):
        self.name = name
        self._tokens = tokens

    # -- colour ----------------------------------------------------------
    def rgb(self, key: str) -> tuple:
        return tuple(self._tokens[key])

    def rgba(self, key: str, alpha: int = 255) -> tuple:
        r, g, b = self._tokens[key]
        return (r, g, b, alpha)

    def flag(self, key: str) -> bool:
        return bool(self._tokens[key])

    def get(self, key: str, default=None):
        return self._tokens.get(key, default)

    def keys(self):
        return tuple(self._tokens.keys())

    def scaled(self, key: str, alpha: int) -> tuple:
        """RGB token + explicit alpha, e.g. theme.scaled('glow', 18)."""
        r, g, b = self._tokens[key]
        return (r, g, b, alpha)

    def __repr__(self) -> str:
        return f"Theme({self.name!r})"


def get_theme(name: str | None = None) -> Theme:
    """Resolve the active theme: explicit arg > ADHERE_THEME env > default."""
    chosen = name or os.environ.get(THEME_ENV) or DEFAULT_THEME
    if chosen not in THEMES:
        raise SystemExit(
            f"Unknown theme {chosen!r}. Available: {', '.join(sorted(THEMES))}"
        )
    return Theme(chosen, THEMES[chosen])


def studio_root() -> str:
    return STUDIO_ROOT


def out_dir(*parts: str) -> str:
    """
    Resolve an output directory relative to the studio root.

    ADHERE_OUT_DIR prefixes everything (kept relative to studio/), which is how
    the V3 preview is built into build/v3-preview/ without touching committed
    assets. Absolute paths are rejected so the repo stays relocatable.
    """
    raw = os.environ.get(OUT_ENV, "").strip()
    if os.path.isabs(raw) or raw.startswith("~"):
        raise SystemExit(f"{OUT_ENV} must be a relative path inside studio/, got {raw!r}")
    prefix = raw.strip("/")
    base = os.path.join(STUDIO_ROOT, prefix) if prefix else STUDIO_ROOT
    path = os.path.join(base, *parts)
    os.makedirs(path, exist_ok=True)
    return path


def out_path(*parts: str) -> str:
    """Like out_dir() but for a file: creates the parent, returns the path."""
    path = out_dir(*parts[:-1])
    return os.path.join(path, parts[-1])


def asset(*parts: str) -> str:
    """Read-only asset path inside studio/ (fonts, brand-assets, projects...)."""
    return os.path.join(STUDIO_ROOT, *parts)
