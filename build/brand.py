"""Make the TiKodo logo files the game uses, from the logos of the TiKodo website.

    python build/brand.py [path to tikodo_platform/packages/website/public]

Writes img/brand/tikodo-logo.webp (robot and lettering, for light backgrounds) and
img/brand/tikodo-robot.webp (the robot alone). The build lists them and caches them for offline play.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "tikodo_platform", "packages", "website", "public")
OUT = os.path.join(ROOT, "img", "brand")
os.makedirs(OUT, exist_ok=True)

# The horizontal logo with dark lettering (TiKodo names it for white backgrounds).
logo = Image.open(os.path.join(SRC, "logo_h_white.png")).convert("RGBA")
alpha = logo.getchannel("A").point(lambda v: 255 if v > 40 else 0)
box = alpha.getbbox()

# The robot is the first block from the left; the lettering starts after the first empty column.
px = alpha.load()
cols = [any(px[x, y] for y in range(box[1], box[3])) for x in range(box[0], box[2])]
gap = cols.index(False)
robot_box = alpha.crop((box[0], box[1], box[0] + gap, box[3])).getbbox()
robot_box = (box[0] + robot_box[0], box[1] + robot_box[1], box[0] + robot_box[2], box[1] + robot_box[3])


def save(img, name, width):
    pad = int(img.height * 0.04)
    framed = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    framed.alpha_composite(img, (pad, pad))
    if framed.width > width:
        framed = framed.resize((width, round(framed.height * width / framed.width)), Image.LANCZOS)
    path = os.path.join(OUT, name)
    framed.save(path, "WEBP", quality=90, method=6)
    print("wrote", os.path.relpath(path, ROOT), framed.size)


save(logo.crop(box), "tikodo-logo.webp", 720)
save(logo.crop(robot_box), "tikodo-robot.webp", 256)
