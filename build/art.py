"""Turn the hero pictures in art/ into small see-through card pictures in img/heroes/.

Usage: python build/art.py [repo folder]

Put one picture per hero in <repo>/art/, named after the hero: either the hero's name
(Luani.jpg, Kalorësi.png, ...) or its id (luan.jpg, kalo.png, ...). The adventure characters
work the same way (Pufi.jpg, Toli.jpg, "Kubi i peltes.jpg", ...). Mbrapa.jpg is the back of
the cards and Harta.jpg / "Harta DnD.jpg" are the boards (maps) for the two sets of adventures:
those are only resized, to img/card-back.webp and img/board-kids.webp / img/board-dnd.webp. The pictures should
show the character alone on a plain white background, with a dark outline, like the
Gemini prompts. The white around the character is made see-through, the picture is
trimmed to the character and saved as img/heroes/<id>.webp. Then run build_pwa.py.
"""
import glob
import io
import os
import re
import sys
import unicodedata

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
SRC_DIR, OUT_DIR = os.path.join(ROOT, "art"), os.path.join(ROOT, "img", "heroes")
BACK_NAMES, BACK_OUT = ("mbrapa", "back"), os.path.join(ROOT, "img", "card-back.webp")
BOARDS = {"harta": "kids", "harta dnd": "dnd", "harta d&d": "dnd"}
MAX_SIDE, MARGIN = 720, 0.03


def plain(s):
    """Lower case, no accents: 'Kalorësi' -> 'kaloresi'."""
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def heroes():
    """The hero and adventure-character ids and names, read from the game itself so the two never drift apart."""
    src = io.open(os.path.join(ROOT, "build", "game.html"), encoding="utf-8").read()
    found = re.findall(r"\{ id: '(\w+)', e: '[^']*', name: '([^']+)'", src)
    assert len(found) >= 12, "could not read the heroes from game.html"
    return found


def cut_out(im):
    """Make the white background see-through: flood-fill from the edges, so white inside
    the outline (eyes, teeth, stars) stays. Then trim to the character."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    key = (255, 0, 255)
    filled = rgb.copy()
    seeds = [(x, y) for x in range(0, w, max(1, w // 24)) for y in (0, h - 1)] + \
            [(x, y) for y in range(0, h, max(1, h // 24)) for x in (0, w - 1)]
    for x, y in seeds:
        r, g, b = filled.getpixel((x, y))
        if min(r, g, b) > 225:
            ImageDraw.floodfill(filled, (x, y), key, thresh=40)
    # background = pixels that became the key colour
    diff = ImageChops.difference(filled, Image.new("RGB", (w, h), key)).convert("L")
    bg = diff.point(lambda v: 255 if v < 8 else 0)
    # eat the pale fringe left between the white and the outline
    light = rgb.convert("L").point(lambda v: 255 if v > 205 else 0)
    for _ in range(2):
        bg = ImageChops.lighter(bg, ImageChops.multiply(bg.filter(ImageFilter.MaxFilter(3)), light))
    alpha = ImageChops.invert(bg).filter(ImageFilter.GaussianBlur(0.8))
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    box = alpha.point(lambda v: 255 if v > 24 else 0).getbbox()
    if not box:
        return out
    m = int(max(box[2] - box[0], box[3] - box[1]) * MARGIN)
    box = (max(0, box[0] - m), max(0, box[1] - m), min(w, box[2] + m), min(h, box[3] + m))
    return out.crop(box)


def main():
    by_key = {}
    for hid, name in heroes():
        by_key[hid] = hid
        by_key[plain(name)] = hid
    os.makedirs(OUT_DIR, exist_ok=True)
    done, unknown = [], []
    for f in sorted(glob.glob(os.path.join(SRC_DIR, "*"))):
        stem, ext = os.path.splitext(os.path.basename(f))
        if ext.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        if plain(stem) in BACK_NAMES:
            back = Image.open(f).convert("RGB")
            back.thumbnail((800, 1120), Image.LANCZOS)  # 63 x 88 mm at about 320 dpi
            back.save(BACK_OUT, "WEBP", quality=88, method=6)
            done.append(f"card back ({back.size[0]}x{back.size[1]}, {os.path.getsize(BACK_OUT) // 1024} KB)")
            continue
        if plain(stem) in BOARDS:
            board = Image.open(f).convert("RGB")
            board.thumbnail((2400, 2400), Image.LANCZOS)  # a full A4 page at about 220 dpi
            dest = os.path.join(ROOT, "img", "board-%s.webp" % BOARDS[plain(stem)])
            board.save(dest, "WEBP", quality=84, method=6)
            done.append(f"board {BOARDS[plain(stem)]} ({board.size[0]}x{board.size[1]}, {os.path.getsize(dest) // 1024} KB)")
            continue
        hid = by_key.get(plain(stem))
        if not hid:
            unknown.append(os.path.basename(f))
            continue
        pic = cut_out(Image.open(f))
        pic.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        dest = os.path.join(OUT_DIR, hid + ".webp")
        pic.save(dest, "WEBP", quality=86, method=6)
        done.append(f"{hid} ({pic.size[0]}x{pic.size[1]}, {os.path.getsize(dest) // 1024} KB)")
    print("made:", ", ".join(done) or "nothing")
    if unknown:
        print("not a hero name, skipped:", ", ".join(unknown))
    missing = [name for hid, name in heroes() if not os.path.exists(os.path.join(OUT_DIR, hid + ".webp"))]
    if missing:
        print("still without a picture:", ", ".join(missing))


if __name__ == "__main__":
    main()
