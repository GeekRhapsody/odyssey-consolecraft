"""Builds ConsoleCraft's cards: each card's Blockbench project (blockbench/<id>.bbmodel), which Blockbench exports as a
glTF binary, finished for the launcher (models/systems/<id>.glb: see craft/postpass.py).

    python tools/build.py                    every card
    python tools/build.py gb ps2             those cards
    python tools/build.py --projects-only    the Blockbench projects only (Blockbench isn't needed)
    python tools/build.py --export-only gb   export a project as it is, after editing it in Blockbench
    python tools/build.py --inspect=<odyssey-scrape.exe> ...   check each card with the launcher's model inspector

Needs Python 3.10+, Pillow and Blockbench 5 (BLOCKBENCH_EXE, or C:\\Program Files\\Blockbench\\Blockbench.exe).
Blockbench runs in a profile of its own (in %LOCALAPPDATA%\\consolecraft), so your own settings aren't touched.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

import systems  # noqa: E402
from catalogue import SYSTEMS  # noqa: E402
from craft import postpass  # noqa: E402
from craft.blockbench import Blockbench  # noqa: E402

PROJECTS = ROOT / 'blockbench'
MODELS = ROOT / 'models' / 'systems'


def write_project(model_id, builder):
    model = builder(model_id)
    PROJECTS.mkdir(exist_ok=True)
    (PROJECTS / f'{model_id}.bbmodel').write_text(json.dumps(model.bbmodel(), separators=(',', ':')), encoding='utf-8')
    return model


THEME_HEAD = '''\
# ConsoleCraft: every system's console made of blocks in Blockbench, its faces painted in pixel art, playing a
# clip of its own while it's focused. Written by tools/build.py (edit the look there, and the cards in tools/systems/):
# each card's Blockbench project is blockbench/<id>.bbmodel, exported to models/systems/<id>.glb. Everything this
# theme leaves out (the games' boxes, the systems' colours) is Memory Card's, the launcher's base theme.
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

[ui.menu]                          # dark grey menus, warm white text, a lamp-yellow focus
background = "#1D1D20"
text = "#F2EEE6"
accent = "#FFC94A"

'''


def write_theme(registry):
    """theme.toml: the look, then every system's card (see catalogue.py), each with what it shows once it's built."""
    lines = [THEME_HEAD]
    for system in sorted(SYSTEMS):
        mid = systems.SHARED.get(system, system)
        note = registry[mid](mid).note if mid in registry else ''
        lines.append(f'[systems.{system}]\nmodel = "models/systems/{mid}.glb"' + (f'   # {note}' if note else '') + '\n\n')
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
    ap.add_argument('--projects-only', action='store_true', help="write the .bbmodel files only")
    ap.add_argument('--export-only', action='store_true', help='export the .bbmodel files as they are')
    ap.add_argument('--inspect', metavar='EXE', help="the launcher's odyssey-scrape.exe, to check each card")
    ap.add_argument('--blockbench', metavar='EXE', help='Blockbench.exe (default: BLOCKBENCH_EXE or Program Files)')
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

    if not args.export_only:
        for i in ids:
            m = write_project(i, registry[i])
            s = m.stats()
            print(f'{i}: {s["boxes"]} boxes, {s["parts"]} parts, {s["triangles"]} triangles, scale {s["scale"]}')
    if args.projects_only:
        return

    MODELS.mkdir(parents=True, exist_ok=True)
    started = time.time()
    with tempfile.TemporaryDirectory() as tmp, Blockbench(args.blockbench) as bb:
        for i in ids:
            raw = Path(tmp) / f'{i}.glb'
            info = bb.export(PROJECTS / f'{i}.bbmodel', raw)
            out = postpass.finish(raw.read_bytes(), material_name='craft')
            (MODELS / f'{i}.glb').write_bytes(out)
            print(f'{i}: exported by Blockbench ({info["elements"]} boxes, clips {", ".join(info["clips"]) or "none"}), '
                  f'{len(out) // 1024} KB')
    print(f'{len(ids)} exported in {time.time() - started:.1f} s')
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
