"""Looks at the cards in the launcher itself (a checkout of OdysseyLauncher, built with dotnet build).

    python tools/preview.py setup [ids]           a user folder with an empty game for each system (every built-in
                                                  system without ids), scanned, one game a favourite and one played
    python tools/preview.py grid [--page=N]       the systems grid, a page at a time (artifacts/preview/<name>-grid-N.png)
    python tools/preview.py card <id> ...         a card on its details screen, a frame every --every seconds of its
                                                  clip, in one strip (artifacts/preview/<id>.png)
    python tools/preview.py clip <id> ...         a recording of one loop of a card's clip on its details screen
                                                  (artifacts/preview/<id>.mp4 and .gif; needs ffmpeg)

--name=<name> picks the user folder: the launcher's artifacts/consolecraft-<name> (default 'all'), with this theme
linked into its themes folder. --launcher=<folder> names the checkout (default: ../OdysseyLauncher).
"""
import argparse
import json
import os
import shutil
import sqlite3
import struct
import subprocess
import time
import tomllib
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'artifacts' / 'preview'


def godot_exe():
    exe = os.environ.get('GODOT') or shutil.which('godot')
    if not exe:
        found = sorted(Path(os.environ.get('LOCALAPPDATA', '.'), 'Microsoft', 'WinGet', 'Packages').glob(
            'GodotEngine.GodotEngine.Mono*/Godot_v4.*_mono_win64/Godot_v4.*_mono_win64_console.exe'))
        exe = str(found[-1]) if found else None
    if not exe:
        raise SystemExit("Godot not found: put the launcher's godot.cmd on PATH, or set GODOT")
    return exe


def clip_length(glb):
    """The length of a card's focused clip, in seconds, from its .glb."""
    data = Path(glb).read_bytes()
    doc = json.loads(data[20:20 + struct.unpack_from('<I', data, 12)[0]])
    return max(doc['accessors'][s['input']]['max'][0] for a in doc.get('animations', []) for s in a['samplers'])


