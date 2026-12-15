"""Pieces many cards share: lights, figures on screens, media, controllers, displays and keyboards."""
from .colour import rgb, shade
from .paint import C, F, H, KEYS, LABEL, R, SCREEN, SPRITES, T, V, VENTS

ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')


def pixels(parent, name, rows, pal, x0, ytop, z0, depth=0.3, pivot=None, facing='front'):
    """A figure made of one small box a pixel, standing in front of a screen (facing='front': rows run down the
    screen from ytop, columns along +x from x0, the boxes from z0 out to z0 + depth). Returns its part."""
    if isinstance(rows, str):
        rows = SPRITES[rows]
    w, h = max(len(r) for r in rows), len(rows)
    part = parent.part(name, pivot or (x0 + w / 2, ytop - h, z0))
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch not in pal:
                continue
            part.box((x0 + i, ytop - j - 1, z0), (x0 + i + 1, ytop - j, z0 + depth), pal[ch], rim=False,
                     flat=('front', 'back', 'left', 'right', 'top', 'bottom'), name=f'{part.name}_{i}_{j}')
    part.kind = 'figure'   # figures meet on a screen (check.py lets them)
    return part


def item(parent, name, sprite, pal, x, y, z, depth=0.6):
    """Something that pops out of the card in a clip (Clip.pop_out): a figure of one box a pixel (paint.SPRITES[sprite],
    or rows, looked up in pal), its middle at (x, y, z) at rest, which must be inside the card: it's too small to see
    there, but it still counts towards the card's size."""
    rows = SPRITES[sprite] if isinstance(sprite, str) else sprite
    w, h = max(len(r) for r in rows), len(rows)
    return pixels(parent, name, rows, pal, x - w / 2, y + h / 2, z - depth / 2, depth=depth, pivot=(x, y, z))


def light(parent, name, frm, to, colour, face='front', inset=0.4):
    """A lamp that's off at rest: a box of its lit colour sunk just under the surface its face is on, which a clip's
    show() brings out (by 'out', the offset to give it). frm/to are the lamp's rectangle on that surface."""
    frm, to = list(frm), list(to)
    axis, sign = {'front': (2, 1), 'back': (2, -1), 'top': (1, 1), 'right': (0, 1), 'left': (0, -1)}[face]
    for k in range(3):
        # in from its rectangle's edges, so its sides never lie in the planes of the faces round it (they'd flicker)
        if k != axis and to[k] - frm[k] > 0.1:
            frm[k], to[k] = frm[k] + 0.02, to[k] - 0.02
    surface = to[axis] if sign > 0 else frm[axis]
    if sign > 0:
        frm[axis], to[axis] = surface - inset, surface - 0.02
    else:
        frm[axis], to[axis] = surface + 0.02, surface + inset
    part = parent.part(name, tuple((a + b) / 2 for a, b in zip(frm, to)))
    part.box(frm, to, colour, rim=False, flat=('front', 'back', 'left', 'right', 'top', 'bottom'),
             name=f'{name}_lamp')
    out = [0, 0, 0]
    out[axis] = sign * (inset + 0.06)
    part.out = tuple(out)
    part.kind = 'lamp'   # it rises out of the surface it's sunk under (check.py lets it)
    return part


def cartridge(parent, name, frm, to, colour, label_face='back', label=None, grip=True, pivot=None):
    """A cartridge as a box with a label on one face and ridges along its top."""
    part = parent.part(name, pivot or ((frm[0] + to[0]) / 2, frm[1], (frm[2] + to[2]) / 2))
    w = abs(to[0] - frm[0])
    h = abs(to[1] - frm[1])
    d = abs(to[2] - frm[2])
    faces = {}
    face_w, face_h = {'front': (w, h), 'back': (w, h), 'left': (d, h), 'right': (d, h), 'top': (w, d),
                      'bottom': (w, d)}[label_face]
    lw = round(face_w) - 4
    lh = round(face_h * 0.6)
    faces[label_face] = [LABEL(2, 2, max(3, lw), max(3, lh), **(label or {}))]
    if grip:
        faces['top'] = [VENTS(1, 'c', max(1, round(w) - 2), 1, 'base-1.2', period=2, vertical=True)] if round(d) >= 1 else []
    part.box(frm, to, colour, name=f'{name}_shell', **faces)
    return part


