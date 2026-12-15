"""Nintendo's home consoles."""
import math

from craft import (TABLE, UPRIGHT, BTN, C, DIAG, DOTS, DPAD, F, H, LABEL, P, PICTURE, R, SCREEN, T, V, VENTS, Model,
                   parts)
from craft.paint import SCENES
from systems import card

ABXY = {'a': '#D83A3A', 'b': '#E8BE1E', 'x': '#3A5ED8', 'y': '#2E9E4A'}


def flip_pop(c, part, t0, dur, offset, spin):
    """Out to offset and back, turning by spin (whole turns) on the way. The turn is held once it's done, so the part
    never unwinds in one frame, as pop()'s own spin does at its end."""
    c.pop(part, t0, dur, offset)
    c.turn(part, t0, dur, spin)


def cap(parent, name, frm, to, colour, **faces):
    """A button's cap, a part of its own pivoting under its middle, painted round on top unless faces say otherwise."""
    if not faces:
        faces = {'top': [BTN(0, 0, 'base', max(1, round(min(to[0] - frm[0], to[2] - frm[2]))))]}
    return parts.button(parent, name, frm, to, colour, **faces)


def face_cap(parent, name, cx, cy, z, size, colour, depth=0.5):
    """A round button standing out of a face that looks to +z, a part of its own."""
    s = size / 2
    return parts.button(parent, name, (cx - s, cy - s, z), (cx + s, cy + s, z + depth), colour,
                        front=[BTN(0, 0, 'base', max(1, round(size)))], pivot=(cx, cy, z))


def circling(amp, turns=2):
    """A stick swung round in circles, easing in and out, so it's at rest at both ends."""
    return lambda u: (amp * math.sin(math.pi * u) * math.sin(2 * math.pi * turns * u), 0,
                      amp * math.sin(math.pi * u) * math.cos(2 * math.pi * turns * u))


def emblem4(x, y):
    """The Super Famicom's emblem of four dots, in the pad's ABXY colours."""
    return [P(x + 1, y, ABXY['x']), P(x + 2, y + 1, ABXY['a']), P(x + 1, y + 2, ABXY['b']), P(x, y + 1, ABXY['y'])]


