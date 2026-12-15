"""SNK's consoles and handhelds: the Neo Geo AES, the Neo Geo CD and the two Neo Geo Pockets."""
import math

from craft import TABLE, UPRIGHT, C, DOTS, H, P, R, SCREEN, SLOT, T, VENTS, Model, parts
from systems import card
from systems.sega import ART, anticipate, rounded, silver_disc

NEO_BLACK = '#1C1C21'
# A, B, C and D, as the Neo Geo's sticks and pads colour them
ABCD = ('#D8342C', '#F0C028', '#3AAA48', '#2A62D8')


# -- the Neo Geo AES and its arcade stick ------------------------------------------------------------------------
@card('neogeo')
def neogeo(mid):
    m = Model(mid, 'Neo Geo', TABLE, note='the Neo Geo AES, its huge cartridge in the slot in the raised racetrack, '
              'and its arcade stick in front; its focused clip heaves the cartridge up for a turn and drops it home '
              'with a thump, slides POWER on, then rolls the lever round a quarter and fires A, then B, C and D in '
              'a combo that rocks the console')
    con = m.part('aes', (0, 0, -1))
    top = [T(3, 25, 'NEO GEO', '#E8E8EE', tiny=True), H(3, 29, 18, '#C83030'), H(23, 29, 8, '#9A9AA4'),
           R(33, 24, 10, 5, 'base-0.7')]
    con.box((-23, 0, -17), (23, 7, 15), NEO_BLACK, name='aes_body', top=top,
            front=[SLOT(4, 2, 12, 2), R(30, 2, 5, 2, '#0A0A0C'), R(37, 2, 5, 2, '#0A0A0C'), P(20, 3, '#3A1010')],
            right=[VENTS(4, 2, 24, 3, 'base-1.2', period=2, vertical=True)],
            left=[VENTS(4, 2, 24, 3, 'base-1.2', period=2, vertical=True)])
    rounded(con, 'aes_track', (-15, 7, -13), (17, 8.5, 3), '#2A2A31', cut=3,
            top=[R(1, 1, 24, 14, 'base-0.5'), R(2, 5, 22, 3, '#060608'), H(2, 8, 22, 'base+0.6')])
    cart = con.part('aes_cart', (1, 3, -6.2))
    cart.box((-10, 3, -7.7), (12, 20, -4.7), '#18181C', name='aes_cart_shell',
             front=[R(1, 1, 20, 2, '#101014'), H(2, 1, 8, '#E8E8EE'), H(15, 1, 4, '#D83A30'),
                    ART(1, 3, 20, 8, sky='#7A1A2A', moon='#F8D048', land='#1A0A14', title='#F8C030')],
             back=[R(2, 1, 18, 7, 'base+0.5')], top=[VENTS(1, 1, 20, 1, 'base-1.2', period=2, vertical=True)])
    power = parts.button(con, 'aes_power', (12, 8.52, 8), (14, 9.2, 9.6), '#8A8A94')
    reset = parts.button(con, 'aes_reset', (16, 7.02, 11.5), (19, 7.6, 13.5), '#3A3A44')
    lamp = parts.light(con, 'aes_lamp', (-3, 3, 0), (-2, 4, 15), '#FF3A2A')
    con.box((10, 7, 6.5), (20, 8.5, 11), '#2A2A31', name='aes_switches', top=[R(1, 1, 8, 1, '#0A0A0C')])

    stick = m.part('stick', (-10, 0, 25))
    stick.box((-23, 0, 18), (3, 5, 32), NEO_BLACK, name='stick_body',
              top=[R(1, 1, 24, 12, '#24242A'), C(6, 6.5, 4, 'base-0.6')],
              front=[T('c', 1, 'NEO GEO', '#6A6A76', tiny=True)])
    lever = stick.part('stick_lever', (-17, 5, 24.5))
    lever.box((-17.5, 5, 24), (-16.5, 9, 25), '#2A2A30', rim=False, name='stick_shaft')
    lever.box((-18.6, 8.4, 22.9), (-15.4, 11.6, 26.1), '#D8302A', rim=False, name='stick_ball',
              top=[P(0, 0, 'base+1.6'), P(1, 0, 'base+1')])
    keys = [parts.button(stick, f'stick_{k}', (x - 1.2, 5.02, z - 1.2), (x + 1.2, 5.8, z + 1.2), col, top=[P(0, 0, 'base+1.4')])
            for k, x, z, col in zip('abcd', (-9.5, -6, -2.5, 1), (27, 26.2, 25.6, 25.4), ABCD)]
    stick.box((-2.5, 5.02, 19.5), (0, 5.4, 20.5), '#4A4A52', rim=False, name='stick_start')

    c = m.clip('focused', 5.0)
    anticipate(c, con, 0.0, 0.3, 0.08)
    c.tween(cart, 'position', 0.25, 0.7, (0, 15, 0), ease='out_back')
    c.turn(cart, 0.35, 0.8, (0, 360, 0))
    c.tween(cart, 'position', 1.2, 0.3, (0, -15, 0), ease='in')
    c.squash(con, 1.5, 0.16, 0.5)
    c.tween(power, 'position', 1.85, 0.12, (0, 0, -1.2))
    c.show(lamp, [(1.95, 4.6)], lamp.out)
    # a quarter-circle forward for a player facing right: down, down and forward, forward
    c.path(lever, 2.2, 0.55, [(18, 0, 0), (16, 0, -16), (0, 0, -18)], channel='rotation')
    c.press(keys[0], 2.7, depth=0.5)
    c.hop(stick, 2.75, dur=0.4, height=1.2, squash=0.1)
    for k, t in ((1, 3.2), (2, 3.4), (3, 3.6)):
        c.press(keys[k], t, depth=0.5, dur=0.16)
    c.shake(con, 3.55, 0.5, amp=(0.5, 0, 0), cycles=5)
    c.curve(lever, 'rotation', 3.15, 0.6, lambda u: (0, 0, 20 * math.sin(2 * math.pi * 1.5 * u) * (1 - u)))
    c.press(reset, 4.25, depth=0.3)
    c.tween(power, 'position', 4.55, 0.12, (0, 0, 1.2))
    c.hop(stick, 4.1, dur=0.6, height=3, squash=0.16)
    return m


