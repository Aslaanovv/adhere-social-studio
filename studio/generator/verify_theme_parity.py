#!/usr/bin/env python3
"""
Theme parity check — the safety net for the palette refactor.

Regenerates the committed asset matrix with a chosen theme into a scratch
directory and compares it against what is committed in launch/, tiktok/ and
brand-assets/.

    python generator/verify_theme_parity.py                 # expect v2_yellow to match exactly
    python generator/verify_theme_parity.py --theme v3_emerald   # expect differences

Comparison rules
----------------
PNG  pixel equality (encoder versions differ across hosts, pixels must not)
PDF  equality after neutralising the embedded CreationDate/ModDate
MP4  byte equality (same ffmpeg build on the same host)

Exit code 0 = parity as expected, 1 = mismatch.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)

GENERATORS = [
    "generate_launch_graphics.py",
    "generate_adhere_promo_videos.py",
    "generate_yuchiie_carousel.py",
    "generate_yuchiie_video.py",
]
TREES = ("launch", "tiktok", "brand-assets")


def walk(root, exts):
    out = []
    for d in TREES:
        base = os.path.join(root, d)
        for dirpath, _, files in os.walk(base):
            for f in files:
                if f.lower().endswith(exts):
                    out.append(os.path.relpath(os.path.join(dirpath, f), root))
    return sorted(out)


def png_equal(a, b):
    ia = np.asarray(Image.open(a).convert("RGB"), dtype=np.int16)
    ib = np.asarray(Image.open(b).convert("RGB"), dtype=np.int16)
    return ia.shape == ib.shape and int(np.abs(ia - ib).max()) == 0


def pdf_equal(a, b):
    """
    Compare the embedded content streams and page count.

    Pillow's PDF writer reserves object numbers differently across versions
    (and stamps CreationDate), so the container bytes are not stable. The
    stream payloads — the rendered slide JPEGs — are.
    """
    import hashlib

    def streams(p):
        data = open(p, "rb").read()
        payloads = re.findall(rb"stream\r?\n(.*?)endstream", data, re.S)
        pages = len(re.findall(rb"/Type\s*/Page\b(?!s)", data))
        return pages, [hashlib.sha256(s).hexdigest() for s in payloads]

    return streams(a) == streams(b)


def mp4_equal(a, b):
    return open(a, "rb").read() == open(b, "rb").read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", default="v2_yellow")
    ap.add_argument("--keep", action="store_true", help="keep the scratch render dir")
    args = ap.parse_args()

    scratch = tempfile.mkdtemp(prefix="adhere-parity-")
    work = os.path.join(scratch, "studio")
    shutil.copytree(STUDIO, work, ignore=shutil.ignore_patterns("__pycache__", "node_modules", "build"))

    env = dict(os.environ, ADHERE_THEME=args.theme)
    env.pop("ADHERE_OUT_DIR", None)
    for gen in GENERATORS:
        print(f"  rendering {gen} [{args.theme}] ...", flush=True)
        res = subprocess.run([sys.executable, os.path.join("generator", gen)],
                             cwd=work, env=env, capture_output=True, text=True)
        if res.returncode != 0:
            print(res.stdout[-2000:])
            print(res.stderr[-2000:])
            raise SystemExit(f"{gen} failed with {res.returncode}")

    checks = [(".png", png_equal, "pixels"), (".pdf", pdf_equal, "content"), (".mp4", mp4_equal, "bytes")]
    failures = 0
    for ext, fn, label in checks:
        rels = walk(os.path.join(STUDIO), (ext,))
        same = 0
        for rel in rels:
            if fn(os.path.join(STUDIO, rel), os.path.join(work, rel)):
                same += 1
            else:
                print(f"    DIFF {rel}")
        failures += len(rels) - same
        print(f"  {ext:5s} identical {same}/{len(rels)} ({label})")

    if args.keep:
        print(f"  scratch kept at {work}")
    else:
        shutil.rmtree(scratch, ignore_errors=True)

    if args.theme == "v2_yellow":
        if failures:
            print(f"PARITY FAILED ({failures} files differ)")
            print("  NOTE: render with ADHERE_THEME=v2_yellow explicitly; a bare run")
            print("        now uses the v3_emerald default.")
            return 1
        print("PARITY OK — v2_yellow reproduces the committed assets")
        return 0
    if failures == 0:
        print(f"{args.theme}: renders are identical to the committed assets")
    else:
        print(f"{args.theme}: {failures} file(s) differ from the committed v2 assets (expected for a new theme)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
