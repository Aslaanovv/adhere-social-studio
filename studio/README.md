# ADHERE Social Studio

Static brand launch suite + Python asset generators for **ADHERE**, a design & engineering studio.
Produces every asset needed to run the brand across LinkedIn, Instagram, Facebook and TikTok:
page covers, carousels, LinkedIn PDFs, 60fps promo films, and client showcase packs.

This repository is **fully self-contained**. It does not read from, clone, or depend on any other repo.

---

## What's inside

```
studio/
├── generator/                 Python renderers (Pillow + numpy + ffmpeg)
│   ├── extract_brand_assets.py          logos → transparent RGBA + TikTok avatars
│   ├── generate_launch_graphics.py      covers, Post 01, Post 02, LinkedIn PDFs
│   ├── generate_adhere_promo_videos.py  brand promo 9:16 + 4:5 (60fps)
│   ├── generate_yuchiie_carousel.py     7-slide TikTok photo-mode carousel
│   └── generate_yuchiie_video.py        16s TikTok motion showcase reel
├── preview/
│   ├── index.html             browser viewer for every generated asset
│   └── serve.py               local preview server (port 8080)
├── assets/
│   ├── fonts/                 Jakarta, Space Grotesk, JetBrains Mono (.ttf)
│   ├── profile/               founder headshot
│   └── projects/              project screenshots used inside the renders
├── brand-assets/              logos + TikTok avatars (committed output)
├── launch/                    covers, Post 01 / Post 02 carousels, promo videos
└── tiktok/showcase-01-yuchiie/
```

---

## Requirements

- **Python 3.10+** with `pillow`, `numpy`, `imageio-ffmpeg`
- **Node 18+** (only for the optional font refresh)

```bash
pip install pillow numpy imageio-ffmpeg
```

`imageio-ffmpeg` ships its own ffmpeg binary — no system ffmpeg install needed.

---

## Run it

```bash
# 1. regenerate every asset from source
npm run build

# 2. browse the result in a browser
npm run preview        # http://localhost:8080
```

Or run a single step:

```bash
npm run brand      # logos + avatars
npm run launch     # covers, carousels, PDFs
npm run promo      # promo films
npm run carousel   # TikTok carousel
npm run showcase-video
```

All paths are resolved relative to the repository root, so it builds from any location.

### Themes

Assets render in **Neo-Emerald** — deep green + warm gold on near-black — which is
`DEFAULT_THEME` in `generator/palette.py`.

```bash
ADHERE_THEME=v2_yellow npm run build            # the original yellow Bauhaus look
ADHERE_OUT_DIR=build/v3-preview npm run build   # render without touching committed assets
npm run verify                                  # prove v2_yellow still reproduces the committed set
```

Two rules keep this maintainable:

- **Colour lives only in `generator/palette.py`.** Edit tokens there; never inline an RGB literal.
- **Art primitives live in `generator/art.py`** (grain, vignette, logo retint, CTA, eyebrows,
  rules, background plates). They read the active theme, so both looks share one code path.

`npm run verify` regenerates the whole matrix into a scratch directory and compares it to what is
committed. It reports PNGs by **pixel**, PDFs by **embedded content stream**, and MP4s by
**decoded frames + audio** — container bytes vary between Pillow and ffmpeg builds, so they are
not a valid gate.

---

## Output

| Asset | Where |
|---|---|
| LinkedIn / Facebook / IG covers | `launch/page-covers/` |
| Launch Post 01 & 02 (4:5 + 9:16 + PDF) | `launch/post-01-*/`, `launch/post-02-*/` |
| Brand promo films | `launch/post-03-promo-videos/` |
| Yuchiie TikTok carousel + reel | `tiktok/showcase-01-yuchiie/` |
| Logos & avatars | `brand-assets/` |

---

## Deploying the viewer

The preview server is a plain static file server. To publish it:

```bash
# Vercel — static output, no build step
# (the repo's vercel.json already sets outputDirectory=studio, a no-op install, and the
# / and /download/* rewrites — no build step runs)
npx vercel --prod
```

Point the output directory at `preview/` and set the framework preset to **Other**.

---

## Notes

- Fonts are pre-converted to `.ttf` and committed, so rendering never depends on `node_modules`.
- `.mp4` files are generated, not sourced — re-running the build reproduces the same frames and audio.
- Absolute paths were removed from every generator; nothing depends on where the repo is cloned.