# -- the Neo Geo CD, the top-loader, and its pad -----------------------------------------------------------------
def neo_pad(parent, cx, cz):
    """The Neo Geo CD's pad lying on the table: its clicky stick, A B C D in an arc, SELECT and START. Returns its
    part, with .stick and .keys."""
    pad = parent.part('pad', (cx, 0, cz))
    pad.box((cx - 11, 0, cz - 4.5), (cx + 11, 2.6, cz + 3.5), NEO_BLACK, name='pad_body',
            top=[C(5.5, 4, 3.6, 'base-0.7'), T(10, 0, 'SNK', '#E8E8EE', tiny=True), P(5, 0, '#E8E8EE'), P(1, 4, '#E8E8EE'),
                 P(9, 4, '#E8E8EE'), P(5, 7, '#E8E8EE')])
    pad.box((cx - 10, 0, cz + 3.5), (cx - 3, 2.3, cz + 7), NEO_BLACK, name='pad_grip_l')
    pad.box((cx + 3, 0, cz + 3.5), (cx + 10, 2.3, cz + 7), NEO_BLACK, name='pad_grip_r')
    pad.stick = parts.stick(pad, 'pad_stick', cx - 5.5, 2.62, cz - 0.5, colour='#2A2A30', cap='#3A3A42', w=3, h=1.8)
    pad.keys = [parts.button(pad, f'pad_{k}', (cx + x - 1, 2.62, cz + z - 1), (cx + x + 1, 3.3, cz + z + 1), col,
                             top=[P(0, 0, 'base+1.4')])
                for k, x, z, col in zip('abcd', (5.8, 8.6, 3.4, 7.2), (1.4, 0.4, -0.4, -2.4), ABCD)]
    pad.box((cx - 0.8, 2.62, cz - 2), (cx + 0.6, 2.95, cz - 1.2), '#3A3A42', rim=False, name='pad_select')
    pad.box((cx - 0.8, 2.62, cz + 0.2), (cx + 0.6, 2.95, cz + 1), '#3A3A42', rim=False, name='pad_start')
    return pad


