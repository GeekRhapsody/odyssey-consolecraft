"""Builds ConsoleCraft's cards: each card's glTF binary, which the launcher loads (models/systems/<id>.glb: see
craft/gltf.py), its playing screen's video if it has one (videos/<id>.mp4: see craft/video.py), and a Blockbench
project to look at it in (blockbench/<id>.bbmodel; its screen shows its rest picture, and edits made there don't come
back into the build: the cards are tools/systems/'s code).

    python tools/build.py                    every card
    python tools/build.py gb ps2             those cards
    python tools/build.py --inspect=<odyssey-scrape.exe> ...   check each card with the launcher's model inspector
    python tools/build.py --theme            write theme.toml (alone, or after the cards)

Needs Python 3.11+, Pillow and ffmpeg (on the PATH: it encodes the screens).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

import systems  # noqa: E402
from catalogue import SYSTEMS  # noqa: E402
from craft import gltf, video  # noqa: E402

PROJECTS = ROOT / 'blockbench'
MODELS = ROOT / 'models' / 'systems'
VIDEOS = ROOT / 'videos'


def build(model_id, builder):
    """Writes the card's model, its screen's video (or removes a video it no longer has) and its Blockbench project;
    returns the model and whether it has a video."""
    model = builder(model_id)
    screen = video.playing_screen(model)
    MODELS.mkdir(parents=True, exist_ok=True)
    (MODELS / f'{model_id}.glb').write_bytes(gltf.card(model, screen))
    clip = next((c for c in model.clips if c.name == 'focused'), None)
    out = VIDEOS / f'{model_id}.mp4'
    if screen is not None and clip is not None:
        VIDEOS.mkdir(exist_ok=True)
        video.encode(screen.frames(clip), (screen.w * video.SCALE, screen.h * video.SCALE), out)
    else:
        screen = None
        out.unlink(missing_ok=True)
    PROJECTS.mkdir(exist_ok=True)
    (PROJECTS / f'{model_id}.bbmodel').write_text(json.dumps(model.bbmodel(), separators=(',', ':')), encoding='utf-8')
    return model, screen is not None


THEME_HEAD = '''\
# ConsoleCraft: every system's console made of blocks in Blockbench's style, its faces painted in pixel art, playing
# a clip of its own while it's focused, its screen playing too. Written by tools/build.py (edit the look there, and
# the cards in tools/systems/): each card is models/systems/<id>.glb, and a card whose screen plays has its video in
# videos/<id>.mp4. Everything this theme leaves out (the games' boxes, the systems' colours) is Memory Card's, the
# launcher's base theme.
format = 1
name = "ConsoleCraft"
author = "Claudio Filipe"
look_transition_ms = 300

[look.background]                  # charcoal: dark grey, lighter at the top, so black consoles still stand out
top_left     = "#3C3C40"
top_right    = "#36363A"
bottom_left  = "#151517"
bottom_right = "#1B1B1E"

[look.ambient]                     # neutral, light enough that the black consoles keep their shape
colour = "#606064"
energy = 1.0

[[look.lights]]                    # the key light, from the top left and in front, as the pixel art's shading has it
direction = [0.45, -0.65, -0.6]
colour = "#FFF2DC"
energy = 1.05

[[look.lights]]                    # a cool, nearly neutral fill from the right
direction = [-0.75, -0.15, -0.6]
colour = "#CDD2DC"
energy = 0.55

[[look.lights]]                    # a warm glow from below
direction = [0.0, 0.9, -0.4]
colour = "#FF9A6A"
energy = 0.2

[ui.menu]                          # dark grey menus, warm white text, a lamp-yellow focus, in a blocky pixel face
background = "#1D1D20"
text = "#F2EEE6"
accent = "#FFC94A"
font = "fonts/PixelifySans-SemiBold.ttf"   # Pixelify Sans, SIL Open Font License 1.1 (fonts/OFL.txt)

'''


def write_theme(registry):
    """theme.toml: the look, then every system's card (see catalogue.py), each with what it shows once it's built."""
    lines = [THEME_HEAD]
    for system in sorted(SYSTEMS):
        mid = systems.SHARED.get(system, system)
        note = registry[mid](mid).note if mid in registry else ''
        entry = f'[systems.{system}]\nmodel = "models/systems/{mid}.glb"' + (f'   # {note}' if note else '') + '\n'
        if (VIDEOS / f'{mid}.mp4').exists():
            entry += f'video = "videos/{mid}.mp4"\n'
        lines.append(entry + '\n')
    tmp = ROOT / 'theme.toml.tmp'
    tmp.write_text(''.join(lines).rstrip() + '\n', encoding='utf-8', newline='\n')
    os.replace(tmp, ROOT / 'theme.toml')


def inspect(exe, path):
    r = subprocess.run([exe, 'inspect-model', '--kind=system', str(path)], capture_output=True, text=True)
    lines = [ln.strip() for ln in r.stdout.splitlines() if ln.strip() and not re.match(r'(Config|Data|Media):', ln)]
    return r.returncode, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*', help='model ids (default: every card)')
    ap.add_argument('--inspect', metavar='EXE', help="the launcher's odyssey-scrape.exe, to check each card")
    ap.add_argument('--theme', action='store_true', help='write theme.toml (alone, or after the cards)')
    args = ap.parse_args()

    registry = systems.load_all()
    for module, error in systems.ERRORS.items():
        print(f'warning: tools/systems/{module}.py did not load: {error}', file=sys.stderr)
    if args.theme and not args.ids:
        write_theme(registry)
        return
    ids = args.ids or sorted(registry)
    unknown = [i for i in ids if i not in registry]
    if unknown:
        raise SystemExit(f'unknown cards: {", ".join(unknown)}')

    started = time.time()
    for i in ids:
        m, plays = build(i, registry[i])
        st = m.stats()
        print(f'{i}: {st["boxes"]} boxes, {st["parts"]} parts, {st["triangles"]} triangles, '
              f'{(MODELS / f"{i}.glb").stat().st_size // 1024} KB' + (', its screen plays' if plays else ''))
    print(f'{len(ids)} built in {time.time() - started:.1f} s')
    if args.theme:
        write_theme(registry)

    if args.inspect:
        bad = 0
        for i in ids:
            code, lines = inspect(args.inspect, MODELS / f'{i}.glb')
            text = ' | '.join(lines)
            if code != 0 or 'warning' in text.lower() or 'rejected' in text.lower():
                bad += 1
            print(f'{i}: {text}')
        if bad:
            raise SystemExit(f'{bad} cards have warnings or errors')


if __name__ == '__main__':
    main()
