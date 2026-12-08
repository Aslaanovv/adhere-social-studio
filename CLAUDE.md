# ADHERE Social Studio

Self-contained Python suite that generates + previews all social media assets
for the ADHERE brand (LinkedIn, Instagram, Facebook, TikTok). Lives in `studio/`.

## Run

```bash
cd studio
npm run preview     # browse all assets + download zips at http://localhost:8080
npm run build       # regenerate ALL assets from the generators
```

Single steps: `npm run brand` | `npm run launch` | `npm run promo` | `npm run carousel` | `npm run showcase-video`

Python deps (once): `pip install pillow numpy imageio-ffmpeg`
No system ffmpeg needed (imageio-ffmpeg ships its own binary).

## Layout

- `studio/generator/` — the 5 Python renderers. **Edit these, not the outputs.**
- `studio/launch/` — committed outputs: covers, Post 01/02 carousels (4:5 + 9:16), LinkedIn PDFs, promo films
- `studio/tiktok/` — showcase packs (Yuchiie done, more pending)
- `studio/assets/projects/` + `studio/source-assets/` — project screenshots ready for future packs (top-beauty, la-camille, ehtwaa, malmoum, rabtek, zero-guilt)
- `studio/preview/serve.py` — the viewer; its download buttons serve two committed zips (kept un-gitignored in `studio/.gitignore`)

## Conventions

- After changing a generator, re-run it and commit the regenerated outputs together with the code change.
- All paths in generators must stay relative (no absolute paths — verified on import).
- Fonts are committed `.ttf` files under `studio/assets/fonts/` — rendering never needs node_modules.
- Windows machine: use `python`, not `python3`.
- Portfolio repo (Aslaanovv/portfolio) is completely separate — never mix these repos.