@card('neogeocd')
def neogeocd(mid):
    m = Model(mid, 'Neo Geo CD', TABLE, note='the Neo Geo CD, the top-loader, and its pad; its focused clip presses '
              'POWER, flips the lid up and drops a disc in, shuts it, then waits through the long load, its light '
              'blinking while the pad taps its foot, and leaps for joy when the game comes on')
    con = m.part('ngcd', (0, 0, 0))
    con.box((-19, 0, -16), (19, 8, 15), NEO_BLACK, name='ngcd_body',
            front=[R(12, 2, 14, 4, 'base-0.6'), R(16, 3, 6, 2, '#0A0A0C')],
            top=[T('c', 2, 'SNK', '#E8E8EE', tiny=True)])
    con.box((-17, 0, 15), (17, 5.5, 18), NEO_BLACK, name='ngcd_nose', top=[H(1, 0, 32, 'base+0.6')],
            front=[R(22, 2, 6, 2, '#0A0A0C')])
    for side in (-1, 1):
        for z in (-12, -6, 0, 6):
            x0, x1 = sorted((side * 19, side * 20.6))
            con.box((x0, 1, z), (x1, 7.4, z + 3.4), NEO_BLACK, name='ngcd_fin')
    lid = con.part('ngcd_lid', (0, 8, -12))
    lid.box((-12, 8.02, -12), (12, 9.4, 10), '#24242A', name='ngcd_lid_panel',
            top=[T('c', 4, 'NEOGEO', '#E8E8EE'), T('c', 10, 'CD', '#E8642A'), DOTS(10, 16, 5, 3, 'base-1', period=2),
                 H(2, 20, 20, 'base+0.5')],
            bottom=[R(0, 0, 24, 22, '#101014')])
    disc = silver_disc(con, 'ngcd_disc', 0, 8.04, -1, label=('#C83030', '#F0F0F0'))
    power = parts.button(con, 'ngcd_power', (-17, 8.02, 10), (-13, 8.7, 13.4), '#8A8A94', top=[H(1, 0, 2, 'base+1')])
    lamp = parts.light(con, 'ngcd_lamp', (-11, 0, 12), (-10, 8, 13), '#FF8A2A', face='top')
    pad = neo_pad(m, -14, 27)

    c = m.clip('focused', 5.6)
    c.press(power, 0.05, depth=0.4)
    c.swing(lid, 0.25, 1.9, (-75, 0, 0), hold=0.7)
    c.pop(disc, 0.55, 0.9, (0, 11, 0), spin=(0, 360, 0))
    c.squash(disc, 1.45, 0.3, 0.3)
    c.squash(con, 2.15, 0.08, 0.35)
    # the famous load: the light blinks on and on while the pad taps its foot and sighs
    c.show(lamp, [(2.3 + 0.45 * k, 2.5 + 0.45 * k) for k in range(5)] + [(4.55, 5.5)], lamp.out)
    for k in range(4):
        c.hop(pad, 2.35 + 0.4 * k, dur=0.3, height=1.0, squash=0.08)
    c.squash(pad, 4.0, 0.1, 0.45)
    c.hop(con, 4.55, dur=0.6, height=3.5, squash=0.12)
    for k, t in enumerate((4.65, 4.8, 4.95, 5.1)):
        c.press(pad.keys[k], t, depth=0.5, dur=0.14)
    c.wiggle(pad, 4.6, 0.8, amp=(0, 8, 0), cycles=2)
    return m


# -- the Neo Geo Pocket in carbon black, and the Neo Geo Pocket Color in Platinum Blue ---------------------------
NGP_PAL = ('#1C201C', '#485046', '#7C867A', '#AAB4A6')
FIGHTER = ['.##.', '.##.', '####', '.##.', '#..#']


