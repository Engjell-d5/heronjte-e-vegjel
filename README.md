# Heronjtë e Vegjël

An Albanian dice-adventure game for small children (3–5). A parent narrates like a D&D game master; the kids pick heroes, decide what their hero does, roll the die and choose the path. Ten adventures, each a little different every time.

How the kids shape the story:
- **Encounters:** "what does your hero do?" Each approach shows how hard it is (🎲 2+, 3+, 4+). A low roll is a funny "Oops!", then the other child helps and it works.
- **Together (2 players):** both kids roll and keep the better die (🎲🎲 4+).
- **Hero powers:** every hero's power works on 2+; once per adventure, twice from level 3, three times from level 5.
- **The bag:** every adventure starts with a 🧪 magic drink (+2 to a roll) and a 🍀 lucky clover (roll twice, keep the better). Successes can turn up more as loot, a 6 finds a 💎, and things collected early (fruit, carrots, shells, fish, honey, a bone…) unlock a sure-fire option later.
- **Levels:** each child's hero goes up a level after every finished adventure (saved on the device).

**Play:** https://engjell-d5.github.io/heronjte-e-vegjel/

## 3D characters and AR

Pufi the dragon, Tigri and Roboti exist as low-poly 3D models (`models/*.glb`). Tap **🧊 Personazhet 3D** on the adventures screen, **🧊 Shiko në 3D** on the tiger's or robot's hero card, or the button in Pufi's adventure. Kids spin the character with a finger; on a tablet or phone, **📷 Vendose në tavolinë** uses the camera to stand it on your real table (Android: Chrome with ARCore; iPad/iPhone: Safari Quick Look). The viewer is Google's [model-viewer](https://modelviewer.dev/), loaded only when the 3D view opens and cached for offline play.

The models are built with the lowpoly-forge toolkit from the scripts in `build/3d/`:

```
<lowpoly-forge>/.venv/Scripts/python.exe build/3d/forge_build.py pufi --export
python build/build_pwa.py build/game.html .
```

Without `--export` it only renders preview PNGs next to the script, so you can check the look first.

## Install on a tablet (works offline afterwards)

1. Open the link once with internet and wait for the green badge "✓ Loja punon edhe pa internet në këtë pajisje".
2. **iPad:** Safari → Share → *Add to Home Screen*. **Android:** Chrome → ⋮ → *Install app*.
3. Open it from the home-screen icon. It runs without internet and updates itself the next time it is online.

## Updating

Edit `build/game.html`, then rebuild the site files at the repo root:

```
python build/build_pwa.py build/game.html .
```

Commit and push; the service worker version changes with the page, so tablets pick up the new version on their next online visit.
