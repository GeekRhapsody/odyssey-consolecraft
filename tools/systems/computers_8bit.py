"""8-bit home computers: the pieces their cards share (the portable television many stand in front of, pictures that
come and go on a screen, keyboards whose rows a clip can press, a cassette recorder) and the cards of the machines that
stand in front of that television, the PET and the C64. computers_8bit_more.py has the rest."""
from craft import (DESK, BTN, C, DIAG, DOTS, F, H, LABEL, LED, P, PICTURE, R, S, SLOT, STRIPES, T, V, VENTS, WOOD,
                   Model, font, parts, video)
from craft.motion import inout, out, out_bounce
from systems import card


# -- text in the 2x3 font, with the digits and marks the kit's tiny font leaves out -----------------------------------
_MINI = dict(font.TINY)
_MINI.update({
    '0': ['##', '##', '##'], '1': ['#', '#', '#'], '2': ['##', '.#', '#.'], '3': ['##', '.#', '##'],
    '4': ['#.', '##', '.#'], '5': ['##', '#.', '.#'], '6': ['#.', '##', '##'], '7': ['##', '.#', '.#'],
    '8': ['##', '##', '##'], '9': ['##', '##', '.#'], '.': ['.', '.', '#'], ':': ['#', '.', '#'],
    '*': ['#.', '.#', '#.'], '"': ['#', '.', '.'], '>': ['#.', '.#', '#.'], ']': ['##', '.#', '##'],
    '/': ['.#', '#.', '#.'], '(': ['.#', '#.', '.#'], ')': ['#.', '.#', '#.'], '!': ['#', '#', '.'],
    '?': ['##', '.#', '#.'], 'J': ['.#', '.#', '##'], 'Q': ['##', '##', '.#'], ',': ['.', '.', '#'],
    "'": ['#', '.', '.'], '+': ['..', '##', '..'], '=': ['##', '..', '##'], '_': ['..', '..', '##'],
    ';': ['#', '.', '#'], '#': ['##', '##', '##'], '-': ['..', '##', '..'],
})


def MINI(x, y, s, c, maxw=None):
    """Text in the 2x3 font, cut short where it would pass maxw pixels (a line running off the screen's paper)."""
    def paint(cv):
        col = cv.col(c)
        X, Y = cv.X(x), cv.Y(y)
        cx = X
        for ch in s:
            g = _MINI.get(ch.upper(), _MINI[' '])
            gw = len(g[0])
            if maxw is not None and cx + gw > X + maxw:
                break
            for dy, row in enumerate(g):
                for dx, v in enumerate(row):
                    if v == '#':
                        cv.put(cx + dx, Y + dy, col)
            cx += gw + 1
    return paint