def disc(parent, name, cx, y, cz, r=6, colour='#D4D8E2', thick=0.6, label=('#E04848', '#F0D040'), pivot=None):
    """A disc lying flat, made round the blocky way (a cross of three boxes), its top a printed label round a hole:
    label = (its colour, a band's colour)."""
    part = parent.part(name, pivot or (cx, y, cz))
    a = round(r * 2)
    b = round(r * 2 * 0.72)
    c = round(r * 2 * 0.4)
    # the square in the middle is the highest, so its printed top covers the arms' tops where they cross it
    for i, (w, d, lift) in enumerate(((a, c, 0.0), (c, a, 0.01), (b, b, 0.02))):
        if i == 2:
            ops = [C(b / 2, b / 2, b / 2 - 0.6, label[0]), R(0, b // 2 - 1, b, 2, label[1]),
                   C(b / 2, b / 2, max(1.2, b / 6), colour), C(b / 2, b / 2, 0.8, '#202028'),
                   H(1, 1, 2, '#FFFFFF')]
        else:
            ops = [H(1, 0, max(1, w - 2), 'base+1.5'), R(0, 1, w, max(1, d - 2), 'base')]
        part.box((cx - w / 2, y + lift, cz - d / 2), (cx + w / 2, y + thick + lift, cz + d / 2), colour,
                 rim=False, name=f'{name}_{i}', top=ops, flat=('front', 'back', 'left', 'right', 'bottom'))
    return part


def floppy(parent, name, cx, y, cz, size=8, colour='#2A2C34', label='#E8E4D8', shutter='#B8BCC4', pivot=None,
           standing=False):
    """A 3.5-inch disk lying flat (or standing on its edge, facing +z, when standing): its shutter and label."""
    part = parent.part(name, pivot or (cx, y, cz))
    s, t = size, 0.6
    ops = [R(2, 0, s - 4, 3, shutter), R(3, 1, 2, 1, '#606470'), R(1, s - 4, s - 2, 3, label),
           H(2, s - 3, s - 4, '#5070C0')]
    if standing:
        part.box((cx - s / 2, y, cz - t / 2), (cx + s / 2, y + s, cz + t / 2), colour, rim=False, name=f'{name}_disk',
                 front=ops, flat=('left', 'right', 'top', 'bottom', 'back'))
    else:
        part.box((cx - s / 2, y, cz - s / 2), (cx + s / 2, y + t, cz + s / 2), colour, rim=False, name=f'{name}_disk',
                 top=ops, flat=('front', 'left', 'right', 'back', 'bottom'))
    return part


def cassette(parent, name, cx, y, cz, w=9, h=6, colour='#2A2A30', label='#E8DCC0', pivot=None):
    """A cassette tape standing on its long edge, facing +z: its label and the two reels' windows."""
    part = parent.part(name, pivot or (cx, y, cz))
    iw, ih = round(w), round(h)  # the face's canvas is whole pixels, whatever the tape's size
    ops = [R(1, 1, iw - 2, ih - 3, label), R(2, 2, iw - 4, 2, '#3A3A40'), R(2, 2, 1, 1, '#E0E0E0'),
           R(-3, 2, 1, 1, '#E0E0E0'), H(1, 1, iw - 2, '#D05030')]
    part.box((cx - w / 2, y, cz - 0.5), (cx + w / 2, y + h, cz + 0.5), colour, rim=False, name=f'{name}_tape',
             front=ops, back=ops, flat=('left', 'right', 'top', 'bottom'))
    return part


def crt(parent, name, cx, y, cz, w, h, d, colour, scene='off', bezel=None, screen_inset=2, back_taper=0.75,
        chin=0, scene_args=None, pivot=None):
    """A television or monitor standing on y facing +z: its cabinet (front w x h, d deep, the back narrower), its
    bezel and the picture (paint.SCENES[scene]). Returns its part, with .screen = (x0, y0, x1, y1, z) of the glass
    in the model's units, for figures that move over the picture."""
    part = parent.part(name, pivot or (cx, y, cz))
    front_d = max(2, round(d * 0.4))
    sw, sh = w - 2 * screen_inset, h - 2 * screen_inset - chin
    ops = []
    if bezel:
        ops.append(R(1, 1, w - 2, h - 2 - chin, bezel))
    ops.append(SCREEN(screen_inset, screen_inset, sw, sh, scene, **(scene_args or {})))
    part.box((cx - w / 2, y, cz - front_d), (cx + w / 2, y + h, cz), colour, name=f'{name}_front', front=ops)
    bw, bh = w * back_taper, h * back_taper
    part.box((cx - bw / 2, y + (h - bh) / 2, cz - d), (cx + bw / 2, y + (h + bh) / 2, cz - front_d), shade(colour, -0.4),
             name=f'{name}_back', back=[VENTS(2, 2, max(1, round(bw) - 4), max(1, round(bh) - 4), 'base-1.2', period=2)])
    x0 = cx - w / 2 + screen_inset
    y1 = y + h - screen_inset
    part.screen = (x0, y1 - sh, x0 + sw, y1, cz)
    return part


def keyboard(parent, name, cx, y, cz, w, d, colour, keys='#3A3530', gap='#1C1A18', h=2.5, back_h=None, pitch=2,
             top=None, pivot=None):
    """A keyboard lying on y, its front towards +z: a slab (higher at the back, back_h) with its keys painted on top
    (paint.KEYS); top= adds paint (a badge, coloured keys). Returns its part, with .rows = [z of each row of keys]."""
    part = parent.part(name, pivot or (cx, y, cz))
    back_h = back_h if back_h is not None else h
    kw, kd = w - 4, d - 4
    ops = [KEYS(2, 2, kw, kd, keys, gap, pitch=pitch)] + list(top or [])
    part.box((cx - w / 2, y, cz - d / 2), (cx + w / 2, y + h, cz + d / 2), colour, name=f'{name}_deck', top=ops)
    if back_h > h:
        part.box((cx - w / 2, y + h, cz - d / 2), (cx + w / 2, y + back_h, cz - d / 2 + 2), colour, name=f'{name}_back')
    part.rows = [cz - d / 2 + 2 + pitch * k for k in range(kd // pitch)]
    return part


def pad(parent, name, cx, y, cz, w, d, colour, h=2, top=None, grips=None, pivot=None):
    """A controller lying on the table, its top up and its cable end towards -z: a body w x d with top= paint, and
    grips=[(x offset, width, length)] reaching towards the player (+z). Returns its part."""
    part = parent.part(name, pivot or (cx, y, cz))
    part.box((cx - w / 2, y, cz - d / 2), (cx + w / 2, y + h, cz + d / 2), colour, name=f'{name}_body', top=top or [])
    for k, (dx, gw, gl) in enumerate(grips or []):
        part.box((cx + dx - gw / 2, y, cz + d / 2), (cx + dx + gw / 2, y + h * 0.85, cz + d / 2 + gl), colour,
                 name=f'{name}_grip{k}')
    return part


def joystick(parent, name, cx, y, cz, base='#2A2A2E', stick_colour='#1A1A1E', knob=None, button='#D03028', size=6,
             height=6, pivot=None):
    """An Atari-style joystick: a square base, a stick (a part, .stick, a clip can tip about its foot) and a fire
    button (.fire) on the base's far left corner."""
    part = parent.part(name, pivot or (cx, y, cz))
    s = size / 2
    part.box((cx - s, y, cz - s), (cx + s, y + 2, cz + s), base, name=f'{name}_base',
             top=[F(0, 0, size, size, 'base-1')])
    st = part.part(f'{name}_stick', (cx, y + 2, cz))
    st.box((cx - 0.6, y + 2, cz - 0.6), (cx + 0.6, y + 2 + height, cz + 0.6), stick_colour, rim=False, name=f'{name}_shaft')
    if knob:
        st.box((cx - 1, y + 1.5 + height, cz - 1), (cx + 1, y + 3 + height, cz + 1), knob, rim=False, name=f'{name}_knob')
    fire = part.part(f'{name}_fire', (cx - s + 1, y + 2, cz - s + 1))
    fire.box((cx - s + 0.3, y + 2, cz - s + 0.3), (cx - s + 1.8, y + 2.7, cz - s + 1.8), button, rim=False, name=f'{name}_btn')
    part.stick, part.fire = st, fire
    return part


def button(parent, name, frm, to, colour, top=None, front=None, rim=False, pivot=None):
    """A part for one button (or stick, or switch), so a clip can press it."""
    part = parent.part(name, pivot or ((frm[0] + to[0]) / 2, frm[1], (frm[2] + to[2]) / 2))
    faces = {}
    if top:
        faces['top'] = top
    if front:
        faces['front'] = front
    part.box(frm, to, colour, rim=rim, name=f'{name}_cap', **faces)
    part.kind = 'button'   # pressed into what it's on (check.py lets it go a little way)
    return part


def cross(parent, name, cx, y, cz, size=5, arm=None, h=0.8, colour='#2A2A30', flat=True):
    """A D-pad lying flat (flat=True, its top up) or standing on a face (flat=False, facing +z): a part of three
    boxes that don't overlap, so their faces never fight."""
    arm = arm or max(1, round(size / 3))
    s, a = size / 2, arm / 2
    part = parent.part(name, (cx, y, cz))
    if flat:
        part.box((cx - s, y, cz - a), (cx + s, y + h, cz + a), colour, rim=False, name=f'{name}_h')
        part.box((cx - a, y, cz - s), (cx + a, y + h, cz - a), colour, rim=False, name=f'{name}_n')
        part.box((cx - a, y, cz + a), (cx + a, y + h, cz + s), colour, rim=False, name=f'{name}_s')
    else:
        part.box((cx - s, y - a, cz), (cx + s, y + a, cz + h), colour, rim=False, name=f'{name}_h')
        part.box((cx - a, y + a, cz), (cx + a, y + s, cz + h), colour, rim=False, name=f'{name}_u')
        part.box((cx - a, y - s, cz), (cx + a, y - a, cz + h), colour, rim=False, name=f'{name}_d')
    part.kind = 'button'   # pressed and rocked into what it's on (check.py lets it go a little way)
    return part


def stick(parent, name, cx, y, cz, colour='#2A2A30', cap='#3A3A42', w=2, h=1.6):
    """An analogue stick: a post and a wider cap, a part a clip can tip."""
    part = parent.part(name, (cx, y, cz))
    part.box((cx - w / 4, y, cz - w / 4), (cx + w / 4, y + h * 0.6, cz + w / 4), colour, rim=False, name=f'{name}_post')
    part.box((cx - w / 2, y + h * 0.6, cz - w / 2), (cx + w / 2, y + h, cz + w / 2), cap, rim=False, name=f'{name}_cap',
             top=[R(0, 0, 1, 1, 'base+1.5')])
    part.kind = 'button'   # tipped, its foot dipping into what it's on (check.py lets it go a little way)
    return part


def raster(polygon, w, h):
    """The pixels (rows of '#' and '.') inside a polygon of (x, y) points, y down, tested at each pixel's centre."""
    rows = []
    for j in range(h):
        row = ''
        for i in range(w):
            x, y = i + 0.5, j + 0.5
            inside = False
            for k in range(len(polygon)):
                (x1, y1), (x2, y2) = polygon[k], polygon[k - 1]
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    inside = not inside
            row += '#' if inside else '.'
        rows.append(row)
    return rows


def star_polygon(cx, cy, outer, inner, points=5, turn=-90):
    import math
    pts = []
    for k in range(points * 2):
        r = outer if k % 2 == 0 else inner
        a = math.radians(turn + k * 180 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def erode(rows):
    """The rows with every pixel on the shape's edge taken off."""
    h, w = len(rows), max(len(r) for r in rows)
    get = lambda i, j: 0 <= j < h and 0 <= i < len(rows[j]) and rows[j][i] != '.'
    return [''.join(rows[j][i] if get(i, j) and all(get(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    else '.' for i in range(len(rows[j]))) for j in range(h)]


def emblem(parent, name, rows, pal, x0, ytop, z0, depth, front_pal=None, pivot=None, bevel=1.0):
    """A shape from a bitmap, made solid: each row's runs of one character a box (facing +z, from z0 to z0 + depth),
    then (bevel) the shape less its edge, standing proud of it by bevel in front_pal's colours (or pal's, lighter)."""
    h = len(rows)
    w = max(len(r) for r in rows)
    part = parent.part(name, pivot or (x0 + w / 2, ytop - h, z0 + depth / 2))

    def runs(rws, palette, za, zb, tag, lighter):
        for j, row in enumerate(rws):
            i = 0
            while i < len(row):
                ch = row[i]
                if ch not in palette:
                    i += 1
                    continue
                k = i
                while k < len(row) and row[k] == ch:
                    k += 1
                col = palette[ch]
                if lighter:
                    col = shade(col, lighter)
                part.box((x0 + i, ytop - j - 1, za), (x0 + k, ytop - j, zb), col, rim=False,
                         flat=('back', 'bottom', 'top', 'left', 'right', 'front'), name=f'{name}_{tag}{j}_{i}')
                i = k
    runs(rows, pal, z0, z0 + depth, 'b', 0)
    if bevel:
        inner = erode(rows)
        runs(inner, front_pal or pal, z0 + depth, z0 + depth + bevel, 'f', 0 if front_pal else 0.8)
    return part
