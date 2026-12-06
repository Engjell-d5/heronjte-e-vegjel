# TiKodo Aventurat

An Albanian dice-adventure board game for small children (3–5), made by [TiKodo](https://tikodo.al) and sold as a boxed game that the web app supports. A parent narrates like the game master of a role-playing game; the kids pick heroes, decide what their hero does, roll the die and choose the path. Thirteen adventures, each a little different every time.

Two ways to play, as tabs on the hero and adventure screens:
- **🐾 Heronjtë e vegjël:** animal heroes, a robot, a superhero and a prince, with ten storybook adventures.
- **⚔️ Heronjtë e legjendave:** kid versions of the classic fantasy classes (knight, wizard, elf ranger, ninja rogue, bard, dwarf) and three missions (**⚔️ Misionet e legjendave**) that start in a tavern: kobolds who took the festival pies (with a mimic chest), a wizard's tower (stone golem, door riddle, runaway spellbook) and a dragon's mountain (griffon, jelly cube, a dragon afraid of the dark). The giant's castle appears in both tabs.

How the kids shape the story:
- **Encounters:** "what does your hero do?" Each approach shows how hard it is (🎲 2+, 3+, 4+) and what kind of check it is (💪 strength, 🧠 wits, ❤️ heart). A low roll is a funny "Oops!", then the other child helps and it works.
- **Plain dice rolls:** every number gets the heroes through (and counts the apples, steps or crystals), but 1–2 brings a funny "Oops!" on the way and 5–6 a surprise for the bag, a 🍀 or a 🧪. The roll screen shows this before the die is thrown. As in a role-playing game, the choices decide the road and the die decides how well it goes.
- **Together (2 players):** both kids roll and keep the better die (🎲🎲 4+).
- **Hero powers:** every hero's power works on 2+; once per adventure, twice from level 3, three times from level 5.
- **The bag:** every adventure starts with a 🧪 magic drink (+2 to a roll) and a 🍀 lucky clover (roll twice, keep the better). Successes can turn up more as loot, a 6 finds a 💎, and things collected early (fruit, carrots, shells, fish, honey, a bone…) unlock a sure-fire option later.
- **Levels:** each child's hero goes up a level after every finished adventure (saved on the device).

**Play:** https://engjell-d5.github.io/heronjte-e-vegjel/

## Printing for the table

**🖨️ Karta për printim** on the adventures screen prints everything for playing at the table, on A4. Each page has a **Printo** tick, so you print only what you need. The cards are trading cards (63 × 88 mm, nine per page) with a frame coloured by the hero's strength:
- **Hero cards:** with the hero's picture, or blank for the child to draw their own (a switch at the top; a drawing made in the game always wins).
- **Adventure characters:** Pufi, Toli the innkeeper, the kobold, the mimic, the golem, the griffon, the jelly cube and Zjarrmi the dragon.
- **Magic items and bag items:** to hand out during play.
- **Card backs:** the "TiKodo Aventurat" back. Print that page on the other side of each card sheet; the grid is centred, so it lines up either way.
- **Boards:** the 🐾 world map and the ⚔️ missions map, each over a whole page. At every step of the adventure the heroes move one stone forward.
- **Stand-up figures:** every hero and adventure character as a fold-over paper figure (3 × 4 cm) to move on the board.
- **Rules:** a one-page guide for the narrator.
- **Adventure scripts:** for playing without a screen. Pick one or more adventures under **📜 Skenarët** and each prints as a script (about two pages): every scene to read aloud, the narrator tips, when to move a stone on the board, each choice and how high the die must roll, what 1–2 and 5–6 bring, the bag items, and where each road leads. The scripts are made from the adventures in the game, so the paper and the screen always tell the same story. **Printo vetëm skenarët** leaves only the scripts ticked.

## TiKodo branding

The game is part of TiKodo ("Teknologjia për Fëmijë", tikodo.al) and keeps its own storybook look, with TiKodo's marks on top: the logo on the cover and on the card backs, the robot and the name "TiKodo Aventurat" at the top of every printed page, and a "Një lojë nga TiKodo" line on the cover. The logo files are the TiKodo platform's own SVG logos; to copy them again after a brand change:

```
python build/brand.py ../tikodo_platform/packages/app/public
```

That writes `img/brand/tikodo-logo.svg` and `img/brand/tikodo-robot.svg`; the build caches them for offline play. The game does not use the "D&D" name: the knight/wizard set is **⚔️ Heronjtë e legjendave** and its adventures are **⚔️ Misionet e legjendave**.

## Character pictures

The heroes and adventure characters were drawn with Gemini in one shared style (white background, thick navy outline). The originals live in `art/`, named after the character (`Luani.jpg`, `Kalorësi.jpg`, `Kubi i peltes.jpg`, …; `Mbrapa.jpg` is the card back, `Harta.jpg` and `Harta DnD.jpg` are the boards). They stay out of git because they are large; the folder sits in OneDrive. To add or replace a picture, drop it into `art/` and run:

```
python build/art.py
python build/build_pwa.py build/game.html .
```

`art.py` makes the white around each character see-through, trims it and writes small WebP files to `img/heroes/` (the card back and boards go to `img/`); those are committed and cached for offline play. The game shows a character's picture on the cards, the hero picker and in the scenes, and falls back to its emoji when there is no picture.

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

## The copy on TiKodo (app.tikodo.al/aventurat/)

The boxed game comes with a one-time code. On TiKodo the game opens only for an account that has typed that code at `app.tikodo.al/aktivizo?loja=aventurat` (PRO accounts and admins get in too). Anyone else is sent to that page; a device that opened it once keeps working offline.

That copy is built from the same `build/game.html` into the platform repo, with the account check added:

```
python build/build_platform.py ../tikodo_platform/packages/app/public/aventurat
```

Then commit the `packages/app/public/aventurat/` folder in `tikodo_platform`; it goes live with the platform's next deploy. The account check asks the platform API (`GET /user/product-access/tikodo-aventurat`), so the product with slug `tikodo-aventurat` must exist there, linked to a PRO chapter, with codes made in the admin's Products page.