def CT(x, y, w, s, c):
    """Text in the 3x5 font centred on the run of w pixels from x."""
    return T(x + (w - font.measure(s)) // 2, y, s, c)


def BANDS(x, y, w, h, colours, heights):
    """Horizontal bands down a rectangle, the colours and heights taken in turn (a loading border's stripes)."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        j, k = 0, 0
        while j < h:
            hh = heights[k % len(heights)]
            cv.rect(X, Y + j, w, min(hh, h - j), colours[k % len(colours)])
            j += hh
            k += 1
    return paint


def NOISE(x, y, w, h, colours, cell=2, seed=7):
    """Blocks of the colours scattered over a rectangle, the same every time (a crashed screen's garbage)."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        state = seed
        for j in range(0, h, cell):
            for i in range(0, w, cell):
                state = (state * 1103515245 + 12345) % 2147483648
                cv.rect(X + i, Y + j, min(cell, w - i), min(cell, h - j), colours[(state >> 16) % len(colours)])
    return paint


def text_screen(border, paper, ink, lines, bw=2, bh=2, cursor=None, top=1):
    """A computer's text screen as a picture: the border round the paper, then lines down from its top, each a string
    in the 2x3 font (in ink) or (text, colour, big), big picking the 3x5 font where it fits across the paper, as many
    as fit; cursor: a block's colour, the size of its letters, on the line after them, or after the last one's text if
    it fits there inside the paper. The cursor blinks while the screen plays."""
    def picture(x, y, w, h, t=0.0, length=0.0):
        ops = [R(x, y, w, h, border), R(x + bw, y + bh, w - 2 * bw, h - 2 * bh, paper)]
        tx, ty, tw, bottom, right = x + bw + 1, y + bh + top, w - 2 * bw - 2, y + h - bh, x + w - bw
        big, last = False, None
        for line in lines:
            text, colour, big = (line, ink, False) if isinstance(line, str) else (tuple(line) + (False,))[:3]
            big = big and tx + font.measure(text) <= right
            if ty + (5 if big else 3) > bottom:
                break
            ops.append(T(tx, ty, text, colour) if big else MINI(tx, ty, text, colour, maxw=tw))
            last = (ty, (font.measure(text) if big else _mini_width(text)))
            ty += 6 if big else 4
        if cursor and video.blink(t, length):
            cw, ch = (3, 5) if big else (2, 3)
            if ty + ch <= bottom:
                ops.append(R(tx, ty, cw, ch, cursor))
            elif last and tx + last[1] + 1 + cw <= right:
                ops.append(R(tx + last[1] + 1, last[0], cw, ch, cursor))
        return ops
    picture.moves = bool(cursor)
    return picture


def _mini_width(s):
    return sum(len(_MINI.get(ch.upper(), _MINI[' '])[0]) + 1 for ch in s) - 1 if s else 0


def krow(width, *runs):
    """A row of keys as key_rows takes it, width units long: runs of (x, how many, each one's width, its character),
    the keys of a run a unit apart."""
    row = ['.'] * width
    for x, n, kw, ch in runs:
        for i in range(n):
            for j in range(kw):
                if 0 <= x + i * (kw + 1) + j < width:
                    row[x + i * (kw + 1) + j] = ch
    return ''.join(row)


# -- the portable television ------------------------------------------------------------------------------------------
TV_SILVER, TV_PANEL = '#AEB2B8', '#1A1A1D'


def television(parent, cx, y, cz, picture, w=36, h=28, d=14, name='tv', cabinet=TV_SILVER, panel=TV_PANEL,
               wood=False):
    """A made-up 1980s portable: a silver cabinet with a black front, the screen on its left, a strip of controls on
    its right, a carrying handle on top; or (wood) the American set of the time, its cabinet woodgrain round the
    black front and no handle, two units bigger each way for its frame. picture(x, y, w, h) gives the screen's paint at
    rest, 26 x 20 pixels. Returns its part, with .screen = (x0, y0, x1, y1, z) as parts.crt has it."""
    tv = parent.part(name, (cx, y, cz))
    m = 3 if wood else 2
    w, h = (w + 2, h + 2) if wood else (w, h)
    sw, sh = w - 2 * m - 6, h - 2 * m - 4
    cabinet = '#6E4224' if wood else cabinet
    face = ([WOOD(0, 0, w, h, cabinet)] if wood else []) + [R(m - 1, m - 1, w - 2 * m + 2, h - 2 * m + 2, panel)]
    # the glass (its corners rounded), the knobs, the speaker and the badge
    face.append(PICTURE(m, m, sw, sh, picture, corners=panel))
    kx = w - m - 5
    face += [BTN(kx, m + 1, '#5A5C62', 4), BTN(kx, m + 7, '#5A5C62', 4), DOTS(kx, m + 13, 4, 7, '#050506'),
             MINI(m + 1, h - m - 3, 'ODYSSEY', '#C8CCD2'), LED(kx + 3, h - m - 3, '#5A1410')]
    front_d = 5
    grain = [WOOD(0, 0, 40, 40, cabinet)] if wood else []
    tv.box((cx - w / 2, y, cz - front_d), (cx + w / 2, y + h, cz), cabinet, name=f'{name}_front', front=face,
           top=grain, left=grain, right=grain)
    bw, bh = w * 0.72, h * 0.78
    tv.box((cx - bw / 2, y + 0.5, cz - d), (cx + bw / 2, y + 0.5 + bh, cz - front_d), cabinet, name=f'{name}_back',
           back=[VENTS(2, 2, round(bw) - 4, round(bh) - 4, 'base-1.2', period=2)], flat=('left', 'right', 'top'))
    if not wood:
        for k, hx in enumerate((cx - w / 2 + 5, cx + w / 2 - 6)):
            tv.box((hx, y + h, cz - 3.5), (hx + 1, y + h + 2, cz - 1.5), '#7E8288', name=f'{name}_post{k}')
        tv.box((cx - w / 2 + 4.5, y + h + 2, cz - 3.5), (cx + w / 2 - 4.5, y + h + 3, cz - 1.5), '#2A2B30',
               name=f'{name}_handle')
    x0 = cx - w / 2 + m
    y1 = y + h - m
    tv.screen = (x0, y1 - sh, x0 + sw, y1, cz)
    return tv


def monitor(parent, cx, y, cz, picture, sw=26, sh=20, d=16, case='#3A3B3E', bezel='#1C1C1F', name='monitor',
            border=3, chin=4, controls=None, back=None):
    """A monitor standing on y facing +z: its case round the bezel and the glass (sw x sh pixels, picture(x, y, w, h)
    its paint at rest), border pixels each side and above, chin pixels more below for the controls' paint (ops placed
    from the chin's top left), the back narrower. Returns its part, with .screen as television()'s."""
    mon = parent.part(name, (cx, y, cz))
    w, h = sw + 2 * border, sh + 2 * border + chin
    face = [R(border - 1, border - 1, sw + 2, sh + 2, bezel), PICTURE(border, border, sw, sh, picture, corners=bezel)]
    if controls:
        cy0 = border + sh + 1
        face += [op for op in controls(cy0, w)]
    mon.box((cx - w / 2, y, cz - 6), (cx + w / 2, y + h, cz), case, name=f'{name}_front', front=face)
    bw, bh = w * 0.74, h * 0.74
    mon.box((cx - bw / 2, y + 0.5, cz - d), (cx + bw / 2, y + 0.5 + bh, cz - 6), back or case, name=f'{name}_back',
            back=[VENTS(2, 2, round(bw) - 4, round(bh) - 4, 'base-1.2', period=2)], flat=('left', 'right', 'top'))
    x0, y1 = cx - w / 2 + border, y + h - border
    mon.screen = (x0, y1 - sh, x0 + sw, y1, cz)
    return mon


def floppy525(parent, name, cx, y, cz, colour='#1E1E22', label='#F2F0E8', stripe='#3050B0', standing=True):
    """A 5.25-inch floppy, 11 units square: its label, its hub's hole and its read slot, standing on its edge facing +z
    (to slide into a drive's slot) or lying flat."""
    part = parent.part(name, (cx, y, cz))
    ops = [R(2, 1, 7, 3, label), H(2, 2, 7, stripe), C(5.5, 6.5, 1.6, '#4A4A50'), C(5.5, 6.5, 0.7, colour),
           R(5, 8, 1, 3, '#6A5A48')]
    if standing:
        part.box((cx - 5.5, y, cz - 0.2), (cx + 5.5, y + 11, cz + 0.2), colour, name=f'{name}_disk', rim=False,
                 front=ops, flat=('left', 'right', 'top', 'bottom', 'back'))
    else:
        part.box((cx - 5.5, y, cz - 5.5), (cx + 5.5, y + 0.4, cz + 5.5), colour, name=f'{name}_disk', rim=False,
                 top=ops, flat=('left', 'right', 'front', 'bottom', 'back'))
    return part


# -- pictures and figures that come and go on a screen ----------------------------------------------------------------
def overlay(display, name, picture=None, area=None, layer=0, colour='#000000'):
    """A picture over the screen of display (a part with .screen), or over area = (x, y, w, h) of it in pixels from
    its top left, drawn into the screen's video while a clip shows it (c.show(o, spans, o.out)). Pictures on higher
    layers are drawn over lower ones, so they can be shown together. picture(x, y, w, h) gives its paint; without one
    it's a plain colour."""
    x0, y0, x1, y1, z = display.screen
    px, py, pw, ph = area or (0, 0, round(x1 - x0), round(y1 - y0))
    part = display.part(name, (x0 + px + pw / 2, y1 - py - ph / 2, z))
    part.virtual, part.out = True, (0, 0, 1)
    display.screen_layers.append(video.Overlay(part, picture, (px, py, pw, ph), layer, colour))
    return part


def figure(display, name, rows, pal, px, py, layer=12, depth=0.3):
    """A figure of one box a pixel over the screen of display, its top left at (px, py) pixels from the screen's top
    left, hidden behind the glass at rest: .show is the part a clip shows (c.show(f.show, spans, f.out)), and the
    returned part (its child) is the one to move. Its layer stands it in front of the overlays below it."""
    x0, y0, x1, y1, z = display.screen
    holder = display.part(f'{name}_on', (x0 + px, y1 - py, z))
    fig = parts.pixels(holder, name, rows, pal, x0 + px, y1 - py, z - 0.34, depth=depth)
    fig.show, fig.out = holder, (0, 0, 0.38 + 0.05 * layer)
    return fig


def sprite(display, name, rows, pal, bg, px, py, layer=12):
    """A flat figure drawn into the screen's video, its top left at (px, py) pixels from the screen's top left, shown
    as figure()'s is (c.show(f.show, spans, f.out)) and moved by the returned part's offsets. bg was the colour round
    it when it was a box of its own; drawn into the picture, it needs none."""
    x0, y0, x1, y1, z = display.screen
    w, h = max(len(r) for r in rows), len(rows)
    holder = display.part(f'{name}_on', (x0 + px, y1 - py, z))
    fig = holder.part(name, (x0 + px + w / 2, y1 - py - h, z))
    holder.virtual = fig.virtual = True
    fig.show, fig.out = holder, (0, 0, 1)
    display.screen_layers.append(video.Sprite(holder, fig, rows, pal, px, py, layer))
    return fig


def flicker(c, parts_, t0, t1, period):
    """Shows parts_ in turn, one at a time, every period from t0 to t1 (a loading border's stripes, a drive's lamp)."""
    spans = {p: [] for p in parts_}
    n = max(1, round((t1 - t0) / period))
    for k in range(n):
        p = parts_[k % len(parts_)]
        on, off = t0 + k * period, min(t1, t0 + (k + 1) * period)
        if spans[p] and abs(spans[p][-1][1] - on) < 1e-6:
            spans[p][-1] = (spans[p][-1][0], off)
        else:
            spans[p].append((on, off))
    for p, s in spans.items():
        if s:
            c.show(p, s, p.out)


def side_trip(c, part, t0, dur, clear, up=9, lean=4, spin=(360, 0, 0)):
    """Media pulled clear of a slot in a machine's side (clear: the offset that frees it), tossed up and back over
    the machine with a spin, and pushed home again: leaning back over the machine keeps it in sight, as the card is
    framed to its size at rest."""
    cx, cy, cz = clear
    back = -lean if cx > 0 else (lean if cx < 0 else 0)
    c.path(part, t0, dur, [clear, (cx + back, cy + up, cz), clear])
    c.curve(part, 'rotation', t0 + dur * 0.25, dur * 0.5, lambda u: tuple(s * inout(u) for s in spin))
    return t0 + dur


# -- keyboards whose rows a clip can press ----------------------------------------------------------------------------
def key_rows(parent, name, x0, y, zf, rows, pal, depth=2, pitch=3, h=0.6):
    """Rows of keys standing on a deck at y, the front row's front edge at zf and each row behind the last by pitch:
    each row a string, one character a unit across from x0, looked up in pal (leading dots move a row along; other
    dots are the gaps between its keys, pal['.']). Each row is a box of its own part, so a clip can press the rows in
    a wave. Returns the parts, front first."""
    out = []
    dark = {k: (v, -1.2) for k, v in pal.items()}
    for i, row in enumerate(rows):
        lead = len(row) - len(row.lstrip('.'))
        body = row.strip('.')
        xa, xb = x0 + lead, x0 + lead + len(body)
        zb = zf - i * pitch
        part = parent.part(f'{name}{i}', ((xa + xb) / 2, y, zb - depth / 2))
        part.box((xa, y + 0.02, zb - depth), (xb, y + 0.02 + h, zb), pal[body[0]], name=f'{name}{i}_keys', rim=False,
                 top=[S(0, 0, [body] * round(depth), pal)], front=[S(0, 0, [body], dark)],
                 flat=('left', 'right', 'back'))
        part.kind = 'button'   # a row of keys, pressed into its deck (check.py lets it go a little way)
        out.append(part)
    return out


def type_on(c, rows, t0, seq, gap=0.12, depth=0.35, dur=0.13):
    """Presses the rows (indices into rows, a tuple for keys held together) one after another from t0."""
    t = t0
    for s in seq:
        for r in (s if isinstance(s, tuple) else (s,)):
            c.press(rows[r], t, depth=depth, dur=dur)
        t += gap
    return t


def wave(c, rows, t0, step=0.07, depth=0.35, dur=0.16, back=False):
    """A ripple across the keyboard: each row pressed a moment after the one in front of it (or behind)."""
    for k, r in enumerate(reversed(rows) if back else rows):
        c.press(r, t0 + k * step, depth=depth, dur=dur)
    return t0 + len(rows) * step + dur


# -- a cassette recorder ----------------------------------------------------------------------------------------------
def recorder(parent, name, cx, y, cz, w=12, d=16, h=4, colour='#2C2C2E', plate='#B4B6BA', label='#F2F0EA',
             reels=False):
    """A cassette recorder lying on y, its front towards +z: a plate on its top, the lid over the cassette's well
    (hinged along its back edge) and five piano keys along its front. Returns its part, with .lid (open it with a
    negative turn about x), .tape (the cassette in the well under it, to leap out while it's open), .play and .stop
    (keys to press) and, with reels, .reels: the two hubs seen through the lid's window, to turn while it plays."""
    rec = parent.part(name, (cx, y, cz))
    x0, z0, z1 = cx - w / 2, cz - d / 2, cz + d / 2
    lz0, lz1 = z0 + 1, z1 - 4.5
    rec.box((x0, y, z0), (x0 + w, y + h, z1), colour, name=f'{name}_body',
            top=[R(1, 1, w - 2, d - 2, plate), R(1, 1, w - 2, round(lz1 - lz0) + 1, '#141416'),
                 H(1, d - 4, w - 2, 'base-1')])
    lid = rec.part(f'{name}_lid', (cx, y + h + 1.2, lz0))
    lw, ld = w - 2, round(lz1 - lz0)
    lid.box((x0 + 1, y + h + 0.02, lz0), (x0 + w - 1, y + h + 1.2, lz1), colour, name=f'{name}_lidbox',
            top=[R(1, 1, lw - 2, ld - 2, '#22242A'), R(2, 2, lw - 4, ld - 4, '#3A3A42'),
                 R(3, 2, lw - 6, 2, label), H(3, 2, lw - 6, '#D05030'), R(3, 5, 1, 2, '#101012'),
                 R(lw - 4, 5, 1, 2, '#101012')])
    tape = rec.part(f'{name}_tape', (cx, y + h + 0.4, (lz0 + lz1) / 2))
    side = [R(1, 1, 6, 3, label), H(1, 1, 6, '#D05030'), R(1, 5, 2, 2, '#E0E0E0'), R(5, 5, 2, 2, '#E0E0E0')]
    tape.box((cx - 4, y + h + 0.05, lz0 + 1.2), (cx + 4, y + h + 0.75, lz1 - 1.2), '#5A5A66', name=f'{name}_cassette',
             rim=False, top=side, bottom=side, flat=('left', 'right', 'back'))
    keys = []
    for k in range(5):
        kx = x0 + 0.9 + k * 2.1
        holder = rec.part(f'{name}_key{k}', (kx + 0.9, y + h, z1 - 2)) if k in (1, 4) else rec
        top = [P(0, 0, '#D03028')] if k == 0 else []
        holder.box((kx, y + h + 0.02, z1 - 3.8), (kx + 1.8, y + h + 1.0, z1 - 0.6), '#202022', name=f'{name}_piano{k}',
                   rim=False, top=top)
        keys.append(holder)
    rec.lid, rec.tape, rec.play, rec.stop = lid, tape, keys[1], keys[4]
    if reels:
        rec.reels = []
        for k, rx in enumerate((x0 + 1 + 3.5, x0 + w - 1 - 3.5)):
            reel = lid.part(f'{name}_reel{k}', (rx, y + h + 1.2, lz0 + 6))
            reel.box((rx - 0.5, y + h + 1.22, lz0 + 5.5), (rx + 0.5, y + h + 1.55, lz0 + 6.5), '#E8E8E8', rim=False,
                     name=f'{name}_hub{k}', flat=('left', 'right', 'front', 'back', 'top', 'bottom'))
            rec.reels.append(reel)
    return rec


def load_tape(c, rec, t0, dur=1.3):
    """STOP/EJECT, the lid up, the cassette leaping out in a flip and dropping back in while it's open, the lid down
    with a clunk."""
    half, hold = 0.225 * dur, 0.55 * dur
    c.press(rec.stop, t0, depth=0.5)
    c.swing(rec.lid, t0 + 0.12, dur, (-72, 0, 0), hold=hold)
    c.pop(rec.tape, t0 + 0.12 + half, hold, (0, 9, 2.5), spin=(360, 0, 0))
    c.squash(rec, t0 + 0.12 + dur, 0.12, 0.35)
    return t0 + 0.12 + dur


# -- the ZX Spectrum --------------------------------------------------------------------------------------------------
ZX = dict(black='#000000', blue='#0000CD', red='#CD0000', magenta='#CD00CD', green='#00CD00', cyan='#00CDCD',
          yellow='#CDCD00', white='#CDCDCD', bblue='#0000FF', bred='#FF0000', bmagenta='#FF00FF', bgreen='#00FF00',
          bcyan='#00FFFF', byellow='#FFFF00', bwhite='#FFFFFF')
ZX_RAINBOW = ('#D8231F', '#F2C81F', '#25A646', '#1E9FD8')


def _zx_rest(x, y, w, h):
    """Just switched on: the white border and paper, the copyright line along the bottom."""
    return [R(x, y, w, h, ZX['white']), MINI(x + 2, y + h - 5, 'C 1982 SINCLAIR RESEARCH LTD', ZX['black'],
                                             maxw=w - 4)]


def _zx_loading(colours, heights, header):
    def picture(x, y, w, h):
        ops = [BANDS(x, y, w, h, colours, heights), R(x + 2, y + 2, w - 4, h - 4, ZX['white'])]
        if header:
            ops.append(MINI(x + 3, y + 3, 'PROGRAM: BLAST', ZX['black'], maxw=w - 6))
        return ops
    return picture


def _zx_title(third):
    """The made-up game's loading screen, a third of its paper at a time: a starry sky and moon, the title, a planet's
    rim of hills."""
    def picture(x, y, w, h):
        if third == 0:
            return [R(x, y, w, h, ZX['black']), C(x + w - 4.5, y + 3, 2.2, ZX['byellow']),
                    C(x + w - 5.3, y + 2.4, 1.2, ZX['black'])] + \
                   [P(x + i, y + j, ZX['bwhite']) for i, j in ((1, 1), (5, 3), (9, 0), (12, 4), (3, 4), (15, 2))]
        if third == 1:
            return [R(x, y, w, h, ZX['blue']), CT(x, y, w, 'BLAST', ZX['bcyan'])]
        return [R(x, y, w, h, ZX['black']), R(x, y + h - 2, w, 2, ZX['green']),
                S(x, y + 1, ['..##.......###....##..', '.####....######..####.', '######..########.#####'],
                  {'#': ZX['magenta']})]
    return picture


@card('zxspectrum')
def zxspectrum(mid):
    m = Model(mid, 'ZX Spectrum', DESK, note='a 48K in front of a portable television; its focused clip types '
              'LOAD "", flashes the border red and cyan, then blue and yellow as the loading screen comes in a third '
              'at a time, flies a ship across it with a hop of joy, and resets to the copyright line')
    black, key = '#16161A', '#5A6E74'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -2, _zx_rest)
    spec = desk.part('spectrum', (0, 0, 11))
    plate = [MINI(2, 4, 'SINCLAIR', '#D8D8D8'), MINI(-24, 4, 'ZX SPECTRUM', '#D8D8D8')]
    plate += [DIAG(24 + 2 * k + j, 21, 4, c) for k, c in enumerate(ZX_RAINBOW) for j in (0, 1)]
    # the keywords printed over each key on the plate, a dash of white or red in the gaps between the rows
    for r, (zrow, lead) in enumerate(((16, 3), (13, 2), (10, 1), (7, 0))):
        plate.append(S(1 + lead, zrow - 1, ['ww.' * 10], {'w': '#B8BCC0' if r % 2 else '#C04040'}))
    spec.box((-18, 0, 0), (18, 2, 22), black, name='spec_plate', top=plate)
    spec.box((-18, 2, 0), (18, 4, 4), black, name='spec_hump', front=[H(0, 0, 36, 'base+0.8')])
    rows = key_rows(spec, 'keys', -17, 2, 18, ['...' + 'kk.' * 9 + 'kk', '..' + 'kk.' * 9 + 'kk',
                                                '.' + 'kk.' * 9 + 'kk', 'kk.' * 9 + 'kk'],
                    {'k': key, '.': '#0C0C0E'}, depth=2, pitch=3)
    pilot = [overlay(tv, 'pilot_a', _zx_loading((ZX['red'], ZX['cyan']), (2,), False), layer=0, colour=ZX['red']),
             overlay(tv, 'pilot_b', _zx_loading((ZX['cyan'], ZX['red']), (2,), False), layer=1, colour=ZX['cyan'])]
    data = [overlay(tv, 'data_a', _zx_loading((ZX['blue'], ZX['yellow']), (1, 2, 1, 1, 2), True), layer=2,
                    colour=ZX['blue']),
            overlay(tv, 'data_b', _zx_loading((ZX['yellow'], ZX['blue']), (2, 1, 1, 2, 1), True), layer=3,
                    colour=ZX['yellow'])]
    blank = overlay(tv, 'blank', layer=4, colour=ZX['black'])
    thirds = [overlay(tv, f'third{k}', _zx_title(k), area=(2, 2 + a, 22, b - a), layer=5 + k)
              for k, (a, b) in enumerate(((0, 5), (5, 10), (10, 16)))]
    ship = figure(tv, 'ship', ['..#..', '.###.', '##.##'], {'#': ZX['bwhite']}, 3, 5, layer=9)

    c = m.clip('focused', 5.6)
    # LOAD "" and ENTER: J, then SYMBOL SHIFT and P twice, then ENTER
    type_on(c, rows, 0.15, (1, (0, 2), (0, 2), 1), gap=0.17)
    c.squash(spec, 0.68, 0.06, 0.3)
    flicker(c, pilot, 1.0, 1.9, 0.12)
    flicker(c, data, 1.9, 3.75, 0.06)
    for k, t in enumerate((2.25, 2.75, 3.25)):
        c.show(thirds[k], [(t, 4.65)], thirds[k].out)
    c.show(blank, [(3.75, 4.8)], blank.out)
    c.show(ship.show, [(3.8, 4.6)], ship.out)
    c.path(ship, 3.8, 0.8, [(4, 1, 0), (9, -1, 0), (14, 0, 0)])
    c.hop(spec, 3.85, dur=0.6, height=4, squash=0.16)
    c.wiggle(tv, 4.3, 0.6, amp=(0, 0, 3), cycles=2)
    wave(c, rows, 4.95, step=0.06, depth=0.3)
    return m


# -- the ZX81 ---------------------------------------------------------------------------------------------------------
Z81_PAPER, Z81_INK = '#E6E6E2', '#101010'


def _zx81_rest(x, y, w, h):
    """White, the inverse K cursor waiting at the bottom left."""
    return [R(x, y, w, h, Z81_PAPER), R(x + 1, y + h - 7, 5, 7, Z81_INK), T(x + 2, y + h - 6, 'K', Z81_PAPER)]


def _zx81_typed(x, y, w, h):
    return [R(x, y, w, h, Z81_PAPER), T(x + 1, y + 1, 'LOAD', Z81_INK), T(x + 17, y + 1, '"', Z81_INK),
            R(x + 21, y, 5, 7, Z81_INK), T(x + 22, y + 1, 'L', Z81_PAPER)]


def _zx81_game(x, y, w, h):
    """The made-up game in the ZX81's blocks: its title in inverse along the top, a walled field with blocks in it."""
    ops = [R(x, y, w, h, Z81_PAPER), R(x, y, w, 7, Z81_INK), T(x + 1, y + 1, 'BLOX', Z81_PAPER),
           MINI(x + 18, y + 2, '42', Z81_PAPER), F(x, y + 8, w, h - 8, Z81_INK)]
    ops += [R(x + i, y + j, 2, 2, Z81_INK) for i, j in ((4, 10), (11, 12), (18, 10), (21, 14), (7, 14))]
    return ops


@card('zx81')
def zx81(mid):
    m = Model(mid, 'ZX81', DESK, note='the little black ZX81, its 16K RAM pack in its back, in front of a portable '
              'television; its focused clip types LOAD "" on the membrane, loads through flickering bands into a '
              'game, until the RAM pack wobbles and the screen crashes; a thump and it starts again')
    black = '#232325'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -3, _zx81_rest)
    zx = desk.part('zx81', (0, 0, 18))
    zx.box((-15, 0, 6), (15, 4.5, 15), black, name='zx81_back',
           top=[MINI(2, 1, 'SINCLAIR', '#3E3E44'), T(2, 4, 'ZX81', '#E8562A')])
    zx.box((-15, 0, 15), (15, 2, 30), black, name='zx81_front')
    membrane = zx.part('membrane', (0, 2, 22.5))
    keys = [R(0, 0, 30, 14, '#141416')]
    for r in range(4):
        for k in range(10):
            keys += [R(1 + 3 * k, 1 + 3 * r, 2, 2, '#CFCFCB'), P(1 + 3 * k, 1 + 3 * r, '#2A2A2A')]
            if (k + r) % 3 == 0:
                keys.append(P(1 + 3 * k, 3 + 3 * r, '#C84030'))
    membrane.box((-15, 2.02, 15.5), (15, 2.42, 29.5), '#141416', name='zx81_membrane', rim=False, top=keys,
                 flat=('left', 'right', 'back'))
    ram = zx.part('rampack', (0, 2.5, 6))
    ram.box((-6, 0.5, 0.5), (6, 7, 6), '#1C1C1E', name='rampack_case', top=[MINI(2, 1, '16K RAM', '#5A5A62')],
            front=[H(1, 1, 10, 'base+1')], back=[VENTS(2, 1, 8, 4, 'base-1', period=2)])
    typed = overlay(tv, 'typed', _zx81_typed, area=(0, 13, 26, 7), layer=0, colour=Z81_PAPER)
    bands = [overlay(tv, 'bands_a', lambda x, y, w, h: [BANDS(x, y, w, h, (Z81_INK, Z81_PAPER), (1, 2, 1, 3, 2, 1))],
                     layer=1),
             overlay(tv, 'bands_b', lambda x, y, w, h: [BANDS(x, y, w, h, (Z81_PAPER, Z81_INK), (2, 1, 3, 1, 1, 2))],
                     layer=2)]
    game = overlay(tv, 'game', _zx81_game, layer=3, colour=Z81_PAPER)
    glitch = overlay(tv, 'glitch', lambda x, y, w, h: [NOISE(x, y, w, h, (Z81_INK, Z81_PAPER, '#808080', Z81_INK))],
                     layer=5)
    runner = sprite(tv, 'runner', ['.#.', '###', '#.#'], {'#': Z81_INK}, Z81_PAPER, 2, 16, layer=4)

    c = m.clip('focused', 5.4)
    for t in (0.12, 0.32, 0.5, 0.68, 0.9):
        c.press(membrane, t, depth=0.22, dur=0.12)
    c.show(typed, [(0.3, 1.0)], typed.out)
    flicker(c, bands, 1.0, 2.3, 0.07)
    c.show(game, [(2.3, 4.45)], game.out)
    c.show(runner.show, [(2.3, 3.6)], runner.out)
    c.path(runner, 2.35, 1.2, [(5, 0, 0), (9, 3, 0), (15, 3, 0), (20, 0, 0)])
    c.wiggle(ram, 3.15, 1.0, amp=(14, 0, 9), cycles=3)
    c.shake(tv, 3.6, 0.5, amp=(0.4, 0, 0))
    c.show(glitch, [(3.6, 4.45)], glitch.out)
    c.hop(zx, 4.05, dur=0.5, height=3, squash=0.2)
    c.squash(ram, 4.55, 0.12, 0.35)
    return m


