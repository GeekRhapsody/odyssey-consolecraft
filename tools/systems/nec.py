"""NEC's consoles: the PC Engine, the SuperGrafx, the PC Engine Duo and the PC-FX."""
from craft import TABLE, C, DIAG, DOTS, H, P, R, S, T, V, VENTS, Model, parts
from systems import card
from systems.sega import ART, anticipate, silver_disc, word


def sideways(text):
    """text in sega.word()'s letters turned to read from the bottom up, as rows for S()."""
    rows = word(text)
    return [''.join(rows[j][i] for j in range(len(rows))) for i in range(len(rows[0]) - 1, -1, -1)]


def hucard(parent, name, x0, x1, y, z0, z1, art):
    """A HuCard lying flat (its label up, its contacts towards -z), pivot at its middle so a clip can flip it."""
    part = parent.part(name, ((x0 + x1) / 2, y + 0.2, (z0 + z1) / 2))
    w, d = round(x1 - x0), round(z1 - z0)
    part.box((x0, y, z0), (x1, y + 0.4, z1), '#E8E6DE', rim=False, name=f'{name}_card',
             top=[ART(1, d // 2 - 1, w - 2, d // 2, **art), H(1, d - 2, w - 2, '#C8C4B8')],
             bottom=[R(0, 0, w, d, '#D8D4C8'), R(1, -3, w - 2, 2, '#C8A848')],
             flat=('front', 'back', 'left', 'right'))
    return part


def turbo_pad(parent, cx, cz, body, panel, accent, keys='#3A3A42'):
    """The PC Engine's pad, and the TurboPads after it, lying on the table: the cord's hump at its back, the D-pad, II
    and I, SELECT and RUN. Returns its part, with .dpad, .two, .one and .run."""
    pad = parent.part('pad', (cx, 0, cz))
    pad.box((cx - 12, 0, cz - 4.5), (cx + 12, 2.4, cz + 4.5), body, name='pad_body',
            top=[R(1, 1, 22, 7, panel), T(2, 1, 'NEC', accent, tiny=True), C(4.5, 5, 3.4, accent), C(4.5, 5, 2.6, panel),
                 C(18, 5.4, 1.8, accent), C(21.4, 5.4, 1.8, accent), P(17, 2, accent), P(21, 2, accent)])
    pad.box((cx - 3, 0, cz - 6), (cx + 3, 3.4, cz - 4.5), body, name='pad_hump', top=[H(1, 0, 4, 'base-0.8')])
    pad.dpad = parts.cross(pad, 'pad_dpad', cx - 7.5, 2.42, cz + 0.5, size=5, h=0.5, colour=keys)
    pad.two = parts.button(pad, 'pad_2', (cx + 5, 2.42, cz - 0.1), (cx + 7, 3.0, cz + 1.9), keys, top=[P(0, 0, 'base+1.4')])
    pad.one = parts.button(pad, 'pad_1', (cx + 8.4, 2.42, cz - 0.1), (cx + 10.4, 3.0, cz + 1.9), keys,
                           top=[P(0, 0, 'base+1.4')])
    pad.box((cx - 2.6, 2.42, cz + 2.4), (cx - 0.8, 2.8, cz + 3.2), keys, rim=False, name='pad_select')
    pad.run = parts.button(pad, 'pad_run', (cx + 0.4, 2.42, cz + 2.4), (cx + 2.2, 2.8, cz + 3.2), keys)
    return pad


def turbo_play(c, pad, t, dur=1.2):
    """II and I fired in turbo bursts while the D-pad rocks and the pad buzzes with them."""
    for k in range(int(dur / 0.12)):
        c.press(pad.two if k % 2 else pad.one, t + 0.12 * k, depth=0.45, dur=0.1)
    c.path(pad.dpad, t, dur, [(0, 0, 12), (12, 0, 0), (0, 0, -12)], channel='rotation')
    c.shake(pad, t, dur, amp=(0.2, 0, 0.12), cycles=9)


# -- the PC Engine: the white one, a HuCard in its slot, its pad ------------------------------------------------
@card('pcengine')
def pcengine(mid):
    m = Model(mid, 'PC Engine', TABLE, note='the white PC Engine, a HuCard in its slot, its pad in front; its '
              'focused clip slides the HuCard out, flips it over in the air and slides it home, locks it with the '
              'green power switch and plays RUN, then II and I in turbo bursts')
    white, red = '#ECEBE6', '#D83A30'
    con = m.part('pcengine', (0, 0, 0))
    con.box((-17, 0, -17), (17, 6, 17), white, name='pce_body',
            top=[R(11, 21, 12, 13, 'base-0.7'), C(17, 32, 3.5, 'base-1')],
            front=[R(11, 0, 12, 4, 'base-0.8'), C(29, 2.5, 1.6, '#3A3A40'), P(29, 2, '#101014')],
            right=[C(8, 3, 1.4, '#3A3A40')], back=[R(8, 1, 18, 3, '#2A2A30')])
    deck = [VENTS(2, 9, 7, 8, 'base-0.9', period=2), VENTS(21, 9, 7, 8, 'base-0.9', period=2),
            T(18, 2, 'PC', red), H(17, 8, 9, red)]
    con.box((-15, 6, -16), (15, 7.5, 4), white, name='pce_deck', top=deck, front=[R(9, 0, 12, 1, '#2A2A30')])
    card_ = hucard(con, 'pce_hucard', -6, 6, 6.02, -2, 14, {'sky': '#E05A2A', 'moon': '#F8E060', 'land': '#2A1A4A'})
    switch = parts.button(con, 'pce_switch', (-14, 1.5, 17), (-11, 4, 17.6), '#2AAA4A', front=[V(0, 0, 3, 'base+1')])
    pad = turbo_pad(m, -14, 26, '#D6D6D2', '#55555E', red)

    c = m.clip('focused', 4.6)
    anticipate(c, con, 0.0, 0.25, 0.05)
    c.slide(card_, 0.15, 2.0, (0, 0, 10), hold=0.9)
    c.pop(card_, 0.7, 0.9, (0, 7, 0), spin=(0, 0, 360))
    c.tween(switch, 'position', 2.25, 0.12, (2, 0, 0))
    c.squash(con, 2.3, 0.08, 0.35)
    c.press(pad.run, 2.5, depth=0.3)
    turbo_play(c, pad, 2.75, 1.2)
    c.hop(pad, 4.0, dur=0.5, height=2.5, squash=0.14)
    c.tween(switch, 'position', 4.35, 0.12, (-2, 0, 0))
    return m


# -- the SuperGrafx: the PC Engine's battleship -----------------------------------------------------------------
@card('supergrafx')
def supergrafx(mid):
    m = Model(mid, 'SuperGrafx', TABLE, note='the SuperGrafx in charcoal, SUPER GRAFX up its spine in blue, a HuCard '
              'in its slot, its pad in front; its focused clip snaps the green switch on and rumbles the battleship '
              'into life, shoots the HuCard out in a spin and back in, and fires II and I in turbo')
    grey, dark, blue = '#55575E', '#45474D', '#2AA8E0'
    con = m.part('supergrafx', (0, 0, 0))
    wings = [H(1, y, 7, 'base-0.8') for y in (8, 15, 22)] + [H(30, y, 7, 'base-0.8') for y in (8, 15, 22)]
    con.box((-19, 0, -14), (19, 4, 20), grey, name='sg_wings', top=wings,
            right=[VENTS(4, 1, 26, 2, 'base-1', period=2, vertical=True)])
    for x in (-15.5, 15.5):
        for z in (-8, 0, 8):
            con.box((x - 2.6, 4, z - 1.6), (x + 2.6, 5, z + 1.6), grey, name='sg_bump', top=[C(2.6, 1.6, 1.8, 'base-0.5')])
    logo = [S(4, 13, sideways('SUPER'), {'#': blue}), S(10, 15, sideways('GRAFX'), {'#': blue})] + \
           [C(x, z, 1.1, '#2A2A30') for x in (2.5, 13.5) for z in (2.5, 31.5)] + \
           [V(1, 1, 32, 'base-0.6'), V(14, 1, 32, 'base-0.6')]
    con.box((-8, 4, -12), (8, 9, 22), dark, name='sg_spine', top=logo, front=[R(4, 1, 8, 3, '#2A2A30')])
    con.box((-18, 4, -20), (-8, 9, -12), dark, name='sg_back_l', top=[R(2, 2, 6, 4, '#2A2A30')])
    con.box((8, 4, -20), (18, 8, -12), dark, name='sg_back_r', top=[H(2, 2, 6, 'base-0.8'), H(2, 4, 6, 'base-0.8')])
    con.box((-7, 4, -22), (7, 10, -12), grey, name='sg_slot', front=[R(2, 4, 10, 1, '#101014')])
    con.box((-18, 0, -20.5), (18, 4, -14), grey, name='sg_back')
    card_ = hucard(con, 'sg_hucard', -5, 5, 9.02, -14, -1, {'sky': '#2A6AD0', 'moon': '#F0F0F0', 'land': '#14204A'})
    switch = parts.button(con, 'sg_switch', (-15.5, 9.02, -17.5), (-12.5, 10, -15), '#2ACA6A', top=[H(0, 0, 3, 'base+1')])
    pad = turbo_pad(m, -13, 29, '#4A4C52', '#3A3C42', blue, keys='#2A2C32')

    c = m.clip('focused', 4.8)
    c.tween(switch, 'position', 0.1, 0.12, (2, 0, 0))
    c.shake(con, 0.25, 0.9, amp=(0.25, 0.12, 0), cycles=10)
    for t in (0.3, 0.6, 0.9):
        c.squash(con, t, 0.05, 0.25)
    c.slide(card_, 1.2, 1.6, (0, 0, 4), hold=1.0)
    c.pop(card_, 1.5, 1.0, (0, 12, 0), spin=(0, 360, 0))
    c.squash(con, 2.55, 0.08, 0.35)
    c.press(pad.run, 2.75, depth=0.3)
    turbo_play(c, pad, 2.95, 1.2)
    c.hop(pad, 4.2, dur=0.5, height=2.5, squash=0.14)
    c.tween(switch, 'position', 4.55, 0.12, (-2, 0, 0))
    return m


# -- the PC Engine Duo: the PC Engine with its CD-ROM drive built in ------------------------------------------------
@card('pcenginecd')
def pcenginecd(mid):
    m = Model(mid, 'PC Engine CD', TABLE, note='a PC Engine Duo, the PC Engine with its CD drive built in, and its '
              'pad; its focused clip presses OPEN and lifts the lid, spins the disc up on its spindle, shuts the lid '
              'as BUSY flickers and plays RUN, II and I in turbo bursts')
    grey, teal, lav = '#4A4C53', '#2AB0A4', '#8A9AE8'
    con = m.part('duo', (0, 0, 0))
    ribs = [VENTS(1, 1, 30, 4, 'base-1', period=2, vertical=True)]
    con.box((-22, 0, -16), (22, 6, 16), grey, name='duo_body', left=ribs, right=ribs,
            front=[R(6, 1, 18, 4, 'base-0.6'), R(7, 2, 16, 1, '#1A1A1E'), DIAG(9, 4, 2, 'base+0.6'), DIAG(11, 3, 2, 'base+0.6', False),
                   DIAG(13, 4, 2, 'base+0.6'), DIAG(15, 3, 2, 'base+0.6', False), C(33, 3, 1.4, '#2A2A30')],
            top=[T(3, 3, 'DUO', '#8A9AE8'), H(3, 10, 11, 'base-0.6'), R(2, 27, 14, 3, 'base-0.5')])
    lid = con.part('duo_lid', (8, 6, -15))
    lid.box((-5, 6.02, -15), (21, 7.2, 11), '#56585F', name='duo_lid_panel',
            top=[DIAG(1, 24, 22, 'base-1'), DIAG(2, 24, 21, 'base+0.6'), H(4, 20, 14, '#2A2A30'),
                 T(20, 2, 'CD', '#8A9AE8', tiny=True)],
            bottom=[R(0, 0, 26, 26, '#2A2A30')])
    disc = silver_disc(con, 'duo_disc', 8, 6.04, -2, label=('#3A7AD0', '#F0D040'))
    switch = parts.button(con, 'duo_switch', (-21, 1.5, 16), (-18, 4, 16.6), teal, front=[V(0, 0, 3, 'base+1')])
    opener = parts.button(con, 'duo_open', (14.5, 6.02, 12), (18.5, 6.6, 15.5), lav, top=[H(1, 0, 2, 'base+1.2')])
    busy = parts.light(con, 'duo_busy', (11, 0, 13.5), (12, 6, 14.5), '#FF5A3A', face='top')
    pad = turbo_pad(m, -12, 26, '#4A4C52', '#3A3C42', '#3A8AE8', keys='#2A2C32')

    c = m.clip('focused', 5.0)
    c.tween(switch, 'position', 0.05, 0.12, (2, 0, 0))
    c.press(opener, 0.3, depth=0.4)
    c.swing(lid, 0.45, 2.4, (-62, 0, 0), hold=1.2)
    c.tween(disc, 'position', 0.9, 0.3, (0, 3, 0), ease='out')
    c.turn(disc, 0.9, 1.4, (0, 1080, 0))
    c.tween(disc, 'position', 2.0, 0.3, (0, -3, 0), ease='in')
    c.squash(con, 2.85, 0.08, 0.35)
    c.show(busy, [(3.0, 3.15), (3.3, 3.5), (3.65, 3.8), (3.95, 4.3)], busy.out)
    c.press(pad.run, 3.0, depth=0.3)
    turbo_play(c, pad, 3.2, 1.1)
    c.hop(pad, 4.35, dur=0.5, height=2.5, squash=0.14)
    c.tween(switch, 'position', 4.75, 0.12, (-2, 0, 0))
    return m


# -- the PC-FX: NEC's tower -----------------------------------------------------------------------------------------
@card('pcfx')
def pcfx(mid):
    m = Model(mid, 'PC-FX', TABLE, note="NEC's PC-FX, a white tower, and its pad; its focused clip winks the "
              'expansion door open and shut, flips the lid on top up, tosses the disc out and back in, lights POWER '
              'and flickers BUSY, then runs through I to VI on the pad')
    white = '#DCDCD8'
    tower = m.part('pcfx', (0, 0, 0))
    front = [R(2, 1, 12, 29, 'base-0.5'), T(4, 3, 'NEC', '#6A6A74', tiny=True), T(3, 7, 'PC', '#8A8A94', tiny=True),
             T(8, 7, 'FX', '#2A2A32', tiny=True), R(5, 11, 4, 4, '#E8C020'), R(6, 12, 2, 2, '#D02A6A'), P(8, 14, '#3A5AD0'),
             P(5, 17, '#2A4A2A'), P(5, 19, '#4A2A1A'), R(4, 26, 6, 1, '#5A5A62'), R(4, 28, 6, 1, '#5A5A62')]
    side = [R(4, 6, 22, 20, 'base+0.4'), DOTS(6, 8, 18, 16, 'base-0.9', period=2), VENTS(1, 6, 2, 20, 'base-0.8', period=2)]
    tower.box((-8, 0, -15), (8, 30, 15), white, name='fx_tower', front=front, right=side, left=side)
    tower.box((-8, 30, -15), (8, 32, -7), white, name='fx_cap', top=[VENTS(2, 1, 12, 6, 'base-0.9', period=2)],
              front=[H(1, 1, 14, 'base-0.6')])
    # hinged along its top's back edge: opened about its bottom edge, its back would swing into the cap behind it
    lid = tower.part('fx_lid', (0, 31.4, -7))
    lid.box((-7, 30.02, -6.9), (7, 31.4, 13), white, name='fx_lid_panel', top=[H(2, 3, 10, 'base-0.8'), R(5, 17, 4, 2, 'base-0.6')],
            bottom=[R(0, 0, 14, 20, '#A8A8A6')])
    disc = silver_disc(tower, 'fx_disc', 0, 30.04, 3, r=6, label=('#D02A6A', '#E8C020'))
    door = tower.part('fx_door', (0, 5, 15.2))
    door.box((-5, 5, 15), (5, 10, 15.5), white, name='fx_door_panel', front=[DOTS(1, 1, 8, 3, 'base-0.9', period=2)])
    power = parts.light(tower, 'fx_power', (-3, 12, 0), (-2, 13, 15), '#4CFF5A')
    busy = parts.light(tower, 'fx_busy', (-3, 10, 0), (-2, 11, 15), '#FF8A2A')
    pad = m.part('pad', (7, 0, 25))
    pad.box((-5, 0, 21), (19, 2.4, 29), white, name='pad_body',
            top=[C(5, 4, 3.4, 'base-0.6'), T(10, 1, 'NEC', '#6A6A74', tiny=True), R(10, 5, 4, 1, '#9A9AA2')])
    pad.box((-3, 0, 29), (4, 2.2, 31.5), white, name='pad_grip_l')
    pad.box((10, 0, 29), (17, 2.2, 31.5), white, name='pad_grip_r')
    dpad = parts.cross(pad, 'pad_dpad', 0, 2.42, 25, size=5, h=0.5, colour='#8A8A92')
    keys = [parts.button(pad, f'pad_{k}', (x - 0.8, 2.42, z - 0.8), (x + 0.8, 2.9, z + 0.8), '#9A9AA2', top=[P(0, 0, 'base+1')])
            for k, (x, z) in enumerate(((13, 24), (15, 23.4), (17, 22.8), (13, 26.4), (15, 25.8), (17, 25.2)))]

    c = m.clip('focused', 5.0)
    c.show(power, [(0.1, 4.9)], power.out)
    c.swing(door, 0.25, 0.8, (75, 0, 0), hold=0.15)
    anticipate(c, tower, 0.95, 0.3, 0.05)
    c.swing(lid, 1.15, 2.2, (-85, 0, 0), hold=1.0)
    c.pop(disc, 1.55, 1.1, (0, 13, 3), spin=(360, 0, 0))
    c.squash(disc, 2.65, 0.3, 0.3)
    c.squash(tower, 3.35, 0.06, 0.35)
    c.show(busy, [(3.4, 3.55), (3.7, 3.85), (4.0, 4.1), (4.25, 4.5)], busy.out)
    for k, b in enumerate(keys):
        c.press(b, 3.45 + 0.13 * k, depth=0.4, dur=0.12)
    c.path(dpad, 3.4, 0.9, [(0, 0, 12), (-12, 0, 0)], channel='rotation')
    c.wiggle(tower, 4.25, 0.7, amp=(0, 0, 3), cycles=2)
    return m