def vdisc(parent, name, cx, cy, cz, r, colour, label):
    """A disc standing on its edge, its faces looking to -x and +x (the blocky round of parts.disc, stood up)."""
    part = parent.part(name, (cx, cy, cz))
    a, b, c = round(2 * r), round(2 * r * 0.72), round(2 * r * 0.4)
    for i, (h, d, lift) in enumerate(((a, c, 0.0), (c, a, 0.02), (b, b, 0.04))):
        ops = [C(b / 2, b / 2, b / 2 - 0.6, label[0]), R(0, b // 2 - 1, b, 2, label[1]), C(b / 2, b / 2, 1.2, colour),
               C(b / 2, b / 2, 0.8, '#202028')] if i == 2 else [R(0, 0, d, h, 'base')]
        t = 0.3 + lift
        part.box((cx - t, cy - h / 2, cz - d / 2), (cx + t, cy + h / 2, cz + d / 2), colour, rim=False,
                 name=f'{name}_{i}', right=ops, left=ops, flat=('front', 'back', 'top', 'bottom'))
    return part


# -- the NES and the Famicom Disk System --------------------------------------------------------------------------
@card('nes')
def nes(mid):
    m = Model(mid, 'Nintendo Entertainment System', TABLE, note='the front-loading NES-001 with its controller; its '
              'focused clip flips the door up, slides the cartridge out and tosses it end over end, puts it back and '
              'shuts the door, then powers on and plays on the pad')
    light, dark, band, ink = '#D0D0CB', '#8C8D91', '#26262A', '#C8202A'
    body = m.part('body', (0, 0, 0))
    body.box((-25, 0, -20), (25, 1, 16), '#6A6B70', name='foot')
    body.box((-26, 1, -21), (26, 7, 17), dark, name='lower',
             front=[R(4, 1, 13, 4, 'base-0.6'), P(2, 2, '#5A1A1A'), R(33, 1, 4, 4, '#18181C'),
                    R(34, 2, 2, 2, '#5A5A60'),
                    R(38, 1, 4, 4, '#18181C'), R(39, 2, 2, 2, '#5A5A60')],
             # the chamber's floor, seen only while the door is up
             top=[R(2, 35, 32, 3, '#1C1C20')])
    body.box((8, 7, -21), (26, 16, 18), light, name='upper',
             top=[R(0, 0, 7, 9, band), R(0, 9, 7, 20, '#B4B4B0'), VENTS(0, 10, 7, 18, '#7C7C7A', period=2),
                  R(0, 29, 7, 10, band)],
             front=[R(0, 0, 7, 9, band)])
    body.box((-26, 7, -21), (8, 16, 14), light, name='chamber',
             front=[R(2, 0, 32, 9, '#1E1E22'), H(3, 6, 30, '#3A3A40')])
    body.box((-26, 7, 14), (-24, 16, 18), light, name='jamb')
    door = body.part('door', (-8, 16, 14))
    door.box((-24, 7, 14), (8, 16, 18), light, name='door_face',
             front=[T(1, 1, 'NINTENDO', ink)] + [P(1 + 2 * i, 7, ink) for i in range(15)],
             top=[H(0, 0, 32, 'base-1')])
    power = parts.button(body, 'power', (-21.5, 2, 17), (-17, 4.5, 17.7), '#55565C')
    reset = parts.button(body, 'reset', (-16, 2, 17), (-11.5, 4.5, 17.7), '#55565C')
    lamp = parts.light(body, 'lamp', (-24, 4, 17), (-23, 5, 17), '#FF2A20')
    # the cartridge, lying in its chamber behind the door (out of sight at rest), its label up
    cart = body.part('cart', (-8, 9.5, -0.5))
    cart.box((-16, 8, -11), (0, 11, 10), '#8E8E93', name='cart_shell',
             top=[LABEL(2, 4, 12, 10, bg='#E8E0D0', art=('#D04020', '#F8D040', '#303030')),
                  VENTS(2, 16, 12, 3, 'base-1.2', period=2)])

    pad = m.part('pad', (-20, 0, 27.5))
    pad.box((-30, 0, 23), (-10, 2, 32), '#C9C9C4', name='pad_body',
            top=[R(1, 2, 18, 6, '#1E1E22'), H(12, 1, 6, ink), R(7, 2, 5, 6, '#B2B2AE'), H(7, 3, 5, '#8E8E8C'),
                 H(7, 7, 5, '#8E8E8C'), R(7, 5, 2, 1, '#26262A'), R(10, 5, 2, 1, '#26262A'), R(13, 3, 5, 4, '#C4C4C0')])
    dpad = parts.cross(pad, 'dpad', -26, 2, 27.5, size=5, h=0.5, colour='#26262A')
    b_btn = cap(pad, 'b', (-16.8, 2, 26.6), (-15.2, 2.6, 28.2), '#D02028')
    a_btn = cap(pad, 'a', (-14.6, 2, 26.6), (-13, 2.6, 28.2), '#D02028')

    c = m.clip('focused', 4.9)
    c.squash(pad, 0.05, 0.12, 0.35)
    c.swing(door, 0.35, 2.5, (-105, 0, 0), hold=1.7)
    # out far enough that its toss end over end clears the open door, which overhangs the front
    c.tween(cart, 'position', 0.75, 0.45, (0, 0, 31), ease='out')
    c.hop(cart, 1.2, dur=0.85, height=9, squash=0.1, spin=(360, 0, 0))
    c.tween(cart, 'position', 2.05, 0.38, (0, 0, -31))
    c.squash(body, 2.86, 0.07, 0.35)
    c.press(power, 3.0, depth=0.5, axis=(0, 0, -1))
    c.show(lamp, [(3.08, 4.8)], lamp.out)
    c.curve(dpad, 'rotation', 3.2, 0.9,
            lambda u: (10 * math.sin(2 * math.pi * 2 * u), 0, 10 * math.sin(2 * math.pi * u)))
    c.presses(a_btn, (3.3, 3.62, 3.86), depth=0.4)
    c.presses(b_btn, (3.46, 3.74), depth=0.4)
    c.wiggle(pad, 3.25, 0.9, amp=(0, 7, 0), cycles=2)
    c.press(reset, 4.1, depth=0.5, axis=(0, 0, -1))
    c.hop(body, 4.2, dur=0.5, height=2.2, squash=0.08)
    return m


@card('fds')
def fds(mid):
    m = Model(mid, 'Famicom Disk System', TABLE, note='a Famicom on its Disk System drive, its RAM adapter in the slot '
              'and its controllers docked; its focused clip ejects the disk card, which leaps out and rolls over in '
              'the air before slotting back in, flickers the drive lamp, then powers the Famicom on and plays on '
              'controller II')
    red, maroon, cream, black, gold = '#B8202C', '#9C1C28', '#E9E4D6', '#1E1E22', '#C9AE72'
    drive = m.part('drive', (0, 0, -4))
    drive.box((-20, 0, -22), (20, 13, 14), red, name='drive_case',
              front=[R(1, 2, 38, 11, black), VENTS(2, 3, 4, 3, '#3A3A40', period=2), R(8, 4, 22, 2, '#0A0A0C'),
                     H(8, 6, 22, '#4A4A50'), T(3, 7, 'NINTENDO', '#E8E8E8'), P(35, 10, '#5A1A1A')],
              right=[H(1, 7, 34, 'base-1')], left=[H(1, 7, 34, 'base-1')])
    eject = parts.button(drive, 'eject', (11, 6.5, 14), (14.5, 8.5, 14.7), '#F0C020')
    lamp = parts.light(drive, 'lamp', (15, 2, 14), (16, 3, 14), '#FF3A20')
    disk = drive.part('disk', (-1, 8, -0.5))
    disk.box((-8, 7.6, -7), (6, 8.4, 6), '#F0C21C', name='disk_card', rim=False,
             top=[R(1, 1, 12, 6, '#F6F2E4'), T(2, 2, 'A', '#C82020'), H(6, 2, 6, '#3050B0'), H(6, 4, 5, '#3050B0'),
                  R(5, 8, 4, 3, '#6A5A2A')],
             bottom=[R(1, 1, 12, 6, '#F6F2E4'), T(2, 2, 'B', '#C82020'), H(6, 2, 6, '#3050B0'),
                     R(5, 8, 4, 3, '#6A5A2A')],
             flat=('front', 'back', 'left', 'right'))

    fc = m.part('famicom', (0, 13, 1.5))
    fc.box((-16, 13, -9), (16, 20, 12), cream, name='fc_body',
           front=[R(0, 1, 32, 5, maroon), T('c', 1, 'FAMICOM', cream)],
           top=[R(2, 14, 28, 6, 'base-0.25')])
    fc.box((-12, 20, -9), (12, 24, 2), black, name='ram_adapter',
           top=[VENTS(1, 1, 10, 9, '#34343A', period=2)], front=[H(14, 1, 8, '#D8D8D8')])
    pad_face = [R(2, 2, 17, 5, gold), DOTS(10, 3, 3, 3, '#7A6A40')]
    fc.box((-19.5, 13, -9), (-16, 22, 12), maroon, name='dock_l',
           left=[R(2, 2, 17, 5, gold), DPAD(13, 2, black, 5), BTN(4, 3, '#3A1E22', 2), BTN(7, 3, '#3A1E22', 2)])
    fc.box((16, 13, -9), (19.5, 22, 12), maroon, name='dock_r', right=pad_face + [DPAD(3, 2, black, 5)])
    power = parts.button(fc, 'power', (-13, 20, 6.5), (-10, 20.8, 10), maroon)
    reset = parts.button(fc, 'reset', (10, 20, 6.5), (13, 20.8, 10), maroon)
    fc.box((-2, 20, 5.5), (2, 22, 10), maroon, name='lever')
    b_btn = parts.button(fc, 'b', (19.5, 16.2, -2.8), (20.1, 18.2, -0.8), '#3A1E22', pivot=(19.5, 17.2, -1.8))
    a_btn = parts.button(fc, 'a', (19.5, 16.2, -5.8), (20.1, 18.2, -3.8), '#3A1E22', pivot=(19.5, 17.2, -4.8))

    c = m.clip('focused', 5.0)
    c.press(eject, 0.2, depth=0.5, axis=(0, 0, -1))
    # all the way out of the drive before it leaps, so its roll clears the Famicom on top
    c.tween(disk, 'position', 0.3, 0.4, (0, 0, 22), ease='out')
    c.hop(disk, 0.7, dur=0.9, height=11, squash=0.0, spin=(0, 0, 360))
    c.tween(disk, 'position', 1.6, 0.35, (0, 0, -22))
    c.squash(drive, 1.95, 0.06, 0.35)
    c.show(lamp, [(2.05, 2.25), (2.35, 2.5), (2.6, 2.95)], lamp.out)
    c.tween(power, 'position', 2.4, 0.12, (0, 0, -1.6))
    c.hop(fc, 2.6, dur=0.55, height=2.5, squash=0.1)
    for k, t in enumerate((3.25, 3.45, 3.65, 3.85)):
        c.press(a_btn if k % 2 else b_btn, t, depth=0.4, axis=(-1, 0, 0))
    c.press(reset, 4.0, depth=0.4)
    c.wiggle(fc, 4.05, 0.6, amp=(0, 6, 0), cycles=2)
    c.tween(power, 'position', 4.7, 0.12, (0, 0, 1.6))
    return m


# -- the Super Famicom and the Super Nintendo, and what stands in their slot ----------------------------------------
SFC_TOP = 10        # the deck's height above the console's feet
SFC_SLOT_Z = -12    # the middle of the slot, front to back


def super_famicom(parent, kind, y0=0.0, pressed=('power', 'eject', 'reset')):
    """The Super Famicom's shell, which the PAL Super Nintendo shares (kind 'sfc' or 'snes' prints its name), standing
    on y0, its slot empty. Returns its part, with .lamp and a part for each of its buttons a clip presses (.power,
    .eject, .reset, as pressed names them; the others are plain boxes)."""
    grey, deck, knob, ink = '#CACACE', '#A9A9AF', '#5C5C64', '#4A4A54'
    con = parent.part('console', (0, y0, 0))
    con.box((-16, y0, -19), (16, y0 + 1, 18), '#8E8E96', name='foot')
    con.box((-17, y0 + 1, -20), (17, y0 + 6, 19), grey, name='lower',
            front=[R(3, 1, 28, 3, 'base-0.5'), R(7, 1, 7, 3, '#4E4E56'), H(8, 2, 5, '#B4B4BA'),
                   R(20, 1, 7, 3, '#4E4E56'),
                   H(21, 2, 5, '#B4B4BA')],
            right=[H(2, 1, 35, 'base-0.6')], left=[H(2, 1, 35, 'base-0.6')])
    word = 'FAMICOM' if kind == 'sfc' else 'NINTENDO'
    top = [R(2, 2, 28, 26, deck), R(4, 5, 24, 5, '#3C3C44'), R(3, 19, 26, 7, 'base-0.35')] + emblem4(25, 3)
    top += [T(2 if kind == 'sfc' else 1, 29, word, ink)]
    con.box((-16, y0 + 6, -19), (16, y0 + SFC_TOP, 17), grey, name='upper', top=top, front=[P(27, 1, '#6A2A2A')])
    t = y0 + SFC_TOP
    buttons = {'power': ((-12, t, 1), (-8, t + 0.9, 4.5), knob, [VENTS(0, 0, 4, 3, 'base+1', period=2)]),
               'eject': ((-4.5, t, 2), (4.5, t + 0.6, 5.5), '#B8B8C0' if kind == 'sfc' else '#B2B0BE',
                         [H(2, 1, 5, 'base-0.8')]),
               'reset': ((8, t, 1.5), (12, t + 0.8, 5), knob, [])}
    for name, (frm, to, colour, top) in buttons.items():
        if name in pressed:
            setattr(con, name, parts.button(con, name, frm, to, colour, top=top))
        else:
            con.box(frm, to, colour, name=name, rim=False, top=top)
    con.lamp = parts.light(con, 'lamp', (11, y0 + 8, 17), (12, y0 + 9, 17), '#FF2A20')
    return con


def sfc_cart(con, name, y0, colour, label, w=23.0):
    """A cartridge standing in the slot, its label to the front: a part pivoting at its foot."""
    part = con.part(name, (0, y0 + 6, SFC_SLOT_Z))
    z0, z1 = SFC_SLOT_Z - 1.5, SFC_SLOT_Z + 1.5
    part.box((-w / 2, y0 + 6, z0), (w / 2, y0 + 18, z1), colour, name=f'{name}_shell',
             front=[LABEL(2, 1, round(w) - 4, 6, **label)], back=[VENTS(2, 1, round(w) - 4, 6, 'base-1', period=2)])
    part.box((-w / 2 + 1, y0 + 18, z0 + 0.2), (w / 2 - 1, y0 + 19, z1 - 0.2), colour, name=f'{name}_crown')
    return part


def sfc_pad(parent, cx, cz):
    """The Super Famicom's pad lying on the table (the PAL Super Nintendo's is the same): returns its part, with .dpad
    and .buttons (a, b, x, y)."""
    grey, dark = '#C6C6CA', '#9C9CA4'
    pad = parent.part('pad', (cx, 0, cz))
    pad.box((cx - 7, 0, cz - 3.5), (cx + 7, 1.7, cz + 3.5), grey, name='pad_bar',
            top=[DIAG(4, 4, 2, '#56565E'), DIAG(8, 4, 2, '#56565E'), H(4, 1, 6, 'base-0.8')])
    pad.box((cx - 13, 0, cz - 5), (cx - 6, 2, cz + 5), grey, name='pad_left', top=[C(3.5, 5, 3.2, 'base-0.5')])
    pad.box((cx - 14, 0, cz - 3), (cx - 13, 2, cz + 3), grey, name='pad_left_end')
    pad.box((cx + 6, 0, cz - 5), (cx + 13, 2, cz + 5), grey, name='pad_right', top=[C(3.5, 4.8, 3.4, dark)])
    pad.box((cx + 13, 0, cz - 3), (cx + 14, 2, cz + 3), grey, name='pad_right_end')
    pad.box((cx - 12, 0.4, cz - 5.6), (cx - 7, 1.8, cz - 5), '#A8A8AE', name='shoulder_l')
    pad.box((cx + 7, 0.4, cz - 5.6), (cx + 12, 1.8, cz - 5), '#A8A8AE', name='shoulder_r')
    pad.dpad = parts.cross(pad, 'dpad', cx - 9.5, 2, cz, size=5, h=0.5, colour='#4C4C54')
    pad.buttons = {}
    for key, (dx, dz) in {'x': (9.5, -2.3), 'a': (11.6, -0.2), 'b': (9.5, 1.9), 'y': (7.4, -0.2)}.items():
        x, z = cx + dx, cz + dz
        pad.buttons[key] = cap(pad, key, (x - 0.8, 2, z - 0.8), (x + 0.8, 2.5, z + 0.8), ABXY[key])
    return pad


def snes_note(kind):
    return {'snes': 'the PAL Super Nintendo with its pad, a cartridge in its slot',
            'sfc': 'the Super Famicom with its pad, a cartridge in its slot'}[kind]


@card('snes')
def snes(mid):
    m = Model(mid, 'Super Nintendo Entertainment System', TABLE, note=snes_note('snes') + '; its focused clip '
              'presses EJECT and the cartridge springs out in a twirl and drops back home, then it powers on and the '
              'pad plays its four coloured buttons in turn')
    con = super_famicom(m, 'snes')
    cart = sfc_cart(con, 'cart', 0, '#9C9CA2', {'bg': '#E8E4DC', 'art': ('#2A58C8', '#F8D040', '#3AA048')})
    pad = sfc_pad(m, -14, 29)
    c = m.clip('focused', 4.8)
    c.squash(con, 0.0, 0.05, 0.3)
    c.press(con.eject, 0.25, depth=0.4)
    flip_pop(c, cart, 0.32, 1.0, (0, 16, 0), (0, 360, 0))
    c.squash(con, 1.3, 0.08, 0.4)
    c.tween(con.power, 'position', 1.55, 0.12, (0, 0, 1.6))
    c.show(con.lamp, [(1.62, 4.7)], con.lamp.out)
    for k, key in enumerate(('y', 'b', 'a', 'x', 'y', 'b', 'a', 'x')):
        c.press(pad.buttons[key], 1.9 + 0.17 * k, depth=0.4, dur=0.16)
    c.curve(pad.dpad, 'rotation', 1.9, 1.3, lambda u: (8 * math.sin(2 * math.pi * 3 * u), 0, 0))
    c.wiggle(pad, 2.0, 1.3, amp=(0, 5, 0), cycles=3)
    c.hop(pad, 3.35, dur=0.55, height=3, squash=0.15)
    c.press(con.reset, 4.0, depth=0.4)
    c.wiggle(con, 4.05, 0.5, amp=(0, 3, 0), cycles=2)
    c.tween(con.power, 'position', 4.55, 0.12, (0, 0, -1.6))
    return m


@card('sfc')
def sfc(mid):
    m = Model(mid, 'Super Famicom', TABLE, note=snes_note('sfc') + '; its focused clip powers on, has the pad hop and '
              'play while the cartridge dances in its slot, then presses EJECT and the cartridge somersaults out and '
              'lands back')
    con = super_famicom(m, 'sfc')
    cart = sfc_cart(con, 'cart', 0, '#A2A2A8', {'bg': '#F2EEE2', 'art': ('#E04848', '#FFE070', '#2E8A3A')})
    pad = sfc_pad(m, -14, 29)
    c = m.clip('focused', 4.6)
    c.hop(pad, 0.0, dur=0.45, height=2.5, squash=0.15)
    c.hop(pad, 0.45, dur=0.45, height=2.5, squash=0.15)
    c.tween(con.power, 'position', 0.5, 0.12, (0, 0, 1.6))
    c.show(con.lamp, [(0.58, 4.5)], con.lamp.out)
    for k, key in enumerate(('a', 'b', 'x', 'y', 'a', 'b')):
        t = 1.0 + 0.2 * k
        c.press(pad.buttons[key], t, depth=0.4, dur=0.16)
        c.curve(cart, 'rotation', t, 0.2, lambda u, s=(1 if k % 2 else -1): (0, 0, s * 7 * math.sin(math.pi * u)))
        # a bob with each sway, so the foot's lower corner doesn't sink into the console
        c.curve(cart, 'position', t, 0.2, lambda u: (0, 0.7 * math.sin(math.pi * u), 0))
    c.press(con.eject, 2.35, depth=0.4)
    # high enough that, upside down at the top of its somersault, it clears the deck
    flip_pop(c, cart, 2.42, 1.05, (0, 17.5, 0), (360, 0, 0))
    c.squash(con, 3.45, 0.08, 0.4)
    c.curve(pad.dpad, 'rotation', 3.55, 0.6, lambda u: (10 * math.sin(2 * math.pi * 2 * u), 0, 0))
    c.wiggle(pad, 3.55, 0.6, amp=(0, 6, 0), cycles=2)
    c.press(con.reset, 4.05, depth=0.4)
    c.tween(con.power, 'position', 4.35, 0.12, (0, 0, -1.6))
    return m


@card('satellaview')
def satellaview(mid):
    m = Model(mid, 'Satellaview', TABLE, note='a Super Famicom on its Satellaview receiver, the BS-X cartridge in its '
              'slot with a memory pack in its top; its focused clip powers the receiver and the console on, drops '
              'three broadcast waves into the cartridge while ACCESS flickers, then pops the memory pack out in a '
              'twirl and back')
    grey, ink = '#CACACE', '#4A4A54'
    stack = m.part('stack', (0, 0, 0))
    stack.box((-17, 0, -20), (17, 8, 19), grey, name='receiver',
              front=[R(2, 1, 30, 6, 'base-0.4'), H(8, 2, 11, ink), H(8, 4, 14, ink),
                     C(25, 4, 1.5, 'base-0.9'), C(29, 4, 1.5, 'base-0.9'), V(25, 3, 2, '#2A2A30'),
                     V(29, 3, 2, '#2A2A30')]
              + emblem4(4, 2),
              right=[VENTS(3, 2, 33, 4, 'base-0.8', period=2, vertical=True)])
    power_lamp = parts.light(stack, 'rx_power', (12, 3, 19), (13, 5, 19), '#FF3020')
    access = parts.light(stack, 'rx_access', (8, 3, 19), (9, 5, 19), '#40FF70')
    con = super_famicom(stack, 'sfc', 8, pressed=('power',))
    cart = con.part('bsx', (0, 14, SFC_SLOT_Z))
    cart.box((-11.5, 14, -13.5), (11.5, 26, -10.5), '#62626A', name='bsx_shell',
             front=[LABEL(2, 4, 19, 4, bg='#F2D84A', art=('#3A3A88', '#FF6A3A', '#2A2A30'), title='#30303A')])
    cart.box((-10.5, 26, -13.3), (10.5, 27, -10.7), '#62626A', name='bsx_crown')
    pack = cart.part('pack', (0, 24, SFC_SLOT_Z))
    pack.box((-6.5, 22, -13.7), (6.5, 28.5, -10.3), '#4A4A52', name='pack_shell',
             front=[R(1, 1, 11, 2, '#ECECEC'), H(2, 1, 6, '#3050B0')])
    waves = []
    for k, w in enumerate((9, 7, 5)):
        rows = ['.' + '#' * (w - 2) + '.', '#' + '.' * (w - 2) + '#']
        holder = stack.part(f'wave{k}', (0, 3, 0))
        wave = parts.pixels(holder, f'wave{k}_fall', rows, {'#': '#FFF2A0'}, -w / 2, 4, -0.15)
        waves.append((holder, wave))

    c = m.clip('focused', 5.0)
    c.show(power_lamp, [(0.15, 4.85)], power_lamp.out)
    c.tween(con.power, 'position', 0.35, 0.12, (0, 0, 1.6))
    c.show(con.lamp, [(0.42, 4.8)], con.lamp.out)
    for k, (holder, wave) in enumerate(waves):
        t = 0.7 + 0.45 * k
        c.show(holder, [(t, t + 0.62)], (0, 33, SFC_SLOT_Z))
        c.tween(wave, 'position', t, 0.6, (0, -9, 0), ease='in')
        c.tween(wave, 'position', t + 0.62, 0.01, (0, 9, 0))
    c.show(access, [(0.95, 1.1), (1.25, 1.45), (1.6, 1.75), (1.9, 2.2), (2.3, 2.45)], access.out)
    flip_pop(c, pack, 2.6, 1.0, (0, 13, 0), (0, 360, 0))
    c.squash(cart, 3.6, 0.1, 0.35)
    c.squash(stack, 3.62, 0.05, 0.4)
    c.wiggle(stack, 4.0, 0.6, amp=(0, 4, 0), cycles=2)
    c.tween(con.power, 'position', 4.65, 0.12, (0, 0, -1.6))
    return m


@card('sgb')
def sgb(mid):
    m = Model(mid, 'Super Game Boy', TABLE, note='the Super Game Boy standing in a PAL Super Nintendo\'s slot, a Game '
              'Boy cartridge in its top; its focused clip powers on, pops the Game Boy cartridge up like toast, a '
              'little and then high in a somersault, catches it, and sends a heart up out of it')
    con = super_famicom(m, 'snes', pressed=('power', 'reset'))
    grey = '#A6A6AC'
    sg = con.part('sgb', (0, 6, SFC_SLOT_Z))
    # its foot, hidden in the deck, stops short of the console's lower half, so its wiggle doesn't sink a corner in
    sg.box((-11.5, 8, -14.5), (11.5, 20, -9.5), grey, name='sgb_shell',
           front=[VENTS(0, 0, 3, 10, 'base-0.9', period=2), VENTS(20, 0, 3, 10, 'base-0.9', period=2),
                  R(1, 1, 21, 9, '#ECECEE'), T(2, 1, 'SUPER', '#D03030'), T('c', 7, 'GAMEBOY', '#3040B0', tiny=True)],
           top=[R(6, 1, 11, 3, '#1E1E24')],
           left=[VENTS(0, 0, 5, 14, 'base-0.9', period=2)], right=[VENTS(0, 0, 5, 14, 'base-0.9', period=2)])
    gbc = sg.part('gbcart', (0, 16, SFC_SLOT_Z))
    gbc.box((-5, 16, -12.8), (5, 27, -11.2), '#8E8E92', name='gbcart_shell',
            front=[LABEL(1, 1, 8, 6, bg='#E8E0D0', art=('#2A3A80', '#F0C030', '#3A9A40'))],
            top=[H(1, 0, 8, 'base-1')])
    holder = sg.part('heart_holder', (0, 14, SFC_SLOT_Z))
    heart = parts.pixels(holder, 'heart', 'heart', {'#': '#F04070'}, -2.5, 17, -12.15)

    c = m.clip('focused', 4.8)
    c.tween(con.power, 'position', 0.15, 0.12, (0, 0, 1.6))
    c.show(con.lamp, [(0.22, 4.7)], con.lamp.out)
    c.squash(sg, 0.4, 0.06, 0.2)
    c.pop(gbc, 0.45, 0.42, (0, 4, 0))
    c.squash(sg, 0.95, 0.08, 0.25)
    flip_pop(c, gbc, 1.15, 1.15, (0, 17, 0), (360, 0, 0))
    c.squash(sg, 2.3, 0.12, 0.4)
    c.squash(con, 2.32, 0.05, 0.4)
    c.show(holder, [(2.55, 3.55)], (0, 15, 0))
    c.tween(heart, 'position', 2.55, 1.0, (0, 6, 0), ease='out')
    c.curve(heart, 'scale', 2.55, 1.0, lambda u: (0.5 * math.sin(math.pi * u) - 0.9 * u ** 4,) * 3)
    c.tween(heart, 'position', 3.56, 0.01, (0, -6, 0))
    c.wiggle(sg, 2.7, 0.9, amp=(0, 0, 6), cycles=2)
    c.press(con.reset, 3.85, depth=0.4)
    c.hop(con, 3.95, dur=0.5, height=2, squash=0.08)
    c.tween(con.power, 'position', 4.55, 0.12, (0, 0, -1.6))
    return m


@card('sufami')
def sufami(mid):
    m = Model(mid, 'SuFami Turbo', TABLE, note='Bandai\'s SuFami Turbo standing in a Super Famicom\'s slot, a mini '
              'cartridge in each of its two slots; its focused clip powers on, bobs the two cartridges up and down in '
              'turn like keys, then throws both up spinning opposite ways and catches them')
    con = super_famicom(m, 'sfc', pressed=('power', 'reset'))
    dark = '#6C6C74'
    st = con.part('sufami', (0, 6, SFC_SLOT_Z))
    # its foot, hidden in the deck, stops short of the console's lower half, so its wiggle doesn't sink a corner in
    st.box((-13, 8, -16), (13, 17, -8), dark, name='st_base',
           front=[R(1, 1, 24, 6, '#86868E'), T('c', 2, 'SUFAMI', '#ECECF0')],
           top=[R(2, 2, 10, 4, '#2A2A30'), R(14, 2, 10, 4, '#2A2A30')])
    st.box((-13, 17, -16), (13, 20, -14.5), dark, name='st_back')
    carts = []
    for k, (x0, art) in enumerate(((-11, ('#3A70D0', '#FFE070', '#E04848')), (1, ('#E07030', '#FFF0A0', '#3A8A4A')))):
        ct = st.part(f'mini{k}', (x0 + 5, 13, -12))
        ct.box((x0, 13, -13.5), (x0 + 10, 24, -10.5), '#D8D6CE', name=f'mini{k}_shell',
               front=[R(1, 1, 8, 6, '#F0C838'), LABEL(2, 2, 6, 4, bg='#FFF8E0', art=art)])
        carts.append(ct)

    c = m.clip('focused', 4.8)
    c.tween(con.power, 'position', 0.15, 0.12, (0, 0, 1.6))
    c.show(con.lamp, [(0.22, 4.7)], con.lamp.out)
    for k, t in enumerate((0.45, 0.75, 1.05, 1.35)):
        c.pop(carts[k % 2], t, 0.32, (0, 4, 0), hang=0.05)
    c.squash(st, 1.75, 0.08, 0.2)
    flip_pop(c, carts[0], 1.95, 1.1, (0, 14, 0), (0, 360, 0))
    flip_pop(c, carts[1], 2.05, 1.1, (0, 15, 0), (0, -360, 0))
    c.squash(st, 3.12, 0.1, 0.4)
    c.squash(con, 3.14, 0.05, 0.4)
    c.wiggle(st, 3.5, 0.7, amp=(0, 0, 5), cycles=2)
    c.press(con.reset, 4.0, depth=0.4)
    c.tween(con.power, 'position', 4.55, 0.12, (0, 0, -1.6))
    return m


# -- the Nintendo 64 and its 64DD ---------------------------------------------------------------------------------
def n64(parent, y0=0.0, cart=True):
    """The Nintendo 64 standing on y0 (on the 64DD for one): returns its part, with .power, .reset, .lamp and .cart
    (None when its slot is empty, its dust flaps showing)."""
    char = '#3A3B40'
    con = parent.part('console', (0, y0, 0))
    port = lambda x: [R(x, 1, 3, 3, '#8E8E96'), P(x + 1, 2, '#1A1A1E')]
    front = port(10) + port(14) + port(25) + port(29)
    front += [R(18, 0, 6, 3, '#1A1A1E'), P(19, 1, '#2050D8'), P(20, 1, '#E03030'), P(21, 1, '#20A040'),
              P(22, 1, '#F0C020'),
              P(20, 3, '#4A1818')]
    con.box((-21, y0, -16), (21, y0 + 5, 14), char, name='base', front=front,
            top=[F(15, 18, 12, 7, 'base-1'), R(19, 18, 4, 1, 'base+1')],
            right=[VENTS(18, 1, 10, 3, 'base-1', period=2, vertical=True)])
    con.box((-22, y0, 0), (-12, y0 + 7, 16), char, name='pod_l', front=[H(1, 1, 8, 'base+0.5')])
    con.box((12, y0, 0), (22, y0 + 7, 16), char, name='pod_r', front=[H(1, 1, 8, 'base+0.5')])
    slot = [R(7, 4, 16, 4, '#141418'), VENTS(5, 9, 20, 2, '#1E1E22', period=2, vertical=True), H(10, 1, 10, 'base-0.6')]
    if not cart:
        slot += [R(8, 4, 14, 1, '#5A5B62'), R(8, 6, 14, 1, '#5A5B62')]
    con.box((-15, y0 + 5, -16), (15, y0 + 9, -3), char, name='hump', top=slot)
    con.power = parts.button(con, 'power', (-19, y0 + 7, 2), (-15, y0 + 7.8, 6), '#2C2D32',
                             top=[VENTS(0, 0, 4, 4, 'base+1')])
    con.reset = parts.button(con, 'reset', (15, y0 + 7, 2), (19, y0 + 7.8, 5.5), '#2C2D32')
    con.lamp = parts.light(con, 'lamp', (-1, y0 + 1, 14), (0, y0 + 2, 14), '#FF2A20')
    con.cart = None
    if cart:
        ct = con.part('cart', (0, y0 + 6, -9.5))
        ct.box((-5.5, y0 + 6, -11), (5.5, y0 + 15, -8), '#8C8C92', name='cart_body',
               front=[LABEL(1, 1, 9, 5, bg='#E4E4E8', art=('#7A2AB0', '#FFD040', '#2A9A50'))])
        ct.box((-6.5, y0 + 15, -11.2), (6.5, y0 + 17.5, -7.8), '#8C8C92', name='cart_grip',
               top=[VENTS(1, 1, 11, 2, 'base-1', period=2, vertical=True)])
        con.cart = ct
    return con


def n64_pad(parent, cx, cz):
    """The Nintendo 64's controller lying on the table, its three grips towards the player: returns its part, with
    .stick, .dpad, .a, .b and .start."""
    grey = '#A8A9AE'
    pad = parent.part('pad', (cx, 0, cz))
    pad.box((cx - 10, 0, cz - 3), (cx + 10, 2.2, cz + 3), grey, name='pad_top',
            top=[P(15, 0, '#F0C020'), P(14, 1, '#F0C020'), P(16, 1, '#F0C020'), P(15, 2, '#F0C020'),
                 H(5, 0, 5, 'base-0.6')])
    pad.box((cx - 10, 0, cz + 3), (cx - 5, 2, cz + 10), grey, name='grip_l')
    pad.box((cx - 2, 0, cz + 3), (cx + 2, 2, cz + 9), grey, name='grip_m')
    pad.box((cx + 5, 0, cz + 3), (cx + 10, 2, cz + 10), grey, name='grip_r')
    pad.dpad = parts.cross(pad, 'dpad', cx - 7, 2.2, cz + 0.2, size=4, h=0.4, colour='#55565E')
    pad.start = cap(pad, 'start', (cx - 0.7, 2.2, cz - 0.5), (cx + 0.7, 2.6, cz + 0.9), '#D02828')
    pad.b = cap(pad, 'b', (cx + 3.2, 2.2, cz - 0.4), (cx + 4.8, 2.7, cz + 1.2), '#2EA04A')
    pad.a = cap(pad, 'a', (cx + 5.4, 2.2, cz + 0.8), (cx + 7.2, 2.7, cz + 2.6), '#3A5ED8')
    pad.stick = parts.stick(pad, 'stick', cx, 2, cz + 5, colour='#8E8E94', cap='#B4B4BA', w=2.6)
    return pad


@card('n64')
def nintendo_64(mid):
    m = Model(mid, 'Nintendo 64', TABLE, note='the charcoal Nintendo 64 with its grey controller, a cartridge standing '
              'in its slot; its focused clip launches the cartridge up in a double twirl and back home, slides POWER '
              'on and lights the lamp, then the controller rumbles while its stick swings round')
    con = n64(m)
    pad = n64_pad(m, -14, 24)
    c = m.clip('focused', 4.8)
    c.curve(pad.stick, 'rotation', 0.0, 0.5, lambda u: (0, 0, -14 * math.sin(math.pi * u)))
    c.press(pad.start, 0.1, depth=0.3)
    c.squash(con.cart, 0.25, 0.12, 0.2)
    flip_pop(c, con.cart, 0.35, 1.1, (0, 17, 0), (0, 720, 0))
    c.squash(con, 1.45, 0.08, 0.4)
    c.tween(con.power, 'position', 1.65, 0.12, (0, 0, 1.6))
    c.show(con.lamp, [(1.72, 4.7)], con.lamp.out)
    c.curve(pad.stick, 'rotation', 2.0, 1.2, circling(16))
    c.presses(pad.a, (2.1, 2.5, 2.9), depth=0.4)
    c.presses(pad.b, (2.3, 2.7), depth=0.4)
    c.presses(pad.dpad, (2.2, 2.6, 2.95), depth=0.3)
    c.shake(pad, 3.1, 0.5, amp=(0.5, 0, 0.3), cycles=7)
    c.press(con.reset, 3.7, depth=0.5)
    c.wiggle(con, 3.75, 0.55, amp=(0, 3, 0), cycles=2)
    c.hop(pad, 4.0, dur=0.5, height=2.5, squash=0.15)
    c.tween(con.power, 'position', 4.55, 0.12, (0, 0, -1.6))
    return m


@card('n64dd')
def nintendo_64dd(mid):
    m = Model(mid, '64DD', TABLE, note='the Nintendo 64 standing on its 64DD drive, its controller in front; its '
              'focused clip presses EJECT and the magnetic disk slides out, flips over and slides back in, the '
              'drive\'s lamp blinks as it reads, and the console powers on while the controller plays')
    char = '#3A3B40'
    dd = m.part('drive', (0, 0, 0))
    dd.box((-21, 0, -16), (21, 10, 14), char, name='dd_base',
           front=[R(9, 1, 24, 8, '#26272C'), R(11, 3, 17, 2, '#0C0C10'), H(11, 5, 17, '#3A3B42'), P(11, 7, '#3A1A18')],
           right=[VENTS(4, 2, 24, 6, 'base-1', period=2, vertical=True)])
    dd.box((-22, 0, 0), (-12, 10, 16), char, name='dd_pod_l', front=[H(1, 1, 8, 'base+0.5'), H(1, 5, 8, 'base-0.7')])
    dd.box((12, 0, 0), (22, 10, 16), char, name='dd_pod_r', front=[H(1, 1, 8, 'base+0.5'), H(1, 5, 8, 'base-0.7')])
    eject = parts.button(dd, 'eject', (8, 3.5, 14), (10.5, 5.5, 14.7), '#9A9AA2', front=[BTN(0, 0, 'base', 2)])
    busy = parts.light(dd, 'busy', (-10, 2, 14), (-9, 3, 14), '#FF3A20')
    disk = dd.part('disk', (-1.5, 6, -1))
    disk.box((-8, 5.4, -8), (5, 6.6, 6), '#34343C', name='disk_shell', rim=False,
             top=[R(3, 1, 7, 4, '#B8BCC4'), R(2, 7, 9, 5, '#E8E4D8'), H(3, 8, 6, '#C83030'), H(3, 10, 5, '#3050B0')],
             bottom=[R(3, 1, 7, 4, '#B8BCC4'), R(2, 7, 9, 5, '#E8E4D8')], flat=('front', 'back', 'left', 'right'))
    con = n64(dd, 10, cart=False)
    pad = n64_pad(m, -14, 26)
    c = m.clip('focused', 5.0)
    c.press(eject, 0.2, depth=0.5, axis=(0, 0, -1))
    # all the way out of the drive before it leaps, so its flip end over end clears the console on top
    c.tween(disk, 'position', 0.3, 0.45, (0, 0, 23), ease='out')
    c.hop(disk, 0.75, dur=0.9, height=10, squash=0.0, spin=(360, 0, 0))
    c.tween(disk, 'position', 1.65, 0.4, (0, 0, -23))
    c.squash(dd, 2.05, 0.06, 0.35)
    c.show(busy, [(2.15, 2.35), (2.45, 2.6), (2.7, 2.85), (2.95, 3.3)], busy.out)
    c.tween(con.power, 'position', 2.5, 0.12, (0, 0, 1.6))
    c.show(con.lamp, [(2.58, 4.85)], con.lamp.out)
    c.hop(con, 2.65, dur=0.5, height=2, squash=0.08)
    c.curve(pad.stick, 'rotation', 3.0, 1.2, circling(16))
    c.presses(pad.a, (3.1, 3.45, 3.8), depth=0.4)
    c.presses(pad.b, (3.28, 3.62), depth=0.4)
    c.presses(pad.dpad, (3.2, 3.55, 3.9), depth=0.3)
    c.presses(pad.start, (4.15,), depth=0.3)
    c.press(con.reset, 4.4, depth=0.5)
    c.wiggle(pad, 3.2, 1.0, amp=(0, 6, 0), cycles=2)
    c.tween(con.power, 'position', 4.7, 0.12, (0, 0, -1.6))
    return m


# -- the GameCube, the Wii and the Wii U --------------------------------------------------------------------------
@card('gc')
def gamecube(mid):
    m = Model(mid, 'GameCube', TABLE, note='the indigo GameCube, its handle at the back and its controller in front; '
              'its focused clip presses OPEN, springs the lid up and spins a mini disc up out of it and back, shuts '
              'the lid, powers on, then the controller plays and turns a happy circle')
    indigo, panel = '#5047AA', '#D0D0D8'
    cube = m.part('cube', (0, 0, 0))
    cube.box((-11, 0, -11), (11, 1, 12), '#2E2870', name='feet')
    ports = []
    for x in (2, 7, 12, 17):
        ports += [F(x, 7, 5, 5, '#B0B0BA'), R(x + 1, 8, 3, 3, '#202030')]
    grille = [R(5, 3, 13, 10, '#2A2560')] + [V(5 + 2 * i, 3, 10, '#3E37A0') for i in range(7)] + \
             [H(5, 3 + 2 * j, 13, '#3E37A0') for j in range(5)]
    cube.box((-12, 1, -12), (12, 18, 13), indigo, name='shell',
             front=[R(2, 5, 20, 11, panel), H(4, 13, 7, '#3A3A48'), H(13, 13, 7, '#3A3A48'),
                    P(2, 2, '#1E3A1E')] + ports,
             right=grille, left=grille,
             top=[C(12, 13.5, 7, '#2A2A36'), C(12, 13.5, 1, '#9A9AA8')])
    lid = cube.part('lid', (0, 18.6, -9.5))
    lid.box((-10.5, 18, -9.5), (10.5, 18.6, 11.5), '#5A51B8', name='lid_plate',
            top=[C(10.5, 10.5, 7.5, '#18181E'), F(9, 9, 3, 3, '#E0E0EA'), P(10, 10, '#E0E0EA')])
    open_btn = parts.button(cube, 'open', (-10, 18, -11.6), (-6, 18.6, -9.8), '#C8C8D0')
    power = parts.button(cube, 'power', (-11.6, 18, 11.6), (-9.2, 18.5, 12.8), '#4A42A0')
    cube.box((9.2, 18, 11.6), (11.6, 18.5, 12.8), '#4A42A0', name='reset', rim=False)
    lamp = parts.light(cube, 'lamp', (-10, 15, 13), (-9, 16, 13), '#40FF60')
    cube.box((-8, 12, -16), (8, 14, -14.5), '#1E1E24', name='handle_bar')
    cube.box((-10, 12, -14.5), (-8, 14, -12), '#1E1E24', name='handle_l')
    cube.box((8, 12, -14.5), (10, 14, -12), '#1E1E24', name='handle_r')
    disc = parts.disc(cube, 'disc', 0, 16.6, 1.5, r=5.5, colour='#D8DCE6', label=('#ECECF4', '#4A44A8'))

    cx, cz = -15, 22
    # turning about the middle of the pad and its grips, its spinning hop's grips clear the console's corner
    pad = m.part('pad', (cx, 0, cz + 2.25))
    pad.box((cx - 9, 0, cz - 3.5), (cx + 9, 2.4, cz + 3.5), indigo, name='pad_face',
            top=[R(16, 2, 1, 3, '#B4B4C0'), R(11, 0, 3, 1, '#B4B4C0'), P(9, 3, '#B4B4C0')])
    pad.box((cx - 10.5, 0, cz + 0.5), (cx - 5, 2.1, cz + 8), indigo, name='grip_l')
    pad.box((cx + 5, 0, cz + 0.5), (cx + 10.5, 2.1, cz + 8), indigo, name='grip_r')
    a_btn = cap(pad, 'a', (cx + 3.6, 2.4, cz - 1.4), (cx + 6.2, 3.0, cz + 1.2), '#2EA650')
    b_btn = cap(pad, 'b', (cx + 1.4, 2.4, cz + 1.3), (cx + 2.9, 2.9, cz + 2.8), '#D83A3A')
    stick = parts.stick(pad, 'stick', cx - 5.5, 2.4, cz - 0.8, colour='#8A8A96', cap='#B8B8C4', w=2.6)
    cstick = parts.stick(pad, 'cstick', cx + 4.8, 2.1, cz + 3.4, colour='#C8A010', cap='#F0C828', w=1.8)
    dpad = parts.cross(pad, 'dpad', cx - 3, 2.4, cz + 2.4, size=3, h=0.4, colour='#B4B4C0')

    c = m.clip('focused', 4.8)
    c.press(open_btn, 0.1, depth=0.4)
    c.swing(lid, 0.2, 2.1, (-80, 0, 0), hold=1.3)
    flip_pop(c, disc, 0.5, 1.2, (0, 16, 0), (0, 720, 0))
    c.squash(cube, 2.3, 0.07, 0.35)
    c.press(power, 2.5, depth=0.4)
    c.show(lamp, [(2.56, 4.75)], lamp.out)
    c.curve(stick, 'rotation', 2.8, 1.0, circling(16))
    c.presses(a_btn, (2.85, 3.15, 3.45), depth=0.5)
    c.presses(b_btn, (3.0, 3.3), depth=0.4)
    c.presses(dpad, (3.1, 3.4), depth=0.3)
    c.wiggle(cstick, 3.5, 0.4, amp=(20, 0, 0), cycles=1.5)
    c.hop(pad, 3.9, dur=0.65, height=4, squash=0.15, spin=(0, 360, 0))
    c.wiggle(cube, 4.2, 0.55, amp=(0, 0, 4), cycles=2)
    return m


@card('wii')
def wii(mid):
    m = Model(mid, 'Wii', UPRIGHT, note='the white Wii standing on its stand, its remote leaning on its side; its '
              'focused clip lights the power light, rolls a disc out of the slot like a wheel and back in, the slot '
              'glows blue, and the remote rumbles, lights player 1 and hops')
    white = '#EEEEF2'
    con = m.part('console', (0, 0, 0))
    con.box((-6.5, 0, -15), (6.5, 3.5, 15), '#B9BAC0', name='stand', top=[R(2, 0, 9, 30, 'base-0.8')])
    con.box((-4.5, 3, -21), (4.5, 34, 21), white, name='shell',
            front=[V(6, 3, 22, '#16161C'), R(1, 2, 3, 2, '#DCDCE2'), P(1, 1, '#3A2A2A'), R(1, 5, 3, 2, '#DCDCE2'),
                   F(1, 8, 4, 11, 'base-1'), R(1, 21, 3, 2, '#DCDCE2'), P(2, 21, '#9A9AA2'),
                   T(1, 26, 'WII', '#A0A0A8', tiny=True)],
            top=[VENTS(2, 4, 5, 34, 'base-0.7', period=2)])
    glow = parts.light(con, 'glow', (1.5, 9, 21), (2.5, 31, 21), '#5AC8FF')
    power_led = parts.light(con, 'power_led', (-3.5, 32, 21), (-2.5, 33, 21), '#50FF70')
    disc = vdisc(con, 'disc', 2, 19, 11, 6, '#D8DCE6', ('#ECECF4', '#3A8AD8'))
    remote = con.part('remote', (11, 0, 10), rot=(0, 0, 7.5))
    remote.box((8, 0, 8), (14, 27, 12), white, name='remote_body',
               front=[P(2, 1, '#D03030'), P(3, 1, '#D03030'), DPAD(2, 3, '#B4B4BC', 3), BTN(2, 8, '#E2E2E8', 2),
                      P(1, 12, '#B0B0B8'), P(3, 12, '#4AA8FF'), P(4, 12, '#B0B0B8'), DOTS(1, 15, 4, 3, '#B0B0B8', 2),
                      BTN(2, 19, '#E2E2E8', 2), BTN(2, 22, '#E2E2E8', 2), H(1, 25, 4, '#3A4A70')],
               top=[R(0, 0, 6, 4, '#26262C')])
    p1 = parts.light(remote, 'p1', (9, 1, 12), (10, 2, 12), '#5AB0FF')

    c = m.clip('focused', 5.0)
    c.show(power_led, [(0.2, 4.85)], power_led.out)
    c.tween(disc, 'position', 0.45, 0.45, (0, 0, 17), ease='out')
    c.hop(disc, 0.9, dur=1.0, height=5, squash=0.0, spin=(360, 0, 0))
    c.tween(disc, 'position', 1.9, 0.4, (0, 0, -17))
    c.show(glow, [(2.3, 2.55), (2.75, 3.0), (3.2, 4.85)], glow.out)
    c.shake(remote, 2.6, 0.7, amp=(0.45, 0, 0.3), cycles=9)
    c.show(p1, [(2.7, 4.85)], p1.out)
    c.hop(remote, 3.5, dur=0.55, height=3, squash=0.08)
    # a wobble away from the console it leans on, falling back against it each time
    c.curve(remote, 'rotation', 4.1, 0.6, lambda u: (0, 0, -4 * abs(math.sin(2 * math.pi * 2 * u)) * (1 - u)))
    return m


@card('wiiu')
def wii_u(mid):
    m = Model(mid, 'Wii U', TABLE, note='the black Wii U lying down, its GamePad standing in its cradle in front, the '
              'Wii U Menu on its screen; its focused clip spins a disc out of the console and back, then the GamePad '
              'picks a tile, starts the game with A, plays it with a hop and goes HOME')
    black, pad_c = '#1E1F24', '#232429'
    con = m.part('console', (19, 0, -11))
    con.box((6, 0, -30), (32, 7, 8), black, name='shell',
            front=[H(4, 2, 17, '#060608'), H(4, 3, 17, '#3A3B42'), R(1, 1, 2, 1, '#3A3B42'), F(5, 4, 9, 2, '#34353C'),
                   T(17, 4, 'WIIU', '#55565F', tiny=True), P(3, 5, '#1A2A3A')],
            top=[DIAG(3, 37, 24, 'base+0.7'), DIAG(6, 37, 20, 'base+0.4')],
            right=[VENTS(4, 2, 30, 3, 'base-0.8', period=2, vertical=True)])
    power = parts.button(con, 'power', (7, 1, 8), (9, 3, 8.6), '#2C2D33', front=[BTN(0, 0, 'base', 2)])
    lamp = parts.light(con, 'lamp', (9, 1, 8), (10, 2, 8), '#3AB0FF')
    disc = parts.disc(con, 'disc', 18.5, 4.6, -2, r=6, colour='#D8DCE6', label=('#ECECF4', '#2AA0D8'))

    cradle = m.part('cradle', (-6, 0, 16))
    cradle.box((-18, 0, 12), (6, 3, 21), '#26272C', name='cradle_base')
    gp = m.part('gamepad', (-6, 3, 16.5), rot=(-22, 0, 0))
    menu = [R(6, 2, 24, 14, '#0C0C10'), R(7, 3, 22, 12, '#E2E4EC')]
    palette = ('#3AA0E0', '#F0A030', '#60C050', '#E05050', '#A070E0', '#40C0B0', '#F070A0', '#7080F0', '#E8C030',
               '#50B0A0', '#D06040', '#8890A0')
    for j in range(3):
        for i in range(4):
            menu.append(R(8 + 5 * i, 4 + 4 * j, 4, 3, palette[4 * j + i]))
    gp.box((-24, 3, 14.5), (12, 22, 18.5), pad_c, name='gp_body',
           front=menu + [DPAD(1, 8, '#3A3B44', 5), P(32, 8, '#4A4B54'), P(30, 10, '#4A4B54'), P(32, 12, '#4A4B54'),
                         T(1, 15, 'WIIU', '#4A4B54', tiny=True), R(14, 1, 8, 1, '#0A0A0C')])
    stick_l = parts.button(gp, 'stick_l', (-22.3, 17.7, 18.5), (-19.7, 20.3, 19.6), '#3A3B42',
                           front=[BTN(0, 0, 'base', 3)], pivot=(-21, 19, 18.5))
    stick_r = parts.button(gp, 'stick_r', (7.7, 17.7, 18.5), (10.3, 20.3, 19.6), '#3A3B42',
                           front=[BTN(0, 0, 'base', 3)], pivot=(9, 19, 18.5))
    a_btn = face_cap(gp, 'a', 10.5, 11.5, 18.5, 1.3, '#4A4B54')
    home = face_cap(gp, 'home', -5.5, 4.5, 18.5, 1.3, '#4A4B54')
    # the selection frame round the menu's first tile, and the game's picture waiting behind the screen
    sel = gp.part('select', (-14, 16.5, 18.5))
    for k, (frm, to) in enumerate((((-16.5, 18), (-11.5, 18.5)), ((-16.5, 14.5), (-11.5, 15)), ((-16.5, 15), (-16, 18)),
                                   ((-12, 15), (-11.5, 18)))):
        sel.box((frm[0], frm[1], 18.55), (to[0], to[1], 18.85), '#FFFFFF', rim=False, name=f'select_{k}',
                flat=('front', 'back', 'left', 'right', 'top', 'bottom'))
    game = gp.part('game', (-6, 7, 17.8))
    game.box((-17, 7, 17.6), (5, 19, 18.1), '#000000', name='game_screen', rim=False,
             front=[SCREEN(0, 0, 22, 12, 'sky')], flat=('back', 'left', 'right', 'top', 'bottom'))
    hero = parts.pixels(game, 'hero', 'hero', {'#': '#E83A3A'}, -13, 15, 18.1, depth=0.2)

    c = m.clip('focused', 5.0)
    c.press(power, 0.15, depth=0.4, axis=(0, 0, -1))
    c.show(lamp, [(0.22, 4.85)], lamp.out)
    c.tween(disc, 'position', 0.3, 0.38, (0, 0, 16), ease='out')
    c.hop(disc, 0.68, dur=0.7, height=7, squash=0.0, spin=(0, 360, 0))
    c.tween(disc, 'position', 1.38, 0.3, (0, 0, -16))
    c.squash(con, 1.68, 0.06, 0.3)
    # the frame hops tile to tile and waits on the game's while it plays, then goes home after HOME
    for t, step in ((1.6, (5, 0, 0)), (1.88, (5, 0, 0)), (2.16, (0, -4, 0))):
        c.tween(sel, 'position', t, 0.16, step, ease='out_back')
    c.hide(sel, [(2.6, 4.25)])
    c.tween(sel, 'position', 4.4, 0.4, (-10, 4, 0))
    c.press(a_btn, 2.45, depth=0.4, axis=(0, 0, -1))
    c.show(game, [(2.6, 4.25)], (0, 0, 0.55))
    c.wiggle(gp, 2.62, 0.5, amp=(0, 0, 3), cycles=1.5)
    c.path(hero, 2.75, 1.3, [(4, 0, 0), (8, 0, 0), (12, 0, 0)])
    c.hop(hero, 2.95, dur=0.4, height=4, squash=0.0)
    c.hop(hero, 3.5, dur=0.4, height=4, squash=0.0)
    c.curve(stick_l, 'rotation', 2.8, 1.2, lambda u: (0, 14 * math.sin(2 * math.pi * 2 * u), 0))
    c.curve(stick_r, 'rotation', 3.0, 1.0, lambda u: (12 * math.sin(2 * math.pi * 2 * u), 0, 0))
    c.press(home, 4.12, depth=0.3, axis=(0, 0, -1))
    c.hop(gp, 4.35, dur=0.5, height=1.5, squash=0.06)
    c.squash(cradle, 4.7, 0.12, 0.28)
    return m


# -- the Switch and the Switch 2 ----------------------------------------------------------------------------------
@card('switch')
def switch(mid):
    m = Model(mid, 'Nintendo Switch', UPRIGHT, note='the Switch standing with its neon blue and red Joy-Con on; its '
              'focused clip slides the right Joy-Con up off its rail, spins it in the air and clicks it back, then a '
              'figure runs and hops on the screen while the left stick steers')
    black, blue, red = '#2B2C31', '#1EB8E6', '#FF4D5A'
    con = m.part('console', (0, 0, 0))
    con.box((-19, 0, -1.5), (19, 22, 1.5), black, name='tablet', front=[SCREEN(2, 2, 34, 18, 'sky')],
            top=[R(3, 1, 3, 1, '#45464C'), R(8, 1, 2, 1, '#45464C')])
    hero = parts.pixels(con, 'hero', 'hero', {'#': '#E83A3A'}, -12, 11, 1.5)
    jl = con.part('joy_l', (-22.5, 0, 0))
    jl.box((-25, 0, -1.5), (-19, 22, 1.5), blue, name='joy_l_body',
           front=[H(2, 1, 2, '#1A1A1E'), P(3, 10, '#1A1A1E'), P(2, 12, '#1A1A1E'), P(4, 12, '#1A1A1E'),
                  P(3, 14, '#1A1A1E'),
                  R(2, 18, 2, 2, '#1A1A1E')])
    jl.box((-26.5, 2, -1.5), (-25, 20, 1.5), blue, name='joy_l_edge')
    stick_l = parts.button(jl, 'stick_l', (-23.4, 14.5, 1.5), (-20.6, 17.3, 2.6), '#1E1E22',
                           front=[BTN(0, 0, 'base', 3)], pivot=(-22, 15.9, 1.5))
    jr = con.part('joy_r', (22.5, 0, 0))
    jr.box((19, 0, -1.5), (25, 22, 1.5), red, name='joy_r_body',
           front=[H(1, 1, 3, '#1A1A1E'), V(2, 0, 3, '#1A1A1E'), P(3, 3, '#1A1A1E'), P(1, 5, '#1A1A1E'),
                  P(3, 7, '#1A1A1E'),
                  R(2, 17, 2, 2, '#3A3A40')])
    jr.box((25, 2, -1.5), (26.5, 20, 1.5), red, name='joy_r_edge')
    stick_r = parts.button(jr, 'stick_r', (20.6, 8.5, 1.5), (23.4, 11.3, 2.6), '#1E1E22', front=[BTN(0, 0, 'base', 3)],
                           pivot=(22, 9.9, 1.5))
    a_btn = face_cap(jr, 'a', 23.5, 17, 1.5, 1.2, '#1A1A1E')

    c = m.clip('focused', 4.6)
    c.squash(jr, 0.08, 0.08, 0.25)
    c.tween(jr, 'position', 0.3, 0.42, (0, 25, 0), ease='out')
    c.hop(jr, 0.75, dur=0.85, height=1.5, squash=0.0, spin=(0, 360, 0))
    c.tween(jr, 'position', 1.6, 0.32, (0, -25, 0), ease='in')
    c.squash(con, 1.92, 0.07, 0.35)
    c.path(hero, 2.2, 1.6, [(6, 0, 0), (12, 0, 0), (18, 0, 0), (9, 0, 0)])
    c.hop(hero, 2.45, dur=0.45, height=5, squash=0.0)
    c.hop(hero, 3.05, dur=0.45, height=5, squash=0.0)
    c.presses(a_btn, (2.42, 3.02), depth=0.4, axis=(0, 0, -1))
    c.curve(stick_l, 'rotation', 2.2, 1.6, lambda u: (0, 18 * math.sin(2 * math.pi * 2 * u), 0))
    c.curve(stick_r, 'rotation', 2.6, 1.0, lambda u: (14 * math.sin(2 * math.pi * 2 * u), 0, 0))
    c.pop(jl, 3.9, 0.4, (0, 3, 0), hang=0.05)
    c.squash(con, 4.3, 0.04, 0.3)
    return m


@card('switch2')
def switch2(mid):
    m = Model(mid, 'Nintendo Switch 2', UPRIGHT, note='the Switch 2 on its kickstand with its Joy-Con 2, their sticks '
              'ringed in light blue and red; its focused clip snaps the right Joy-Con 2 off, lays it on its side on '
              'the table and glides it as a mouse while the cursor clicks a tile, then snaps it home with a jolt')
    black, joy = '#232428', '#2E2F34'
    con = m.part('console', (0, 0, 0))
    opened, closed = 2.52, 4.85   # the blue tile's game, from just after the second click on it (below)

    def screen(x, y, w, h, t=0.0, length=0.0):
        """The HOME menu at rest: its title bar, five game tiles and the row of icons under them; while it plays,
        the blue tile's game, a side-scroller, opens just after the second click on it, and the menu is back by the
        clip's end."""
        if length and opened <= t < closed:
            return [lambda cv: SCENES['sky'](cv, x, y, w, h, t=t, length=length)]
        ops = [R(x, y, w, h, '#1C1D24'), R(x, y, w, 2, '#2A2B34'), H(x + 30, y, 6, '#C8C8D0')]
        ops += [R(x + 2 + 7 * i, y + 6, 6, 6, c) for i, c in enumerate(('#E05050', '#3A9AE0', '#F0B030', '#50B060',
                                                                         '#A070E0'))]
        return ops + [H(x + 3, y + 16, 30, '#3A3B44')] + [P(x + 6 + 6 * i, y + 17, '#8A8B94') for i in range(5)]
    screen.moves = True

    con.box((-21, 0, -1.5), (21, 24, 1.5), black, name='tablet', front=[PICTURE(2, 2, 38, 20, screen)],
            top=[R(4, 1, 3, 1, '#45464C'), R(9, 1, 2, 1, '#45464C')])
    con.box((-14, 0, -6), (14, 1, -4.5), black, name='kickstand_bar')
    con.box((-14, 1, -5), (-13, 9, -1.5), black, name='kickstand_l')
    con.box((13, 1, -5), (14, 9, -1.5), black, name='kickstand_r')
    tile = con.part('tile', (-7, 13, 1.5))
    tile.box((-10, 10, 1.5), (-4, 16, 1.8), '#3A9AE0', rim=False, name='tile_face', front=[R(1, 1, 4, 4, '#7AC0F0')],
             flat=('back', 'left', 'right', 'top', 'bottom'))
    cursor = parts.pixels(con, 'cursor', ['#...', '##..', '###.', '####', '##..', '..#.'], {'#': '#FFFFFF'}, 10, 18,
                          1.85, depth=0.25)
    jl = con.part('joy_l', (-24.5, 0, 0))
    jl.box((-28, 0, -1.5), (-21, 24, 1.5), joy, name='joy_l_body',
           front=[H(2, 1, 2, '#55565E'), C(3.5, 6.5, 2.6, '#5AD0F0'), C(3.5, 6.5, 1.8, joy), V(6, 2, 20, '#3AA8D0'),
                  P(3, 12, '#55565E'), P(2, 14, '#55565E'), P(4, 14, '#55565E'), P(3, 16, '#55565E'),
                  R(2, 20, 2, 2, '#45464E')])
    jl.box((-29, 2, -1.5), (-28, 22, 1.5), joy, name='joy_l_edge')
    stick_l = parts.button(jl, 'stick_l', (-25.8, 16.2, 1.5), (-23.2, 18.8, 2.7), '#1C1C20',
                           front=[BTN(0, 0, 'base', 3)],
                           pivot=(-24.5, 17.5, 1.5))
    jr = con.part('joy_r', (24.5, 12, 0))
    jr.box((21, 0, -1.5), (28, 24, 1.5), joy, name='joy_r_body',
           front=[H(4, 1, 3, '#55565E'), V(5, 0, 3, '#55565E'), P(3, 3, '#55565E'), P(2, 5, '#55565E'),
                  P(4, 5, '#55565E'),
                  P(3, 7, '#55565E'), C(3.5, 13.5, 2.6, '#FF5A40'), C(3.5, 13.5, 1.8, joy), V(0, 2, 20, '#E8503A'),
                  R(3, 19, 2, 2, '#45464E'), R(3, 22, 1, 1, '#45464E')])
    jr.box((28, 2, -1.5), (29, 22, 1.5), joy, name='joy_r_edge')
    stick_r = parts.button(jr, 'stick_r', (23.2, 9.2, 1.5), (25.8, 11.8, 2.7), '#1C1C20', front=[BTN(0, 0, 'base', 3)],
                           pivot=(24.5, 10.5, 1.5))

    c = m.clip('focused', 5.0)
    c.squash(jr, 0.25, 0.06, 0.2)
    # off its rail and out in front of the tablet, so it turns without swinging through it (and back the same way)
    c.tween(jr, 'position', 0.4, 0.14, (3, 0, 3), ease='out')
    c.shake(con, 0.4, 0.3, amp=(0.4, 0, 0), cycles=4)
    c.tween(jr, 'position', 0.6, 0.55, (-16, -8.5, 9))
    c.tween(jr, 'rotation', 0.6, 0.55, (0, 0, 90))
    # the cursor's tip goes to the tile twice, and the mouse follows it (the screen's up is away on the table)
    aim = [(-17, -5, 0), (-8, 1, 0), (-17, -5, 0), (-4, 0, 0)]
    c.path(cursor, 1.25, 1.75, aim)
    c.path(jr, 1.25, 1.75, [(0.3 * x, 0, -0.3 * y) for x, y, _ in aim])
    for t in (1.62, 2.32):
        c.squash(jr, t, 0.1, 0.25)
        c.curve(tile, 'scale', t, 0.45, lambda u: (0.25 * math.sin(math.pi * u),) * 2 + (0,))
    # the tile and the cursor out of the game's way: the tile back into the tablet, the cursor gone
    c.show(tile, [(opened, closed)], (0, 0, -1.2))
    c.hide(cursor, [(opened, closed)])
    c.tween(jr, 'rotation', 3.05, 0.5, (0, 0, -90))
    c.tween(jr, 'position', 3.05, 0.5, (16, 8.5, -9))
    c.tween(jr, 'position', 3.6, 0.12, (-3, 0, -3), ease='in')
    c.squash(con, 3.72, 0.07, 0.35)
    c.shake(con, 3.72, 0.3, amp=(0.5, 0, 0), cycles=4)
    c.curve(stick_l, 'rotation', 3.9, 0.8, lambda u: (0, 16 * math.sin(2 * math.pi * 2 * u), 0))
    c.curve(stick_r, 'rotation', 4.1, 0.7, lambda u: (14 * math.sin(2 * math.pi * 2 * u), 0, 0))
    return m