# -- the ZX Spectrum Next ---------------------------------------------------------------------------------------------
NEXT_STRIPES = ('#D9383F', '#E8C23A', '#6DBE45', '#2FB5E3')


def _next_menu(sel):
    """NextZXOS's menu: a window, its black title bar with the stripes, the options with one picked."""
    def picture(x, y, w, h):
        ops = [R(x, y, w, h, ZX['white']), R(x + 2, y + 2, w - 4, h - 4, ZX['black']),
               R(x + 3, y + 7, w - 6, h - 10, ZX['bwhite']), MINI(x + 4, y + 3, 'NEXTZXOS', ZX['bwhite'])]
        ops += [DIAG(x + w - 10 + 2 * k + j, y + 6, 4, c) for k, c in enumerate(NEXT_STRIPES) for j in (0, 1)]
        ops.append(R(x + 3, y + 8 + 3 * sel, w - 6, 3, ZX['bcyan']))
        for k, item in enumerate(('BROWSER', 'COMMAND LINE', 'CALCULATOR')):
            ops.append(MINI(x + 4, y + 8 + 3 * k, item, ZX['black'], maxw=w - 8))
        return ops
    return picture


def _next_files(x, y, w, h):
    ops = [R(x, y, w, h, ZX['blue']), R(x + 1, y + 1, w - 2, 4, ZX['bwhite']),
           MINI(x + 2, y + 1, 'BROWSER', ZX['black'])]
    for k, name in enumerate(('GAMES/', 'DEMOS/', 'NEXUS.NEX', 'TOOLS/')):
        if k == 2:
            ops.append(R(x + 1, y + 6 + 3 * k, w - 2, 3, ZX['byellow']))
        ops.append(MINI(x + 2, y + 6 + 3 * k, name, ZX['black'] if k == 2 else ZX['bwhite'], maxw=w - 4))
    return ops


