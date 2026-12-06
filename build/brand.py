"""Copy the TiKodo logo files the game uses from the TiKodo platform.

    python build/brand.py [path to tikodo_platform/packages/app/public]

The platform builds its logos as plain SVG (brand/build-logo.mjs, no fonts inside), so the game
uses the same files:
  img/brand/tikodo-logo.svg   robot and lettering, ink colour, for light backgrounds
  img/brand/tikodo-robot.svg  the robot alone
The build lists them and caches them for offline play.
"""
import glob
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "tikodo_platform", "packages", "app", "public")
OUT = os.path.join(ROOT, "img", "brand")
os.makedirs(OUT, exist_ok=True)

FILES = {"tikodo-logo-ink.svg": "tikodo-logo.svg", "tiko.svg": "tikodo-robot.svg"}
for name in FILES:
    path = os.path.join(SRC, name)
    if not os.path.exists(path):
        sys.exit("missing %s (pass the platform's packages/app/public folder)" % path)
    svg = open(path, encoding="utf-8").read()
    assert "<text" not in svg and "font-family" not in svg, name + " uses a font; outline it first"

# Older builds used cropped raster logos; drop them so the build doesn't cache both.
for old in glob.glob(os.path.join(OUT, "*.webp")):
    os.remove(old)
for name, out in FILES.items():
    shutil.copyfile(os.path.join(SRC, name), os.path.join(OUT, out))
    print("wrote", os.path.join("img", "brand", out))
