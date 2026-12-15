# Making ConsoleCraft's cards

Every card is a Python function in `tools/systems/` that builds a `craft.Model`: parts (the glTF's nodes, Blockbench's groups) holding boxes (Blockbench's cubes) whose faces are painted in pixel art, and a `focused` clip. `tools/build.py` writes the card for the launcher (`models/systems/<id>.glb`, by `craft/gltf.py`), its screen's video if it has one that plays (`videos/<id>.mp4`, by `craft/video.py`), and a Blockbench project to look at it in (`blockbench/<id>.bbmodel`: turn the card, play its clip; its screen shows its rest picture, and edits there don't come back into the build).

Read three cards before writing one: `game_boy` in `systems/nintendo_handhelds.py` (a handheld standing up), `ps2` in `systems/sony.py` (a console, a tray, a disc and a pad) and `c64` in `systems/computers_8bit.py` (a computer, its monitor and a drive). `favourites` in `systems/collections.py` is an emblem.

The families' modules have builders of their own worth reusing before writing another: the Super Famicom, N64 and Game Boy bodies and the DS clamshell (`nintendo_consoles.py`, `nintendo_handhelds.py`); the Mega Drive, lettering (`word`), plates, rounded slabs, a silver disc and an anticipation move (`sega.py`, which `nec.py` and `snk.py` import); the portable television, monitors, a cassette recorder, a 5.25-inch floppy, keys typed a row at a time and pictures shown in layers behind a screen's glass (`computers_8bit.py`); a monitor with pictures that change, a mouse that glides and clicks, windows that zoom (`computers_16bit.py`, which `pcs.py` imports); rounded handheld bodies, a picture turned a quarter for a handheld turned on its end, and the turn itself (`oddities_handhelds.py`); painting across neighbouring boxes, bitmaps made into few boxes, cylinders and a puff of steam (`engines.py`); and the arcade cabinet, `Cabinet`, with its screens and controls (`arcade_kit.py`).

## The pipeline

```
python tools/build.py <ids> --inspect=<odyssey-scrape.exe>      build and check cards
python tools/preview.py setup <system ids> --name=<yours>       a launcher user folder with those systems (once)
python tools/preview.py card <id> --name=<yours>                a strip of the card's clip on its details screen
python tools/preview.py grid --name=<yours> --columns=4 --rows=3   the systems grid, to see cards at grid size
```

- `build.py` prints each card's boxes, parts, triangles and size, whether its screen plays, and the inspector's verdict. A card must be "accepted as a system model" with no warning. It needs ffmpeg on the PATH for the screens' videos; 180 cards take about a minute.
- `preview.py` needs the launcher (`../OdysseyLauncher`, built with `dotnet build`) and Godot (`GODOT`, its console exe). Its strips are 250 × 276 frames, every 0.5 s of the clip from its start: look at them with an image viewer. `grid` shows Favourites, Recently played, All games and then your systems by name.
- theme.toml names every system's card and its video (`python tools/build.py --theme` rewrites it, with each card's note and a `video` line for each card whose screen plays: run it after a build that adds or removes a screen).

## Units and poses

- One unit of a box is one pixel of its texture, as Blockbench's own style has it. Make each card **40 to 64 units on its largest side** (a handheld about 48 tall, a console and its pad about 56 across), whatever the real thing's size: every card is scaled to 1 m, so this keeps the pixels the same size from card to card. Recognisable beats true to scale.
- +Y is up and the front faces **+Z** (towards the viewer). Stand everything on y = 0 and centre it roughly on x = 0, z = 0.
- `Model(mid, title, pose, note)` takes a pose: `TABLE` (a console lying on a table: turned −28° and tipped 25° towards the viewer), `DESK` (a computer, −26°, 20°), `UPRIGHT` (a handheld or a cabinet standing up, −22°, 9°), `EMBLEM` (−16°, 6°). Build the card facing straight ahead; the pose does the turning.
- `note` is one line for theme.toml: what the card shows and what its clip does, in plain UK English (see the examples).

## Parts and boxes

```python
m = Model(mid, 'Game Boy', UPRIGHT, note='...')
body = m.part('body', pivot)                 # a part of the model; parts can hold parts: body.part('lid', pivot)
body.box((x0, y0, z0), (x1, y1, z1), colour, name='shell', front=[...ops], top=[...])
body.blk(cx, y, cz, w, h, d, colour, ...)    # the same, centred on (cx, cz), standing on y
```

- A part turns, moves and scales about its **pivot** in clips: put a lid's pivot on its hinge, a button's under it, a console's at its bottom centre (so it squashes onto the table).
- `box(..., rot=(x, y, z), origin=...)` turns a box at rest (Blockbench's rotated cube); use it sparingly, for a slope or a tilt that makes the shape.
- `rim=False` leaves off the 1-pixel bevel (for small boxes: buttons, sprites). `flat=('left', ...)` paints those faces one plain colour (no texture space). `hide=(...)` for faces that never show. Faces lying flush against another box of the same part are found and hidden by themselves.
- Overlapping boxes whose faces are in the same plane flicker (z-fighting): never let two faces share a plane where they overlap. Build a cross as three boxes that don't overlap (`parts.cross`), and lift a box that sits on another by at least 0.02.
- Every box costs 12 triangles and its faces' texture space. Keep a card under **250 boxes and 30 parts**; the atlas is at most 256 × 256 pixels (the build stops if it's more: make big plain faces smaller, or `flat`).

## Painting faces

Each face is painted on its own canvas, as you look at it from outside: x left to right, y top to bottom. The top face has the box's front at its bottom edge; the bottom face has the front at its top edge; the right face (+x) has the front at its left edge; the left face has the front at its right edge. Negative coordinates count from the far edge (−1 is the last column), and `'c'` centres. A face is first filled with its box's colour (lighter on top, darker at the back and below), then the operations run, then the rim is shaded.

| Operation | Paints |
|---|---|
| `R(x, y, w, h, c)` / `F(...)` | a rectangle / its outline |
| `P(x, y, c)`, `H(x, y, w, c)`, `V(x, y, h, c)` | a pixel, a row, a column |
| `T(x, y, 'TEXT', c, tiny=False)` | text in the 3×5 font (capitals, digits, `-.!/':+&?*="_<>`), or the 2×3 one (it has no digits, and at card size it reads as marks, not letters: use it for print you don't need to read) |
| `S(x, y, rows, pal)` | a sprite: rows of characters looked up in `pal` |
| `C(cx, cy, r, c)` | a filled circle (radius in pixels, centre may be on half pixels) |
| `BTN(x, y, c, size)` | a round button with its highlight and shadow |
| `DPAD(x, y, c, size)` | a painted D-pad |
| `LED(x, y, c, w, h)` | a lamp's lens (use `parts.light` for one that lights up) |
| `SLOT(x, y, w, h)` | a dark opening with a lighter lip |
| `VENTS(x, y, w, h, c, period, vertical)` / `DOTS(...)` | slots / a speaker's holes |
| `DIAG(x, y, n, c, rising)` | a diagonal line |
| `STRIPES(x, y, w, colours, h)` | bands of colours (a rainbow badge) |
| `GRAD(x, y, w, h, c1, c2, steps)` | banded gradient |
| `WOOD(x, y, w, h, c)` | wood grain |
| `KEYS(x, y, w, h, key, gap, pitch)` | a keyboard's keys from above |
| `LABEL(x, y, w, h, bg, art, title)` | a made-up game's label |
| `SCREEN(x, y, w, h, scene, **args)` | a screen's picture: `off`, `lcd` (4 greens, `pal=`), `sky` (a side-scroller), `space`, `text` (`bg`, `fg`, `border`, `lines`), `desktop`, `title` (`title=`), `vector`. It plays (below) unless it's `off` or `desktop` |
| `PICTURE(x, y, w, h, picture, corners=)` | a screen showing `picture(x, y, w, h)`'s ops; it plays if pictures come and go over it or the picture moves. `corners=` rounds the glass's corners in that colour |

Colours are `'#RRGGBB'`, a name from `craft.NAMED` (`black`, `grey`, `red`, `wood`, `glass`, `led`, ...), `'base'` (the box's colour), `'base+1'` or `'base-1.5'` (steps along its ramp: darker steps are cooler, lighter ones warmer, as pixel artists shade), or `(colour, k)`.

## Screens that play

The launcher plays a card's video on one material of the card, its screen, while the card is focused, starting with its `focused` clip each time it loops (the launcher's docs/THEMING.md, "Card videos"). The kit makes that video from the card's own screen, in its own pixels.

- A screen registers itself where it's painted: `SCREEN`, `PICTURE`, the arcade's `SCR`, `GAME(..., screen=True)` (engines.py) and `TURNED` (oddities_handhelds.py). Its glass is that part of the face, turned or tipped with its box; on a face painted across several boxes (`_rounded`), it belongs to the box holding its middle. The build puts a quad 0.03 in front of it with the `video` material, its texture the screen's first frame.
- **The first frame is the rest picture**, the face's own paint, so a card looks the same until it's focused; and the last frames come back to it, so the loop is seamless.
- **A picture moves** if its function takes `t` and `length` (seconds into a clip of `length` seconds; `length` 0 is at rest) and is marked `picture.moves = True` (or decorated with `video.moving`). At `t` 0 it must paint exactly its still picture. `video.loop_shift(t, length, period, speed)` scrolls by whole pixels and a whole number of periods by the clip's end; `video.blink(t, length, period)` blinks, on at rest and at the end. A picture can follow the card's own clip by its times (the Z-machine's typing, the Palm's tap).
- **Pictures that come and go over a screen** are drawn into its video, timed by the clip as their boxes used to be: `overlay()` and `sprite()` (computers_8bit.py) and `picture()` (computers_16bit.py) make parts with no geometry (`Part.virtual`) on the screen's part, which `c.show`, `c.path`, `zoom()` and the rest move as before. Figures of a box a pixel (`figure()`, `pointer()`, `parts.pixels`) stay 3D, in front of the glass.
- The launcher plays one video a card: the one with pictures coming and going over it, or else its biggest screen that moves. The build stops if pictures come and go on a part with no screen painted on it.
- Never paint outside a screen's rectangle: the video can't show it, and it hides under the glass. Text that doesn't fit its face or screen is cut off (`T` doesn't wrap): measure it with `font.measure`.

## Shared pieces (`craft.parts`)

- `light(parent, name, frm, to, colour, face='front')`: a lamp that is off at rest (sunk just under the surface); `clip.show(lamp, [(t_on, t_off), ...], lamp.out)` lights it.
- `pixels(parent, name, 'hero' or rows, {'#': colour}, x0, ytop, z0)`: a figure of one box a pixel, standing in front of a screen, to move over it. `paint.SPRITES` has `hero`, `ship`, `ghost`, `star`, `heart`, `coin`, `note`, `ball`; make your own (original shapes, never a game's character).
- `item(parent, name, sprite, pal, x, y, z)`: something that pops out (`c.pop_out`): a figure centred on (x, y, z) at rest, which must be inside the card (it's too small to see there, but it counts towards the card's size).
- `cartridge(...)`, `disc(...)`, `floppy(...)`, `cassette(...)`: media with made-up labels.
- `crt(parent, name, cx, y, cz, w, h, d, colour, scene=..., bezel=..., scene_args=...)`: a television or monitor; its `.screen` is the glass's rectangle, for figures.
- `keyboard(parent, name, cx, y, cz, w, d, colour, keys=..., h=..., back_h=..., top=[...])`: a keyboard slab with painted keys.
- `pad(...)` (a controller lying down, with grips), `joystick(...)` (an Atari-style stick: `.stick` and `.fire` parts), `button(...)`, `cross(...)` (a D-pad of three boxes), `stick(...)` (an analogue stick).
- `emblem(parent, name, rows, pal, x0, ytop, z0, depth)`: a shape from a bitmap, made solid with a bevelled face; `raster(polygon, w, h)` and `star_polygon(...)` make bitmaps from shapes.

## Clips

```python
c = m.clip('focused', 4.5)                       # 3.5 to 6 seconds; it loops while the card is focused
c.hop(part, t, dur=0.6, height=6, squash=0.18, spin=(0, 360, 0))
c.pop(cart, t, 1.0, (0, 18, 0), spin=(0, 360, 0))  # out and back: a cartridge flying up out of its slot
c.slide(tray, t, 2.0, (0, 0, 12), hold=1.0)     # out, hold, back in
c.swing(lid, t, 1.6, (-100, 0, 0), hold=0.6)    # open, hold, shut
c.squash(body, t, 0.12, 0.4)                    # an impact
c.press(button, t, depth=0.6, axis=(0, -1, 0)); c.presses(button, (t1, t2))
c.wiggle(part, t, dur, amp=(0, 0, 8), cycles=2); c.shake(part, t, dur, amp=(0.4, 0, 0))
c.turn(part, t, dur, (0, 360, 0))               # whole turns only (so are hop's and pop's spins)
c.path(sprite, t, dur, [(dx, dy, dz), ...])     # through offsets and back to rest
c.show(lamp, [(t_on, t_off)], lamp.out)         # held jumps (lights, things hidden at rest)
c.pop_out(coin, t, 0.6, (dx, dy, dz))           # an item (parts.item) out of nothing, a turn, and gone
c.hide(part, [(t_off, t_on)])                   # scaled to nothing for a while
c.tween(part, 'position', t, dur, delta)        # move and stay (a later tween brings it back)
c.curve(part, 'rotation', t, dur, lambda u: (...))   # anything else: a delta for u from 0 to 1, 0 at both ends
```

- Moves add up, so a hop and a wiggle on the same part combine. Positions are pixels in the part's parent's frame, rotations degrees about the pivot, scales are added to 1.
- **A clip starts and ends at the rest pose** (the launcher blends into it from rest, and back). Moves that end away from rest must be undone by the end. Rotations may end on whole turns (360°).
- The rest pose is the card as it stands when it isn't focused, so it must look right: the cartridge in its slot, the tray shut, the lid closed, the screen showing something. Anything that only appears in the clip waits inside the body at rest (a disc on a tray, a lit lamp), or rests at almost nothing (`pop_out`: a coin, a heart, a note, from inside the body, out to its offset while still too small to see, then grown; give a spinning item room for its width in front of what it's over).
- `c.value(part, channel, t)` is a channel's value at t: where a figure's run has taken it when something pops out over it.
- A channel is either smooth (moves) or held (`show`, `hide`, `step`), never both: give a lamp its own part.
- **Playful**: anticipation before a jump, squash on landing, overshoot, a little celebration at the end. Tell a small story: media out with a flourish and back in, the power lamp coming on, a figure hopping on the screen, the pad's buttons pressed, a happy wobble. Keep the motion readable at grid size and calm enough to loop.

## Style

ConsoleCraft follows the Blockbench community's style:

- The **shape comes from the boxes, the detail from the texture**: model what makes the silhouette (the body's steps, a cartridge standing out of its slot, the grips of a pad, a monitor behind a keyboard), and paint the rest (vents, ports, labels, small buttons). As few boxes as still read as the thing.
- One texture pixel a unit, everywhere (the faces do this by themselves). No box thinner than 0.3, except a figure's pixels.
- Restricted, saturated palettes with good contrast: pick a console's few real colours and let the ramps shade them. Avoid noise and pillow shading; the rims already give each face its bevel, lit from the top left.
- Round things are made from a few boxes in a cross or steps, or a single box; avoid long staircases. A turned box is fine where it makes the shape.
- Nothing is see-through: every face is opaque.
- Each card depicts the system's own hardware (the Console theme's choices are a good guide: `tools/console-models/README.md` in the launcher's repository says what each of its cards shows). Systems with no hardware get an object, a device or an emblem built from simple shapes.
- Brand and model names may be printed in the pixel font, as the Console theme prints them; don't trace logos. Labels and screens show made-up games only: no game's characters, levels or art.

## Checking a card

1. `build.py --inspect` accepts it, with no warning, and `python tools/check.py <ids>` passes it: the clip ends at rest, no faces in one plane where they overlap, and nothing passes through anything else in the clip (more than 0.3 px; boxes touching at rest, such as a button on its panel, may press 0.8 into each other; lamps (`parts.light`) and figures meeting figures are let be). A pad hopping into its console, a mouse gliding into the keyboard, a cartridge spun through a switch: move it further, raise the hop or turn it while it's clear.
2. At grid size it reads as that system at a glance: its silhouette, its colours, one or two telling details.
3. Its strip shows the clip working: things move the way you meant, nothing pokes through where it shouldn't, and it ends at rest.
4. No flicker (coplanar faces), no magenta (a face that missed the atlas), no painted detail hidden under a box, no text cut off at a face's edge.
5. If its screen plays, `python tools/preview.py clip <id>` shows the screen moving with the clip, starting and ending on its rest picture.