def _next_game(x, y, w, h):
    """The made-up game in the Next's many colours: a dusk sky in bands, a sun, the title, a city's skyline."""
    ops = [BANDS(x, y, w, h, ('#200840', '#401060', '#702080', '#B03870', '#E06050', '#F09040'), (2, 2, 2, 2, 2, 2))]
    ops += [C(x + w / 2, y + 12, 3.5, '#FFD060'), CT(x, y + 2, w, 'NEXUS', '#FFFFFF')]
    ops.append(S(x, y + h - 4, ['#..##...#.###..##..#..', '#.###.#.#####.###.##.#', '######################',
                                 '######################'], {'#': '#101020'}))
    return ops


@card('zxnext')
def zxnext(mid):
    m = Model(mid, 'ZX Spectrum Next', DESK, note='the slim black Next, its stripes running over its right end, in '
              'front of a portable television; its focused clip pops the SD card out of its side in a spin and back, '
              'steps down the menu to the browser and into a game, and shimmies')
    black, key = '#1F2126', '#2B2C30'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -3, _next_menu(0))
    nx = desk.part('next', (0, 0, 10))
    # the panel right of the keys carries their rows on as bands, the stripes in the grooves between them
    top = [MINI(1, 0, 'SINCLAIR', '#3C3E46'), MINI(14, 0, 'ZX SPECTRUM NEXT', '#D23B2A', maxw=18)]
    top += [R(31, 3 + 3 * k, 9, 1, c) for k, c in enumerate(NEXT_STRIPES)]
    nx.box((-20, 0, 2), (20, 2, 18), black, name='next_case', top=top,
           right=[V(12 - 3 * k, 0, 2, c) for k, c in enumerate(NEXT_STRIPES)])
    pal = {'k': key, 'w': '#E6E6E6', '.': '#15161A'}
    rows = key_rows(nx, 'keys', -19, 2, 17, [krow(29, (1, 1, 6, 'k'), (8, 1, 13, 'k'), (22, 1, 6, 'k')),
                                                krow(29, (0, 1, 4, 'k'), (5, 7, 2, 'k'), (26, 1, 3, 'k')),
                                                krow(29, (0, 1, 3, 'k'), (4, 7, 2, 'k'), (25, 1, 4, 'k')),
                                                krow(29, (0, 10, 2, 'k')), krow(29, (1, 9, 2, 'k'))],
                    pal, depth=2, pitch=3)
    sd = nx.part('sd', (-21, 1, 6.5))
    sd.box((-23, 0.8, 4), (-19.5, 1.2, 9), '#2A3A9A', name='sd_card', rim=False,
           top=[R(0, 0, 4, 2, '#F0F0F4'), H(0, 4, 4, '#C8A040')], bottom=[R(0, 0, 4, 5, '#F0F0F4')],
           flat=('left', 'right', 'front', 'back'))
    menu2 = overlay(tv, 'menu2', _next_menu(1), layer=0)
    files = overlay(tv, 'files', _next_files, layer=1, colour=ZX['blue'])
    game = overlay(tv, 'game', _next_game, layer=2, colour='#401060')
    hero = figure(tv, 'hero', ['.##.', '####', '.##.', '#..#'], {'#': '#40E0FF'}, 6, 11, layer=4)

    c = m.clip('focused', 5.4)
    c.pop(sd, 0.1, 1.1, (7, 13, 3), spin=(360, 0, 0))
    c.squash(nx, 1.2, 0.08, 0.3)
    type_on(c, rows, 1.4, (2, 2), gap=0.35)
    c.show(menu2, [(1.5, 1.95)], menu2.out)
    c.show(files, [(1.95, 2.6)], files.out)
    type_on(c, rows, 2.45, (2,))
    c.show(game, [(2.6, 4.7)], game.out)
    c.show(hero.show, [(2.7, 4.6)], hero.out)
    for k, t in enumerate((2.8, 3.4, 4.0)):
        c.hop(hero, t, dur=0.5, height=5, squash=0.0)
        c.press(rows[0], t, depth=0.35)
    c.path(hero, 2.8, 1.8, [(4, 0, 0), (8, 0, 0), (12, 0, 0)])
    wave(c, rows, 4.45, step=0.05, depth=0.3, back=True)
    c.wiggle(nx, 4.6, 0.7, amp=(0, 7, 0), cycles=2)
    return m


# -- the VIC-20 -------------------------------------------------------------------------------------------------------
VIC = dict(black='#000000', white='#FFFFFF', red='#B61F21', cyan='#4DF0FF', purple='#B43FFF', green='#44E237',
           blue='#1A34FF', yellow='#DCD14E', orange='#CA5400')