class Preview:
    def __init__(self, launcher, name):
        self.launcher = Path(launcher)
        self.user = self.launcher / 'artifacts' / f'consolecraft-{name}'
        self.scrape = self.launcher / 'tools' / 'scrape-cli' / 'bin' / 'Debug' / 'net10.0' / 'odyssey-scrape.exe'
        self.name = name

    def _remove_user(self):
        link = self.user / 'themes' / 'consolecraft'
        if link.exists() or os.path.isjunction(link):
            if not os.path.isjunction(link):
                raise SystemExit(f'{link} is not a junction: not removing {self.user}')
            os.rmdir(link)  # removes the link alone, never the theme it points at
        if self.user.exists():
            shutil.rmtree(self.user)

    def setup(self, ids):
        systems = tomllib.loads((self.launcher / 'src' / 'Launcher.Core' / 'Defaults' / 'systems.toml')
                                .read_text(encoding='utf-8'))['systems']
        unknown = [i for i in ids if i not in systems]
        if unknown:
            raise SystemExit(f'not built-in systems: {unknown}')
        self._remove_user()
        roms = self.user / 'ROMs'
        roms.mkdir(parents=True)
        (self.user / 'settings.toml').write_text(
            f'[paths]\nrom_root = "{roms.as_posix()}"\n\n[display]\nscreen_mode = "windowed"\ntheme = "consolecraft"\n\n'
            '[ui]\nshow_clock = false\n', encoding='utf-8')
        for sid in ids or systems:
            ext = next((e for e in systems[sid].get('extensions', []) if e not in ('.m3u', '.cue', '.gdi')), '.zip')
            (roms / sid).mkdir()
            (roms / sid / f'Blocky Adventure{ext}').touch()
        (self.user / 'themes').mkdir()
        subprocess.run(['cmd', '/c', 'mklink', '/J', str(self.user / 'themes' / 'consolecraft'), str(ROOT)],
                       check=True, stdout=subprocess.DEVNULL)
        subprocess.run([str(self.scrape), f'--user-dir={self.user}', 'scan'], check=True, stdout=subprocess.DEVNULL)
        db = sqlite3.connect(self.user / 'library.db')
        db.execute('ATTACH ? AS user', (str(self.user / 'userdata.db'),))
        system, key = db.execute('SELECT system_id, path_key FROM games ORDER BY system_id LIMIT 1').fetchone()
        now = int(time.time() * 1000)
        with db:
            db.execute('INSERT OR REPLACE INTO user.favourites (system_id, path_key, added_at) VALUES (?, ?, ?)', (system, key, now))
            db.execute('INSERT OR REPLACE INTO user.play_stats (system_id, path_key, play_count, total_seconds, last_played_at) VALUES (?, ?, ?, ?, ?)', (system, key, 1, 600, now))
        db.close()
        print(f'{self.user}: {len(ids or systems)} systems')

    def godot(self, args, timeout=300, resolution='1280x800', engine=()):
        cmd = [godot_exe(), '--path', str(self.launcher / 'godot'), '--resolution', resolution, '--fixed-fps', '60',
               *engine, '--', f'--user-dir={self.user}', '--theme=consolecraft'] + args
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            # a wrapper (godot.cmd) dies alone and leaves Godot holding the pipes open, so end the whole tree
            subprocess.run(['taskkill', '/T', '/F', '/PID', str(proc.pid)], capture_output=True)
            out, err = proc.communicate()
        return subprocess.CompletedProcess(cmd, proc.returncode, out, err)

    def grid(self, page, columns, rows, frame):
        OUT.mkdir(parents=True, exist_ok=True)
        out = OUT / f'{self.name}-grid-{page}.png'
        steps = ['down'] * (rows * page) + ['wait'] * 3
        r = self.godot([f'--layout=grid_with_labels:{columns}x{rows}/grid', f'--nav-script={",".join(steps)}',
                        f'--capture={out}', f'--capture-frame={frame + 30 * len(steps)}'])
        if not out.exists():
            raise SystemExit(r.stdout[-3000:] + r.stderr[-2000:])
        print(out)

    def card(self, sid, seconds, every, start, shown_as=None):
        """shown_as: a system of the folder's to show the card on (for a card with no built-in system of its own, such
        as sfc): the card goes in as the user's own card for that system (ConfigDir/models/systems) for the run."""
        OUT.mkdir(parents=True, exist_ok=True)
        tmp = OUT / '_frames'
        tmp.mkdir(exist_ok=True)
        system = shown_as or sid
        own = self.user / 'models' / 'systems' / f'{system}.glb'
        if shown_as:
            own.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / 'models' / 'systems' / f'{sid}.glb', own)
        frames = []
        try:
            for k in range(int(seconds / every) + 1):
                f = tmp / f'{sid}-{k}.png'
                # enter the system, come back to its card and open its details, which play its focused clip
                r = self.godot([f'--start-system={system}', '--nav-script=back,wait,y', f'--capture={f}',
                                f'--capture-frame={start + round(k * every * 60)}', '--no-overlay'])
                if not f.exists():
                    raise SystemExit(r.stdout[-3000:] + r.stderr[-2000:])
                frames.append(Image.open(f).convert('RGB').crop((58, 144, 558, 696)).resize((250, 276)))
        finally:
            if shown_as:
                own.unlink(missing_ok=True)
        strip = Image.new('RGB', (250 * len(frames), 276))
        for k, im in enumerate(frames):
            strip.paste(im, (250 * k, 0))
        out = OUT / f'{sid}.png'
        strip.save(out)
        print(out)


    def clip(self, sid, shown_as=None, start=100, fps=30):
        """One loop of the card's focused clip on its details screen, recorded with Godot's movie mode (every frame
        drawn, at a fixed 60 a second, so the same on every run), cropped to the card and encoded with ffmpeg. The
        movie is MJPEG: PNG frames take Godot longer to write than its debug watchdog allows a frame."""
        ffmpeg = shutil.which('ffmpeg')
        if not ffmpeg:
            raise SystemExit('ffmpeg not found: put it on PATH')
        work = OUT / '_movie'
        work.mkdir(parents=True, exist_ok=True)
        movie = work / f'{sid}.avi'
        movie.unlink(missing_ok=True)
        end = start + round(clip_length(ROOT / 'models' / 'systems' / f'{sid}.glb') * 60)
        system = shown_as or sid
        own = self.user / 'models' / 'systems' / f'{system}.glb'
        if shown_as:
            own.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / 'models' / 'systems' / f'{sid}.glb', own)
        try:
            r = self.godot([f'--start-system={system}', '--nav-script=back,y', '--no-overlay',
                            f'--capture={work / f"{sid}-end.png"}', f'--capture-frame={end + 2}'],
                           timeout=900, engine=('--write-movie', str(movie)))
        finally:
            if shown_as:
                own.unlink(missing_ok=True)
        if not movie.exists():
            raise SystemExit('no movie: ' + r.stdout[-2000:] + r.stderr[-1000:])
        # one loop, from a frame after the details screen has opened; Godot's movie writer records at the project's
        # window size, 1280 x 800, where the details screen's model view is (58, 144) to (558, 696)
        trim = f'trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS,crop=500:552:58:144'
        mp4, gif = OUT / f'{sid}.mp4', OUT / f'{sid}.gif'
        subprocess.run([ffmpeg, '-y', '-v', 'error', '-i', str(movie), '-an', '-vf', f'{trim},fps={fps}',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow',
                        '-movflags', '+faststart', str(mp4)], check=True)
        subprocess.run([ffmpeg, '-y', '-v', 'error', '-i', str(mp4), '-vf',
                        'fps=20,scale=320:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse',
                        str(gif)], check=True)
        movie.unlink(missing_ok=True)
        (work / f'{sid}-end.png').unlink(missing_ok=True)
        print(mp4)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=('setup', 'grid', 'card', 'clip'))
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--launcher', default=str(ROOT.parent / 'OdysseyLauncher'))
    ap.add_argument('--name', default='all')
    ap.add_argument('--page', type=int, default=0)
    ap.add_argument('--columns', type=int, default=6)
    ap.add_argument('--rows', type=int, default=4)
    ap.add_argument('--frame', type=int, default=150)
    ap.add_argument('--seconds', type=float, default=4.0)
    ap.add_argument('--every', type=float, default=0.5)
    ap.add_argument('--start', type=int, default=136, help='the frame the strip starts at (the clip starts at about 125)')
    ap.add_argument('--as', dest='shown_as', help="card: show it on this system of the folder's (for sfc, saturnjp, ...)")
    args = ap.parse_args()
    p = Preview(args.launcher, args.name)
    if args.what == 'setup':
        p.setup(args.ids)
    elif args.what == 'grid':
        p.grid(args.page, args.columns, args.rows, args.frame)
    elif args.what == 'clip':
        for sid in args.ids:
            p.clip(sid, args.shown_as)
    else:
        for sid in args.ids:
            p.card(sid, args.seconds, args.every, args.start, args.shown_as)


if __name__ == '__main__':
    main()
