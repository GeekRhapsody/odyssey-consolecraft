"""Systems with no hardware of their own: game engines, fantasy consoles, pinball and ports, each an object, a device
or its name made solid. The helpers at the top (shapes from bitmaps, round things, painting in the card's own units,
made-up games' screens) are collections.py's too."""
import math

from craft import (TABLE, UPRIGHT, EMBLEM, DESK, BTN, C, DIAG, DOTS, DPAD, GRAD, H, KEYS, P, R, SLOT, STRIPES, T, V,
                   VENTS, WOOD, Model, PICTURE, font, parts, shade, video)
from craft.motion import inout
from systems import card

ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')
SIDES = ('back', 'bottom', 'left', 'right', 'top')
FRONT_RIM = (1.0, 0.5, -0.6, -1.0)      # the kit's front rim: top, left, right, bottom


# -- helpers ----------------------------------------------------------------------------------------------------------
def noise(x, y, seed=0):
    """A repeatable number in [0, 1) for a pixel, for speckles and grain."""
    n = (int(math.floor(x)) * 374761393 + int(math.floor(y)) * 668265263 + seed * 982451653) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def _norm(frm, to):
    return tuple(min(a, b) for a, b in zip(frm, to)), tuple(max(a, b) for a, b in zip(frm, to))


def at(frm, to, face, fn):
    """Paints a face pixel by pixel with fn(x, y, z) -> colour or None, given each pixel's centre in the part's units,
    so a pattern runs on unbroken across neighbouring boxes."""
    (x0, y0, z0), (x1, y1, z1) = _norm(frm, to)
    where = {'front': lambda i, j: (x0 + i + .5, y1 - j - .5, z1), 'back': lambda i, j: (x1 - i - .5, y1 - j - .5, z0),
             'right': lambda i, j: (x1, y1 - j - .5, z1 - i - .5), 'left': lambda i, j: (x0, y1 - j - .5, z0 + i + .5),
             'top': lambda i, j: (x0 + i + .5, y1, z0 + j + .5),
             'bottom': lambda i, j: (x0 + i + .5, y0, z1 - j - .5)}[face]

    def paint(cv):
        for j in range(cv.h):
            for i in range(cv.w):
                c = fn(*where(i, j))
                if c is not None:
                    cv.put(i, j, cv.col(c))
    return paint


def gbox(part, frm, to, colour, fn, faces=('front',), **kw):
    """A box whose faces (faces=) are painted by fn(x, y, z) in the part's units (see at()), then by any ops given."""
    frm, to = _norm(frm, to)
    for f in faces:
        kw[f] = [at(frm, to, f, fn)] + list(kw.get(f, []))
    return part.box(frm, to, colour, **kw)


def rects(rows):
    """A bitmap's cells as rectangles of one character each, as few as greedy meshing finds (rows first or columns
    first, whichever needs fewer): [(i0, j0, i1, j1, ch)], i across and j down, the ends exclusive."""
    def greedy(grid):
        h, w = len(grid), len(grid[0])
        used = [[False] * w for _ in range(h)]
        out = []
        for j in range(h):
            for i in range(w):
                ch = grid[j][i]
                if ch == '.' or used[j][i]:
                    continue
                i1 = i
                while i1 < w and grid[j][i1] == ch and not used[j][i1]:
                    i1 += 1
                j1 = j + 1
                while j1 < h and all(grid[j1][k] == ch and not used[j1][k] for k in range(i, i1)):
                    j1 += 1
                for jj in range(j, j1):
                    for k in range(i, i1):
                        used[jj][k] = True
                out.append((i, j, i1, j1, ch))
        return out
    w = max(len(r) for r in rows)
    grid = [r.ljust(w, '.') for r in rows]
    a = greedy(grid)
    b = [(j0, i0, j1, i1, ch) for i0, j0, i1, j1, ch in greedy([''.join(c) for c in zip(*grid)])]
    return a if len(a) <= len(b) else b


def edge_rim(rows, i0, j0, i1, j1, cell=1):
    """Shades a front face's rim only where the shape ends (the cell beyond the edge is empty), as the kit's rim shades
    a single box's, so the joins between a shape's boxes don't show."""
    def filled(i, j):
        return 0 <= j < len(rows) and 0 <= i < len(rows[j]) and rows[j][i] != '.'
    top, left, right, bottom = FRONT_RIM

    def paint(cv):
        for j in range(cv.h):
            for i in range(cv.w):
                ci, cj = i0 + i // cell, j0 + j // cell
                k = 0.0
                if j == 0 and not filled(ci, j0 - 1):
                    k += top
                if j == cv.h - 1 and not filled(ci, j1):
                    k += bottom
                if i == 0 and not filled(i0 - 1, cj):
                    k += left
                if i == cv.w - 1 and not filled(i1, cj):
                    k += right
                if k:
                    cv.put(i, j, shade(cv.px[j][i], k))
    return paint


def add_blocks(part, rows, pal, x0, ytop, z0, depth, cell=1, paint=None, rim=True, flat=SIDES, tag='b'):
    """Adds a bitmap's shape to a part, made solid with as few boxes as greedy meshing finds: facing +z from z0 to
    z0 + depth, a cell `cell` units square, its rows running down from ytop and its columns along +x from x0. Its front
    is painted by paint(x, y, z) (see at()) and its rim shaded along the shape's outline only; the other faces are
    plain (flat), the theme's lights shading them."""
    rows = [''.join(ch if ch in pal else '.' for ch in r) for r in rows]
    for i0, j0, i1, j1, ch in rects(rows):
        frm = (x0 + i0 * cell, ytop - j1 * cell, z0)
        to = (x0 + i1 * cell, ytop - j0 * cell, z0 + depth)
        ops = [at(frm, to, 'front', paint)] if paint else []
        if rim:
            ops.append(edge_rim(rows, i0, j0, i1, j1, cell))
        fl = tuple(flat) + (() if ops else ('front',))
        part.box(frm, to, pal[ch], rim=False, flat=fl, front=ops, name=f'{part.name}_{tag}{i0}_{j0}')
    return part


def blocks(parent, name, rows, pal, x0, ytop, z0, depth, pivot=None, cell=1, **kw):
    """A part holding a bitmap's shape made solid (see add_blocks); its pivot defaults to the shape's foot."""
    w, h = max(len(r) for r in rows) * cell, len(rows) * cell
    part = parent.part(name, pivot or (x0 + w / 2, ytop - h, z0 + depth / 2))
    return add_blocks(part, rows, pal, x0, ytop, z0, depth, cell=cell, **kw)


def sprite(parent, name, rows, pal, x0, ytop, z0, depth=0.4, pivot=None):
    """A flat figure from a bitmap (one colour a character), as few boxes as will make it: for a pointer, a note, a
    heart or a figure moving over a screen."""
    return blocks(parent, name, rows, pal, x0, ytop, z0, depth, pivot=pivot, rim=False, flat=ALL)


def disc_rows(r):
    """A filled circle of radius r as a bitmap of '#', 2r cells square."""
    w = int(math.ceil(2 * r))
    return [''.join('#' if (i + .5 - w / 2) ** 2 + (j + .5 - w / 2) ** 2 <= r * r else '.' for i in range(w))
            for j in range(w)]


def round_rects(r):
    """A circle of radius r, the blocky way: a column across it and two shorter ones each side, which don't
    overlap: [(u0, u1, v0, v1)] about its centre, in whole units."""
    a1, a2, b2, b3 = round(r * 0.4), round(r * 0.75), round(r * 0.86), round(r * 0.52)
    return [(-a1, a1, -r, r), (-a2, -a1, -b2, b2), (a1, a2, -b2, b2), (-r, -a2, -b3, b3), (a2, r, -b3, b3)]


def cylinder(part, cx, y, cz, r, h, colour, paint=None, faces=('front', 'right', 'top'), name='cyl'):
    """A cylinder standing on y, made round the blocky way (round_rects); paint(x, y, z) paints the faces named (see
    at()), and the others are plain. No rims, so the boxes' joins don't show on its top; the facets shade themselves."""
    for k, (u0, u1, v0, v1) in enumerate(round_rects(r)):
        frm, to = (cx + u0, y, cz + v0), (cx + u1, y + h, cz + v1)
        flat = tuple(f for f in ALL if f not in faces or not paint)
        ops = {f: [at(frm, to, f, paint)] for f in faces if paint}
        part.box(frm, to, colour, rim=False, flat=flat, name=f'{part.name}_{name}{k}', **ops)


# -- made-up games' screens --------------------------------------------------------------------------------------------
def GAME(x, y, w, h, kind, pal, screen=False):
    """A made-up game's picture in a palette (darkest first): 'platform' (a sky, a cloud, ledges, coins, a bush and
    the ground), 'shooter' (stars, a row of invaders of our own and a ship), 'maze' (a top-down room, its walls, a chest
    and a key), 'blocks' (a well of falling blocks) or 'road' (a road running away to the hills). screen: it's on a
    screen, which plays (craft.video) while the card is focused; on a label or a box it stays still."""
    scene = SCENES_OF_OUR_OWN[kind]

    def painter(cv, t, length):
        scene(cv, 0, 0, w, h, [cv.col(c) for c in pal], t, length)
    painter.moves = True

    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        scene(cv, X, Y, w, h, [cv.col(c) for c in pal])
        if screen:
            video.register(cv, X, Y, w, h, painter)
    return paint