def _vic_title(x, y, w, h):
    """The made-up game: its title over rows of invaders from nowhere, a green ground."""
    ops = [R(x, y, w, h, VIC['black']), CT(x, y + 1, w, 'ZAP!', VIC['yellow'])]
    for j, colour in enumerate((VIC['red'], VIC['purple'])):
        ops += [S(x + 3 + 5 * i, y + 8 + 4 * j, ['#.#', '###'], {'#': colour}) for i in range(4)]
    ops.append(R(x, y + h - 1, w, 1, VIC['green']))
    return ops


@card('vic20')
def vic20(mid):
    m = Model(mid, 'VIC-20', DESK, note='the cream breadbin with its brown keys and tan function keys, a cartridge in '
              'its back, in front of a portable television; its focused clip pulls the cartridge out in a spin and '
              'plugs it back with a thump, switches on to the game and plays it on f1, Z, X and the space bar')
    case, key, tan, gap = '#E9E2CB', '#4A382D', '#C49A62', '#2A221C'
    desk = m.part('desk', (0, 0, 0))
    rest = text_screen(VIC['cyan'], VIC['white'], VIC['blue'],
                       ['**** CBM BASIC V2 ****', ('READY.', VIC['blue'], True)], bw=2, bh=2, cursor=VIC['blue'])
    tv = television(desk, -2, 0, -5, rest)
    vic = desk.part('vic', (0, 0, 13))
    top = [R(1, 8, 32, 15, gap), R(33, 11, 4, 12, gap), R(1, 4, 9, 5, '#141416'), P(3, 5, '#5080E0'),
           P(4, 5, '#5080E0'), P(3, 6, '#5080E0'), P(5, 6, '#E04030'), P(3, 7, '#5080E0'), P(4, 7, '#5080E0'),
           R(10, 3, 24, 7, '#C4AA70'), T(11, 4, 'VIC 20', '#2A2418'), LED(35, 5, '#E83020', 2, 1)]
    vic.box((-19, 0, 1), (19, 3.5, 25), case, name='vic_deck', top=top, front=[H(1, 1, 36, 'base-0.6')])
    vic.box((-19, 3.5, 1), (19, 5, 4), case, name='vic_back', top=[VENTS(1, 0, 36, 3, 'base-0.8', period=2)])
    rows = key_rows(vic, 'keys', -18, 3.5, 24, [krow(36, (7, 1, 17, 'k')),
                                                 krow(36, (3, 9, 2, 'k'), (33, 1, 2, 't')),
                                                 krow(36, (2, 10, 2, 'k'), (33, 1, 2, 't')),
                                                 krow(36, (1, 10, 2, 'k'), (33, 1, 2, 't')),
                                                 krow(36, (0, 11, 2, 'k'), (33, 1, 2, 't'))],
                    {'k': key, 't': tan, '.': gap}, depth=2, pitch=3)
    cart = vic.part('cart', (-10, 1.4, 2))
    cart.box((-15, 1.4, -3.5), (-5, 3.2, 2), '#EFEBE0', name='cart_case',
             top=[LABEL(1, 1, 8, 4, bg='#F8F0D8', art=('#3050C0', '#F0C030', '#3A9A40'))])
    black = overlay(tv, 'off', layer=0, colour=VIC['black'])
    title = overlay(tv, 'title', _vic_title, layer=1)
    ship = sprite(tv, 'ship', ['.#.', '###'], {'#': VIC['cyan']}, VIC['black'], 4, 17, layer=3)

    c = m.clip('focused', 5.2)
    # the television stands just behind the cartridge: it's pulled only clear of the port and flipped over the top
    # (a spin about the upright would swing its back into the television)
    c.tween(cart, 'position', 0.1, 0.16, (0, 0, -1.2))
    c.pop(cart, 0.26, 1.0, (0, 10, 0), spin=(360, 0, 0))
    c.tween(cart, 'position', 1.26, 0.12, (0, 0, 1.2), ease='in')
    c.squash(vic, 1.38, 0.12, 0.4)
    c.show(black, [(1.45, 1.7)], black.out)
    c.show(title, [(1.7, 4.6)], title.out)
    c.show(ship.show, [(1.9, 4.5)], ship.out)
    type_on(c, rows, 1.95, (4, 1, 1, 0, 1, 0), gap=0.28)
    c.path(ship, 2.0, 2.2, [(6, 0, 0), (12, 0, 0), (17, 0, 0), (8, 0, 0)])
    wave(c, rows, 4.55, step=0.06, depth=0.3)
    c.hop(vic, 4.6, dur=0.5, height=2.5, squash=0.12)
    return m


# -- the Plus/4 -------------------------------------------------------------------------------------------------------
TED = dict(border='#B8B8B8', paper='#EEEEEE', ink='#101010')


def _plus4_title(x, y, w, h):
    """The made-up game: a ringed planet in a purple sky, its title over it."""
    ops = [BANDS(x, y, w, h, ('#200838', '#381058', '#502070', '#702888'), (5, 5, 5, 5)),
           C(x + w / 2, y + 12, 4.5, '#E08A30'), R(x + w // 2 - 8, y + 12, 16, 1, '#F0D070'),
           CT(x, y + 1, w, 'ORBIT', '#F8E8A0')]
    ops += [P(x + i, y + j, '#FFFFFF') for i, j in ((2, 8), (22, 6), (5, 17), (20, 16), (15, 9))]
    return ops


@card('plus4')
def plus4(mid):
    m = Model(mid, 'Commodore Plus/4', DESK, note='the dark Plus/4 with its cream keys and cooling fins, its 1531 '
              'Datassette at its right, in front of a portable television; its focused clip ejects the cassette in a '
              'flip and back, types LOAD, plays the tape through SEARCHING and FOUND to the game, and stops')
    case, key, fkey, gap = '#2A2A2D', '#E6E1D2', '#A9A9A6', '#1E1E20'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -4, text_screen(TED['border'], TED['paper'], TED['ink'],
                                                  ['COMMODORE BASIC V3.5', '3-PLUS-1 ON KEY F1',
                                                   ('READY.', TED['ink'], True)]))
    p4 = desk.part('plus4', (-5, 0, 12))
    top = [R(1, 5, 34, 18, gap)] + [R(2 + 4 * k, 5, 3, 1, fkey) for k in range(4)]
    p4.box((-23, 0, 1), (13, 3, 24), case, name='plus4_deck', top=top)
    p4.box((-23, 3, 1), (13, 4.5, 6), case, name='plus4_back',
           top=[VENTS(1, 0, 34, 5, 'base-1', period=2, vertical=True), R(2, 1, 12, 3, case),
                STRIPES(2, 1, 4, ['#D04040', '#F0D040', '#40A040'], 1), MINI(7, 1, 'PLUS/4', '#D8D8D8')])
    rows = key_rows(p4, 'keys', -22, 3, 23, [krow(34, (5, 1, 15, 'k')),
                                              krow(34, (2, 8, 2, 'k'), (30, 1, 2, 'k')),
                                              krow(34, (1, 8, 2, 'k'), (27, 1, 2, 'k'), (32, 1, 2, 'k')),
                                              krow(34, (1, 8, 2, 'k'), (30, 1, 2, 'k')),
                                              krow(34, (0, 9, 2, 'k'))],
                    {'k': key, '.': gap}, depth=2, pitch=3)
    rec = recorder(desk, 'datassette', 21, 0, 13, colour='#2C2C2E', plate='#B8BABE', reels=True)
    press = overlay(tv, 'press', text_screen(TED['border'], TED['paper'], TED['ink'], ['PRESS PLAY ON TAPE']), layer=0)
    found = overlay(tv, 'found', text_screen(TED['border'], TED['paper'], TED['ink'],
                                             ['PRESS PLAY ON TAPE', 'OK', '', 'SEARCHING', 'FOUND ORBIT']), layer=1)
    blank = overlay(tv, 'blank', layer=2, colour=TED['border'])
    title = overlay(tv, 'title', _plus4_title, layer=3)
    moon = figure(tv, 'moon', ['.#.', '###', '.#.'], {'#': '#C8F0FF'}, 3, 3, layer=5)

    c = m.clip('focused', 5.8)
    load_tape(c, rec, 0.1, dur=1.2)
    type_on(c, rows, 1.55, (2, 3, 2, 2, 1), gap=0.1)
    c.show(press, [(2.05, 2.5)], press.out)
    c.tween(rec.play, 'position', 2.35, 0.12, (0, -0.6, 0))
    c.tween(rec.play, 'position', 4.85, 0.12, (0, 0.6, 0))
    c.show(found, [(2.5, 3.0)], found.out)
    c.show(blank, [(3.0, 3.45)], blank.out)
    for reel in rec.reels:
        c.turn(reel, 2.45, 2.4, (0, -720, 0), ease='linear')
    c.show(title, [(3.45, 5.2)], title.out)
    c.show(moon.show, [(3.5, 5.15)], moon.out)
    c.path(moon, 3.55, 1.5, [(6, 5, 0), (14, 8, 0), (18, 3, 0), (9, 0, 0)])
    type_on(c, rows, 3.7, (1, 2, 0, 2, 1, 0), gap=0.2)
    c.press(rec.stop, 4.8, depth=0.5)
    wave(c, rows, 5.0, step=0.05, depth=0.3, back=True)
    c.hop(p4, 5.15, dur=0.45, height=2, squash=0.1)
    return m


# -- the Electron -----------------------------------------------------------------------------------------------------
def _electron_title(x, y, w, h):
    """The made-up game in Mode 2's eight colours: a cave's jagged roof and floor, its title, a gem."""
    ops = [R(x, y, w, h, '#000000'), CT(x, y + 7, w, 'CAVE', '#FFFF00')]
    ops.append(S(x, y, ['######################', '#.##.###.#.####.##.###', '..#...#.....#....#..#.'],
                 {'#': '#FF0000'}))
    ops.append(S(x, y + h - 3, ['..#...#..#...#.#...#..', '.###.###.##..###.##.#.', '######################'],
                 {'#': '#FF0000'}))
    return ops


