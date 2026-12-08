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
npx vercel --prod
```

Point the output directory at `preview/` and set the framework preset to **Other**.

---

## Notes

- Fonts are pre-converted to `.ttf` and committed, so rendering never depends on `node_modules`.
- `.mp4` files are generated, not sourced — re-running the build reproduces them byte-for-byte in shape.
- Absolute paths were removed from every generator; nothing depends on where the repo is cloned.
