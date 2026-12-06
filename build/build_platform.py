"""Build the copy of TiKodo Aventurat that the TiKodo platform serves at app.tikodo.al/aventurat/.

    python build/build_platform.py [path to tikodo_platform/packages/app/public/aventurat]

It is the same offline game as the GitHub Pages copy, plus the account check: the page opens only
for a TiKodo account that redeemed the code from the box (or is PRO or an admin). Anyone else is
sent to app.tikodo.al/aktivizo?loja=aventurat. The platform's Vite build copies the folder into
the app as it is, and nginx serves it without the app's single-page fallback.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    ROOT, "..", "tikodo_platform", "packages", "app", "public", "aventurat"))
PRODUCT = "tikodo-aventurat"  # Product.slug on the platform; the box codes belong to it

if os.path.basename(DEST) != "aventurat" or os.path.basename(os.path.dirname(DEST)) != "public":
    sys.exit("expected .../packages/app/public/aventurat, got " + DEST)

# Start clean so pictures or models removed from the game don't linger on the platform.
if os.path.isdir(DEST):
    shutil.rmtree(DEST)
os.makedirs(DEST)
for folder in ("img", "models"):
    if os.path.isdir(os.path.join(ROOT, folder)):
        shutil.copytree(os.path.join(ROOT, folder), os.path.join(DEST, folder))

subprocess.run([sys.executable, os.path.join(HERE, "build_pwa.py"), os.path.join(HERE, "game.html"), DEST,
                "--gate=" + PRODUCT], check=True)