@card('electron')
def electron(mid):
    m = Model(mid, 'Acorn Electron', DESK, note='the cream Electron with a Plus 1 on its back, a ROM cartridge in its '
              'slot, in front of a portable television; its focused clip flips the cartridge up out of its slot and '
              'back in, presses CTRL and BREAK, and plays the game')
    case, key, band = '#E4DCC6', '#ECE6D4', '#3B4038'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -4, text_screen('#000000', '#000000', '#F0F0F0',
                                                  ['ACORN ELECTRON', '', 'BASIC', ('>', '#F0F0F0', True)],
                                                  cursor='#F0F0F0'))
    el = desk.part('electron', (0, 0, 15))
    top = [R(1, 0, 36, 4, band), MINI(2, 1, 'ACORN', '#F0F0EC'), MINI(14, 1, 'ELECTRON', '#F0F0EC'),
           P(12, 1, '#6EC83C'), P(12, 2, '#6EC83C'), R(1, 5, 36, 15, '#5A5448')]
    el.box((-19, 0, 5), (19, 3, 25), case, name='electron_deck', top=top)
    rows = key_rows(el, 'keys', -18, 3, 24, [krow(36, (8, 1, 18, 'k')), krow(36, (3, 10, 2, 'k')),
                                              krow(36, (1, 11, 2, 'k')), krow(36, (0, 11, 2, 'k'), (33, 1, 2, 'r')),
                                              krow(36, (1, 10, 2, 'k'), (33, 1, 2, 'r'))],
                    {'k': key, 'r': '#C8C0A8', '.': '#5A5448'}, depth=2, pitch=3)
    plus1 = desk.part('plus1', (0, 0, 2))
    plus1.box((-19, 0, -1), (19, 5.5, 5), case, name='plus1_case',
              top=[MINI(2, 2, 'PLUS 1', '#968C78'), SLOT(21, 2, 7, 2), SLOT(29, 2, 7, 2)])
    cart = plus1.part('rom', (5.5, 5.5, 2.0))
    cart.box((2, 2.5, 1.3), (9, 8.5, 2.7), '#3A3A42', name='rom_case',
             front=[LABEL(1, 1, 5, 4, bg='#F0E8D0', art=('#E04030', '#F0D040', '#3050C0'))])
    title = overlay(tv, 'title', _electron_title, layer=0)
    gem = sprite(tv, 'gem', ['.#.', '###', '.#.'], {'#': '#00FFFF'}, '#000000', 3, 13, layer=2)

    c = m.clip('focused', 5.0)
    c.pop(cart, 0.1, 1.1, (0, 11, 1), spin=(0, 360, 0))
    c.squash(plus1, 1.2, 0.14, 0.4)
    type_on(c, rows, 1.55, ((2, 4),), gap=0.2, depth=0.4, dur=0.2)
    c.shake(tv, 1.75, 0.3, amp=(0.3, 0, 0))
    c.show(title, [(1.85, 4.4)], title.out)
    c.show(gem.show, [(2.0, 4.35)], gem.out)
    c.path(gem, 2.05, 2.2, [(5, 0, 0), (9, -1, 0), (14, 0, 0), (18, -1, 0)])
    type_on(c, rows, 2.3, (1, 0, 1, 3, 0, 1), gap=0.33)
    # a gentle landing: squashed any wider, the Electron's back would press into the Plus 1 it's plugged into
    c.hop(el, 4.4, dur=0.5, height=2.5, squash=0.1)
    return m


# -- the Dragon 32 and the Tano Dragon --------------------------------------------------------------------------------
VDG = dict(green='#22DD22', dark='#0A3A0A', black='#000000', yellow='#FFFF40', blue='#3040FF', red='#FF3030',
           buff='#F0F0E0', orange='#FF8020', cyan='#40FFFF', magenta='#FF40FF')
DRAGON_LETTERS = ('#DC2828', '#F0821E', '#F0D228', '#3CAA3C', '#2878DC', '#8C3CB4')


def _dragon_title(x, y, w, h):
    """The made-up game in the VDG's blocks: a moon over blocky hills, its title."""
    ops = [R(x, y, w, h, VDG['black']), R(x + 1, y + 1, w - 2, 9, VDG['blue']), C(x + 19, y + 4, 2.2, VDG['buff']),
           CT(x, y + 3, w - 6, 'DRAKE', VDG['yellow'])]
    ops.append(S(x + 1, y + 10, ['.....##.....##.....##.', '...######.######..####', '######################'],
                 {'#': VDG['green']}))
    return ops


def _tano_listing(n):
    return text_screen(VDG['black'], VDG['green'], VDG['dark'], ['10 PRINT"TANO! ";', '20 GOTO 10', 'RUN'][:n], bh=1,
                       cursor=VDG['dark'])


def _tano_run(x, y, w, h):
    ops = [R(x, y, w, h, VDG['black']), R(x + 2, y + 2, w - 4, h - 4, VDG['green'])]
    for j in range(4):
        ops.append(MINI(x + 3 - (j % 2) * 2, y + 3 + 4 * j, 'TANO! TANO! TANO! TANO!', VDG['dark'], maxw=w - 5))
    return ops


def _dragon(mid, tano):
    name = 'Tano Dragon' if tano else 'Dragon 32'
    note = ('the ivory Tano Dragon, DRAGON By TANO on its badge, in front of a portable television; its focused clip '
            'types a two-line program in ripples across the keys and runs it, filling the screen with its greeting, '
            'and shimmies') if tano else \
           ('the beige Dragon 32, its badge in rainbow letters, a cartridge in its right side, in front of a portable '
            'television; its focused clip slides the cartridge out, flips it and slides it back, starts the game and '
            'plays it on the arrow keys')
    m = Model(mid, name, DESK, note=note)
    case, key, well = ('#E2DCC8', '#2A2627', '#1C1A1A') if tano else ('#D9CDAE', '#232325', '#161618')
    desk = m.part('desk', (0, 0, 0))
    boot = ['(C) 1983 DRAGON DATA LTD', '64K BASIC INTERPRETER 1.0'] if tano else \
           ['(C) 1982 DRAGON DATA LTD', '16K BASIC INTERPRETER 1.0']
    tv = television(desk, -2, 0, -6, text_screen(VDG['black'], VDG['green'], VDG['dark'],
                                                  boot + ['(C) BY MICROSOFT', ('OK', VDG['dark'], True)], bh=1,
                                                  cursor=VDG['dark']))
    dr = desk.part('dragon', (0, 0, 12))
    badge = [R(1, 1, 35, 7, '#121214')]
    if tano:
        badge += [T(2, 2, 'DRAGON', '#F0F0EA'), MINI(27, 2, 'BY', '#EC3C28'), MINI(27, 5, 'TANO', '#EC2C24')]
    else:
        badge += [T(2 + 4 * k, 2, ch, DRAGON_LETTERS[k]) for k, ch in enumerate('DRAGON')] + \
                 [T(28, 2, '32', '#F0F0EA')]
    dr.box((-22, 0, -1), (16, 5, 8), case, name='dragon_back', top=badge + [H(1, 0, 36, 'base-0.6')],
           right=[R(0, 2, 7, 2, '#141416')])
    dr.box((-22, 0, 8), (16, 3, 25), case, name='dragon_deck', top=[R(0, 0, 38, 16, well)])
    rows = key_rows(dr, 'keys', -21, 3, 24, [krow(36, (9, 1, 16, 'k')), krow(36, (2, 10, 2, 'k')),
                                              krow(36, (1, 11, 2, 'k')), krow(36, (0, 11, 2, 'k')),
                                              krow(36, (1, 11, 2, 'k'))],
                    {'k': key, '.': well}, depth=2, pitch=3)
    c = m.clip('focused', 5.4 if tano else 5.0)
    if tano:
        lines = [overlay(tv, f'listing{n}', _tano_listing(n), layer=n) for n in (1, 2, 3)]
        run = overlay(tv, 'run', _tano_run, layer=4)
        t = 0.1
        for n in range(3):
            for k in range(3):
                wave(c, rows, t + 0.3 * k, step=0.05, depth=0.3, back=bool(n % 2))
            c.show(lines[n], [(t + 0.8, 3.1 if n < 2 else 3.3)], lines[n].out)
            t += 0.95
        c.show(run, [(3.3, 4.7)], run.out)
        c.wiggle(dr, 3.35, 0.9, amp=(0, 6, 0), cycles=3)
        c.hop(dr, 4.75, dur=0.5, height=2.5, squash=0.14)
        return m
    cart = dr.part('cart', (17.5, 1.2, 4.5))
    cart.box((13, 1.2, 1.5), (21, 2.8, 7.5), '#ECE8DE', name='cart_case',
             top=[R(1, 1, 6, 4, '#141418'), MINI(2, 2, 'DRA', '#FFD646')])
    title = overlay(tv, 'title', _dragon_title, layer=0)
    hero = sprite(tv, 'hero', ['.##.', '####', '#..#'], {'#': VDG['red']}, VDG['black'], 3, 15, layer=2)
    side_trip(c, cart, 0.1, 1.3, (3.5, 0, 0), up=9, lean=5)
    c.squash(dr, 1.42, 0.1, 0.35)
    c.show(title, [(1.6, 4.5)], title.out)
    c.show(hero.show, [(1.75, 4.45)], hero.out)
    type_on(c, rows, 1.9, (0, 1, 2, 1, 4, 3, 1), gap=0.3)
    c.path(hero, 2.0, 2.2, [(5, 0, 0), (9, -3, 0), (13, 0, 0), (17, 0, 0)])
    c.hop(dr, 4.5, dur=0.45, height=2, squash=0.12)
    return m


