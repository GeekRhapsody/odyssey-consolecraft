# ConsoleCraft

A theme for [Odyssey Launcher](https://github.com/GeekRhapsody/OdysseyLauncher): every system's console rebuilt from blocks in [Blockbench](https://www.blockbench.net), its faces painted in pixel art, each with a playful animation of its own while it's focused. A cartridge pops out of its slot in a spin and drops back in, a disc tray slides out and a disc flips up, a computer types away while a little ship loops round its screen.

## Installing

In Odyssey Launcher: **Settings**, then **Appearance**, then **Download themes**, then **ConsoleCraft**. Choose it under **Theme**.

By hand: put this folder in the launcher's `themes` folder as `consolecraft` (`%APPDATA%\OdysseyLauncher\themes\consolecraft\`, or `userdata\themes\consolecraft\` in a portable install).

## What's in it

- `theme.toml`: the look (a dusk-blue background, lights from the top left as the pixel art is shaded, night-blue menus with a lamp-yellow focus) and every system's card.
- `models/systems/<id>.glb`: 180 cards, one for every one of the launcher's 174 built-in systems (MSX and MSX1 share one), for Favourites, Recently played and All games, and for the regional variants a user can define (Super Famicom, Saturn (JP), Mega-CD (JP), Dreamcast (NA/JP)). Each is light: 84 to about 1,200 triangles (300 on most), one texture of 512² (a few of 1024²), 20 to 110 KB, and a `focused` clip of 3 to 6 seconds. With no idle clip, cards the user isn't looking at keep the launcher's own gentle bob, and the grid draws each in one call.
- `blockbench/<id>.bbmodel`: each card's Blockbench project. Open one in Blockbench 5 to turn the card round, look at its texture or play its animation (Animate tab, `focused`).
- `tools/`: the Python that builds the cards (below).

Game templates and the systems' colours are the launcher's base theme's.

## How the cards are made

Each card is a short Python function in `tools/systems/` that places boxes, paints their faces and keys the animation, using the kit in `tools/craft/`. `tools/build.py` writes the card's Blockbench project, then drives Blockbench itself (in a profile of its own, so your Blockbench settings aren't touched) to open it and export it as a glTF binary, and finishes that for the launcher: each part's boxes merged into one mesh, and the pixel-art texture scaled up so the launcher's smooth filtering keeps its pixels sharp.

```
python tools/build.py                 every card
python tools/build.py gb ps2          those cards
python tools/build.py --export-only gb    export a project you've changed in Blockbench (a later build of that card from tools/systems/ replaces it)
```

It needs Python 3.11 or later with Pillow, and Blockbench 5 (`BLOCKBENCH_EXE` if it isn't in `C:\Program Files\Blockbench`). `tools/check.py` checks what the launcher's model inspector can't (each part's boxes in its mesh, clips ending where they start, no faces fighting), and `tools/preview.py` shows cards in the launcher itself, from a checkout of the launcher's repository. [tools/CARDS.md](tools/CARDS.md) is the guide to making and changing cards.

## Credits

Every model, texture and animation here was made for this theme, in the Blockbench community's blocky, pixel-art style. The games on its labels and screens are made up.

The consoles, computers and their names are their makers' trademarks, shown to say which system each card is for. This theme isn't affiliated with or endorsed by any of them, or by Blockbench.