@card('ngp', 'ngpc')
def neo_geo_pocket(mid):
    colour = mid == 'ngpc'
    body_c = '#4F74C4' if colour else '#25252B'
    m = Model(mid, 'Neo Geo Pocket Color' if colour else 'Neo Geo Pocket', UPRIGHT,
              note=('the Neo Geo Pocket Color in Platinum Blue' if colour else
                    'the monochrome Neo Geo Pocket in carbon black') + ', standing up, a cartridge in its back; its '
              'focused clip pops the cartridge out in a spin and back in, switches on, then sweeps the clicky stick '
              'round a quarter and fires A: the fighter on the screen throws a fireball and the Pocket jumps with it')
    body = m.part('body', (0, 0, 0))
    screen = SCREEN(15, 4, 14, 13, 'sky') if colour else SCREEN(15, 4, 14, 13, 'lcd', pal=NGP_PAL)
    face = [DOTS(0, 0, 42, 26, 'base+0.35' if not colour else 'base+0.25', period=2),
            R(13, 1, 18, 21, '#0C0C10'), screen, T(16, 18, 'NEOGEO', '#7A7A86', tiny=True), P(29, 18, '#E05A2A'),
            T('c', 23, 'SNK', 'base-0.8', tiny=True), DOTS(3, 15, 6, 5, '#0A0A0C', period=2),
            C(6.5, 8.5, 4, 'base-0.9'), C(6.5, 8.5, 3, '#141418'), P(8, 2, '#3A1408'), H(2, 2, 4, '#3A3A44'),
            C(38.5, 3.5, 1.2, '#141418')]
    if colour:
        face.append(T(19, 1, 'COLOR', '#E05A2A', tiny=True))
    body.box((-21, 1, -4), (21, 27, 4), body_c, name='ngp_core', front=face, top=[H(2, 3, 8, 'base-1')])
    for side in (-1, 1):
        x0, x1 = sorted((side * 21, side * 23.5))
        body.box((x0, 3, -4), (x1, 25, 4), body_c, name='ngp_end', front=[DOTS(0, 0, 3, 22, 'base+0.3', period=2)])
    body.box((-19, 0, -3.6), (19, 1, 3.6), body_c, name='ngp_foot')
    body.box((-19, 27, -4), (19, 28, 4), body_c, name='ngp_brow')
    stick = body.part('ngp_stick', (-14.5, 18.5, 4))
    stick.box((-15.3, 17.7, 4), (-13.7, 19.3, 5.2), '#141418', rim=False, name='ngp_stick_post')
    stick.box((-17, 16, 5.2), (-12, 21, 6.2), '#34343C', rim=False, name='ngp_stick_cap',
              front=[C(2.5, 2.5, 1.2, 'base-0.8'), P(0, 0, 'base+1.4'), P(1, 0, 'base+1')])
    a = parts.button(body, 'ngp_a', (11.6, 9.6, 4), (14.4, 12.4, 4.8), '#18181C', front=[P(0, 0, 'base+1.5')])
    b = parts.button(body, 'ngp_b', (15.8, 11.6, 4), (18.6, 14.4, 4.8), '#18181C', front=[P(0, 0, 'base+1.5')])
    lamp = parts.light(body, 'ngp_lamp', (-13, 24, 0), (-12, 25, 4), '#FF5A2A')
    cart = parts.cartridge(body, 'ngp_cart', (3, 18, -3.6), (17, 30, -1.2), '#2A2A32', label_face='back',
                           label={'art': ('#D84A2A', '#F8E060', '#2A2A5A')})
    ink = {'#': '#F0F0F0'} if colour else {'#': NGP_PAL[0]}
    fighter = parts.pixels(body, 'ngp_fighter', FIGHTER, ink, -5, 18, 4.0)
    # the fireball waits inside the body until it's thrown (shown by its holder, moved by itself)
    holder = body.part('ngp_fireball', (0, 15, 3.4))
    ball = parts.pixels(holder, 'ngp_ball', ['##', '##'], {'#': '#F8D040' if colour else NGP_PAL[1]}, -1, 16, 3.4)

    c = m.clip('focused', 4.8)
    anticipate(c, body, 0.0, 0.25, 0.05)
    c.pop(cart, 0.2, 1.0, (0, 13, 0), spin=(0, 360, 0))
    c.squash(body, 1.2, 0.1, 0.4)
    c.show(lamp, [(1.4, 4.6)], lamp.out)
    c.path(stick, 1.7, 0.6, [(0, -1.5, 0), (1.1, -1.1, 0), (1.5, 0, 0)], channel='position')
    c.press(a, 2.3, depth=0.5, axis=(0, 0, -1))
    c.hop(fighter, 2.25, dur=0.5, height=3, squash=0.0)
    # a coin pops out over the fighter's head as it jumps
    coin = parts.item(body, 'ngp_coin', 'coin', {'#': '#F8D040' if colour else NGP_PAL[0]}, -3, 15.5, 0)
    c.pop_out(coin, 2.35, 0.6, (0, 7, 6.8))
    c.show(holder, [(2.35, 3.25)], (0, 0, 0.62))
    c.tween(ball, 'position', 2.35, 0.9, (9, 0, 0), ease='linear')
    c.tween(ball, 'position', 3.3, 0.1, (-9, 0, 0), ease='linear')
    c.hop(body, 2.35, dur=0.6, height=3, squash=0.12)
    c.presses(b, (3.5, 3.75), depth=0.5, axis=(0, 0, -1))
    c.path(fighter, 3.45, 0.8, [(2, 0, 0), (4, 0, 0), (2, 0, 0)])
    c.wiggle(body, 4.0, 0.7, amp=(0, 0, 6), cycles=2)
    return m