@card('dragon32')
def dragon32(mid):
    return _dragon(mid, False)


@card('tanodragon')
def tanodragon(mid):
    return _dragon(mid, True)


# -- the Oric Atmos ---------------------------------------------------------------------------------------------------
ORIC = dict(black='#000000', white='#FFFFFF', red='#FF2020', green='#20E020', yellow='#FFFF30', cyan='#30FFFF')


def _oric_screen(status, lines):
    def picture(x, y, w, h):
        ops = [R(x, y, w, h, ORIC['black']), MINI(x + 1, y + 1, status, ORIC['white'], maxw=w - 2)]
        ty = y + 5
        for text in lines:
            ops.append(MINI(x + 1, ty, text, ORIC['white'], maxw=w - 2))
            ty += 4
        return ops
    return picture


def _oric_title(x, y, w, h):
    """The made-up game: a green field with its holes, the title in red."""
    ops = [R(x, y, w, h, ORIC['black']), R(x, y + 8, w, h - 8, ORIC['green']), CT(x, y + 1, w, 'MOLE', ORIC['red'])]
    ops += [R(x + i, y + 13, 4, 2, '#604020') for i in (2, 11, 20)]
    return ops


@card('oric')
def oric(mid):
    m = Model(mid, 'Oric Atmos', DESK, note='the black Atmos on its red base with a cassette recorder at its right, '
              'in front of a portable television; its focused clip opens the recorder, drops a cassette in with a '
              'bounce, types CLOAD, plays the tape while the reels turn, and a mole pops out of its holes')
    shell, base, key, red, well = '#16161A', '#C8281E', '#1C1C1F', '#E0352A', '#0C0C0E'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -4, _oric_screen('CAPS', ['ORIC EXTENDED BASIC V1.1', '(C) 1983 TANGERINE',
                                                            '37631 BYTES FREE', 'READY']))
    at = desk.part('atmos', (-6, 0, 12))
    at.box((-22.5, 0, 2.5), (10.5, 2, 22.5), base, name='atmos_base')
    at.box((-23, 2, 2), (11, 4, 23), shell, name='atmos_deck', top=[R(1, 6, 32, 15, well)],
           front=[H(0, 0, 34, 'base+0.6')])
    at.box((-23, 4, 2), (11, 5.5, 7), shell, name='atmos_back',
           top=[DOTS(1, 1, 14, 4, '#3A3A40'), R(18, 1, 15, 3, '#2A2A2E'), MINI(19, 1, 'ORIC', '#F0F0EA'),
                MINI(27, 1, '48K', '#B0B2B6')])
    rows = key_rows(at, 'keys', -22, 4, 22, [krow(32, (2, 1, 3, 'r'), (7, 1, 17, 'k'), (26, 1, 3, 'r')),
                                                krow(32, (0, 1, 4, 'r'), (5, 8, 2, 'k'), (29, 1, 3, 'r')),
                                                krow(32, (0, 1, 3, 'r'), (4, 9, 2, 'k'), (31, 1, 1, 'r')),
                                                krow(32, (1, 10, 2, 'k')), krow(32, (0, 1, 2, 'r'), (3, 9, 2, 'k'))],
                    {'k': key, 'r': red, '.': well}, depth=2, pitch=3)
    rec = recorder(desk, 'recorder', 19, 0, 13, colour='#1E1E21', plate='#B0B2B6', reels=True)
    search = overlay(tv, 'search', _oric_screen('SEARCHING..', ['CLOAD""']), layer=0)
    loading = overlay(tv, 'loading', _oric_screen('LOADING MOLE', ['CLOAD""']), layer=1)
    title = overlay(tv, 'title', _oric_title, layer=2)
    mole = sprite(tv, 'mole', ['.##.', '#..#', '####'], {'#': '#8A5A30', '.': '#F0C8A0'}, ORIC['green'], 11, 10,
                  layer=4)

    c = m.clip('focused', 5.8)
    c.press(rec.stop, 0.1, depth=0.5)
    c.swing(rec.lid, 0.2, 1.3, (-72, 0, 0), hold=0.6)
    c.curve(rec.tape, 'position', 0.55, 0.6,
            lambda u: (0, 12 * (out(u / 0.25) if u < 0.25 else 1 - out_bounce((u - 0.25) / 0.75)), 0))
    c.squash(rec, 1.5, 0.12, 0.35)
    type_on(c, rows, 1.6, (1, 2, 3, 2, 2, (1, 4), 2), gap=0.09)
    c.show(search, [(2.2, 2.9)], search.out)
    c.tween(rec.play, 'position', 2.4, 0.12, (0, -0.6, 0))
    c.tween(rec.play, 'position', 4.0, 0.12, (0, 0.6, 0))
    for reel in rec.reels:
        c.turn(reel, 2.5, 1.5, (0, -720, 0), ease='linear')
    c.show(loading, [(2.9, 3.6)], loading.out)
    c.show(title, [(3.6, 5.5)], title.out)
    c.show(mole.show, [(3.7, 5.45)], mole.out)
    for t, dx in ((3.75, 0), (4.3, -9), (4.85, 18)):
        if dx:
            c.tween(mole, 'position', t - 0.06, 0.04, (dx, 0, 0))
        c.hop(mole, t, dur=0.45, height=3, squash=0.0)
        c.press(rows[0], t - 0.05, depth=0.35)
    c.tween(mole, 'position', 5.4, 0.04, (-9, 0, 0))
    c.press(rec.stop, 4.0, depth=0.5)
    c.wiggle(at, 5.0, 0.6, amp=(0, 0, 3), cycles=2)
    return m


# -- the PET 2001 -----------------------------------------------------------------------------------------------------
PET_INK, PET_PAPER = '#DDF2F0', '#1C2325'


def _pet_game(x, y, w, h):
    """The made-up game in the PET's quarter blocks: a road, walls of blocks, its title."""
    ops = [R(x, y, w, h, PET_PAPER), MINI(x + 1, y + 1, 'TANK  SCORE 00', PET_INK, maxw=w - 2),
           H(x, y + 5, w, PET_INK), H(x, y + h - 2, w, PET_INK)]
    ops += [R(x + i, y + j, 2, 3, PET_INK) for i, j in ((5, 7), (13, 9), (21, 7), (25, 10))]
    return ops


@card('pet')
def pet(mid):
    m = Model(mid, 'PET 2001', DESK, note='the first PET, keyboard, cassette deck and monitor in one cream case on its '
              'black plinth; its focused clip tilts the cassette door open, flips a cassette out and back, types LOAD, '
              'plays the tape to READY. and drives a tank across the screen')
    case, band, key, plate = '#E6E3D8', '#151517', '#E6E4DC', '#2A2A2C'
    desk = m.part('desk', (0, 0, 0))
    body = desk.part('pet', (0, 0, 0))
    body.box((-20, 0, -15), (20, 1.5, 15), band, name='pet_plinth')
    body.box((-22, 1.5, -3), (22, 6.5, 18), case, name='pet_deck', top=[R(13, 9, 31, 12, plate)])
    body.box((-22, 1.5, -5), (22, 11, -3), band, name='pet_band',
             front=[MINI(2, 3, 'COMMODORE', '#B8BABE'), T(31, 2, 'PET', '#C8CACC')])
    body.box((-22, 1.5, -24), (22, 11, -5), case, name='pet_back')
    body.box((-14, 11, -22), (14, 12, -9), '#B9B7AF', name='pet_neck')
    monitor = body.part('monitor', (0, 12, -15))
    rest = text_screen(PET_PAPER, PET_PAPER, PET_INK, ['*** COMMODORE BASIC ***', '7167 BYTES FREE',
                                                       ('READY.', PET_INK, True)], bw=0, bh=0, cursor=PET_INK)
    monitor.box((-17, 12, -12), (17, 33, -6), case, name='hood_front',
                front=[R(1, 1, 32, 18, '#121214'), PICTURE(3, 2, 28, 15, rest)])
    monitor.box((-14, 13, -23), (14, 31, -12), case, name='hood_back')
    monitor.screen = (-14, 16, 14, 31, -6)
    # the cassette deck at the left of the deck: its housing, its piano keys and its door
    body.box((-21, 6.5, 2), (-9, 8.5, 17), '#D8D4C8', name='pet_cassette',
             top=[R(1, 1, 10, 9, '#2A2C30'), R(1, 11, 10, 3, '#202022')] +
             [V(3 + 2 * k, 11, 3, '#5A5A5E') for k in range(4)])
    play = body.part('play', (-15.9, 8.5, 14.5))
    play.box((-16.6, 8.52, 13.2), (-15.2, 9.3, 15.8), '#303034', name='play_key', rim=False)
    # hinged along its top front edge, so tipped open past upright it leans out over the PLAY key without touching it
    door = body.part('door', (-15, 9.2, 12.5))
    door.box((-20, 8.52, 3), (-10, 9.2, 12.5), '#3A3C42', name='door_window',
             top=[R(1, 1, 8, 7, '#2A2C30'), R(2, 2, 6, 3, '#F2F0EA'), H(2, 2, 6, '#D05030'), R(2, 6, 2, 2, '#101012'),
                  R(6, 6, 2, 2, '#101012')])
    tape = body.part('tape', (-15, 7, 7.5))
    tape.box((-19, 6.6, 4), (-11, 8.4, 11), '#F2F0EA', name='tape_case', rim=False,
             top=[R(1, 1, 6, 3, '#F2F0EA'), H(1, 1, 6, '#C83A2A'), R(1, 4, 6, 2, '#3A2A22')],
             flat=('left', 'right', 'back', 'bottom', 'front'))
    pal = {'k': key, 'r': '#C8302A', 'b': '#2C8CC8', '.': plate}
    rows = key_rows(body, 'keys', -8, 6.5, 17, [krow(29, (0, 1, 1, 'r'), (2, 1, 1, 'b'), (4, 1, 7, 'r'),
                                                      (12, 4, 1, 'k'), (22, 4, 1, 'k')),
                                                 krow(29, (0, 9, 1, 'k'), (18, 1, 1, 'r'), (22, 4, 1, 'k')),
                                                 krow(29, (0, 9, 1, 'k'), (18, 1, 1, 'r'), (22, 4, 1, 'k')),
                                                 krow(29, (0, 10, 1, 'k'), (22, 4, 1, 'k')),
                                                 krow(29, (0, 10, 1, 'k'), (22, 1, 1, 'r'), (24, 3, 1, 'k'))],
                    pal, depth=1, pitch=2)
    press = overlay(monitor, 'press', text_screen(PET_PAPER, PET_PAPER, PET_INK, ['LOAD', 'PRESS PLAY ON TAPE #1'],
                                                  bw=0, bh=0), layer=0)
    loading = overlay(monitor, 'loading', text_screen(PET_PAPER, PET_PAPER, PET_INK,
                                                      ['LOAD', 'PRESS PLAY ON TAPE #1', 'OK', 'SEARCHING', 'LOADING'],
                                                      bw=0, bh=0), layer=1)
    game = overlay(monitor, 'game', _pet_game, layer=2, colour=PET_PAPER)
    tank = sprite(monitor, 'tank', ['.##.', '####', '#.#.'], {'#': PET_INK}, PET_PAPER, 1, 10, layer=4)

    c = m.clip('focused', 6.0)
    c.press(play, 0.05, depth=0.3)
    c.swing(door, 0.15, 1.3, (105, 0, 0), hold=0.5)
    c.pop(tape, 0.55, 0.5, (0, 10, -2), spin=(360, 0, 0))
    c.squash(body, 1.5, 0.05, 0.3)
    type_on(c, rows, 1.6, (2, 3, 2, 2, 2), gap=0.1)
    c.show(press, [(2.1, 2.55)], press.out)
    c.tween(play, 'position', 2.4, 0.12, (0, -0.5, 0))
    c.show(loading, [(2.55, 3.4)], loading.out)
    c.tween(play, 'position', 3.35, 0.12, (0, 0.5, 0))
    type_on(c, rows, 3.5, (3, 3, 1, 2), gap=0.1)
    type_on(c, rows, 4.2, (4, 0, 4, 0, 4), gap=0.25)
    c.show(game, [(3.95, 5.6)], game.out)
    c.show(tank.show, [(4.0, 5.55)], tank.out)
    c.path(tank, 4.05, 1.5, [(7, 0, 0), (14, 0, 0), (22, 0, 0)])
    c.wiggle(monitor, 5.2, 0.7, amp=(5, 0, 0), cycles=2)
    return m


