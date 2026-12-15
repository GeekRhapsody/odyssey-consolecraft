# ConsoleCraft

A theme for [Odyssey Launcher](https://github.com/GeekRhapsody/OdysseyLauncher): every system's console rebuilt from blocks in the style of the [Blockbench](https://www.blockbench.net) community, its faces painted in pixel art, each with a playful animation of its own while it's focused. A cartridge pops out of its slot in a spin and drops back in, a disc tray slides out and a disc flips up, a computer types away while a little ship loops round its screen. Screens play too: a hundred cards' screens scroll, blink, boot and run their made-up games in the cards' own big pixels, and coins, stars, hearts and notes pop out of some of them.

## Installing

In Odyssey Launcher: **Settings**, then **Appearance**, then **Download themes**, then **ConsoleCraft**. Choose it under **Theme**.

By hand: put this folder in the launcher's `themes` folder as `consolecraft` (`%APPDATA%\OdysseyLauncher\themes\consolecraft\`, or `userdata\themes\consolecraft\` in a portable install).

## What's in it

- `theme.toml`: the look (a dark grey background, lights from the top left as the pixel art is shaded, dark grey menus with a lamp-yellow focus in a blocky pixel font) and every system's card, with its screen's video where it has one.
- `fonts/`: the font of the menus and of the text over the grids, Pixelify Sans SemiBold changed to read better small (see Credits), and its licence.
- `models/systems/<id>.glb`: 180 cards, one for every one of the launcher's 174 built-in systems (MSX and MSX1 share one), for Favourites, Recently played and All games, and for the regional variants a user can define (Super Famicom, Saturn (JP), Mega-CD (JP), Dreamcast (NA/JP)). Each is light: 84 to about 1,200 triangles (300 on most), one texture of 512² (a few of 1024²), 20 to 110 KB, and a `focused` clip of 3 to 6 seconds. With no idle clip, cards the user isn't looking at keep the launcher's own gentle bob, and the grid draws each in one call.
- `videos/<id>.mp4`: the screens that play, a few kilobytes each, one pixel of the card's art as 8 × 8 of the video. The launcher plays a card's video on its screen only while the card is focused, from the start of its clip; anywhere else the screen shows its first frame, the picture it has at rest.
- `blockbench/<id>.bbmodel`: each card as a Blockbench project, to look at: open one in Blockbench 5 to turn the card round, look at its texture or play its animation (Animate tab, `focused`). Its screen shows its picture at rest, and changes made there don't come back into the build.
- `tools/`: the Python that builds the cards (below), and `tools/font.py`, which writes the font from its authors' own copy (`python tools/font.py <PixelifySans-SemiBold.ttf>`, with fontTools).

Game templates and the systems' colours are the launcher's base theme's.

## How the cards are made

Each card is a short Python function in `tools/systems/` that places boxes, paints their faces, says which screens play and keys the animation, using the kit in `tools/craft/`. `tools/build.py` writes each card for the launcher (a glTF binary: each part's boxes one mesh, the pixel art scaled up so the launcher's smooth filtering keeps its pixels sharp), encodes its screen's video, and writes its Blockbench project.

```
python tools/build.py                 every card
python tools/build.py gb ps2          those cards
python tools/build.py --theme         theme.toml (alone, or after the cards)
```

It needs Python 3.11 or later with Pillow, and ffmpeg on the PATH (for the screens' videos). `tools/check.py` checks what the launcher's model inspector can't (clips ending where they start, no faces fighting, no parts passing through each other), and `tools/preview.py` shows cards in the launcher itself, from a checkout of the launcher's repository. [tools/CARDS.md](tools/CARDS.md) is the guide to making and changing cards.

## Credits

Every model, texture, animation and screen here was made for this theme, in the Blockbench community's blocky, pixel-art style. The games on its labels and screens are made up.

The font is [Pixelify Sans](https://github.com/eifetx/Pixelify-Sans) by The Pixelify Sans Project Authors, under the SIL Open Font License 1.1 (`fonts/OFL.txt`), changed by `tools/font.py` to read better at the launcher's text sizes: its ligatures are turned off (its "fi" read as "A"), and its 2 and 5 are redrawn in its own pixel grid (they read as an 8 and an S, so "20 games" looked like "80 games").

The consoles, computers and their names are their makers' trademarks, shown to say which system each card is for. This theme isn't affiliated with or endorsed by any of them, or by Blockbench.