# Each paints its picture at rest and, while its screen plays (t seconds into a clip of length seconds), moves a
# little, ending where it began (video.loop_shift, video.blink).
def _platform(cv, x, y, w, h, p, t=0.0, length=0.0):
    """A platform game: a sky, a cloud, two ledges with coins, a bush and the ground; while it plays, the cloud
    drifts, the ground runs under the player and a coin twinkles."""
    dark, sky, cloud, ground, top, coin = p[0], p[1], p[2], p[3], p[4], p[5]
    cv.rect(x, y, w, h, sky)
    c = video.loop_shift(t, length, w, 1.5)
    for dx, dy, n in ((2, 2, 4), (3, 1, 2)):
        for k in range(n):
            cv.put(x + (dx + k - c) % w, y + dy, cloud)
    gy = y + h - 3
    cv.rect(x, gy, w, 3, ground)
    cv.rect(x, gy, w, 1, top)
    s = video.loop_shift(t, length, 3, 4.0)
    for i in range(x + 1 - s, x + w, 3):
        if i >= x:
            cv.put(i, gy + 2, dark)
    # two ledges, low on the left and high on the right, so a square screen never makes a face of them
    n = max(3, w // 4)
    for lx, ly in ((x + 1, gy - 4), (x + w - n - 1, y + h // 2 - 2)):
        cv.rect(lx, ly, n, 1, top)
        cv.rect(lx, ly + 1, n, 1, ground)
    twinkle = not video.blink(t, length, 0.6)
    for k in range(3):
        cv.put(x + w - n - 1 + 2 * k, y + h // 2 - 4 - (k == 1), top if twinkle and k == 1 else coin)
    cv.rect(x + w // 2, gy - 1, 3, 1, top)
    cv.put(x + w // 2 + 1, gy - 2, top)


def _shooter(cv, x, y, w, h, p, t=0.0, length=0.0):
    """A shooter: stars, a row of invaders of our own and the ship; while it plays, the stars stream down, the
    invaders step from side to side and the ship's shots rise."""
    dark, star, foe, foe2, ship, shot = p[0], p[1], p[2], p[3], p[4], p[5]
    cv.rect(x, y, w, h, dark)
    s = video.loop_shift(t, length, h, 4.0)
    for k in range(w * h // 12):
        cv.put(x + (k * 37 + 5) % w, y + ((k * 53 + 3) + s) % h, star)
    step = (0, 1, 0, -1)[int(4 * t * max(1, round(length / 1.6)) / length) % 4] if length else 0
    for k in range(max(1, (w - 2) // 5)):
        fx, fy = x + 2 + 5 * k + step, y + 2
        col = foe if k % 2 == 0 else foe2
        cv.put(fx, fy, col)
        cv.put(fx + 2, fy, col)
        cv.rect(fx, fy + 1, 3, 1, col)
        cv.put(fx + 1, fy + 2, col)
    sx = x + w // 2 - 1
    cv.rect(sx, y + h - 3, 3, 2, ship)
    cv.put(sx + 1, y + h - 4, ship)
    up = video.loop_shift(t, length, 4, 8.0)
    for gap in (7, 9):
        cv.put(sx + 1, y + h - gap - up, shot)


def _maze(cv, x, y, w, h, p, t=0.0, length=0.0):
    """A top-down room: its walls, a chest and a key, which glints while it plays."""
    dark, floor, wall, chest, key, mark = p[0], p[1], p[2], p[3], p[4], p[5]
    cv.rect(x, y, w, h, floor)
    for j in range(y + 1, y + h, 3):
        for i in range(x + (j % 2), x + w, 4):
            cv.put(i, j, shade(floor, -0.5))
    cv.rect(x, y, w, 2, wall)
    cv.rect(x, y, 2, h, wall)
    cv.rect(x + w - 2, y, 2, h, wall)
    cv.rect(x, y + h - 2, w // 2 - 2, 2, wall)
    cv.rect(x + w // 2 + 2, y + h - 2, w - w // 2 - 2, 2, wall)
    cv.rect(x + w // 2 - 2, y + h // 2 - 1, 4, 1, wall)
    cv.rect(x + 3, y + 3, 3, 2, chest)
    cv.put(x + 4, y + 4, dark)
    cv.rect(x + w - 5, y + h - 6, 2, 1, key if video.blink(t, length, 0.7) else shade(key, 1.5))
    cv.put(x + w - 6, y + h - 6, mark)


def _blocks(cv, x, y, w, h, p, t=0.0, length=0.0):
    """A well of fallen blocks and a piece at the top, which falls while it plays, the next appearing at the top
    as it lands."""
    dark, wall = p[0], p[1]
    cv.rect(x, y, w, h, dark)
    cv.rect(x, y, 1, h, wall)
    cv.rect(x + w - 1, y, 1, h, wall)
    cols = p[2:]
    tops = {}
    for i in range(1, w - 1):
        stack = int(h * 0.25 + (noise(i, 3) * h * 0.3))
        tops[i] = y + h - stack
        for j in range(stack):
            cv.put(x + i, y + h - 1 - j, cols[(i // 2 + j // 2) % len(cols)])
    floor = min(tops.get(i, y + h) for i in (w // 2 - 1, w // 2, w // 2 + 1)) - 2   # the piece's top row on landing
    fall = video.loop_shift(t, length, max(1, floor - (y + 2)), 3.0)
    cv.rect(x + w // 2 - 1, y + 2 + fall, 3, 1, cols[0])
    cv.put(x + w // 2, y + 3 + fall, cols[0])


def _road(cv, x, y, w, h, p, t=0.0, length=0.0):
    """A road running away to the hills, its centre line rushing towards the player while it plays."""
    dark, sky, hill, grass, road, line = p[0], p[1], p[2], p[3], p[4], p[5]
    hy = y + h // 3
    cv.rect(x, y, w, hy - y, sky)
    for i in range(w):
        bump = int(2 + 1.5 * math.sin(i * 0.7))
        cv.rect(x + i, hy - bump, 1, bump, hill)
    cv.rect(x, hy, w, y + h - hy, grass)
    s = video.loop_shift(t, length, 3, 6.0)
    for j in range(hy, y + h):
        half = 1 + (j - hy) * (w // 2) // max(1, y + h - hy)
        cv.rect(x + w // 2 - half, j, 2 * half, 1, road)
        if (j - hy - s) % 3 == 1:
            cv.put(x + w // 2, j, line)
    cv.rect(x + w // 2 - 2, y + h - 3, 4, 2, dark)


SCENES_OF_OUR_OWN = {'platform': _platform, 'shooter': _shooter, 'maze': _maze, 'blocks': _blocks, 'road': _road}


# -- letters -----------------------------------------------------------------------------------------------------------
def word(parent, name, text, glyphs, y0, z0, depth, colour, gap=2, paint=None):
    """Letters from glyphs (bitmaps of '#'), set side by side centred on x = 0 and standing on y0: a part each, its
    pivot at its foot, for clips that make them jump one after another."""
    widths = [max(len(r) for r in glyphs[ch]) for ch in text]
    x = -(sum(widths) + gap * (len(text) - 1)) / 2
    out = []
    for k, ch in enumerate(text):
        rows = glyphs[ch]
        out.append(blocks(parent, f'{name}{k}', rows, {'#': colour}, x, y0 + len(rows), z0, depth, paint=paint,
                          pivot=(x + widths[k] / 2, y0, z0 + depth / 2)))
        x += widths[k] + gap
    return out


def stretch(rows, again):
    """The rows with each row whose index is in `again` repeated once more for each time it's there: a glyph drawn
    short, its uprights lengthened."""
    out = []
    for i, r in enumerate(rows):
        out += [r] * (1 + list(again).count(i))
    return out


# Heavy letters, 4 a stroke, their outer corners cut.
HEAVY = {
    'D': ['##########..', '###########.', '############', '####....####', '####.....###', '####.....###',
          '####.....###', '####.....###', '####.....###', '####.....###', '####.....###', '####....####',
          '############', '###########.', '##########..', '#########...'],
    'O': ['.##########.', '############', '############', '####....####', '####....####', '####....####',
          '####....####', '####....####', '####....####', '####....####', '####....####', '####....####',
          '############', '############', '.##########.', '..########..'],
    'M': ['#####....#####', '######..######', '##############', '##############', '####.####.####', '####..##..####',
          '####......####', '####......####', '####......####', '####......####', '####......####', '####......####',
          '####......####', '####......####', '####......####', '####......####'],
}

# Square letters, 3 a stroke.
SQUARE = {
    'Q': ['.########.', '##########', '###....###', '###....###', '###....###', '###....###', '###....###',
          '###.##.###', '###..#####', '###...####', '##########', '.#########', '.......###'],
    'U': ['###....###', '###....###', '###....###', '###....###', '###....###', '###....###', '###....###',
          '###....###', '###....###', '###....###', '##########', '##########', '.########.'],
    'A': ['.########.', '##########', '###....###', '###....###', '###....###', '##########', '##########',
          '###....###', '###....###', '###....###', '###....###', '###....###', '###....###'],
    'K': ['###....###', '###...###.', '###..###..', '###.###...', '######....', '#####.....', '#####.....',
          '######....', '###.###...', '###..###..', '###...###.', '###....###', '###....###'],
    'E': ['##########', '##########', '###.......', '###.......', '###.......', '########..', '########..',
          '###.......', '###.......', '###.......', '###.......', '##########', '##########'],
}


# -- ScummVM -----------------------------------------------------------------------------------------------------------
def s_rows(w=18, h=24, stroke=4, slant=0.22):
    """A bold S as a bitmap: two rings, the top one open at its lower right and the bottom one at its upper left,
    sharing the stroke across the middle, slanted forwards."""
    rx, ry = w / 2, h / 4 + stroke / 4
    width = w + int(math.ceil(slant * h))
    rows = []
    for j in range(h):
        row = ''
        for i in range(width):
            y = h - (j + .5)
            x = i + .5 - slant * y
            inside = False
            for cy, gap in ((3 * h / 4 - stroke / 4, (270, 372)), (h / 4 + stroke / 4, (90, 192))):
                ox, oy = (x - rx) / rx, (y - cy) / ry
                ix, iy = (x - rx) / (rx - stroke), (y - cy) / (ry - stroke)
                if ox * ox + oy * oy <= 1 < ix * ix + iy * iy:
                    a = math.degrees(math.atan2(oy, ox)) % 360
                    if not (gap[0] < a < gap[1] or gap[0] < a + 360 < gap[1]):
                        inside = True
            row += '#' if inside else '.'
        rows.append(row)
    return rows


def grow(rows):
    """The rows with every empty cell beside the shape (across, up, down or diagonally) filled with 'o'."""
    h, w = len(rows), max(len(r) for r in rows)
    get = lambda i, j: 0 <= j < h and 0 <= i < len(rows[j]) and rows[j][i] != '.'
    return [''.join(rows[j][i] if get(i, j) else
                    ('o' if any(get(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) else '.')
                    for i in range(-1, w + 1)) for j in range(-1, h + 1)]


POINTER = ['X.......', 'XX......', 'XWX.....', 'XWWX....', 'XWWWX...', 'XWWWWX..', 'XWWWWWX.', 'XWWWWWWX',
           'XWWWXXXX', 'XWXWX...', 'XX.XWX..', 'X...XWX.', '....XX..']


@card('scummvm')
def scummvm(mid):
    m = Model(mid, 'ScummVM', EMBLEM, note="a big green S made solid, slanted forwards, an adventure game's pointer "
              "beside it; its focused clip glides the pointer in to click the S, which leaps into a cartwheel, lands "
              "with a squash and wobbles happily")
    inner = s_rows()
    shape = grow(inner)
    w, h = max(len(r) for r in shape), len(shape)
    cell = 2
    x0, ytop = -w * cell / 2, h * cell
    hopper = m.part('hopper', (0, 0, 0))
    s = hopper.part('s', (0, ytop / 2, 0))
    # a dark green outline slab, the S itself standing proud of it
    add_blocks(s, [r.replace('o', '#') for r in shape], {'#': '#1C6B2A'}, x0, ytop, -4, 6, cell=cell, tag='o')
    glow = lambda x, y, z: ('#8CE878' if y > ytop - 10 else '#5ED058' if y > ytop * 0.62 else
                            '#40B848' if y > ytop * 0.3 else '#2EA03C')
    add_blocks(s, inner, {'#': '#46C04C'}, x0 + cell, ytop - cell, 2, 1.5, cell=cell, paint=glow, tag='f')
    pointer = sprite(m.part('pointer_arm', (21, 8, 5.5)), 'pointer', POINTER, {'X': '#141418', 'W': '#F4F4F4'},
                     17, 15, 5, depth=1.0, pivot=(17, 15, 5.5))

    # the pointer stays in front of the S's plane, so the S turns cartwheels (about z) and never through it
    c = m.clip('focused', 4.4)
    glide = (-7, 10, 0)
    c.tween(pointer.parent, 'position', 0.0, 0.55, glide)
    c.curve(pointer, 'scale', 0.6, 0.22, lambda u: (-0.3 * math.sin(math.pi * u),) * 3)
    c.squash(hopper, 0.64, 0.16, 0.4)
    c.hop(hopper, 1.0, dur=1.2, height=10, squash=0.22)
    c.turn(s, 1.2, 0.62, (0, 0, -360))
    c.hop(pointer.parent, 1.05, dur=0.5, height=3, squash=0.0)
    c.wiggle(hopper, 2.3, 0.9, amp=(0, 0, 7), cycles=2)
    c.wiggle(pointer, 2.5, 0.7, amp=(0, 0, 16), cycles=2)
    c.tween(pointer.parent, 'position', 3.0, 0.55, tuple(-v for v in glide))
    c.hop(hopper, 3.6, dur=0.6, height=3, squash=0.14)
    return m


# -- DOOM and QUAKE ----------------------------------------------------------------------------------------------------
@card('doom')
def doom(mid):
    m = Model(mid, 'Doom', EMBLEM, note='DOOM in heavy rusty-red letters on an iron plinth, their sides brown; its '
              'focused clip jumps the letters one after another, then all four leap together and land with a thud '
              'that shakes the plinth')
    bands = ('#F6A040', '#E8702C', '#CC4A22', '#A8321A', '#7E2214', '#5A1810')

    def rust(x, y, z):
        k = min(len(bands) - 1, max(0, int((26 - y) / 22 * len(bands))))
        c = bands[k]
        n = noise(x * 3, y * 5, 7)
        if n < 0.1:
            return shade(c, -1.2)
        if n > 0.95:
            return shade(c, 0.8)
        return c
    base = m.part('plinth', (0, 0, 0))
    base.box((-31, 0, -7), (31, 4, 7), '#3C383A', name='plinth_slab',
             front=[H(0, 0, 62, '#FF8A30'), DOTS(3, 2, 58, 1, '#8A8488', period=6)],
             top=[R(0, 13, 62, 1, 'base-0.5')])
    # tall letters, so the word reads at grid size: the card is fitted by its width
    glyphs = {ch: stretch(rows, (9, 10, 11, 12, 13, 14) if ch == 'M' else (5, 6, 7, 8, 9, 10))
              for ch, rows in HEAVY.items()}
    letters = word(m, 'letter', 'DOOM', glyphs, 4, -3.5, 7, '#6A3A22', gap=2, paint=rust)

    c = m.clip('focused', 4.4)
    for k, l in enumerate(letters):
        c.hop(l, 0.15 + 0.24 * k, dur=0.62, height=8, squash=0.22)
    c.squash(base, 0.62, 0.06, 0.3)
    c.squash(base, 1.08, 0.06, 0.3)
    turn = lambda u: 2 * math.pi * inout(u)   # a hop's turn over its air time
    half = len(glyphs['D']) / 2
    for k, l in enumerate(letters):
        c.curve(l, 'scale', 1.85, 0.3, lambda u: (0.12 * math.sin(math.pi * u), -0.2 * math.sin(math.pi * u),
                                                  0.12 * math.sin(math.pi * u)))
        # a squash any bigger on landing spreads the letters into each other
        c.hop(l, 2.15, dur=0.9, height=13, squash=0.24, spin=(360, 0, 0) if k in (0, 3) else None)
        if k in (0, 3):
            # somersaults about the letter's middle (held still as the hop turns it), not its foot, which would
            # swing the letter down through the plinth; the hop's air time is 0.18 to 0.68 of it
            c.curve(l, 'position', 2.15 + 0.18 * 0.9, 0.5 * 0.9,
                    lambda u: (0, half * (1 - math.cos(turn(u))), -half * math.sin(turn(u))))
    c.squash(base, 2.78, 0.14, 0.45)
    c.shake(base, 2.78, 0.5, amp=(0.7, 0, 0.3))
    for k, l in enumerate(letters):
        # neighbours rock towards each other in turn, far enough for their tops only just to meet
        c.wiggle(l, 3.25 + 0.08 * k, 0.8, amp=(0, 0, 4 if k % 2 else -4), cycles=2)
    return m


@card('quake')
def quake(mid):
    m = Model(mid, 'Quake', EMBLEM, note='QUAKE in square brown letters on a cracked stone slab; its focused clip '
              'shakes the slab in an earthquake, the letters jolting and hopping out of step while the crack glows, '
              'then a last jolt throws them all up and they land one by one')
    bands = ('#B07A44', '#9A6636', '#86562C', '#704624', '#5A381C')

    def bronze(x, y, z):
        k = min(len(bands) - 1, max(0, int((23 - y) / 18 * len(bands))))
        n = noise(x * 5, y * 3, 3)
        if n < 0.12:
            return shade(bands[k], -1.0)
        return bands[k]

    def stone(x, y, z):
        n = noise(x, y + z, 11)
        return '#5E5B57' if n < 0.25 else '#77736D' if n > 0.8 else None
    slab = m.part('slab', (0, 0, 0))
    # the crack across the slab's front: runs of (x, y, length) on its face, which glow in the quake
    runs = ((8, 3, 6), (14, 2, 3), (17, 1, 8), (25, 2, 4), (29, 3, 9), (38, 2, 5), (43, 1, 4))
    gbox(slab, (-31, 0, -8), (31, 5, 8), '#6C6863', stone, faces=('front', 'top', 'right'),
         front=[H(x, y, n, '#2A2826') for x, y, n in runs])
    crack = slab.part('crack', (0, 2.5, 7.8))
    for x, y, n in runs:
        crack.box((-31 + x, 4 - y, 7.6), (-31 + x + n, 5 - y, 7.98), '#FF8A28', rim=False, flat=ALL,
                  name=f'crack_{x}')
    tall = {'Q': (2, 3, 4, 5, 6), 'U': (1, 2, 3, 4, 5), 'A': (2, 3, 8, 9, 10), 'K': (0, 5, 6, 11, 12),
            'E': (2, 3, 7, 8, 9)}
    glyphs = {ch: stretch(rows, tall[ch]) for ch, rows in SQUARE.items()}
    letters = word(m, 'letter', 'QUAKE', glyphs, 5, -3, 6, '#4A3018', gap=2, paint=bronze)

    c = m.clip('focused', 4.6)
    c.shake(slab, 0.2, 2.3, amp=(0.6, 0, 0.35), cycles=16)
    c.show(crack, [(0.5, 2.9)], (0, 0, 0.46))
    hops = (0.45, 0.8, 0.62, 1.05, 0.9, 1.35, 1.6, 1.25, 1.75, 1.5)
    for k, l in enumerate(letters):
        # neighbours rock against each other, far enough for their tops only just to meet
        c.wiggle(l, 0.3 + 0.05 * k, 2.0, amp=(0, 0, 4 if k % 2 else -4), cycles=5)
        c.hop(l, hops[k], dur=0.4, height=2.5, squash=0.1)
        c.hop(l, hops[k + 5], dur=0.4, height=2, squash=0.1)
    for k, l in enumerate(letters):
        c.hop(l, 2.45, dur=0.9 + 0.12 * k, height=10, squash=0.25)
    c.squash(slab, 2.5, 0.1, 0.35)
    c.squash(slab, 3.3, 0.08, 0.4)
    # any further and the slab's ends rise into the feet of the letters standing on them
    c.wiggle(slab, 3.6, 0.8, amp=(0, 0, 1.7), cycles=2)
    return m


# -- EasyRPG, Solarus, Lutro, M.U.G.E.N and MESS -----------------------------------------------------------------------
@card('easyrpg')
def easyrpg(mid):
    m = Model(mid, 'EasyRPG', TABLE, note='a wooden treasure chest bound in gold, on little gold feet; its focused '
              'clip rattles it, springs the lid open on a heap of gold, pops a jewel and two coins out in spins and '
              'back, slams it shut and hops')
    wood, gold, iron = '#8A5428', '#E8B83A', '#3A3236'
    bands = ((-15, -11), (11, 15))

    def banded(x, y, z):
        if any(a <= x <= b for a, b in bands):
            return '#FFE07A' if noise(x, y + z, 5) > 0.85 else gold
        n = noise(x * 0.3, y + z, 9)
        if (y % 5) < 1:
            return shade(wood, -1.2)
        return shade(wood, -0.5) if n < 0.2 else shade(wood, 0.4) if n > 0.9 else None

    def side(x, y, z):
        if abs(z) > 8:
            return gold
        return shade(wood, -1.2) if (y % 5) < 1 else None

    def hoard(x, y, z):
        # the walls' tops dark, so the seam under the lid shows as a shadow, never a light line
        if abs(x) > 18 or abs(z) > 8:
            return shade(wood, -1.4)
        n = noise(x, z, 4)
        return '#FFF0A0' if n > 0.82 else '#B8862A' if n < 0.25 else gold

    chest = m.part('chest', (0, 0, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            chest.blk(sx * 17.5, 0, sz * 7.5, 3, 2, 3, gold, rim=False, name=f'foot{sx}{sz}')
    body = ((-20, 2, -10), (20, 20, 10))
    gbox(chest, *body, wood, banded, faces=('front',), right=[at(*body, 'right', side)], top=[at(*body, 'top', hoard)],
         name='chest_body', flat=('back', 'left'))
    chest.box((-4, 13, 10), (4, 20, 10.8), gold, name='lock', front=[R(3, 2, 2, 2, iron), R(3, 4, 2, 1, iron)])
    lid = chest.part('lid', (0, 20, -10))
    steps = ((20, 25, -10, 10), (25, 28, -7, 7), (28, 30, -4, 4))
    for k, (y0, y1, z0, z1) in enumerate(steps):
        gbox(lid, (-20, y0, z0), (20, y1, z1), wood, banded, faces=('front', 'top', 'back'),
             right=[at((-20, y0, z0), (20, y1, z1), 'right', side)], left=[], name=f'lid{k}',
             bottom=[R(0, 0, 40, 20, shade(wood, -1.0)), VENTS(0, 0, 40, 20, shade(wood, -1.8), period=5)]
             if k == 0 else [])
    lid.box((-3, 20, 10), (3, 24, 10.8), gold, name='hasp', front=[R(2, 1, 2, 2, iron)])
    gem = chest.part('gem', (0, 14, 0))
    gem.box((-2, 12, -2), (2, 16, 2), '#E8305A', name='gem_stone', rim=False, front=[P(1, 1, '#FFC0D0')],
            right=[P(1, 1, '#FF90A8')])
    coins = []
    for k, (x, z) in enumerate(((-7, 3), (7, -2))):
        coin = chest.part(f'coin{k}', (x, 15, z))
        coin.box((x - 1.5, 13.5, z - 0.4), (x + 1.5, 16.5, z + 0.4), gold, rim=False,
                 front=[R(1, 0, 1, 3, '#FFF0A0')], back=[R(1, 0, 1, 3, '#FFF0A0')], name=f'coin{k}_disc')
        coins.append(coin)

    c = m.clip('focused', 4.4)
    c.shake(chest, 0.0, 0.5, amp=(0.7, 0, 0), cycles=5)
    c.squash(chest, 0.42, 0.12, 0.3)
    c.swing(lid, 0.55, 2.55, (-105, 0, 0), hold=1.75)
    c.pop(gem, 0.72, 1.35, (0, 20, 2), spin=(0, 720, 0))
    c.pop(coins[0], 0.82, 1.05, (-6, 15, 6), spin=(0, 360, 0))
    c.pop(coins[1], 0.95, 1.1, (7, 13, 5), spin=(0, -360, 0))
    c.squash(chest, 3.1, 0.15, 0.4)
    c.hop(chest, 3.5, dur=0.6, height=3, squash=0.15)
    return m


def ray_rows(size, steps):
    """Four rays round a centre as a bitmap size across: steps of (from, to, half width), along and across each ray."""
    c = size / 2
    rows = []
    for j in range(size):
        row = ''
        for i in range(size):
            x, y = i + .5 - c, c - (j + .5)
            on = any(r0 <= a < r1 and b < hw for a, b in ((abs(x), abs(y)), (abs(y), abs(x))) for r0, r1, hw in steps)
            row += '#' if on else '.'
        rows.append(row)
    return rows


@card('solarus')
def solarus(mid):
    m = Model(mid, 'Solarus', EMBLEM, note='a blocky sun, its pointed rays in two rings; its focused clip crouches it, '
              'springs it up and lands it with a squash, turns its two rings of rays opposite ways and pulses its '
              'glow')
    cy = 25
    sun = m.part('sun', (0, 2, 0))

    def glow(x, y, z):
        d = math.hypot(x, y - cy)
        return '#FFF6B0' if d < 4.5 else '#FFE24A' if d < 8.5 else '#FFC424' if d < 11.2 else '#F79A18'

    def ray(x, y, z):
        d = max(abs(x), abs(y - cy), math.hypot(x, y - cy) * 0.75)
        return '#FFD040' if d < 18 else '#FFB020' if d < 21 else '#F48A14'
    disc = blocks(sun, 'disc', disc_rows(13), {'#': '#F5A623'}, -13, cy + 13, -3, 6, paint=glow, pivot=(0, cy, 0))
    # the two rings lie one behind the other, so turning opposite ways their rays pass and never cut through each other
    ra = blocks(sun, 'rays', ray_rows(46, ((15, 18, 3), (18, 21, 2), (21, 23, 1))), {'#': '#F7A51E'}, -23, cy + 23,
                0, 2, paint=ray, pivot=(0, cy, 0))
    rb = sun.part('rays2', (0, cy, 0), rot=(0, 0, 45))
    add_blocks(rb, ray_rows(40, ((15, 18, 2), (18, 20, 1))), {'#': '#F7A51E'}, -20, cy + 20, -2, 1.95, paint=ray)

    c = m.clip('focused', 4.2)
    c.hop(sun, 0.05, dur=1.25, height=6, squash=0.2)
    c.turn(ra, 0.55, 2.3, (0, 0, -360))
    c.turn(rb, 0.65, 2.3, (0, 0, 360))
    # pulses any bigger would push the disc's edge into the rays' inner ends
    for t, k in ((1.45, 0.12), (2.05, 0.1)):
        c.curve(disc, 'scale', t, 0.5, lambda u, k=k: (k * math.sin(math.pi * u),) * 3)
    c.curve(ra, 'scale', 2.8, 0.6, lambda u: (0.18 * math.sin(math.pi * u), 0.18 * math.sin(math.pi * u), 0))
    c.curve(rb, 'scale', 2.95, 0.6, lambda u: (0.18 * math.sin(math.pi * u), 0.18 * math.sin(math.pi * u), 0))
    c.wiggle(sun, 3.25, 0.9, amp=(0, 0, 6), cycles=2)
    return m


def tube_rows(path, width, w, h, x0, ytop, mirror=False):
    """A thick line through path [(x, y)] (in units) as a bitmap of w x h cells whose top left is (x0, ytop): the cells
    within width / 2 of it (and of its mirror image across x = 0, when mirror)."""
    def dist(px, py, a, b):
        (ax, ay), (bx, by) = a, b
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - ax - t * dx, py - ay - t * dy)
    rows = []
    for j in range(h):
        row = ''
        for i in range(w):
            x, y = x0 + i + .5, ytop - j - .5
            xs = (x, -x) if mirror else (x,)
            on = any(dist(xx, y, path[k], path[k + 1]) <= width / 2 for xx in xs for k in range(len(path) - 1))
            row += '#' if on else '.'
        rows.append(row)
    return rows


NOTE = ['...##', '...#.#', '...#..', '.###..', '####..', '.##...']


@card('lutro')
def lutro(mid):
    m = Model(mid, 'Lutro', EMBLEM, note="a golden lyre on its wooden sound box, five strings and two notes in the "
              "air; its focused clip plucks the strings one after another as the notes float up, sways it, and strums "
              "them all with a hop")
    gold, wood = '#E0A830', '#8A4A22'
    lyre = m.part('lyre', (0, 0, 0))
    lyre.box((-14, 0, -4), (14, 10, 4), wood, name='soundbox',
             front=[H(1, 1, 26, gold), H(1, 8, 26, gold), C(14, 5, 2.6, '#2A1408'), C(14, 5, 1.4, '#1A0C04')],
             top=[R(4, 3, 20, 2, shade(wood, -1))])
    shine = lambda x, y, z: '#FFD870' if y > 40 else '#F0BC40' if y > 26 else None
    add_blocks(lyre, tube_rows([(10, 10), (14.5, 18), (18.5, 27), (18, 36), (15, 43), (11.5, 46.5)], 3.6, 44, 38,
                               -22, 48, mirror=True), {'#': gold}, -22, 48, -1.5, 3, paint=shine, tag='arm')
    lyre.box((-17, 36.98, -2.5), (17, 40, 2.5), '#5A3018', name='yoke', front=[H(1, 1, 32, shade(gold, -0.5))])
    for k in range(5):
        lyre.blk(-6 + 3 * k, 40, 0, 1, 1.5, 1, gold, rim=False, name=f'peg{k}')
    lyre.box((-8, 10, -1.2), (8, 11.5, 1.2), '#3A2010', name='bridge', rim=False)
    strings = []
    for k in range(5):
        x = -6 + 3 * k
        s = lyre.part(f'string{k}', (x, 11.5, 0))
        s.box((x - 0.3, 11.5, -0.3), (x + 0.3, 37, 0.3), '#F4ECD6', rim=False, flat=ALL, name=f'string{k}_gut')
        strings.append(s)
    notes = [sprite(m.part(f'note_path{k}', (x, y, 0)), f'note{k}', NOTE, {'#': '#FFF2D0'}, x, y, -0.5, depth=1.0,
                    pivot=(x + 3, y - 6, 0)) for k, (x, y) in enumerate(((19, 52), (23, 40)))]

    c = m.clip('focused', 4.4)
    for k, s in enumerate(strings):
        c.shake(s, 0.15 + 0.2 * k, 0.6, amp=(0.5, 0, 0.2), cycles=7)
    c.path(notes[0].parent, 0.2, 2.0, [(-2, 3, 0), (1, 6, 0), (-1, 9, 0)])
    c.path(notes[1].parent, 0.5, 1.9, [(2, 3, 0), (0, 6, 0), (3, 8, 0)])
    c.wiggle(notes[0], 0.2, 2.0, amp=(0, 0, 18), cycles=3)
    c.wiggle(notes[1], 0.5, 1.9, amp=(0, 0, -18), cycles=3)
    c.wiggle(lyre, 1.2, 1.2, amp=(0, 0, 5), cycles=1.5)
    for s in strings:
        c.shake(s, 2.5, 0.7, amp=(0.6, 0, 0.2), cycles=8)
    c.hop(lyre, 2.45, dur=0.6, height=3, squash=0.16)
    for k, n in enumerate(notes):
        c.hop(n, 2.6 + 0.1 * k, dur=0.6, height=5, squash=0.0, spin=(0, 360, 0))
    c.wiggle(lyre, 3.3, 0.9, amp=(0, 0, -3), cycles=2)
    return m


@card('mugen')
def mugen(mid):
    m = Model(mid, 'M.U.G.E.N', TABLE, note='an arcade stick for a fighting game: a red ball-top lever and six buttons '
              'on a black case printed M.U.G.E.N; its focused clip rolls the lever through a special move and punches, '
              'mashes a combo, then throws an uppercut that hops the whole stick')
    case = m.part('case', (0, 0, 0))
    case.box((-21, 0, -13), (21, 8, 13), '#1C1C22', name='case_body',
             top=[R(1, 1, 40, 24, '#24242C'), T(13, 20, 'M.U.G.E.N', '#ECECEC'), H(13, 17, 27, '#D83A2A'),
                  H(13, 18, 20, '#F0A020'), C(10, 13, 6, '#121216'), C(10, 13, 4, '#2E2E36'),
                  R(31, 2, 3, 2, '#ECECEC'), R(36, 2, 3, 2, '#ECECEC')],
             front=[H(2, 3, 38, '#D83A2A'), H(2, 4, 38, '#8A2018')], right=[H(1, 3, 24, '#D83A2A')])
    stick = case.part('stick', (-11, 8, 0))
    stick.box((-11.7, 8, -0.7), (-10.3, 17, 0.7), '#C8CCD2', rim=False, name='stick_shaft')
    stick.box((-14, 16, -3), (-8, 22, 3), '#E0302A', name='stick_ball', top=[P(1, 1, '#FF9A90'), P(2, 1, '#FF6A60')],
              front=[P(1, 1, '#FF6A60')])
    buttons = []
    layout = ((2, -4, '#E83A3A'), (8.5, -5, '#F0C020'), (15, -4.5, '#3A7AE8'),
              (0.5, 3, '#40B850'), (7, 2, '#ECECEC'), (13.5, 2.5, '#9A50D0'))
    for k, (x, z, col) in enumerate(layout):
        b = case.part(f'button{k}', (x, 8, z))
        b.blk(x, 8, z, 5, 1.6, 5, col, name=f'button{k}_cap', top=[R(0, 0, 5, 5, 'base'), P(1, 1, 'base+1.5'),
                                                                   P(2, 1, 'base+1'), H(1, 4, 4, 'base-1'),
                                                                   V(4, 1, 4, 'base-1')])
        buttons.append(b)

    c = m.clip('focused', 4.4)
    c.path(stick, 0.15, 0.6, [(22, 0, 0), (16, 0, -16), (0, 0, -22)], channel='rotation')
    c.press(buttons[0], 0.68, depth=0.8)
    c.squash(case, 0.72, 0.06, 0.3)
    for k, t in enumerate((1.25, 1.4, 1.55, 1.85, 2.0, 2.15)):
        c.press(buttons[k], t, depth=0.8)
    c.wiggle(stick, 1.2, 1.2, amp=(14, 0, 10), cycles=4)
    c.path(stick, 2.55, 0.5, [(0, 0, -22), (22, 0, 0), (16, 0, -16)], channel='rotation')
    for b in buttons[:3]:
        c.press(b, 3.02, depth=0.8)
    c.hop(case, 3.05, dur=0.65, height=4, squash=0.18)
    c.wiggle(case, 3.7, 0.6, amp=(0, 6, 0), cycles=2)
    return m


@card('mess')
def mess(mid):
    m = Model(mid, 'MESS', EMBLEM, note='a stack of little machines: a desktop computer, a console on it, a wood-grain '
              'television showing a made-up game and a handheld on top; its focused clip powers them on one after '
              'another, flips the handheld up in a spin and wobbles the whole stack like a jelly')
    pc = m.part('pc', (0, 0, 0))
    pc.box((-18, 0, -10), (18, 6, 10), '#CFC6AE', name='pc_case',
           front=[R(3, 2, 10, 2, '#5A5448'), SLOT(4, 2, 8, 1), R(16, 2, 8, 2, '#B8AE96'),
                  VENTS(27, 1, 7, 4, 'base-1.2', period=2, vertical=True)],
           top=[H(0, 2, 36, 'base-0.4')])
    pc_lamp = parts.light(pc, 'pc_lamp', (-3, 3, 0), (-2, 4, 10), '#5AFF6A')
    console = pc.part('console', (0, 6, 0), rot=(0, 5, 0))
    console.box((-13, 6, -8), (13, 11, 8), '#2C2C34', name='console_case',
                front=[R(2, 1, 4, 2, '#15151A'), R(7, 1, 4, 2, '#15151A'), H(13, 2, 10, '#D83A2A')],
                top=[SLOT(5, 4, 16, 2), H(0, 13, 26, '#D83A2A')])
    console_lamp = parts.light(console, 'console_lamp', (10, 7.5, 0), (11, 8.5, 8), '#FF3A2A')
    tv = console.part('tv', (0, 11, 0), rot=(0, -8, 0))
    tv.box((-10, 11, -2), (10, 25, 6), '#7A4A26', name='tv_front',
           front=[WOOD(0, 0, 20, 14, '#7A4A26'), R(1, 1, 15, 12, '#2A2622'),
                  GAME(2, 2, 13, 10, 'shooter', ('#0A0820', '#C8D0FF', '#FF5A8A', '#5AE0FF', '#FFE04A', '#FFFFFF'),
                       screen=True),
                  R(17, 2, 2, 2, '#C8B48A'), R(17, 5, 2, 2, '#C8B48A'), VENTS(17, 9, 2, 4, '#3A2416', period=2)],
           right=[WOOD(0, 0, 8, 14, '#7A4A26')], top=[WOOD(0, 0, 20, 8, '#8A5630')])
    tv.box((-8, 13, -9), (8, 23, -2), '#5A3A20', name='tv_back')
    tv_lamp = parts.light(tv, 'tv_lamp', (7, 12, 0), (8, 13, 6), '#FFC040')
    handheld = tv.part('handheld', (1, 25, 1), rot=(0, 14, 0))
    handheld.box((-3.5, 25, -0.5), (5.5, 38, 2.5), '#D04848', name='handheld_body',
                 front=[R(1, 1, 7, 6, '#2A2630'), R(2, 2, 5, 4, '#7AC0A0'), DPAD(1, 8, '#2A2A30', 3),
                        BTN(5, 8, '#F0D040', 2)],
                 back=[H(1, 3, 7, 'base-1')])
    hh_lamp = parts.light(handheld, 'hh_lamp', (-3, 32, 0), (-2, 33, 2.5), '#FF3A2A')

    machines, lamps = (pc, console, tv, handheld), (pc_lamp, console_lamp, tv_lamp, hh_lamp)
    c = m.clip('focused', 4.4)
    for k, (machine, lamp) in enumerate(zip(machines, lamps)):
        t = 0.2 + 0.32 * k
        c.show(lamp, [(t, 4.15)], lamp.out)
        c.squash(machine, t, 0.1, 0.3)
    c.hop(handheld, 1.6, dur=1.0, height=11, squash=0.25, spin=(0, 360, 0))
    for k, machine in enumerate(machines[:3]):
        c.wiggle(machine, 2.55 + 0.06 * k, 1.4, amp=(0, 0, 2.2 + 0.6 * k), cycles=2.5)
    c.hop(handheld, 3.6, dur=0.5, height=2, squash=0.15)
    return m


# -- AGS, ChaiLove, OpenBOR and Ports ----------------------------------------------------------------------------------
def puff(c, part, t0, dur, rise=(0, 7, 0), sway=8.0):
    """Steam or smoke: rises by `rise` swaying, swells and shrinks away to nothing, comes back down unseen and grows
    again where it started, so it ends at rest."""
    up, back = 0.7, 0.82

    def pos(u):
        k = inout(u / up) if u < up else (1 - (u - up) / (back - up) if u < back else 0.0)
        return tuple(r * k for r in rise)

    def scale(u):
        if u < 0.3:
            s = 0.25 * math.sin(math.pi * u / 0.6)
        elif u < up:
            s = 0.25 - 1.25 * (u - 0.3) / (up - 0.3)
        elif u < back:
            s = -1.0
        else:
            s = -1.0 + (u - back) / (1 - back)
        return (s, s, s)
    c.curve(part, 'position', t0, dur, pos)
    c.curve(part, 'scale', t0, dur, scale)
    c.curve(part, 'rotation', t0, dur * up, lambda u: (0, 0, sway * math.sin(2 * math.pi * u)))


def handle(part, x0, y0, y1, reach, z, colour, name='handle'):
    """A cup's handle on its right: two arms out from x0 and an upright joining them, boxes that only touch."""
    t = 3
    part.box((x0, y1 - t, -z), (x0 + reach - t, y1, z), colour, name=f'{name}_top')
    part.box((x0 + reach - t, y0, -z), (x0 + reach, y1, z), colour, name=f'{name}_side')
    part.box((x0, y0, -z), (x0 + reach - t, y0 + t, z), colour, name=f'{name}_foot')


WISP = ['.#', '#.', '#.', '.#', '.#', '#.']
HEART = ['.##...##.', '####.####', '#########', '#########', '.#######.', '..#####..', '...###...', '....#....']


@card('ags')
def ags(mid):
    m = Model(mid, 'Adventure Game Studio', TABLE, note="a tall royal-blue mug of tea, steam curling up from it; its "
              "focused clip sends the steam up in puffs, then hops the mug round in a spin and lands it with a squash")
    blue, r, h = '#2438C0', 11, 26

    def glaze(x, y, z):
        if abs(y - h) < 1e-6:
            d = math.hypot(x, z)
            return '#4A62E8' if d > r - 1.6 else '#0E1460' if d > r - 3.2 else (
                '#8A5A34' if math.hypot(x + 3, z + 3) < 2 else '#5A3418')
        if y > h - 1:
            return '#4A62E8'
        if y < 2:
            return shade(blue, -0.7)
        if -8 <= x <= -6 and 5 < y < h - 3:
            return '#6A86F4'
        return None
    mug = m.part('mug', (0, 0, 0))
    cylinder(mug, 0, 0, 0, r, h, blue, paint=glaze, name='body')
    handle(mug, r, 7, 21, 7, 2, blue)
    wisps = [blocks(mug, f'steam{k}', WISP, {'#': '#E4E8F2'}, x - 1.5, h + 11, z - 0.75, 1.5, cell=1.5, rim=False,
                    flat=ALL, pivot=(x, h + 2, z)) for k, (x, z) in enumerate(((-6, -2), (0, 2), (6, -1)))]

    c = m.clip('focused', 4.6)
    for k, w in enumerate(wisps):
        puff(c, w, 0.05 + 0.45 * k, 1.9, rise=(0, 8, 0), sway=10 if k % 2 else -10)
        puff(c, w, 2.5 + 0.25 * k, 1.5, rise=(0, 6, 0), sway=-8 if k % 2 else 8)
    c.hop(mug, 2.0, dur=1.0, height=7, squash=0.22, spin=(0, 360, 0))
    c.wiggle(mug, 3.2, 0.8, amp=(0, 0, 5), cycles=2)
    return m


@card('chailove')
def chailove(mid):
    m = Model(mid, 'ChaiLove', TABLE, note='a blue cup of chai on its saucer, a heart drawn in the foam, a spoon in it '
              'and a heart of steam above; its focused clip stirs the spoon round, beats the heart of steam and clinks '
              'the cup on its saucer')
    glaze, pale, saucer_c = '#25AAE1', '#AEE7FF', '#166385'
    sr, cr, ch = 21, 12, 13
    top = 2.5 + ch

    def heart_at(x, z, cx=0.0, cz=1.0):
        i, j = int(math.floor(x - cx + 4.5)), int(math.floor(z - cz + 4))
        return 0 <= j < len(HEART) and 0 <= i < len(HEART[j]) and HEART[j][i] == '#'

    def saucer_paint(x, y, z):
        if abs(y - 2.5) < 1e-6:
            d = math.hypot(x, z)
            return '#2A8AB8' if d > sr - 2 else '#1A6E96' if d > cr + 2 else '#0E4A68'
        return '#2A8AB8' if y > 1.5 else None

    def cup_paint(x, y, z):
        if abs(y - top) < 1e-6:
            d = math.hypot(x, z)
            if d > cr - 1.6:
                return pale
            if d > cr - 3:
                return '#1A7AA8'
            return '#FFF4E4' if heart_at(x, z) else '#9A5A26'
        if y > top - 1:
            return pale
        return '#5CC6F0' if -9 <= x <= -7 and 5 < y < top - 3 else None
    saucer = m.part('saucer', (0, 0, 0))
    cylinder(saucer, 0, 0, 0, sr, 2.5, saucer_c, paint=saucer_paint, name='plate')
    cup = saucer.part('cup', (0, 2.5, 0))
    cylinder(cup, 0, 2.5, 0, cr, ch, glaze, paint=cup_paint, name='body')
    handle(cup, cr, 6, 13, 6, 1.5, glaze)
    spoon = cup.part('spoon', (0, 8, 0))
    spoon.box((-0.6, 8, -0.6), (0.6, 24, 0.6), '#C8CCD2', rot=(0, 0, -24), origin=(0, 8, 0), rim=False,
              name='spoon_handle')
    steam = cup.part('steam', (-4, top + 4, -2))
    # beating about a point a little below its middle, so its tip hardly presses into the wisp it rises from
    heart = sprite(steam, 'heart', HEART, {'#': '#FFE2EA'}, -8.5, top + 15, -3, depth=1.5,
                   pivot=(-4, top + 10, -2.25))
    curl = sprite(steam, 'curl', WISP, {'#': '#F2EEF2'}, -5, top + 7, -3, depth=1.5)

    c = m.clip('focused', 4.4)
    c.turn(spoon, 0.1, 1.6, (0, 720, 0))
    for t in (0.5, 0.78, 2.1, 2.38):
        c.curve(heart, 'scale', t, 0.24, lambda u: (0.22 * math.sin(math.pi * u),) * 3)
    c.path(steam, 0.3, 3.4, [(1, 2, 0), (-1, 4, 0), (1, 3, 0)])
    c.wiggle(curl, 0.3, 3.4, amp=(0, 0, 12), cycles=4)
    c.hop(cup, 2.9, dur=0.5, height=2.5, squash=0.16)
    c.squash(saucer, 3.28, 0.08, 0.35)
    c.wiggle(cup, 3.5, 0.7, amp=(0, 0, 4), cycles=2)
    return m


@card('openbor')
def openbor(mid):
    m = Model(mid, 'OpenBOR', TABLE, note="a dented blue oil drum from a beat 'em up's street, a hazard band round it "
              "and bungs in its lid; its focused clip knocks it tipping to one side and rocking back, sends its lid "
              "flying off in a spin and landing back, then a second blow bounces it")
    blue, r, h = '#2A5CB8', 13, 36

    def paint(x, y, z):
        if abs(y - h) < 1e-6:
            d = math.hypot(x, z)
            if math.hypot(x - 6, z + 4) < 1.8 or math.hypot(x + 6, z + 5) < 1.2:
                return '#1A2A50'
            return '#4A7AD8' if d > r - 1.5 else None
        for band in (11.5, 24.5):
            if abs(y - band) < 0.6:
                return '#5A86E0'
            if abs(y - band + 1) < 0.6:
                return '#1A3A7A'
        if 15 <= y < 21:
            return '#F2C230' if int(x + y + z + 100) % 4 < 2 else '#1A1A1E'
        if y < 3 and noise(x + z, y, 2) < 0.5:
            return '#7A4A2C'
        return None
    drum = m.part('drum', (-r, 0, 0))
    bounce = drum.part('bounce', (r, 0, 0))
    body = bounce.part('body', (0, 0, 0))
    hollow = [R(0, 0, 5, 7, '#1E4590'), H(0, 0, 5, '#122A5C'), H(0, 1, 5, '#183A7A'), H(0, 6, 5, '#3A6AC8')]
    for k, (u0, u1, v0, v1) in enumerate(round_rects(r)):
        # the dent: the front right column pushed in above the upper hoop
        spans = ((0, 26, v1), (26, 33, v1 - 1.6), (33, h, v1)) if (u0, u1) == (5, 10) else ((0, h, v1),)
        for y0, y1, z1 in spans:
            frm, to = (u0, y0, v0), (u1, y1, z1)
            body.box(frm, to, blue, rim=False, flat=('back', 'left', 'bottom'), name=f'col{k}_{y0}',
                     front=[at(frm, to, 'front', paint)] + (hollow if z1 < v1 else []),
                     right=[at(frm, to, 'right', paint)], top=[at(frm, to, 'top', paint)])
    lid = body.part('lid', (0, h, 0))
    cylinder(lid, 0, h, 0, r - 2, 1.4, '#22489A', paint=lambda x, y, z: '#3A68C8' if y > h + 1 else None,
             faces=('front', 'right', 'top'), name='lid')

    c = m.clip('focused', 4.6)
    c.curve(drum, 'rotation', 0.25, 0.75, lambda u: (0, 0, 20 * math.sin(math.pi * min(1, u * 1.3)) * (1 - u) ** 0.3
                                                      if u < 0.77 else 0))
    c.curve(bounce, 'rotation', 0.82, 0.5, lambda u: (0, 0, -7 * math.sin(math.pi * u)))
    c.pop(lid, 0.32, 1.25, (-5, 17, 2), spin=(360, 0, 0))
    c.squash(body, 1.57, 0.14, 0.4)
    c.shake(bounce, 2.2, 0.35, amp=(0.9, 0, 0), cycles=3)
    c.hop(bounce, 2.5, dur=0.75, height=6, squash=0.22, lean=(0, 0, 8))
    c.wiggle(drum, 3.3, 1.0, amp=(0, 0, 4), cycles=2)
    return m


@card('ports')
def ports(mid):
    m = Model(mid, 'Ports', TABLE, note='a little cargo ship on the sea, stacked with coloured containers, its bridge '
              'and funnel at the stern; its focused clip rocks it on the swell, puffs smoke from the funnel, rolls a '
              'wave past and sounds its horn with a squash')
    sea = m.part('sea', (0, 0, 0))

    def waves(x, y, z):
        if abs(y - 4) < 1e-6:
            return '#7AB8F0' if (int(x * 0.5 + z * 0.9) % 6 == 0 and int(z) % 4 == 0) else None
        return '#4A8AE0' if y > 3 else None
    gbox(sea, (-28, 0, -15), (28, 4, 15), '#2A6AC8', waves, faces=('front', 'right', 'top'), flat=('back', 'left'),
         name='sea_slab')
    wave = sea.part('wave', (-14, 4, 11))
    wave.box((-19, 4, 10.5), (-9, 4.8, 12), '#CFE6FF', rim=False, name='wave_crest', top=[H(1, 0, 8, '#FFFFFF')])
    ship = m.part('ship', (0, 4, 0))
    navy, red = '#163E66', '#B83222'

    def hull(x, y, z):
        if abs(y - 9) < 1e-6:
            return '#B8BCC4' if (int(x) % 5) else '#9A9EA6'
        if y < 5:
            return red
        if y > 8:
            return '#F2F2EE'
        return None
    for frm, to in (((-20, 2, -6), (16, 9, 6)), ((16, 2, -4.5), (20, 9, 4.5)), ((20, 3, -2.5), (23, 9, 2.5))):
        gbox(ship, frm, to, navy, hull, faces=('front', 'right', 'top', 'left'), flat=('back',), name=f'hull{frm[0]}')
    ship.box((-19, 9, -5), (-12, 19, 5), '#ECEEF0', name='bridge',
             front=[H(1, 2, 5, '#1E2A38'), H(1, 5, 5, '#1E2A38'), R(0, 0, 7, 1, '#D8DCE0')],
             right=[R(1, 1, 8, 2, '#1E2A38'), H(1, 5, 8, '#1E2A38')], top=[R(1, 1, 5, 8, '#C8CCD2')])
    ship.box((-18, 19, -1.5), (-15, 24, 1.5), red, name='funnel', front=[R(0, 0, 3, 1, '#1A1A1E')],
             right=[R(0, 0, 3, 1, '#1A1A1E')], top=[R(0, 0, 3, 3, '#1A1A1E')])
    ship.box((19, 9, -0.4), (19.8, 16, 0.4), '#C8CCD2', rim=False, name='mast')
    colours = (('#D84A3A', '#3A7AD0', '#F0B030'), ('#3AA060', '#E8E4DC', '#D84A3A'), ('#F0B030', '#D84A3A', '#3A7AD0'),
               ('#3A7AD0', '#F0B030', '#3AA060'))
    for k, row in enumerate(colours):
        x0 = -10 + 6.5 * k
        for tier in range(2 if k != 2 else 1):
            y0 = 9 + 3 * tier
            cols = row if tier == 0 else row[::-1]
            ship.box((x0, y0, -5), (x0 + 6, y0 + 3, 5), cols[0], name=f'boxes{k}_{tier}',
                     front=[VENTS(0, 0, 6, 3, 'base-0.8', period=2, vertical=True)],
                     top=[R(0, 0, 6, 3, cols[2]), R(0, 3, 6, 4, cols[1]), R(0, 7, 6, 3, cols[0]),
                          H(0, 3, 6, '#1A1A1E'), H(0, 6, 6, '#1A1A1E')],
                     right=[VENTS(0, 0, 10, 3, 'base-0.8', period=2, vertical=True)])
    smoke = []
    for k in range(2):
        s = ship.part(f'smoke{k}', (-16.5, 22.5, 0))
        s.box((-17.5, 21.5, -1), (-15.5, 23.5, 1), '#9A9AA4' if k else '#B8B8C0', rim=False, flat=ALL,
              name=f'smoke{k}_puff')
        smoke.append(s)

    c = m.clip('focused', 4.8)
    c.curve(ship, 'rotation', 0.0, 4.8, lambda u: (4 * math.sin(2 * math.pi * 2 * u), 0,
                                                   2.5 * math.sin(2 * math.pi * 3 * u)))
    c.curve(ship, 'position', 0.0, 4.8, lambda u: (0, 0.6 * math.sin(2 * math.pi * 4 * u), 0))
    for k, s in enumerate(smoke):
        puff(c, s, 0.3 + 0.7 * k, 1.8, rise=(-4, 9, 0), sway=0)
        puff(c, s, 2.2 + 0.7 * k, 1.6, rise=(-5, 8, 0), sway=0)
    c.path(wave, 0.4, 3.4, [(12, 0, 0), (26, 0, 1), (36, 0, 0)])
    c.squash(ship, 3.9, 0.1, 0.45)
    return m


# -- Future Pinball, Visual Pinball and the Z-machine ------------------------------------------------------------------
def flipper(parent, name, px, y, pz, length, side, colour='#ECECEC', rest=28, thick=2.0, tall=1.6):
    """A flipper lying on a playfield, its pivot at (px, pz) and its tip reaching inwards and down the playfield, its
    rubber red: a part to flip (a left one flips with +y, a right one with -y)."""
    part = parent.part(name, (px, y, pz))
    x0, x1 = (px - 1, px + length) if side == 'left' else (px - length, px + 1)
    rubber = [H(0, round(tall) - 1, length + 1, '#D82A2A')]
    part.box((x0, y, pz - thick / 2), (x1, y + tall, pz + thick / 2), colour,
             rot=(0, -rest if side == 'left' else rest, 0), origin=(px, y, pz), name=f'{name}_bat',
             top=[H(0, 0, length + 1, 'base+1')], front=rubber, back=rubber)
    return part


@card('fpinball')
def fpinball(mid):
    m = Model(mid, 'Future Pinball', TABLE, note="a pinball machine on its legs, a made-up comet game on its "
              "backglass and playfield; its focused clip pulls the plunger and fires the ball round the bumpers, flips "
              "it back up and drains it home, the backglass flashing and the bumpers kicking")
    cab = m.part('cabinet', (0, 0, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            cab.blk(sx * 10.5, 0, sz * 19.5, 2, 14, 2, '#C8CCD2', name=f'leg{sx}{sz}', rim=False)
    field = [R(0, 0, 24, 44, '#241A4A'), GRAD(1, 1, 22, 30, '#3A2A7A', '#241A4A', 4), V(20, 6, 36, '#ECECEC'),
             R(21, 6, 3, 36, '#1A1236'), DIAG(1, 30, 7, '#ECECEC', rising=False), DIAG(16, 36, 4, '#ECECEC'),
             C(7, 9, 2.5, '#F0B030'), C(15, 12, 1.5, '#5AE0FF'), R(9, 20, 2, 3, '#FF5A8A'), R(13, 20, 2, 3, '#5AE0FF'),
             T(4, 25, 'COMET', '#FFE04A'), P(5, 4, '#FFFFFF'), P(17, 3, '#FFFFFF'), P(11, 6, '#FFFFFF')]
    cab.box((-12, 14, -22), (12, 26, 22), '#2A2236', name='cabinet_body', top=field,
            front=[R(2, 2, 6, 3, '#3A2E50'), R(10, 4, 4, 2, '#F0B030'), H(0, 0, 24, '#C8CCD2')],
            right=[H(0, 0, 44, '#C8CCD2'), STRIPES(4, 3, 36, ['#FF5A8A', '#F0B030', '#5AE0FF'], h=2)],
            left=[H(0, 0, 44, '#C8CCD2')])
    cab.box((-12, 26, 20), (12, 26.8, 22), '#C8CCD2', name='lockdown', rim=False)
    cab.box((12, 22, 18), (12.6, 23.5, 20), '#E8302A', name='flip_button', rim=False)
    def backglass(k):
        """The backglass's made-up comet game, k steps lighter (lit)."""
        b = (lambda col: shade(col, k)) if k else (lambda col: col)
        return [R(1, 1, 24, 20, b('#0A0820')), GRAD(1, 1, 24, 12, b('#2A1A6A'), b('#0A0820'), 3),
                C(18, 7, 4, b('#C05AE0')), C(17, 6, 1.6, b('#E8A0FF')), DIAG(3, 13, 8, b('#FFE04A')),
                DIAG(3, 14, 7, b('#F08A2A')), C(11.5, 5.5, 1.2, b('#FFF4C0')), T('c', 14, 'COMET', b('#FFE04A')),
                DOTS(2, 2, 22, 1, '#FFFFFF' if k else '#8A8AA0', period=3), P(6, 4, '#FFFFFF'), P(22, 15, '#FFFFFF')]
    box = cab.part('backbox', (0, 26, -19))
    box.box((-13, 26, -22), (13, 48, -16), '#2A2236', name='backbox_body', front=backglass(0),
            right=[STRIPES(1, 3, 4, ['#FF5A8A', '#F0B030', '#5AE0FF'], h=2)])
    # the lit backglass waits just inside the backbox, a hair narrower so its sides never meet the box's
    lamp = box.part('backglass_lit', (0, 37, -16.2))
    lamp.box((-12.98, 26.02, -16.42), (12.98, 47.98, -16.04), '#2A2236', rim=False, name='backglass_lamp',
             front=backglass(2.0), flat=('back', 'left', 'right', 'top', 'bottom'))
    bumpers = []
    for k, (x, z) in enumerate(((-5, -9), (4, -11), (-1, -3))):
        b = cab.part(f'bumper{k}', (x, 26, z))
        b.blk(x, 26, z, 4, 1.4, 4, '#ECECEC', name=f'bumper{k}_skirt', rim=False)
        b.blk(x, 27.4, z, 3, 1.4, 3, '#F0B030' if k != 1 else '#FF5A8A', name=f'bumper{k}_cap', rim=False,
              top=[P(0, 0, '#FFFFFF')])
        bumpers.append(b)
    left = flipper(cab, 'flipper_l', -7, 26, 15, 5, 'left')
    right = flipper(cab, 'flipper_r', 5, 26, 15, 5, 'right')
    plunger = cab.part('plunger', (9.5, 20, 22))
    plunger.box((9, 19.5, 22), (10, 20.5, 25), '#C8CCD2', rim=False, name='plunger_rod')
    plunger.box((8.6, 19.1, 25), (10.4, 20.9, 26), '#E8302A', rim=False, name='plunger_knob')
    ball = cab.part('ball', (10, 26, 17))
    ball.box((8.75, 26, 15.75), (11.25, 28.5, 18.25), '#D8DCE2', rim=False, name='ball_steel',
             top=[P(0, 0, '#FFFFFF')], front=[P(0, 0, '#FFFFFF')])

    c = m.clip('focused', 4.8)
    c.tween(plunger, 'position', 0.1, 0.45, (0, 0, 2.6), ease='in')
    c.tween(plunger, 'position', 0.55, 0.1, (0, 0, -2.6), ease='out_back')
    # up the lane and across the top in front of the backbox, which stands on the playfield's far end
    route = [(0, 0, -31.4), (-5, 0, -31.4), (-12, 0, -30), (-15, 0, -26), (-8, 0, -28), (-12, 0, -21), (-16, 0, -5),
             (-11, 0, -22), (-6, 0, -12), (-8, 0, -3), (-2, 0, 0)]
    seg = 3.7 / (len(route) + 1)
    c.path(ball, 0.65, 3.7, route)
    for k, b in ((3, 0), (4, 1), (5, 2), (8, 2)):
        c.squash(bumpers[b], 0.65 + seg * (k + 1), 0.25, 0.3)
    c.swing(left, 0.65 + seg * 7.6, 0.5, (0, 50, 0), ease_out='out')
    c.swing(right, 0.65 + seg * 9.6, 0.5, (0, -50, 0), ease_out='out')
    c.show(lamp, [(0.7, 1.0), (1.2, 1.5), (2.0, 2.6), (3.4, 4.6)], (0, 0, 0.46))
    c.shake(cab, 2.9, 0.4, amp=(0.4, 0, 0), cycles=4)
    c.hop(cab, 4.1, dur=0.5, height=1.5, squash=0.06)
    return m


@card('vpinball')
def vpinball(mid):
    m = Model(mid, 'Visual Pinball', TABLE, note='the bottom corner of a pinball playfield, tilted up as a real one '
              'is: two flippers, slingshots, a pop bumper and a steel ball cradled on the left flipper; its focused '
              'clip flips the ball into the bumper, which lights and kicks it across, and the right flipper sends it '
              'home, the arrows flashing')
    # tilted up towards its back about its front edge, as a playfield is
    pf = m.part('playfield', (0, 0, 16), rot=(10, 0, 0))
    art = [GRAD(0, 0, 44, 32, '#2A78C8', '#184E8A', 5), C(22, 8, 6.5, '#123C6E'), C(22, 8, 5.5, '#1E5A9A'),
           DIAG(2, 18, 9, '#F2F2EE', rising=False), DIAG(33, 26, 9, '#F2F2EE'), V(1, 4, 14, '#F2F2EE'),
           V(42, 4, 14, '#F2F2EE'), R(11, 17, 3, 3, '#3A1A10'), R(30, 17, 3, 3, '#3A1A10'), R(20, 14, 4, 3, '#3A1A10'),
           C(22, 23, 1.5, '#F0B030'), P(22, 23, '#FFF4C0')]
    pf.box((-22, 0, -16), (22, 3, 16), '#1E5A9A', name='playfield_wood', top=art,
           front=[WOOD(0, 0, 44, 3, '#8A5A2A')], right=[WOOD(0, 0, 32, 3, '#7A4A22')])
    pf.box((-22, 3, 13), (22, 5, 16), '#26262E', name='apron', top=[T('c', 0, 'VISUAL', '#F0B030')],
           front=[H(1, 0, 42, '#3A3A42')])
    for side in (-1, 1):
        pf.box((side * 21.6 - 0.6, 3, -16), (side * 21.6 + 0.6, 7, 13), '#C8CCD2', rim=False, name=f'rail{side}')
        pf.box((side * 15 - 2.5, 3, 0), (side * 15 + 2.5, 6, 7), '#F2F2EE', rot=(0, side * 28, 0),
               origin=(side * 15, 3, 3.5), name=f'sling{side}', front=[H(0, 0, 5, '#D82A2A'), H(0, 2, 5, '#D82A2A')],
               right=[H(0, 0, 7, '#D82A2A')], left=[H(0, 0, 7, '#D82A2A')], top=[R(1, 1, 3, 5, '#E8302A')])
    inserts = []
    # each over its dark square in the playfield's art
    for k, (x0, z0, w, col) in enumerate(((-11, 1, 3, '#FF5A3A'), (-2, -2, 4, '#FFE04A'), (8, 1, 3, '#5AE0FF'))):
        inserts.append(parts.light(pf, f'insert{k}', (x0, 0, z0), (x0 + w, 3, z0 + 3), col, face='top'))
    bumper = pf.part('bumper', (0, 3, -8))
    bumper.blk(0, 3, -8, 9, 2, 9, '#F2F2EE', name='bumper_skirt', top=[C(4.5, 4.5, 3.5, '#D8D8D4')])
    bumper.blk(0, 5, -8, 6, 3, 6, '#E8302A', name='bumper_cap', top=[C(3, 3, 2.2, '#FF6A5A'), P(1, 1, '#FFC0B0')])
    glow = bumper.part('bumper_lit', (0, 6.5, -8))
    glow.box((-2.9, 5.05, -10.9), (2.9, 7.95, -5.1), '#FFD8A8', rim=False, flat=ALL, name='bumper_glow')
    left = flipper(pf, 'flipper_l', -13, 3, 8, 11, 'left', rest=24, thick=2.6, tall=2.4)
    right = flipper(pf, 'flipper_r', 13, 3, 8, 11, 'right', rest=24, thick=2.6, tall=2.4)
    ball = pf.part('ball', (-4.4, 3, 7.6))
    ball.box((-6.4, 3, 5.6), (-2.4, 7, 9.6), '#D8DCE2', name='ball_steel', top=[R(1, 1, 1, 1, '#FFFFFF')],
             front=[R(1, 1, 1, 1, '#FFFFFF'), P(2, 2, '#F4F6FA')])

    c = m.clip('focused', 4.4)
    c.swing(left, 0.2, 0.4, (0, 48, 0), ease_out='out')
    # the ball goes up to the bumper's skirt, not into it, and the bumper's kick only just touches it
    c.path(ball, 0.25, 2.6, [(2.5, 0, -8.7), (10, 0, -8), (8.8, 0, 0.7), (4, 0, -8)])
    c.squash(bumper, 0.75, 0.25, 0.35)
    # the lit cap waits just inside the cap: a held step of its scale brings it out through it
    c.step(glow, 'scale', 0.75, (1.12, 1.12, 1.12))
    c.step(glow, 'scale', 1.15, (1, 1, 1))
    c.swing(right, 1.78, 0.4, (0, -48, 0), ease_out='out')
    for k, ins in enumerate(inserts):
        c.show(ins, [(0.35 + 0.12 * k, 0.8 + 0.12 * k), (1.9 + 0.12 * k, 2.4 + 0.12 * k), (3.3, 4.2)], ins.out)
    c.swing(left, 3.2, 0.3, (0, 20, 0), ease_out='out')
    c.hop(ball, 3.22, dur=0.4, height=2, squash=0.0)
    c.squash(pf, 3.6, 0.05, 0.4)
    return m


@card('zmachine')
def zmachine(mid):
    m = Model(mid, 'Z-machine', DESK, note='a 1980s terminal, amber text adventure prose on its screen, its keyboard '
              'in front and a brass lantern lit beside it; its focused clip puts the lantern out with a flicker, types '
              'a command, and the lantern lights again with a hop and swings')
    case, dark = '#E4DCC4', '#3A3630'
    desk = m.part('desk', (0, 0, 0))
    term = desk.part('terminal', (-5, 0, 0))
    term.box((-19, 0, -13), (9, 7, 3), '#CFC6AE', name='stand', front=[H(2, 3, 24, 'base-1')])
    dark_at, typing, enter, rest_at = 0.62, 0.85, 1.95, 4.3   # the lantern out, the keys, the return key (below)

    def screen(x, y, w, h, t=0.0, length=0.0):
        """The adventure's prose in amber at rest; while it plays, the game answering the lantern going out, the
        player typing LIGHT a letter at every other key, and the answer as the lantern lights again; the prose of
        rest by the clip's end. Each new line scrolls the others up."""
        prose, command = '#FFB028', '#FFD070'
        lines = [('YOU SEE', prose), ('A LAMP.', prose), ('>GET IT', command)]
        if length and dark_at <= t < rest_at:
            lines = lines[1:] + [('DARK!', prose)]
        if length and typing <= t < rest_at:
            typed = sum(1 for k in range(0, 9, 2) if t >= typing + 0.11 * k)
            lines = lines[1:] + [('>' + 'LIGHT'[:typed], command)]
        if length and enter <= t < rest_at:
            lines = lines[1:] + [('GLOWS.', prose)]
        ops = [R(x, y, w, h, '#14100A')] + [T(x, y + 1 + 6 * k, text, col) for k, (text, col) in enumerate(lines)]
        if length and typing <= t < enter and video.blink(t, length, 0.5):
            ops.append(R(x + font.measure(lines[-1][0]) + 1, y + 13, 3, 5, command))
        return ops
    screen.moves = True

    term.box((-21, 7, -12), (11, 31, 4), case, name='monitor',
             front=[R(2, 2, 28, 20, dark), PICTURE(3, 3, 26, 18, screen), H(2, 23, 6, 'base-1')],
             right=[VENTS(3, 4, 10, 14, 'base-1', period=2, vertical=True)], top=[VENTS(4, 3, 24, 8, 'base-0.8')])
    term.box((-17, 9, -20), (7, 29, -12), '#CFC6AE', name='monitor_back')
    keys = parts.keyboard(desk, 'keyboard', -5, 0, 13, 32, 10, case, keys='#5A5650', gap='#2E2A26', h=2.5, back_h=3.5)
    lantern = desk.part('lantern', (19.5, 0, 0))
    brass = '#C08A2C'
    lantern.box((14, 0, -5), (25, 2, 5), brass, name='lantern_base', front=[H(0, 1, 11, 'base-1')])
    lantern.box((15.1, 2, -3.9), (23.9, 14, 3.9), '#4A3A20', name='lantern_dark', rim=False, flat=ALL)
    glow = lantern.part('glow', (19.5, 8, 0))
    glow.box((15, 2, -4), (24, 14, 4), '#FFE08A', name='lantern_glass', rim=False,
             front=[R(0, 0, 9, 12, '#FFE08A'), R(3, 5, 3, 5, '#FFFFFF'), R(4, 3, 1, 2, '#FFF4C0')],
             right=[R(2, 5, 4, 5, '#FFF4C0')], flat=('back', 'left', 'top', 'bottom'))
    for sx in (-1, 1):
        for sz in (-1, 1):
            lantern.box((19.5 + sx * 4.5 - 0.6, 2, sz * 4 - 0.6), (19.5 + sx * 4.5 + 0.6, 14, sz * 4 + 0.6), brass,
                        rim=False, name=f'post{sx}{sz}')
    lantern.box((14.5, 14, -4.5), (24.5, 16, 4.5), brass, name='lantern_cap', top=[R(3, 3, 4, 3, 'base-1')])
    lantern.box((17.5, 16, -2), (21.5, 18, 2), brass, name='lantern_chimney')
    lantern.box((17, 18, -0.5), (18, 21, 0.5), brass, rim=False, name='bail_l')
    lantern.box((21, 18, -0.5), (22, 21, 0.5), brass, rim=False, name='bail_r')
    lantern.box((17, 21, -0.5), (22, 22, 0.5), brass, rim=False, name='bail_top')

    c = m.clip('focused', 4.6)
    for t, s in ((0.25, 0.9), (0.33, 1.0), (0.42, 0.9), (0.5, 1.0), (0.6, 0.9), (2.05, 1.0)):
        c.step(glow, 'scale', t, (s, s, s))
    for k in range(9):
        c.press(keys, typing + 0.11 * k, depth=0.3, dur=0.09)
    c.press(keys, enter, depth=0.5, dur=0.14)
    c.hop(term, 1.98, dur=0.45, height=1.5, squash=0.08)
    c.hop(lantern, 2.05, dur=0.7, height=5, squash=0.2)
    c.wiggle(lantern, 2.8, 1.2, amp=(0, 0, 9), cycles=2)
    return m


# -- the fantasy consoles ----------------------------------------------------------------------------------------------
PICO8 = ('#000000', '#1D2B53', '#7E2553', '#008751', '#AB5236', '#5F574F', '#C2C3C7', '#FFF1E8', '#FF004D', '#FFA300',
         '#FFEC27', '#00E436', '#29ADFF', '#83769C', '#FF77A8', '#FFCCAA')
SWEETIE16 = ('#1A1C2C', '#5D275D', '#B13E53', '#EF7D57', '#FFCD75', '#A7F070', '#38B764', '#257179', '#29366F',
             '#3B5DC9', '#41A6F6', '#73EFF7', '#F4F4F4', '#94B0C2', '#566C86', '#333C57')
WASM4 = ('#071821', '#306850', '#86C06C', '#E0F8CF')
LOWRES = ('#0F0F0F', '#07B0B0', '#4CFFFF', '#F4F4F4', '#FF8400', '#FF5900', '#5A3A8A', '#3A8A3A')
HERO = parts.SPRITES['hero']


@card('pico8')
def pico8(mid):
    m = Model(mid, 'PICO-8', DESK, note="a small blocky fantasy console in PICO-8's dark blue, its sixteen colours a "
              "keypad beside its square screen, a cartridge in its top and its little pad in front; its focused clip "
              "pops the cartridge out in a spin and back, ripples the keypad and sends a figure hopping over the "
              "screen")
    p = PICO8
    console = m.part('console', (0, 0, 0))
    for sx in (-1, 1):
        console.blk(sx * 14, 0, 0, 4, 2, 12, p[0], rim=False, name=f'foot{sx}')
    console.box((-18, 2, -9), (18, 26, 9), p[1], name='console_body',
                front=[R(1, 2, 20, 20, p[0]),
                       GAME(2, 3, 18, 18, 'platform', (p[0], p[12], p[7], p[4], p[11], p[10]), screen=True),
                       R(22, 15, 12, 7, p[0]), T(23, 16, 'P8', p[8]), P(31, 16, p[11]), P(31, 18, p[8])],
                top=[T(3, 3, 'PICO-8', p[8]), SLOT(11, 7, 14, 4), H(2, 15, 32, p[13])],
                right=[VENTS(3, 4, 12, 14, 'base-1', period=2, vertical=True)])
    rows = []
    for j in range(4):
        row = console.part(f'keys{j}', (28.5 - 18, 23 - 3 * j, 9))
        for i in range(4):
            x, y = -18 + 23 + 3 * i, 23 - 3 * j
            row.box((x, y - 2, 9), (x + 2, y, 9.8), p[4 * j + i], rim=False, name=f'key{j}{i}',
                    front=[P(0, 0, shade(p[4 * j + i], 1.2))])
        rows.append(row)
    cart = console.part('cart', (0, 20, 0))
    cart.box((-7, 20, -1.5), (7, 32, 1.5), '#5F574F', name='cart_shell',
             front=[R(1, 1, 12, 6, p[7]), GAME(2, 2, 10, 4, 'platform', (p[0], p[12], p[7], p[4], p[11], p[10])),
                    H(2, 1, 6, p[8])], back=[R(1, 1, 12, 6, p[6])], top=[VENTS(1, 1, 12, 1, 'base-1', period=2,
                                                                             vertical=True)])
    hero = parts.pixels(console, 'hero', HERO, {'#': p[14]}, -9, 13, 9.0)
    pad = m.part('pad', (0, 0, 16))
    pad.box((-8, 0, 12), (8, 2.5, 19), p[5], name='pad_body',
            top=[DPAD(1, 1, p[0], 5), BTN(10, 3, p[8], 2), BTN(13, 1, p[12], 2), T(9, 0, 'O', p[7], tiny=True),
                 T(13, 4, 'X', p[7], tiny=True)])
    o_btn = parts.button(pad, 'o_button', (1.5, 2.5, 14.5), (3.5, 3.1, 16.5), p[8])

    c = m.clip('focused', 4.4)
    c.pop(cart, 0.15, 1.0, (0, 7, 0), spin=(0, 360, 0))
    c.squash(console, 1.12, 0.12, 0.38)
    for j, row in enumerate(rows):
        c.press(row, 1.45 + 0.12 * j, depth=0.6, dur=0.25, axis=(0, 0, -1))
        c.press(row, 2.75 + 0.1 * (3 - j), depth=0.6, dur=0.25, axis=(0, 0, -1))
    c.path(hero, 1.5, 2.2, [(2, 0, 0), (4, 3, 0), (5, 0, 0)])
    c.hop(hero, 2.0, dur=0.5, height=4, squash=0.0)
    c.press(o_btn, 1.98, depth=0.5)
    c.hop(pad, 2.6, dur=0.5, height=2.5, squash=0.15)
    c.hop(console, 3.6, dur=0.55, height=2.5, squash=0.14)
    return m


@card('tic80')
def tic80(mid):
    m = Model(mid, 'TIC-80', DESK, note="a tiny fantasy computer in TIC-80's blue and navy, a made-up dungeon game on "
              "its wide screen, a cartridge in its side and its keyboard in front; its focused clip pops the cartridge "
              "out in a flip and back, types, walks a figure to the chest on the screen and hops the computer")
    p = SWEETIE16
    computer = m.part('computer', (0, 0, 0))
    for sx in (-1, 1):
        computer.blk(sx * 11, 0, -3, 5, 3, 10, p[8], rim=False, name=f'foot{sx}')
    computer.box((-17, 3, -10), (17, 29, 4), p[10], name='computer_body',
                 front=[R(0, 0, 34, 3, p[8]), R(0, 23, 34, 3, p[8]), R(2, 4, 30, 18, p[0]),
                        GAME(3, 5, 28, 16, 'maze', (p[0], p[7], p[9], p[3], p[4], p[12]), screen=True)],
                 right=[R(0, 0, 14, 3, p[8]), R(0, 23, 14, 3, p[8]), SLOT(4, 9, 6, 8)],
                 top=[R(0, 0, 34, 14, p[8]), T('c', 6, 'TIC-80', p[12]), H(2, 2, 30, p[15])],
                 back=[R(0, 0, 34, 26, p[9])])
    cart = computer.part('cart', (17, 16, -4))
    cart.box((13, 11.5, -6.5), (22, 20.5, -1.5), p[15], name='cart_shell',
             right=[R(1, 1, 3, 7, p[12]), R(1, 2, 3, 2, p[4])], top=[H(1, 2, 7, p[14])],
             front=[R(4, 1, 4, 7, p[14]), GAME(4, 2, 4, 5, 'maze', (p[0], p[7], p[9], p[3], p[4], p[12]))])
    keyboard = parts.keyboard(computer, 'keyboard', 0, 0, 11, 30, 10, p[15], keys=p[13], gap=p[0], h=2.5, back_h=3)
    hero = parts.pixels(computer, 'hero', HERO, {'#': p[4]}, -10, 15, 4.0)

    c = m.clip('focused', 4.4)
    c.pop(cart, 0.15, 1.05, (4, 7, 2), spin=(360, 0, 0))
    c.squash(computer, 1.15, 0.1, 0.35)
    for k in range(8):
        c.press(keyboard, 1.35 + 0.1 * k, depth=0.3, dur=0.08)
    c.path(hero, 1.4, 2.0, [(4, 0, 0), (8, -3, 0), (13, -3, 0), (16, 0, 0)])
    c.hop(hero, 2.5, dur=0.45, height=3, squash=0.0)
    c.hop(computer, 3.45, dur=0.6, height=3, squash=0.16)
    c.wiggle(computer, 3.95, 0.45, amp=(0, 0, 3), cycles=1.5)
    return m


@card('wasm4')
def wasm4(mid):
    m = Model(mid, 'WASM-4', UPRIGHT, note="a little square green handheld with notched corners, a made-up platform "
              "game on its square screen in WASM-4's four greens; its focused clip presses its buttons and rocks its "
              "pad as the figure hops, then flips the handheld round in a jump")
    body_c, ctrl, bezel = '#638F34', '#D2E6BC', '#1A2412'
    p = WASM4
    hand = m.part('handheld', (0, 0, 0))
    hand.box((-12, 0, -3), (12, 40, 3), body_c, name='body_mid',
             front=[R(2, 2, 20, 20, bezel),
                    GAME(3, 3, 18, 18, 'platform', (p[0], p[3], p[2], p[1], p[0], p[1]), screen=True),
                    T('c', 24, 'WASM-4', ctrl)],
             back=[T('c', 6, 'WASM-4', shade(body_c, -1)), VENTS(4, 26, 16, 6, 'base-1')])
    for sx in (-1, 1):
        hand.box((sx * 12, 3, -3) if sx > 0 else (-15, 3, -3), (15, 37, 3) if sx > 0 else (-12, 37, 3), body_c,
                 name=f'body_side{sx}')
    dpad = parts.cross(hand, 'dpad', -7, 9, 3, size=7, h=1, colour=ctrl, flat=False)
    b1 = hand.part('button_x', (5, 10, 3))
    b1.box((3.5, 8.5, 3), (6.5, 11.5, 4), ctrl, rim=False, name='button_x_cap', front=[BTN(0, 0, ctrl, 3)])
    b2 = hand.part('button_z', (9.5, 12, 3))
    b2.box((8, 10.5, 3), (11, 13.5, 4), ctrl, rim=False, name='button_z_cap', front=[BTN(0, 0, ctrl, 3)])
    hero = parts.pixels(hand, 'hero', HERO, {'#': p[0]}, -3, 27, 3.0)

    c = m.clip('focused', 4.4)
    for t in (0.3, 0.75, 1.2):
        c.press(b1, t, depth=0.6, axis=(0, 0, -1))
        c.hop(hero, t + 0.03, dur=0.42, height=4, squash=0.0)
    c.presses(b2, (0.52, 0.98), depth=0.6, axis=(0, 0, -1))
    c.curve(dpad, 'rotation', 0.2, 1.5, lambda u: (8 * math.sin(2 * math.pi * 2 * u), 8 * math.cos(2 * math.pi * 2 * u)
                                                  - 8 * (1 - u) ** 6 if u > 0 else 0, 0))
    c.path(hero, 0.25, 1.6, [(2, 0, 0), (4, 0, 0), (2, 0, 0)])
    c.hop(hand, 2.0, dur=1.1, height=9, squash=0.22, spin=(0, 360, 0))
    c.wiggle(hand, 3.2, 0.8, amp=(0, 0, 6), cycles=2)
    return m


@card('lowresnx')
def lowresnx(mid):
    m = Model(mid, 'LowRes NX', UPRIGHT, note="LowRes NX's grey handheld held sideways, a made-up racing game on its "
              "screen in teal and orange; its focused clip slides the screen up to show the keyboard under it, types, "
              "slides it back down and races the car on the screen")
    grey, dark, teal = '#8A8A8A', '#1E1E1E', '#1A8C8C'
    p = LOWRES
    hand = m.part('handheld', (0, 0, 0))
    hand.box((-21, 0, -4), (21, 26, 4), grey, name='body',
             front=[R(9, 2, 24, 22, dark), KEYS(10, 4, 22, 18, '#C6C6C6', dark, pitch=3), H(0, 24, 42, teal),
                    DPAD(2, 9, dark, 5), BTN(34, 8, dark, 3), BTN(37, 12, dark, 3)],
             top=[H(2, 3, 38, teal)], right=[H(0, 24, 8, teal)])
    for sx in (-1, 1):
        x0, x1 = (21, 25) if sx > 0 else (-25, -21)
        hand.box((x0, 3, -4), (x1, 23, 4), grey, name=f'grip{sx}', front=[H(0, 21, 4, teal)] if sx else [])
    panel = hand.part('panel', (0, 13, 4.6))
    panel.box((-12, 2, 4), (12, 24, 5.4), dark, name='panel_face',
              front=[R(2, 2, 20, 15, '#0A0A0A'),
                     GAME(3, 3, 18, 13, 'road', (p[0], p[4], p[6], p[1], p[0], p[3]), screen=True),
                     T('c', 17, 'NX', '#C6C6C6')])
    car = parts.pixels(panel, 'car', ['.##.', '####', '#..#'], {'#': p[5]}, -2, 9.5, 5.4)

    c = m.clip('focused', 4.6)
    c.hop(hand, 0.0, dur=0.5, height=2, squash=0.12)
    c.slide(panel, 0.45, 2.1, (0, 17, 0), hold=1.2, ease_out='out_back')
    for k in range(6):
        c.press(hand, 1.05 + 0.12 * k, depth=0.25, dur=0.08, axis=(0, 0, -1))
    c.squash(hand, 2.55, 0.1, 0.35)
    c.path(car, 2.7, 1.5, [(-3, 0, 0), (3, 0, 0), (-2, 0, 0), (2, 0, 0)])
    c.wiggle(hand, 3.0, 1.2, amp=(0, 0, 4), cycles=3)
    c.hop(hand, 4.0, dur=0.5, height=2, squash=0.12)
    return m


@card('vircon32')
def vircon32(mid):
    m = Model(mid, 'Vircon32', TABLE, note="Vircon32's off-white console, a cartridge of a made-up shooter in its top, "
              "and its gamepad in front; its focused clip pops the cartridge out in a spin and back in, lights the "
              "power lamp and plays on the pad")
    body, inset, darkc, mint, red = '#E2E4D6', '#F2F4E4', '#5A6264', '#85C8A8', '#D83A2A'
    console = m.part('console', (0, 0, -4))
    console.box((-20, 0, -15), (20, 9, 5), body, name='console_body',
                front=[H(0, 2, 40, mint), H(0, 3, 40, mint), R(30, 5, 3, 2, red), R(2, 5, 6, 2, darkc),
                       R(10, 5, 6, 2, darkc)],
                right=[VENTS(3, 3, 14, 4, 'base-1', period=2, vertical=True)])
    console.box((-14, 9, -13), (14, 11, 1), inset, name='console_top',
                top=[SLOT(6, 6, 16, 2), T(1, 1, 'V32', darkc), H(1, 12, 26, mint)])
    cart = console.part('cart', (0, 8, -6))
    cart.box((-7, 6, -7), (7, 18, -4), '#3A3E42', name='cart_shell',
             front=[R(1, 1, 12, 7, '#ECECEC'), GAME(2, 2, 10, 5, 'shooter', ('#0A0A1A', '#FFFFFF', red, mint,
                                                                              '#5AE07A', '#FFE04A'))],
             top=[VENTS(1, 1, 12, 1, 'base-1', period=2, vertical=True)])
    lamp = parts.light(console, 'power_lamp', (13, 5, 0), (14, 6, 5), '#5AE07A')
    pad = m.part('pad', (0, 0, 15))
    pad.box((-12, 0, 10), (12, 3, 17), body, name='pad_body',
            top=[R(1, 1, 22, 5, inset), R(10, 3, 4, 1, darkc), T(9, 0, 'V32', mint, tiny=True)])
    for sx in (-1, 1):
        x0, x1 = (-12, -5) if sx < 0 else (5, 12)
        pad.box((x0, 0, 17), (x1, 2.6, 22), body, name=f'grip{sx}')
        pad.box((x0 + 1, 3, 10), (x1 - 1, 3.8, 11), darkc, rim=False, name=f'shoulder{sx}')
    dpad = parts.cross(pad, 'dpad', -7.5, 3, 13.5, size=5, h=0.6, colour=darkc)
    buttons = []
    for k, (x, z, col) in enumerate(((6.5, 12.2, red), (8.5, 14, mint), (4.5, 14, '#E8C040'), (6.5, 15.8, '#5A8AE8'))):
        buttons.append(parts.button(pad, f'button{k}', (x - 0.9, 3, z - 0.9), (x + 0.9, 3.6, z + 0.9), col))

    c = m.clip('focused', 4.6)
    c.hop(pad, 0.0, dur=0.5, height=3, squash=0.2)
    c.pop(cart, 0.35, 1.05, (0, 10, 2), spin=(0, 360, 0))
    c.squash(console, 1.4, 0.12, 0.4)
    c.show(lamp, [(1.5, 4.45)], lamp.out)
    for k, t in enumerate((1.9, 2.1, 2.3, 2.55, 2.75, 3.0)):
        c.press(buttons[k % 4], t, depth=0.4)
    c.presses(dpad, (2.0, 2.4, 2.8), depth=0.4)
    c.wiggle(pad, 2.2, 1.2, amp=(0, 6, 0), cycles=2)
    c.hop(pad, 3.7, dur=0.5, height=2.5, squash=0.14)
    return m