# -- the Commodore 64 -------------------------------------------------------------------------------------------------
C64 = dict(border='#7C70DA', paper='#3E31A2', ink='#7C70DA', black='#000000', white='#FFFFFF', blue='#40318D',
           purple='#8B3F96', lred='#B86962', orange='#8B5429', yellow='#BFCE72', cyan='#67B6BD', lgreen='#94E089')


def _c64_screen(lines):
    return text_screen(C64['border'], C64['paper'], C64['ink'], lines, cursor=C64['ink'])


def _c64_title(x, y, w, h):
    """The made-up game in the C64's colours: a sunset in bands over the sea, its title."""
    ops = [R(x, y, w, h, C64['black']),
           BANDS(x + 2, y + 2, w - 4, 10, (C64['blue'], C64['purple'], C64['lred'], C64['orange'], C64['yellow']),
                 (2, 2, 2, 2, 2)),
           C(x + w / 2, y + 12, 3, C64['yellow']), R(x + 2, y + 12, w - 4, h - 14, C64['blue']),
           CT(x, y + 3, w, 'ZOOM', C64['white'])]
    ops += [H(x + 6 + (j % 2) * 2, y + 14 + 2 * j, w - 12 - (j % 2) * 4, C64['cyan']) for j in range(2)]
    return ops


@card('c64')
def c64(mid):
    m = Model(mid, 'Commodore 64', DESK, note='the breadbin in front of its 1702 monitor, a 1541 drive beside it; its '
              'focused clip slides a floppy out of the drive, flips it and pushes it home, types LOAD"*",8,1 while '
              'the drive rattles and blinks through SEARCHING and LOADING, and flies a ship over the game\'s sunset')
    case, key, fkey, gap = '#C2B9A2', '#3A3127', '#968F7A', '#2A221C'
    desk = m.part('desk', (0, 0, 0))
    # the boot screen's first line, then READY. and its cursor under it, as a real C64 has them (the line about
    # 38911 BASIC bytes free would leave the cursor no room)
    rest = _c64_screen(['**** COMMODORE 64 BASIC V2 ****', ('READY.', C64['ink'], True)])
    mon = monitor(desk, -5, 0, -3, rest, case='#B8AFA4', bezel='#4B3C33', chin=4, d=16,
                  controls=lambda y, w: [MINI(3, y, 'COMMODORE', '#4B3C33'), BTN(w - 9, y, '#8A8274', 2),
                                         LED(w - 4, y + 1, '#E83020')])
    cbm = desk.part('c64', (0, 0, 13))
    top = [R(1, 8, 32, 15, gap), R(33, 8, 4, 12, gap), R(1, 3, 22, 5, '#BDBAAD'), MINI(2, 4, 'COMMODORE 64', '#4A4846'),
           LED(35, 5, '#E83020', 2, 1)] + [V(19 + k, 3, 5, c) for k, c in enumerate(('#D04040', '#F09030', '#F0D040',
                                                                                    '#40A040', '#4060D0'))]
    cbm.box((-19, 0, 1), (19, 3.5, 25), case, name='c64_deck', top=top, front=[H(1, 1, 36, 'base-0.6')])
    cbm.box((-19, 3.5, 1), (19, 5, 4), case, name='c64_back', top=[VENTS(1, 0, 36, 3, 'base-0.8', period=2)])
    rows = key_rows(cbm, 'keys', -18, 3.5, 24, [krow(36, (7, 1, 17, 'k')),
                                                 krow(36, (3, 9, 2, 'k'), (33, 1, 2, 'f')),
                                                 krow(36, (2, 10, 2, 'k'), (33, 1, 2, 'f')),
                                                 krow(36, (1, 10, 2, 'k'), (33, 1, 2, 'f')),
                                                 krow(36, (0, 11, 2, 'k'), (33, 1, 2, 'f'))],
                    {'k': key, 'f': fkey, '.': gap}, depth=2, pitch=3)
    drive = desk.part('drive', (28, 0, 4))
    drive.box((21, 0, -4), (35, 8, 12), '#D0C8B4', name='drive_case',
              front=[R(1, 2, 12, 4, '#6C6158'), SLOT(2, 4, 10, 1), LED(2, 2, '#46F06A')],
              top=[MINI(2, 12, 'C=', '#6C6158'), H(1, 11, 12, 'base-0.6')])
    # the latch turns up about its right end, above the slot, so the disk passes under it; the disk comes all the
    # way out before it flips, clear of the latch standing in front of the slot
    latch = drive.part('latch', (29.5, 4.5, 12))
    latch.box((26.5, 4.2, 12), (29.5, 4.8, 12.6), '#3A3530', name='latch_lever', rim=False)
    busy = parts.light(drive, 'busy', (31.5, 5, 0), (32.5, 6, 12), '#FF3A2C')
    disk = floppy525(drive, 'disk', 28, 3.7, 6, standing=False)
    search = overlay(mon, 'search', _c64_screen(['READY.', 'LOAD"*",8,1', '', 'SEARCHING FOR *']), layer=0)
    loading = overlay(mon, 'loading', _c64_screen(['LOAD"*",8,1', '', 'SEARCHING FOR *', 'LOADING', 'READY.',
                                                   'RUN']), layer=1)
    title = overlay(mon, 'title', _c64_title, layer=2)
    ship = sprite(mon, 'ship', ['..#..', '.###.', '##.##'], {'#': C64['white']}, C64['blue'], 4, 13, layer=4)

    c = m.clip('focused', 5.8)
    c.tween(latch, 'rotation', 0.05, 0.15, (0, 0, -90))
    c.slide(disk, 0.15, 1.25, (0, 0, 12), hold=0.5, ease_out='out_back')
    c.pop(disk, 0.48, 0.55, (0, 7, 1), spin=(360, 0, 0))
    c.tween(latch, 'rotation', 1.45, 0.2, (0, 0, 90), ease='out_back')
    c.squash(drive, 1.42, 0.1, 0.35)
    type_on(c, rows, 1.6, (2, 3, 2, 2, (1, 4), (1, 3), 4, 1, 4, 2), gap=0.08)
    c.show(search, [(2.45, 3.1)], search.out)
    c.show(busy, [(2.5, 2.7), (2.8, 3.3), (3.4, 3.5), (3.6, 3.9)], busy.out)
    c.shake(drive, 2.55, 0.9, amp=(0.25, 0, 0), cycles=10)
    c.show(loading, [(3.1, 4.0)], loading.out)
    c.show(title, [(4.0, 5.4)], title.out)
    # notes rise out of the monitor while the game's title plays its tune
    note = parts.item(mon, 'note', 'note', {'#': '#F0F0F0'}, -5, 15, -6)
    for t, dx in ((4.1, -6), (4.75, 6)):
        c.pop_out(note, t, 0.6, (dx, 16, 7.5))
    c.show(ship.show, [(4.05, 5.35)], ship.out)
    c.path(ship, 4.1, 1.2, [(5, 1, 0), (11, -1, 0), (16, 1, 0)])
    c.hop(cbm, 4.05, dur=0.5, height=2.5, squash=0.14)
    wave(c, rows, 5.2, step=0.06, depth=0.3)
    return m
