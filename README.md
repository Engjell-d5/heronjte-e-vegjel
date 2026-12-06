# Heronjtë e Vegjël

An Albanian dice-adventure game for small children (3–5). A parent narrates like a D&D game master; the kids pick heroes, decide what their hero does, roll the die and choose the path. Seven adventures, each a little different every time.

How the kids shape the story:
- **Encounters:** "what does your hero do?" Each option shows how hard it is (🎲 3+, 4+). A low roll is a funny "Oops!", then the other child helps and it works.
- **Hero powers:** every hero's power works on 2+, once per adventure.
- **The bag:** things collected early (fruit, carrots, shells, a cookie, a bone…) unlock a sure-fire option later.
- **Levels:** each child's hero goes up a level after every finished adventure (saved on the device).

**Play:** https://engjell-d5.github.io/heronjte-e-vegjel/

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
