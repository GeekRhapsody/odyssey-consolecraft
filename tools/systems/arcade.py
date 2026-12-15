"""The arcade boards. An arcade system is a board, played in cabinets, so each card is a cabinet typical of its board,
as the Console theme chose them: NAOMI's Sega candy cabinet (NAOMI 2's and NAOMI GD-ROM's the same), Capcom's two Big
Blues, its BGS-25 and its Impress, Blast City, Versus City, the Atomiswave's, a sit-down driver and a kart racer, a
laserdisc game's, two classic uprights, a four-game cabinet, a twin-monitor one, the Vewlix and the Egret II, each with
its board's name on its marquee and a made-up game on its screen.

They all come from one builder, Cabinet: the shell's bands up from the floor (an upright's side panels, or a candy
cabinet's cheeks round its monitor, with the body between them; turned bands for its slopes), the monitor's bezel set
back between them and tipped back, the control panel standing out in front, the marquee lit, a coin door or a coin
plate; a driving cabinet adds its dash, wheel, pedals and seat. Sizes follow the Console theme's measurements (its
tools/console-models/arcade_layout.py) at 27 to 31 mm a unit, a little wider than real where a marquee needs it.
"""

import math

from craft import UPRIGHT, C, DOTS, F, FILL, H, P, R, STRIPES, T, VENTS, Model, parts
from systems import card
from systems.arcade_kit import (FLAT, RIMMED, CHECKS, Art, poly, stroke, rect, ring, outlined, flame, sc_ocean,
                                 sc_west, sc_flight, sc_fight, sc_brawl, sc_ninja, sc_dusk, sc_arena, sc_race,
                                 sc_ski, sc_bubbles, sc_court, sc_kart, sc_castle, sc_maze, sc_climb, sc_desert,
                                 sc_menu, sc_shmup, sc_platform, FIGURES, mirror, Cabinet, stick, buttons, button,
                                 layout, rings, controls, starts, doors, coin, figure, hidden, lamp, coin_in, blink,
                                 press_start, waggle, push, steer, pump)


# -- NAOMI ---------------------------------------------------------------------------------------------------------
NAOMI_KINDS = {
    'naomi': dict(title='NAOMI', ink='#1A3CA8', glow='#F4F0E2', band='#F08A1C', p1='#2EA84A', p2='#E8508C',
                  line='#2EA84A', scene=sc_ocean, figure='sub', fig='#F2D040',
                  note='a white Sega candy cabinet with NAOMI lit on its marquee, a made-up undersea game on its screen; its '
                       'focused clip flips a coin into the slot, flashes START and presses it, and plays: the sub '
                       'cruises the sea as the stick rolls and the buttons are hit, then a happy hop'),
    'naomi2': dict(title='NAOMI 2', ink='#B81E1E', glow='#F6F2E6', band='#1A3CA8', p1='#2F6AD8', p2='#E83A30',
                   line='#E8641C', scene=sc_west, figure='cowboy', fig='#3A1C0C',
                   note="the same Sega candy cabinet with NAOMI 2's marquee, a made-up western on its screen; its focused "
                        'clip flickers the marquee on, rolls the stick and fires the buttons as the cowboy hops along '
                        'the street, the cabinet jolting at each shot'),
    'naomigd': dict(title='NAOMI GD-ROM', ink='#7AD8FF', glow='#16203C', band='#FFD040', p1='#F2C230', p2='#8A4AD8',
                    line='#3A8AE8', scene=sc_flight, figure='plane', fig='#F4F4F4',
                    note="the same Sega candy cabinet with NAOMI GD-ROM's marquee, a made-up flying game on its screen; its "
                         'focused clip flips a coin in, presses START twice, and loops the plane round the sky as the '
                         'stick follows it and the cabinet banks with it'),
}


@card('naomi', 'naomi2', 'naomigd')
def naomi(mid):
    """Sega's New Astro City (the Console theme's NAOMI cabinet), 750 x 905 x 1445 mm at about 27 mm a unit, its
    marquee taller than real so the board's name reads."""
    k = NAOMI_KINDS[mid]
    m = Model(mid, k['title'], UPRIGHT, note=k['note'])
    white = '#EDEBE4'
    # a line of colour along the side, following the shell's edge round the monitor
    art = Art(white, stroke([(5.4, 30.6), (-1.4, 46.2), (-1.4, 52)], 1.4, k['line']),
              stroke([(3.6, 30.6), (-3.0, 45.8)], 0.7, k['line']), edge='#C8C6BE')
    cab = Cabinet(m, 28, 3, white, art)
    # the lower cabinet: its two doors and the kick plate
    cab.band(0, 26, 10, -17, full=True, front=[R(0, -2, 28, 2, 'base-1.4'), F(2, 3, 14, 19, 'base-0.8'),
                                               P(13, 5, '#4A4A52'), F(18, 3, 8, 7, 'base-0.8'),
                                               R(21, 5, 2, 3, '#3A3A42'), F(18, 12, 8, 10, 'base-0.8'),
                                               P(23, 14, '#4A4A52')])
    cab.band(26, 31, 6, -17, full=True, front=[FILL('#2A2A2E')])
    # the shell's cheeks round the monitor, sloping back with it, the body behind it
    cab.band(31, 47, -4, -17, full=True)
    cab.slope((31, 5.5), (47, -1.5), margin=1.5, depth=11, ext=(1, 2))
    # the marquee, lit, over the screen like a visor; its name in ink on a lit panel with a band of colour
    # NAOMI GD-ROM's marquee is taller, for its second line
    top = 60 if mid == 'naomigd' else 57
    if mid == 'naomigd':
        lettering = [T('c', 1, 'NAOMI', k['ink']), T('c', 7, 'GD-ROM', k['band'])]
    else:
        lettering = [T('c', 2, k['title'], k['ink']), H(2, 7, 24, k['band'])]
    sign = [R(1, 1, 26, top - 49, k['glow'])] + lettering
    cab.band(47, top, 0, -13, full=True, front=sign)
    cab.root.box((-13, top, -12), (13, top + 1, -1), white, rim=False, top=[RIMMED('top')], front=[RIMMED('front')],
                 flat=('back', 'bottom', 'left', 'right'), name='cap')
    off = cab.dimmer(cab.root, 'marquee_off', -14, 14, 47, top, 0, [FILL(white)] + sign)
    bezel = cab.screen((31, 5.5), (47, -1.5), (18, 14), 8, k['scene'], '#17171B',
                       above=[DOTS(1, 1, 5, 2, '#3A3A42'), DOTS(-6, 1, 5, 2, '#3A3A42')])
    # the control panel: each player's stick and six buttons, the start buttons and the coin plate
    sticks = [(-10, 13), (4, 13)]
    panel_art = Art('#C4C6CA', rect(-14, 6, 14, 7.6, '#9EA2A8'), *rings(sticks, 6, '#3A3C44'),
                    ring(-1.2, 10, 0.8, '#3A3C44'), ring(1.2, 10, 0.8, '#3A3C44'),
                    rect(11.6, 8, 13.4, 10.4, '#2E3036'), rect(12.4, 8.6, 12.6, 9.8, '#0C0C10'))
    panel = cab.panel(30, 17, 10.5, 28, '#C4C6CA', art=panel_art, front=[H(0, 1, 26, k['line'])])
    (s1, _), hit = controls(panel, 30, sticks, 6, ((k['p1'],), (k['p2'],)), (k['p1'], k['p2']))
    start = starts(panel, 30, [(-1.2, 10), (1.2, 10)], '#E8E8E0')
    money = coin(panel, 'coin', (12.5, 30, 9.2), (0, -1.6, 0))
    fig = figure(bezel, 'figure', k['figure'], k['fig'], 2, 12 if mid == 'naomigd' else 9)
    if mid == 'naomi':
        c = m.clip('focused', 5.0)
        coin_in(c, money, 0.25, start=(0, 7, 3))
        c.squash(cab.root, 1.3, 0.06, 0.4)
        t = blink(c, start.lamp, 1.55, n=3)
        c.show(start.lamp, [(t + 0.15, 3.4)], start.lamp.out)
        c.press(start, t + 0.12, depth=0.35)
        c.show(off, [(2.55, 2.62), (2.72, 2.78)], off.out)
        c.path(fig, 2.6, 1.9, [(4, 1, 0), (8, -1, 0), (10, 2, 0), (5, 0, 0)])
        waggle(c, s1, 2.7, 1.6, amp=20, cycles=2)
        for n, tt in enumerate((2.9, 3.2, 3.5, 3.8)):
            c.press(hit[n % 3], tt, depth=0.35, dur=0.16)
        c.hop(cab.root, 4.3, dur=0.6, height=1.5, squash=0.08)
    elif mid == 'naomi2':
        c = m.clip('focused', 4.8)
        c.show(off, [(0.05, 0.25), (0.33, 0.45), (0.52, 0.56)], off.out)
        waggle(c, s1, 0.9, 1.4, amp=24, cycles=1.5)
        c.path(fig, 0.9, 2.6, [(3, 0, 0), (5, 0, 0), (8, 0, 0), (10, 0, 0), (5, 0, 0)])
        for n, tt in enumerate((1.2, 1.8, 2.4, 3.0)):
            c.press(hit[n % 3], tt, depth=0.35, dur=0.15)
            c.hop(fig, tt, dur=0.4, height=3, squash=0.0)
            c.shake(cab.root, tt + 0.02, 0.25, amp=(0.25, 0, 0.2), cycles=3)
        c.wiggle(cab.root, 3.9, 0.8, amp=(0, 0, 2.5), cycles=2)
    else:
        c = m.clip('focused', 5.2)
        coin_in(c, money, 0.2, start=(0, 7, 3), flips=3)
        blink(c, start.lamp, 1.4, n=2)
        c.press(start, 1.45, depth=0.35)
        c.press(start, 1.75, depth=0.35)
        loop = [(4 + 4 * math.sin(a), 3 * math.cos(a) - 3, 0) for a in (0.6, 1.4, 2.2, 3.0, 3.8, 4.6, 5.4, 6.2)]
        c.path(fig, 2.1, 2.4, loop)
        waggle(c, s1, 2.1, 2.4, amp=18, cycles=1)
        c.curve(cab.root, 'rotation', 2.1, 2.4, lambda u: (0, 0, -3 * math.sin(2 * math.pi * u) * math.sin(math.pi * u)))
        c.press(hit[0], 3.0, depth=0.35)
        c.press(hit[1], 3.3, depth=0.35)
        c.hop(cab.root, 4.55, dur=0.55, height=1.2, squash=0.08)
    return m


# -- Capcom --------------------------------------------------------------------------------------------------------
# The Big Blues' side panels curving forward under the control panel: (y0, y1, the panels' front, the body's front).
BIG_BLUE_WAIST = ((20, 22, 4.5, 3.5), (22, 24, 7, 4.5), (24, 26.5, 9.5, 5), (26.5, 30, 11, 5))


@card('cps1', 'cps2')
def big_blue(mid):
    """Capcom's American dedicated cabinets (the Console theme's), 660 x 960 x 1830 mm at about 30 mm a unit, a little
    wider than real: the first Big Blue for CPS-1, its head jutting over the screen and its roof sloping away; the
    Q-Sound Big Blue for CPS-2, square-topped, its marquee a lightbox standing on it."""
    q = mid == 'cps2'
    black = '#141418'
    if q:
        m = Model(mid, 'Capcom Play System II', UPRIGHT, note=(
            "Capcom's Q-Sound Big Blue, CPS-2 lit in the lightbox on its square top, a made-up street brawler on its "
            'screen; its focused clip flickers the lightbox on, pushes the stick and mashes the buttons as the '
            'brawler fights his way along, the cabinet thumping at the last blow'))
        side, moulding = '#2D50A8', '#16161A'
        art = Art(side, stroke([(3, 9), (-16, 9)], 0.8, '#F6D23A'), stroke([(3, 7.6), (-16, 7.6)], 0.8, '#F6D23A'),
                  edge=moulding)
    else:
        m = Model(mid, 'Capcom Play System I', UPRIGHT, note=(
            "Capcom's first Big Blue, blue with a white moulding, CPS-1 on its marquee under the jutting head, a made-up "
            'fighter on its screen; its focused clip flips a coin into the door, flashes START, rolls the stick for a '
            'special move and sends a fireball across to knock the rival back, and the marquee flickers for the win'))
        side, moulding = '#2E5EB4', '#E8E8E4'
        art = Art(side, stroke([(3, 3), (-16, 23)], 2.4, '#F6D23A'), stroke([(3, 0.4), (-16, 20.4)], 1.2, '#E83A30'),
                  edge=moulding)
    cab = Cabinet(m, 26, 1, black, art, front=moulding, setback=0.5)
    cab.band(0, 20, 3, -16, colour=side, front=[R(0, -2, 24, 2, '#1C1D22')])
    slot = cab.door(-3, 3, 4, 19, 2.5) if q else cab.door(-4, 4, 5, 18, 2.5)
    for y0, y1, zf, bz in BIG_BLUE_WAIST:
        cab.band(y0, y1, zf, -16, body=bz, front=[FILL('#1C1D22')])
    if q:
        cab.band(30, 47, -7, -16, body=-7.5)
        cab.slope((30.2, 3.5), (47.7, -2.2), margin=0.8, depth=11.5, ext=(0.5, 1.5))
        cab.band(47, 55, -1.7, -16, colour=side, front=[R(2, 1, 8, 6, '#24449A'), DOTS(3, 2, 6, 4, '#101A40'),
                                                        R(14, 1, 8, 6, '#24449A'), DOTS(15, 2, 6, 4, '#101A40')])
        face = [R(1, 1, 19, 6, '#141C52'), R(1, 3, 19, 3, '#20307A'), T('c', 2, 'CPS-2', '#FFFFFF'),
                H(1, 1, 19, '#5AC8FF')]
        off = cab.sign('marquee', (-10.5, 55, -8), (10.5, 63, -3), black, face).off
        bezel = cab.screen((30.2, 3.5), (47.7, -2.2), (16, 12), 9, sc_brawl, '#0E0E11')
        hero = figure(bezel, 'brawler', 'brawler', '#F2C040', 1, 10)
        thug = figure(bezel, 'thug', mirror(FIGURES['brawler']), '#9A4AD8', 10, 10)
    else:
        cab.band(30, 46, -6, -16, body=-6.5)
        cab.slope((30.2, 3.7), (46.5, -4.4), margin=0.8, depth=10.5, ext=(0.5, 1))
        mq = [R(0, 0, 24, 7, '#1A2E8C'), R(1, 2, 22, 3, '#2A48B8'), T('c', 1, 'CPS-1', '#F6D23A'),
              F(0, 0, 24, 7, '#C0241C')]
        cab.band(47, 61, 0.3, -5, front=mq + [R(0, 7, 24, 7, black), DOTS(2, 9, 6, 3, '#3A3A46'),
                                              DOTS(16, 9, 6, 3, '#3A3A46')])
        cab.band(46, 51, -5, -10, body=-5)
        cab.band(54, 61, -5, -21, colour=side, rot=-46.8, origin=(61, -5), proud=0.04)
        off = cab.dimmer(cab.root, 'marquee_off', -12, 12, 54, 61, -0.2, mq)
        bezel = cab.screen((30.2, 3.7), (46.5, -4.4), (16, 12), 9, sc_fight, '#121318',
                           below=[H(1, 0, 14, '#F2D23A'), H(1, 1, 14, '#E83A30')])
        hero = figure(bezel, 'fighter', 'fighter', '#F4F4F0', 2, 10)
        rival = figure(bezel, 'rival', mirror(FIGURES['fighter']), '#E8403A', 9, 10)
        fire = hidden(bezel, 'fireball', 'spark', '#6AD8FF', 7, 7)
    sticks = [(-9, 12), (5, 12)]
    over = Art('#3A3B40' if q else '#9EA0A6', rect(-15, 4, 15, 5.6, '#2A2B30'), *rings(sticks, 6, '#1C1C22'),
               ring(-1.3, 8.6, 0.8, '#1C1C22'), ring(1.3, 8.6, 0.8, '#1C1C22'))
    strip = [R(0, 0, 24, 5, side), T('c', 0, 'CAPCOM', '#F6D23A')] if q else [H(0, 1, 24, '#F6D23A')]
    panel = cab.panel(30, 16, 11.5, 30, black, art=over, h=5 if q else 3, tilt=6, ends=3, front=strip)
    cols = ('#F2F2EE',) if q else ('#F2D23A', '#E83A30', '#3A78E8')
    (s1, _), hit = controls(panel, 30, sticks, 6, cols, ('#16161A',) * 2 if q else ('#E83A30',) * 2)
    start = starts(panel, 30, [(-1.3, 8.6), (1.3, 8.6)])
    if q:
        c = m.clip('focused', 4.8)
        c.show(off, [(0.05, 0.3), (0.38, 0.5), (0.58, 0.62)], off.out)
        push(c, s1, 0.8, 1.8, (0, 0, -18))
        c.path(hero, 0.8, 2.2, [(2, 0, 0), (4, 0, 0), (5, 0, 0), (3, 0, 0)])
        for n, t in enumerate((1.2, 1.45, 1.7, 1.95, 2.2)):
            c.press(hit[n % 3], t, depth=0.35, dur=0.14)
            c.shake(thug, t + 0.05, 0.2, amp=(0.5, 0, 0), cycles=2)
        c.hop(hero, 2.5, dur=0.5, height=2, squash=0.0)
        c.press(hit[2], 2.6, depth=0.4)
        c.path(thug, 2.75, 0.8, [(1, 2, 0), (1, 0, 0)])
        c.squash(cab.root, 2.8, 0.08, 0.4)
        blink(c, start.lamp, 3.4, n=2)
        c.wiggle(cab.root, 3.9, 0.7, amp=(0, 0, 3), cycles=2)
        return m
    money = coin(cab.root, 'coin', slot, (0, 0, -2.5))
    c = m.clip('focused', 5.2)
    coin_in(c, money, 0.15, start=(0, 6, 6))
    c.squash(cab.root, 1.2, 0.05, 0.35)
    t = press_start(c, start, 1.45, n=3)
    c.show(start.lamp, [(t + 0.05, 4.9)], start.lamp.out)
    # a special move: the stick rolled from down to forward, a punch, and the fireball across the screen
    c.curve(s1, 'rotation', 2.35, 0.5, lambda u: (22 * math.cos(math.pi / 2 * u) * math.sin(math.pi * u), 0,
                                                 -22 * math.sin(math.pi / 2 * u) * math.sin(math.pi * u)))
    c.hop(hero, 2.45, dur=0.45, height=1.5, squash=0.0)
    c.press(hit[0], 2.85, depth=0.35)
    c.show(fire, [(2.9, 3.5)], fire.out)
    c.path(fire.fig, 2.9, 0.9, [(3, 0, 0), (6, 0, 0)])
    c.path(rival, 3.45, 0.6, [(2, 1, 0), (1, 0, 0)])
    c.shake(cab.root, 3.45, 0.3, amp=(0.3, 0, 0.2), cycles=3)
    c.press(hit[1], 3.8, depth=0.35)
    c.hop(hero, 3.8, dur=0.45, height=1.5, squash=0.0)
    c.show(off, [(4.2, 4.28), (4.36, 4.42)], off.out)
    c.wiggle(cab.root, 4.4, 0.7, amp=(0, 0, 3), cycles=2)
    return m


@card('cps')
def cps(mid):
    """Capcom's Japanese BGS-25 (the Q-GrandAm 25), 760 x 800 x 1680 mm at about 27 mm a unit: white over a blue
    base, its two Q-Sound speakers on top with the POP sign between them, a blue band rising across each side with
    CAPCOM along the screen's slope."""
    m = Model(mid, 'Capcom Play System', UPRIGHT, note=(
        "Capcom's BGS-25, white over a blue base with CAPCOM up its side, CPS lit on the POP sign between its two Q-Sound "
        'speakers, a made-up ninja game on its screen; its focused clip pumps the speakers to the beat and wobbles the '
        'sign, presses START, and leaps the ninja from roof to roof and back'))
    white, blue = '#EEEEE8', '#1F4FB0'
    art = Art(white, poly([(-5.7, 0), (-15, 0), (-15, 19.3)], blue),
              poly([(8, 11.1), (2.8, 0), (-4.3, 0), (-15, 22.6), (-15, 37), (8, 25.9)], blue),
              *outlined('CAPCOM', 2.6, 31, '#F6D23A', blue, up=True, lean=0.36), edge='#C8C8C0')
    cab = Cabinet(m, 28, 3, white, art)
    cab.band(0, 26, 8, -15, full=True, colour=blue, front=doors(28, '#14388A', '#C8C8D0', '#14306E'))
    cab.band(26, 31.5, 5, -15, full=True, colour=blue, front=[FILL('#14306E')])
    cab.band(31.5, 48, -4, -15, full=True)
    cab.band(48, 54, -2, -13, full=True)
    cab.slope((31.5, 5.7), (50.7, -1.3), margin=1.5, depth=11.5, ext=(1, 1.5))
    bezel = cab.screen((31.5, 5.7), (50.7, -1.3), (18, 14), 10, sc_ninja, '#121216')
    q = [C(3, 3.5, 2.6, '#F4F4F4'), T('c', 1, 'Q', '#141418')]
    pods = [cab.pod(f'speaker{n}', (x0, 54, -10), (x0 + 6, 61, -3), '#18181B', front=q) for n, x0 in
            enumerate((-13, 7))]
    pop = cab.sign('pop', (-6, 54, -6.5), (6, 61, -5.7), '#F4F4F0',
                   [R(1, 1, 10, 5, '#E8302A'), T('c', 1, 'CPS', '#FFFFFF')])
    sticks = [(-10, 11), (3.3, 11)]
    over = Art(white, rect(-14, 4.5, 14, 6.5, blue), *[rect(x - 2.4, 8.6, x + 7.6, 13, '#A9C8F0') for x, _ in sticks],
               *rings(sticks, 6, '#5A6A8A'), ring(-1.1, 7.2, 0.8, '#5A6A8A'), ring(1.1, 7.2, 0.8, '#5A6A8A'),
               rect(11, 5.4, 12.8, 7.2, '#2E3036'), rect(11.8, 5.8, 12, 6.8, '#0C0C10'))
    panel = cab.panel(30, 15, 10, 28, white, art=over, h=5, tilt=6, ends=1,
                      front=[R(0, 0, 26, 5, '#E8DFC0'), T('c', 0, 'CAPCOM', '#C8A020')])
    (s1, _), hit = controls(panel, 30, sticks, 6, ('#E83A30', '#F6D23A', '#3A78E8'), ('#3A78E8', '#E83A30'))
    start = starts(panel, 30, [(-1.1, 7.2), (1.1, 7.2)])
    ninja = figure(bezel, 'ninja', 'ninja', '#1A1A3A', 1, 10)
    c = m.clip('focused', 5.0)
    for pod in pods:
        pump(c, pod, (0.15, 0.55, 0.95, 1.35))
    c.wiggle(pop, 0.3, 1.5, amp=(0, 0, 7), cycles=2)
    press_start(c, start, 1.55, n=2)
    # the ninja crouches, leaps to the far roof (a step up), and later leaps back
    c.hop(ninja, 2.3, dur=0.85, height=4, squash=0.12)
    c.tween(ninja, 'position', 2.45, 0.43, (9, 1, 0))
    c.press(hit[0], 2.4, depth=0.35)
    push(c, s1, 2.35, 0.6, (0, 0, -18))
    c.hop(ninja, 3.4, dur=0.85, height=4, squash=0.12)
    c.tween(ninja, 'position', 3.55, 0.43, (-9, -1, 0))
    c.press(hit[1], 3.5, depth=0.35)
    push(c, s1, 3.45, 0.6, (0, 0, 18))
    c.hop(cab.root, 4.35, dur=0.55, height=1.2, squash=0.08)
    return m


@card('cps3')
def cps3(mid):
    """Capcom's Impress, 740 x 880 x 1720 mm at about 27 mm a unit: white and rounded, two speaker boxes on its top and
    the POP sign between them, the control panel blue edged with pink."""
    m = Model(mid, 'Capcom Play System III', UPRIGHT, note=(
        "Capcom's Impress, white with pink and violet lines down its sides, CPS3 lit on the POP sign between its "
        'speakers, a made-up rooftop fighter on its screen; its focused clip flips a coin into the slot, presses '
        'START, spins the POP sign in a hop, and has the fighters trade blows as the speakers pump'))
    white, pink, purple, blue = '#F0EEF0', '#E85A9A', '#7A4CC0', '#2F5CC8'
    art = Art(white, stroke([(6.6, 28), (-16.2, 51.5)], 1.8, purple), stroke([(6.6, 26.2), (-16.2, 49.7)], 0.9, pink),
              edge='#CCCAD0')
    cab = Cabinet(m, 28, 3, white, art)
    cab.band(0, 26, 10, -16, full=True, front=doors(28))
    cab.band(26, 31, 6.6, -16, full=True, front=[FILL('#2A2A30')])
    cab.band(31, 49.5, -4, -16, full=True)
    cab.band(49.5, 54, -1.6, -15, full=True)
    cab.slope((31.1, 6.6), (49.8, -0.7), margin=1.5, depth=12, ext=(1, 1.5))
    bezel = cab.screen((31.1, 6.6), (49.8, -0.7), (20, 15), 9.7, sc_dusk, '#121216')
    grille = [DOTS(1, 1, 4, 5, '#3A3A44')]
    pods = [cab.pod(f'speaker{n}', (x0, 54, -10), (x0 + 5, 61, -2.5), '#141416', front=grille) for n, x0 in
            enumerate((-14, 9))]
    pop = cab.sign('pop', (-8.5, 54, -6.4), (8.5, 63.5, -5.6), '#F4F4F2',
                   [R(1, 1, 15, 8, pink), T('c', 3, 'CPS3', '#FFFFFF')])
    sticks = [(-9.7, 11.6), (3.6, 11.6)]
    over = Art(white, rect(-14, 7.6, 14, 14.6, pink), rect(-14, 8.2, 14, 14, blue), *rings(sticks, 6, '#1A2A6A'),
               ring(-1, 8.2, 0.8, '#1A2A6A'), ring(1, 8.2, 0.8, '#1A2A6A'),
               rect(10.8, 5.8, 12.6, 7.4, '#2E3036'), rect(11.6, 6.1, 11.8, 7.1, '#0C0C10'))
    panel = cab.panel(30, 16, 10.2, 28, white, art=over, h=6, tilt=5, ends=2,
                      front=[R(0, 0, 24, 6, pink), T('c', 1, 'CAPCOM', '#FFFFFF')])
    (s1, _), hit = controls(panel, 30, sticks, 6, (pink, '#F4F4F4', pink), (pink, '#3A6AD8'))
    start = starts(panel, 30, [(-1, 8.2), (1, 8.2)])
    money = coin(panel, 'coin', (11.7, 30, 6.6), (0, -2.5, 0))
    hero = figure(bezel, 'fighter', 'fighter', '#F070B0', 3, 10)
    rival = figure(bezel, 'rival', mirror(FIGURES['fighter']), '#5AA0F8', 12, 10)
    c = m.clip('focused', 5.2)
    coin_in(c, money, 0.2, start=(0, 7, 3))
    press_start(c, start, 1.35, n=2)
    # a squash any wider would push the sign into the speakers either side
    c.hop(pop, 2.1, dur=0.9, height=3, squash=0.12, spin=(0, 360, 0))
    c.path(hero, 3.0, 0.7, [(3, 0, 0)])
    c.press(hit[0], 3.25, depth=0.35)
    c.path(rival, 3.3, 0.6, [(2, 1, 0)])
    c.hop(rival, 3.75, dur=0.5, height=2, squash=0.0)
    c.path(rival, 3.8, 0.6, [(-3, 0, 0)])
    c.press(hit[1], 3.85, depth=0.35)
    c.shake(hero, 4.05, 0.3, amp=(0.6, 0, 0), cycles=2)
    waggle(c, s1, 3.0, 1.3, amp=16, cycles=1.5)
    for pod in pods:
        pump(c, pod, (4.3, 4.6))
    return m


# -- Sega's and Sammy's --------------------------------------------------------------------------------------------
@card('model3')
def model3(mid):
    """Sega's Blast City (the Console theme's for Model 3), 730 x 870 x 1650 mm at about 27 mm a unit: white, its back
    leaning in to a narrow top, the marquee under a hood jutting over the screen, a swoosh along each side."""
    m = Model(mid, 'Model 3', UPRIGHT, note=(
        "Sega's Blast City, white with a sunset swoosh down its side, MODEL 3 lit under its hood, a made-up snowboarding "
        'game on its screen; its focused clip flips a coin into the door, presses START, and zig-zags the boarder down '
        'the slope as the stick sways, the marquee flickering at the big jump'))
    white = '#F2F2EE'
    sw = [(3.8, 20.7), (-3.3, 43), (-12.1, 53)]
    art = Art(white, stroke(sw, 5.6, '#3A1A6A'), stroke([(z + 1, y - 1.4) for z, y in sw], 3.2, '#E8406A'),
              stroke([(z + 1.8, y - 2.4) for z, y in sw], 1.2, '#F8A030'),
              stroke([(-1.4, 19.3), (-6.6, 34.4), (-13.6, 43)], 1.6, '#6A5AE8'), edge='#CDCDC6')
    cab = Cabinet(m, 28, 3, white, art)
    cab.band(0, 26, 8, -16, full=True, front=[R(0, -2, 28, 2, 'base-1.4'), F(2, 3, 12, 19, 'base-0.8'),
                                              P(12, 5, '#5A5A62')])
    slot = cab.door(6, 11, 9, 21, 8, colour='#DADAD4', entries=1)
    cab.band(26, 30.7, 4.9, -16, full=True, front=[FILL('#2A2A30')])
    cab.band(30.7, 42, -4, -16, full=True)
    cab.band(42, 46, -4, -13, full=True)
    cab.band(46, 52, -4, -10.5, full=True)
    cab.band(42, 63.5, -12, -16, full=True, rot=27.2, origin=(42, -16))
    mq = [R(1, 1, 26, 7, '#2A0C2E'), H(1, 3, 26, '#6A1A3A'), H(1, 5, 26, '#8A2A30'), T('c', 2, 'MODEL 3', '#FFFFFF'),
          F(0, 0, 28, 9, '#C02060')]
    cab.band(52, 61, -1, -7, full=True, front=mq)
    off = cab.dimmer(cab.root, 'marquee_off', -14, 14, 52, 61, -1, mq)
    cab.slope((30.7, 4.9), (51.7, -2.5), margin=1.5, depth=10.5, ext=(1, 2))
    bezel = cab.screen((30.7, 4.9), (51.7, -2.5), (20, 15), 11, sc_ski, '#121216',
                       above=[DOTS(1, 1, 6, 2, '#3A3A44'), DOTS(-7, 1, 6, 2, '#3A3A44')])
    sticks = [(-9.3, 11.4), (4.1, 11.4)]
    over = Art('#2A1450', rect(-14, 4, 14, 6, '#3A1A6A'), rect(-14, 6, 14, 7.6, '#E8406A'),
               rect(-14, 7.6, 14, 8.8, '#F8A030'), *rings(sticks, 3, '#160A30'), ring(-1, 8.2, 0.8, '#160A30'),
               ring(1, 8.2, 0.8, '#160A30'))
    panel = cab.panel(29.5, 16, 11.5, 28, '#ECECE6', art=over, h=4, tilt=5, ends=1, front=[H(0, 1, 26, '#E8406A')])
    (s1, _), hit = controls(panel, 29.5, sticks, 3, ('#3A9AE8',), ('#E83A30', '#3A9AE8'))
    start = starts(panel, 29.5, [(-1, 8.2), (1, 8.2)])
    money = coin(cab.root, 'coin', slot, (0, 0, -2.5))
    boarder = figure(bezel, 'boarder', 'boarder', '#E8402A', 8, 11)
    c = m.clip('focused', 5.0)
    coin_in(c, money, 0.15, start=(0, 6, 6))
    c.squash(cab.root, 1.2, 0.05, 0.35)
    press_start(c, start, 1.4, n=3)
    c.path(boarder, 2.4, 2.0, [(-4, -1, 0), (3, -2, 0), (-3, -4, 0), (2, -2, 0)])
    c.curve(s1, 'rotation', 2.4, 2.0, lambda u: (0, 0, 20 * math.sin(2 * math.pi * 2 * u) * math.sin(math.pi * u)))
    c.hop(boarder, 3.25, dur=0.5, height=2, squash=0.0, spin=(0, 0, 360))
    c.show(off, [(3.3, 3.37), (3.45, 3.5)], off.out)
    c.press(hit[0], 3.25, depth=0.35)
    c.hop(cab.root, 4.4, dur=0.55, height=1.2, squash=0.08)
    return m


@card('stv')
def stv(mid):
    """Sega's Versus City (the Console theme's for ST-V), 870 x 1500 x 1530 mm at about 28 mm a unit: two candy
    cabinets back to back under one roof, a player at each end, the roof orange-red with WINNER on each slope."""
    m = Model(mid, 'Titan Video Game System', UPRIGHT, note=(
        "Sega's Versus City, two white cabinets back to back under an orange roof with WINNER on it, ST-V on its "
        'bulletin board, a made-up bubble puzzle on its screen; its focused clip aims the stick, fires a bubble up into '
        'the rows to pop them, lights WINNER on the roof and wobbles for joy, then fires another'))
    white, roof = '#E8E6E2', '#E8642A'
    hot = ('#3A1A8A', '#B03ADA', '#F06A9A', '#F8D040')
    art = Art(white, *flame((10.7, 0), (5, 44.6), 7, hot), *flame((-10.7, 0), (-5, 44.6), 7, hot), edge='#C8C6C0')
    cab = Cabinet(m, 31, 3, white, art)
    lower = cab.band(0, 26.4, 19.7, -19.7, full=True, front=doors(31))
    lower.flat.discard('back')
    lower.faces['back'] = doors(31) + [RIMMED('back')]
    cab.band(26.4, 28.6, 16.1, -16.1, full=True)
    cab.band(28.6, 44.8, 8, -8, full=True)
    cab.slope((28.6, 16.1), (44.8, 8.2), margin=1.5, depth=9.5, ext=(0.5, 1))
    cab.slope((28.6, -16.1), (44.8, -8.2), margin=1.5, depth=9.5, ext=(0.5, 1), back=True, proud=0.04)
    # the bulletin board over each screen, ST-V on it, under the roof
    board = [R(1, 0, 29, 7, '#2A1450'), H(1, 1, 29, '#5A2A8A'), T('c', 1, 'ST-V', '#FFE040')]
    top = cab.band(44.8, 52, 7.5, -7.5, full=True, front=board)
    top.flat.discard('back')
    top.faces['back'] = board + [RIMMED('back')]
    cab.band(52, 53.1, 5.5, -5.5, full=True, colour=roof)
    cab.band(53.1, 55.6, 3, -3, full=True, colour=roof)
    sign = [R(0, 0, 31, 10, roof), R(4, 2, 23, 6, '#8A2A10'), T('c', 2, 'WINNER', '#E89A6A')]
    for zf, zb, rot, oz, proud in ((7.5, -2.3, 39.6, 7.5, 0.06), (2.3, -7.5, -39.6, -7.5, 0.08)):
        slab = cab.band(50, 52, zf, zb, full=True, colour=roof, rot=rot, origin=(52, oz), proud=proud)
        slab.faces['top'] = sign + [RIMMED('top')] if rot > 0 else [RIMMED('top')]
    winner = cab.root.part('winner_roof', (0, 52, 7.5), rot=(39.6, 0, 0))
    winner_lamp = lamp(winner, 'winner', (-15.5, 51.7, -2.3), (15.5, 52, 7.5),
                       [R(0, 0, 31, 10, '#F8C040'), R(4, 2, 23, 6, '#E83A10'), T('c', 2, 'WINNER', '#FFFFFF')])
    bezel = cab.screen((28.6, 16.1), (44.8, 8.2), (20, 15), 9, sc_bubbles, '#121216')
    cab.screen((28.6, -16.1), (44.8, -8.2), (20, 15), 9, sc_bubbles, '#121216', name='bezel_back', turn=180)
    def overlay(zf):
        # each player's panel the same, from its own front edge at zf (the other player's built facing +z, then turned)
        return Art('#4A1C78', rect(-15.5, zf - 10.8, 15.5, zf - 9.4, '#E82A6A'),
                   rect(-15.5, zf - 9.4, 15.5, zf - 8.4, '#F8C030'), *rings([(-3.2, zf - 4.5)], 6, '#2A0C48'),
                   ring(8.6, zf - 5.7, 0.8, '#2A0C48'), rect(-13.2, zf - 8, -11.4, zf - 6.2, '#2E3036'))
    panel = cab.panel(27.6, 26.8, 11.1, 31, white, art=overlay(26.8), h=4, tilt=5, ends=1)
    back_panel = cab.panel(27.6, -26.8, 11.1, 31, white, art=overlay(-26.8), h=4, tilt=5, ends=1, turn=180,
                           name='panel_back')
    (s1,), hit = controls(panel, 27.6, [(-3.2, 22.3)], 6, ('#40C060', '#E84A8A', '#3A9AE8'), ('#30B050',))
    start = starts(panel, 27.6, [(8.6, 21.1)])
    stick(back_panel, 'stick_back', -3.2, 27.6, -31.3, '#30B050')
    buttons(back_panel, 'bb', layout(-3.2, -31.3, 6), 27.6, '#E84A8A')
    buttons(back_panel, 'bs', [(8.6, -32.5)], 27.6, '#F4F4F0', s=1.2)
    _, y0, _, _, z = bezel.glass
    shot = bezel.part('shot_hold', (0, y0 + 6, z))
    bubble = parts.pixels(shot, 'bubble', FIGURES['bubble'], {'#': '#F6D23A'}, -1.5, y0 + 6, z + 0.05)
    c = m.clip('focused', 5.0)
    for t0 in (0.15, 3.0):
        c.wiggle(s1, t0, 0.5, amp=(0, 0, 18), cycles=1.5)
        c.press(hit[0], t0 + 0.55, depth=0.35)
        c.path(bubble, t0 + 0.6, 1.2, [(1, 7, 0), (1, 7, 0)])
        c.curve(bubble, 'scale', t0 + 0.9, 0.12, lambda u: (0.8 * u,) * 3)
        c.hide(shot, [(t0 + 1.02, t0 + 1.8)])
    blink(c, winner_lamp, 1.3, n=4, on=0.2, off=0.12)
    c.wiggle(cab.root, 1.5, 1.0, amp=(0, 0, 3), cycles=2.5)
    c.press(start, 2.6, depth=0.35)
    c.hop(cab.root, 4.3, dur=0.6, height=1.2, squash=0.08)
    return m


@card('atomiswave')
def atomiswave(mid):
    """Sammy's Atomiswave cabinet (the Console theme's), 760 x 940 x 1710 mm at about 27 mm a unit: white, its hood
    bulging out over the screen to the lit marquee, a band down each side green above and black below, flames at its
    foot."""
    m = Model(mid, 'Atomiswave', UPRIGHT, note=(
        "Sammy's Atomiswave cabinet, white with a green and black band and flames down its side, ATOMISWAVE lit on the "
        'marquee in its bulging hood, a made-up basketball game on its screen; its focused clip bounces the ball and '
        'shoots it through the hoop, the marquee flickering for the score, then presses START and rolls the stick'))
    white, green, black = '#F2F2F0', '#1A9A2A', '#101010'
    band = [(-11, 64), (-3.7, 50), (-3.7, -1)]
    art = Art(white, stroke(band, 5.6, green), rect(-6.5, -1, -0.9, 34, black),
              stroke([(-8.2, 64), (-0.9, 50), (-0.9, 34)], 0.9, '#B8E030'),
              *flame((-3.7, 0), (-3.7, 12), 5.4, ('#E8401A', '#F08A1A', '#F8D040')),
              *outlined('ATOMISWAVE', -1.2, 11, '#FFFFFF', black, up=True), edge='#CFCFCB')
    cab = Cabinet(m, 28, 3, white, art)
    cab.band(0, 26, 9, -18, full=True, front=doors(28))
    cab.band(26, 30.4, 5.9, -18, full=True, front=[FILL('#2A2A30')])
    cab.band(30.4, 49, -4, -18, full=True)
    cab.slope((30.4, 5.9), (49.3, -0.4), margin=1.5, depth=11.5, ext=(1, 2))
    cab.band(49, 51, 1, -18, full=True)
    mq = [R(0, 0, 28, 12, '#0E3A12'), R(0, 3, 28, 2, '#1E6A22'), R(0, 9, 28, 2, '#1E6A22'),
          T('c', 1, 'ATOMIS', '#FFFFFF'), T('c', 7, 'WAVE', '#C8F850')]
    cab.band(51, 63, 2.2, -18, full=True, front=mq, rim=False)
    cab.band(63, 64, 0.3, -15, full=True)
    off = cab.dimmer(cab.root, 'marquee_off', -14, 14, 51, 63, 2.2, mq)
    bezel = cab.screen((30.4, 5.9), (49.3, -0.4), (20, 15), 9.7, sc_court, '#121216')
    sticks = [(-9.3, 12.6), (3.7, 12.6)]
    over = Art(white, rect(-14.5, 5.3, 14.5, 7.2, green), rect(-14.5, 7.2, 14.5, 8.2, '#B8E030'),
               rect(-14.5, 8.2, 14.5, 9, '#F0A020'), *rings(sticks, 6, '#2A3A2A'), ring(-1.5, 9.6, 0.8, '#2A3A2A'),
               ring(1.5, 9.6, 0.8, '#2A3A2A'))
    panel = cab.panel(29.5, 17, 11.7, 29, white, art=over, h=4, tilt=5, ends=2, front=[H(0, 1, 25, green)])
    (s1, _), hit = controls(panel, 29.5, sticks, 6, (green, '#2A2A2E', green), (green, '#E8402A'))
    start = starts(panel, 29.5, [(-1.5, 9.6), (1.5, 9.6)])
    ball = figure(bezel, 'ball', 'ball', '#F07A1A', 3, 6)
    c = m.clip('focused', 5.0)
    c.hop(ball, 0.2, dur=0.45, height=3, squash=0.25)
    c.hop(ball, 0.65, dur=0.45, height=3, squash=0.25)
    c.press(hit[0], 1.1, depth=0.35)
    c.path(ball, 1.15, 1.3, [(4, 6, 0), (8, 8, 0), (10, 5, 0), (10, 2, 0)])
    c.show(off, [(1.9, 1.97), (2.05, 2.12), (2.2, 2.25)], off.out)
    press_start(c, start, 2.6, n=2)
    waggle(c, s1, 3.3, 1.0, amp=20, cycles=2)
    c.hop(cab.root, 4.35, dur=0.55, height=1.2, squash=0.08)
    return m


# -- sit-down drivers ----------------------------------------------------------------------------------------------
@card('model2')
def model2(mid):
    """A sit-down driving cabinet of the mid-1990s (the Console theme's for Model 2), 840 x 1660 x 1720 mm at about
    30 mm a unit, turned further than the pose so the seat shows beside the wheel: the monitor's housing, its canopy
    carrying the marquee, the dash with the wheel and the shifter, the pedals, the seat on its base."""
    m = Model(mid, 'Model 2', UPRIGHT, note=(
        'a sit-down driving cabinet, black with orange sides, MODEL 2 lit on its canopy, a made-up racing game on its '
        'screen; its focused clip presses START, floors the pedal and swings the wheel as the car weaves down the road, '
        'bounces the seat over the kerbs, throws the shifter and flickers the canopy for the lap'))
    black, orange = '#141416', '#F0601A'
    art = Art(black, poly([(-8, 25.3), (-8, 50), (-26.7, 50), (-26.7, 39.3), (-16.7, 28.7)], orange),
              stroke([(-8, 24.3), (-16.7, 27.7), (-26.7, 38.3)], 0.8, '#F2F2EE'), edge='#2A2A30')
    cab = Cabinet(m, 28, 2, black, art, yaw=-30)
    cab.band(0, 23, -8, -26.7, full=True, front=[R(0, -2, 28, 2, '#0C0C0E'), VENTS(4, 4, 20, 12, 'base+0.6', period=2)])
    cab.band(23, 28.7, -8, -26.7, full=True)
    cab.band(28.7, 48, -14, -26.7, full=True)
    cab.slope((28.7, -9.3), (48, -13), margin=1, depth=6.5, ext=(1, 1.5))
    cab.band(48, 50, -11, -26.7, full=True)
    bezel = cab.screen((28.7, -9.3), (48, -13), (18, 14), 10, sc_race, '#0C0C0E')
    canopy = cab.sign('canopy', (-14.3, 50, -28), (14.3, 57.3, -3.3), black,
                      [R(1, 1, 27, 5, '#2A1848'), H(1, 3, 27, '#5A2A5A'), T('c', 1, 'MODEL 2', '#FFE040'),
                       H(1, 6, 27, '#FF5A9A')])
    cab.root.box((-13.35, 0, -8), (13.35, 5, 27.3), '#18181C', name='base', top=[F(0, 0, 27, 35, 'base+1')],
                 front=[H(0, 2, 27, orange)])
    dash = cab.panel(25.7, 0.7, 8.7, 23.3, '#1E1E22', h=3, tilt=6.6, ends=2, name='dash',
                     art=Art('#1E1E22', rect(-11.7, -8, 11.7, -6.6, '#2A2A30')))
    start = button(dash, 'start', -9, 25.7, -3.3, '#E83A30', s=1.6, lit='#FF8A6A')
    buttons(dash, 'view', [(-6.8, -3.3), (-5, -3.3), (-3.2, -3.3)], 25.7, '#3A78E8')
    shifter = dash.part('shifter', (9, 25.7, -3))
    shifter.box((8.7, 25.7, -3.3), (9.3, 30.5, -2.7), '#8A8A90', rim=False, flat=FLAT, name='shifter_rod')
    shifter.box((8.2, 30.2, -3.8), (9.8, 31.8, -2.2), '#141416', rim=False, name='shifter_knob',
                top=[P(0, 0, '#E83A30')])
    wheel = cab.wheel((0, 27.7, 2.3), 32, 5.7)
    pedal = cab.root.part('pedal', (2.5, 5, 5.5))
    pedal.box((1.5, 5, 4.5), (3.5, 7.5, 5.5), '#5A5A62', rim=False, flat=FLAT, name='pedal_plate')
    cab.root.box((-3.5, 5, 4.5), (-1.5, 7, 5.5), '#5A5A62', rim=False, flat=FLAT, name='brake')
    seat = cab.seat(7.7, 21.3, 5, 17.7, 37.3, 18.7, '#E8501A', tilt=12,
                    back=[R(0, 2, 19, 2, '#141416'), C(9.5, 10, 3.4, '#F2F2EE'), T('c', 8, '1', '#141416')])
    car = figure(bezel, 'car', 'car', '#E8302A', 6.5, 4)
    c = m.clip('focused', 5.4)
    press_start(c, start, 0.1, n=2, depth=0.4)
    c.tween(pedal, 'rotation', 0.75, 0.15, (-28, 0, 0))
    c.tween(pedal, 'rotation', 3.3, 0.2, (28, 0, 0))
    c.curve(wheel, 'rotation', 0.9, 2.4,
            lambda u: (0, 0, 60 * math.sin(3 * math.pi * u) * math.sin(math.pi * u) ** 0.5))
    c.curve(car, 'position', 0.9, 2.4,
            lambda u: (-5 * math.sin(3 * math.pi * u) * math.sin(math.pi * u) ** 0.5, 0, 0))
    c.hop(seat, 1.5, dur=0.35, height=0.8, squash=0.1)
    c.hop(seat, 2.6, dur=0.35, height=0.8, squash=0.1)
    c.swing(shifter, 3.4, 0.7, (-35, 0, 0), hold=0.15)
    c.show(canopy.off, [(3.9, 3.97), (4.05, 4.1), (4.18, 4.24)], canopy.off.out)
    c.hop(car, 3.9, dur=0.4, height=2, squash=0.0)
    c.hop(seat, 4.5, dur=0.6, height=1.5, squash=0.15)
    return m


@card('triforce')
def triforce(mid):
    """A sit-down kart racer of the 2000s (the Console theme's for Triforce), 780 x 1600 x 1960 mm at about 31 mm a
    unit, turned further than the pose so its seat shows: a tall housing with speaker rings beside the screen, its sign
    standing on top, a bucket seat with high bolsters on a chequered base."""
    m = Model(mid, 'Namco-Sega-Nintendo Triforce', UPRIGHT, note=(
        'a sit-down kart racer, blue with a red swoosh, TRIFORCE lit on the sign on its top, a made-up kart race on its '
        'screen; its focused clip presses the item button, jiggles the wheel as the kart drifts and jumps, bounces the '
        'bucket seat with each jump, and wobbles the sign'))
    blue, red = '#1A3A9A', '#D8201E'
    art = Art(blue, stroke([(-8, 23), (-15, 33), (-27.4, 47)], 5.8, red),
              stroke([(-8, 19.4), (-15, 29.4), (-27.4, 43.4)], 1.2, '#F06040'), edge='#14286E')
    cab = Cabinet(m, 25, 1.5, blue, art, yaw=-30)
    cab.band(0, 22, -8, -27.4, full=True, front=[R(0, -2, 25, 2, '#0E1E5A'), VENTS(4, 4, 17, 10, 'base-1', period=2)])
    cab.band(22, 27.7, -8, -27.4, full=True)
    cab.band(27.7, 47, -14, -27.4, full=True)
    cab.slope((27.7, -9.9), (47.1, -13.5), margin=1, depth=6, ext=(1, 1.5))
    cab.band(47, 49.4, -12, -27.4, full=True)
    speaker = [C(1.5, 10, 1.4, red), C(1.5, 10, 0.6, '#0E1E5A')]
    bezel = cab.screen((27.7, -9.9), (47.1, -13.5), (16, 12), 9.8, sc_kart, '#2A5AD0', sides=speaker)
    sign = cab.sign('sign', (-16.5, 49.4, -17.7), (16.5, 59.4, -13.8), '#0E2A80',
                    [R(1, 1, 31, 8, '#0E2A80'), H(1, 2, 31, '#FFD040'), H(1, 7, 31, '#FFD040'),
                     T('c', 3, 'TRIFORCE', '#FFFFFF'), F(0, 0, 33, 10, red)])
    cab.root.box((-12.25, 0, -8), (12.25, 4.5, 24.3), blue, name='base', top=[CHECKS('#F2F2EE', 2)],
                 front=[H(0, 1, 25, '#F2F2EE')])
    dash = cab.panel(25.2, 0.1, 8.1, 22, '#141416', h=3, tilt=6, ends=2, name='dash')
    item = button(dash, 'item', -7.7, 25.2, -4.4, red, s=2.2)
    buttons(dash, 'start', [(7.7, -4.4)], 25.2, '#F2F2EE', s=1.4)
    wheel = cab.wheel((0, 27.1, 1.7), 30, 5, colour='#C8201E')
    pedal = cab.root.part('pedal', (2.4, 4.5, 5))
    pedal.box((1.4, 4.5, 4), (3.4, 7, 5), '#8A8A94', rim=False, flat=FLAT, name='pedal_plate')
    seat = cab.seat(6.8, 19.7, 4.5, 16.1, 38, 18, red, tilt=14, bolsters=True,
                    back=[R(0, 3, 18, 3, blue), C(9, 13, 3, '#F2F2EE'), C(9, 13, 1.6, red)])
    kart = figure(bezel, 'kart', 'kart', '#E8302A', 5.5, 5)
    c = m.clip('focused', 5.2)
    c.press(item, 0.2, depth=0.45)
    c.tween(pedal, 'rotation', 0.4, 0.15, (-28, 0, 0))
    c.tween(pedal, 'rotation', 2.9, 0.2, (28, 0, 0))
    for t in (0.55, 2.35):
        c.hop(seat, t, dur=0.6, height=2.5, squash=0.2)
        c.hop(kart, t, dur=0.6, height=3, squash=0.0)
    c.curve(wheel, 'rotation', 1.0, 1.3, lambda u: (0, 0, 32 * math.sin(4 * math.pi * u) * math.sin(math.pi * u)))
    c.curve(kart, 'position', 1.0, 1.3, lambda u: (-3 * math.sin(4 * math.pi * u) * math.sin(math.pi * u), 0, 0))
    # the sign overhangs the top it rocks on: a wider rock would dip its bottom edge into the top
    c.wiggle(sign, 3.1, 0.9, amp=(0, 0, 3.5), cycles=2.5)
    c.show(sign.off, [(3.2, 3.27), (3.35, 3.4)], sign.off.out)
    c.press(item, 3.7, depth=0.45)
    c.hop(seat, 4.3, dur=0.5, height=1, squash=0.12)
    return m


# -- American uprights ---------------------------------------------------------------------------------------------
@card('daphne')
def daphne(mid):
    """A laserdisc game's cabinet of 1983 (the Console theme's for Daphne), 635 x 762 x 1838 mm at about 30 mm a unit,
    wider than real: tall, narrow and black, its marquee leaning out at the top over the score panel's readouts, the
    monitor deep in its bezel, one stick and a button either side of it."""
    m = Model(mid, 'Daphne / LaserDisc', UPRIGHT, note=(
        'a tall black laserdisc cabinet with gold stripes and a disc down its side, DAPHNE lit on its leaning marquee, a '
        'made-up adventure painted on its screen; its focused clip flips a coin into the door, presses START, and leaps '
        'the knight over the moat as the stick is thrown, the score lighting up and the marquee flickering'))
    black, gold = '#0E0E10', '#C8A040'
    disc = [ring(-4, 42, r, c) for r, c in ((6, '#B8BCC8'), (5, '#8A5AD8'), (4, '#3AB0E0'), (3, '#E8D850'),
                                             (2, '#C8CCD8'), (0.8, '#0A0A0A'))]
    art = Art('#0A0A0A', stroke([(9, 6), (-12, 30)], 1.4, gold), stroke([(9, 3.6), (-12, 27.6)], 0.7, gold), *disc,
              edge='#1A1A1E')
    cab = Cabinet(m, 26, 1, black, art, setback=0.5)
    cab.band(0, 23, 10.7, -12.4, front=[R(0, -2, 24, 2, '#1A1A1E')])
    slot = cab.door(-3.7, 3.7, 8.3, 18.7, 10.2)
    cab.band(23, 26, 11, -12.4, body=8)
    cab.band(26, 31, 13, -12.4, body=8)
    cab.band(31, 33.5, 12, -12.4, body=7)
    cab.band(33.5, 53.5, 2, -12.4, body=1.5)
    cab.slope((33.7, 6.8), (53.8, 3), margin=0.9, depth=6, ext=(0.5, 1))
    cab.band(53.5, 63, 7.5, -12.4, body=3)
    cab.root.box((-12, 53.5, 3), (12, 56, 6), '#141416', name='score',
                 front=[R(2, 0, 8, 2, '#3A0A08'), R(14, 0, 8, 2, '#3A0A08')])
    score = lamp(cab.root, 'score_lit', (-10, 54, 5), (-2, 56, 6),
                 [FILL('#3A0A08'), H(0, 0, 8, '#FF4A2A'), H(1, 1, 6, '#FF8A5A')], face='front')
    face = [R(0, 0, 24, 7, '#1A0E20'), R(1, 2, 22, 4, '#3A1820'), T('c', 1, 'DAPHNE', '#FFD040'), H(0, 6, 24, gold)]
    mq = cab.sign('marquee', (-12, 56, 3), (12, 63, 6), black, face, rot=10, origin=(56, 6))
    bezel = cab.screen((33.7, 6.8), (53.8, 3), (14, 11), 10, sc_castle, '#0A0A0C', recess=2,
                       above=[H(1, 2, 12, gold), H(5, 4, 4, gold)], below=[H(1, 1, 12, gold)])
    over = Art('#3A1018', rect(-11.5, 8.3, -11, 12.7, gold), rect(11, 8.3, 11.5, 12.7, gold),
               ring(0, 10.5, 1.7, '#1A0808'), ring(-3.6, 10.5, 1.1, '#1A0808'), ring(3.6, 10.5, 1.1, '#1A0808'))
    panel = cab.panel(31, 13, 5, 24, black, art=over, h=5, tilt=10, ends=0, front=[H(1, 1, 22, gold)])
    s1 = stick(panel, 'stick1', 0, 31, 10.5, '#E02A20')
    hit = [button(panel, f'btn{k}', x, 31, 10.5, '#E02A20', s=1.6) for k, x in enumerate((-3.6, 3.6))]
    start = starts(panel, 31, [(-7, 11.4), (-5.4, 11.4)], '#F2F2EE')
    money = coin(cab.root, 'coin', slot, (0, 0, -2.5))
    knight = figure(bezel, 'knight', 'knight', '#D8DCE8', 0, 7)
    c = m.clip('focused', 5.0)
    coin_in(c, money, 0.15, start=(0, 6, 6))
    c.squash(cab.root, 1.2, 0.05, 0.35)
    press_start(c, start, 1.3, n=2)
    push(c, s1, 2.0, 0.7, (0, 0, -24))
    c.press(hit[1], 2.05, depth=0.35)
    c.hop(knight, 2.0, dur=0.8, height=3, squash=0.15)
    c.tween(knight, 'position', 2.14, 0.4, (8, 0, 0))
    c.show(score, [(2.6, 2.75), (2.85, 3.0), (3.1, 3.9)], score.out)
    push(c, s1, 3.3, 0.7, (0, 0, 24))
    c.press(hit[0], 3.35, depth=0.35)
    c.hop(knight, 3.3, dur=0.8, height=3, squash=0.15)
    c.tween(knight, 'position', 3.44, 0.4, (-8, 0, 0))
    c.show(mq.off, [(4.2, 4.27), (4.35, 4.4)], mq.off.out)
    c.wiggle(cab.root, 4.4, 0.6, amp=(0, 0, 2.5), cycles=2)
    return m


@card('arcade')
def arcade(mid):
    """A classic upright of the early 1980s (the Console theme's for Arcade), 620 x 790 x 1750 mm at about 30 mm a unit,
    wider than real: its side panels coming forward round the control panel, the marquee upright under the top, the
    monitor deep in its bezel; one stick and a button."""
    m = Model(mid, 'Arcade', UPRIGHT, note=(
        'a classic 1980s upright, red with a yellow lightning bolt down its sides, ARCADE lit on its marquee, a made-up '
        'maze game on its screen; its focused clip flips a coin into the door, presses START, and steers the runner '
        'round the maze, the stick following each turn, then flickers the marquee'))
    red, black, yellow = '#B81E1A', '#141416', '#F6D23A'
    bolt = [(5, 52), (-5, 38), (0, 38), (-9, 18), (4, 34), (-1, 34), (8, 52)]
    art = Art(red, poly(bolt, yellow), edge=black)
    cab = Cabinet(m, 26, 1, black, art, setback=0.5)
    cab.band(0, 23, 11.4, -13.3, front=[R(0, -2, 24, 2, '#1C1C20')])
    slot = cab.door(-3.7, 3.7, 8.3, 18.7, 10.9)
    cab.band(23, 29.5, 13, -13.3, body=8)
    cab.band(29.5, 33.5, 11, -13.3, body=7.5)
    cab.band(33.5, 51, 1, -13.3, body=-1.5)
    cab.slope((33.7, 7.1), (50.8, 2), margin=0.8, depth=7.5, ext=(0.5, 1))
    mq = [R(0, 0, 24, 8, '#1A1030'), R(0, 2, 24, 5, '#4A1A30'), T('c', 2, 'ARCADE', '#FFD040'), H(0, 0, 24, red),
          H(0, 7, 24, red)]
    cab.band(51, 59, 7.8, -13.3, body=5.3, front=mq)
    off = cab.dimmer(cab.root, 'marquee_off', -12, 12, 51, 59, 5.3, mq)
    bezel = cab.screen((33.7, 7.1), (50.8, 2), (14, 11), 9, sc_maze, '#0E0E10', recess=2,
                       below=[H(1, 1, 12, yellow), H(1, 2, 12, red)])
    over = Art('#1C1C22', rect(-12, 6.7, 12, 7.4, yellow), ring(-5, 9.8, 1.7, '#0A0A0E'), ring(1.5, 9.8, 1.2, '#0A0A0E'),
               ring(5.3, 11, 0.8, '#0A0A0E'), ring(7.3, 11, 0.8, '#0A0A0E'))
    panel = cab.panel(29.5, 13, 6.3, 24, black, art=over, h=5, tilt=10, ends=0, front=[H(1, 2, 22, yellow)])
    s1 = stick(panel, 'stick1', -5, 29.5, 9.8, red)
    fire = button(panel, 'fire', 1.5, 29.5, 9.8, red, s=1.8)
    start = starts(panel, 29.5, [(5.3, 11), (7.3, 11)], '#F2F2EE')
    money = coin(cab.root, 'coin', slot, (0, 0, -2.5))
    runner = figure(bezel, 'runner', 'runner', '#F8E040', 1, 4)
    route = [(3, 0, 0), (3, 2, 0), (7, 2, 0), (7, 0, 0), (10, 0, 0), (7, 0, 0), (7, 2, 0), (3, 2, 0), (3, 0, 0)]
    c = m.clip('focused', 5.0)
    coin_in(c, money, 0.15, start=(0, 6, 6))
    c.squash(cab.root, 1.2, 0.05, 0.35)
    press_start(c, start, 1.3, n=2)
    c.path(runner, 2.0, 2.4, route)
    steer(c, s1, 2.0, 2.4, route)
    c.press(fire, 3.2, depth=0.4)
    c.show(off, [(4.45, 4.52), (4.6, 4.66)], off.out)
    c.wiggle(cab.root, 4.4, 0.55, amp=(0, 0, 2.5), cycles=2)
    return m


@card('mame')
def mame(mid):
    """Another classic upright (the Console theme's for MAME), narrower, its marquee hooded and jutting over the
    screen: black with a yellow moulding, its monitor turned upright, one stick and a button."""
    m = Model(mid, 'MAME', UPRIGHT, note=(
        'a black classic upright with a yellow moulding and stripes, MAME lit on its jutting marquee, a made-up climbing '
        'game on its upright screen; its focused clip presses START, pushes the stick as the climber runs the girders '
        'and climbs the ladders to the top, flips a coin in for another go, then hops for joy as the marquee flickers'))
    black, gold = '#141416', '#F2C230'
    art = Art('#0A0A0A', *[stroke([(8, 2 + 3.5 * k), (-13, 14 + 3.5 * k)], 1.5, gold) for k in range(3)], edge=gold)
    cab = Cabinet(m, 23, 1, black, art, front=gold, setback=0.5)
    cab.band(0, 22, 10, -13, front=[R(0, -2, 21, 2, '#1C1C20')])
    slot = cab.door(-3.5, 3.5, 7, 17.5, 9.5)
    cab.band(22, 24.5, 11.5, -13, body=8)
    cab.band(24.5, 29.5, 13, -13, body=8)
    cab.band(29.5, 50, 0, -13, body=-2)
    cab.slope((29.8, 8), (49.5, 1.5), margin=0.8, depth=9, ext=(0.5, 1.5))
    mq = [R(0, 0, 21, 9, '#2A1A04'), R(0, 2, 21, 5, '#5A3A08'), T('c', 2, 'MAME', '#FFD040'), H(0, 0, 21, gold),
          H(0, 8, 21, gold)]
    cab.band(50, 59, 6, -13, body=5, front=mq)
    off = cab.dimmer(cab.root, 'marquee_off', -10.5, 10.5, 50, 59, 5, mq)
    bezel = cab.screen((29.8, 8), (49.5, 1.5), (11, 14), 10, sc_climb, '#0E0E10', recess=2, below=[H(1, 1, 9, gold)])
    over = Art('#141416', rect(-10.5, 7.2, 10.5, 7.8, gold), ring(-4, 10, 1.7, '#000000'), ring(1.5, 10, 1.2, '#000000'),
               ring(5, 11, 0.8, '#000000'))
    panel = cab.panel(29.5, 13, 6, 21, black, art=over, h=5, tilt=10, ends=0, front=[H(1, 2, 19, gold)])
    s1 = stick(panel, 'stick1', -4, 29.5, 10, gold)
    fire = button(panel, 'fire', 1.5, 29.5, 10, gold, s=1.8)
    start = starts(panel, 29.5, [(5, 11)], '#F2F2EE')
    money = coin(cab.root, 'coin', slot, (0, 0, -2.5))
    climber = figure(bezel, 'climber', 'hero', '#F4F4F4', 3, 6)
    route = [(3, 0, 0), (3, 4, 0), (-1, 4, 0), (-1, 8, 0), (2, 8, 0), (-1, 8, 0), (-1, 4, 0), (3, 4, 0), (3, 0, 0)]
    c = m.clip('focused', 5.0)
    press_start(c, start, 0.15, n=2)
    c.path(climber, 1.0, 3.2, route)
    steer(c, s1, 1.0, 3.2, route)
    c.press(fire, 2.45, depth=0.4)
    c.hop(climber, 2.4, dur=0.4, height=1.5, squash=0.0)
    coin_in(c, money, 2.6, start=(0, 6, 6), dur=0.9, flips=1)
    c.hop(cab.root, 4.3, dur=0.6, height=1.5, squash=0.1)
    c.show(off, [(4.4, 4.47), (4.55, 4.6)], off.out)
    return m


@card('fbneo')
def fbneo(mid):
    """A four-game cabinet of the 1990s (the Console theme's for FinalBurn Neo), 640 x 880 x 1960 mm at about 31 mm a
    unit, wider than real: red sides, its marquee a lightbox on its top showing the four games inside, four buttons a
    player in an arc."""
    m = Model(mid, 'FinalBurn Neo', UPRIGHT, note=(
        'a red four-game cabinet, FBNEO lit on the lightbox on its top over its four games, FINALBURN up its side, a '
        'made-up desert adventure on its screen; its focused clip runs the lights along the four games and picks one, '
        'presses START, and hits the four buttons in turn as the skimmer races over the dunes'))
    red, black = '#C41A1A', '#141416'
    art = Art(red, poly([(2, 0), (-14.4, 0), (-14.4, 9.7), (2, 18)], '#101014'),
              stroke([(2, 19.4), (-14.4, 11.1)], 0.8, '#F6D23A'),
              *outlined('FINALBURN', -8.2, 15, '#FFFFFF', '#101014', up=True), edge=black)
    cab = Cabinet(m, 25, 1, black, art, setback=0.5)
    cab.band(0, 21, 2, -14.4, colour=red, front=[R(0, -2, 23, 2, '#1C1C20')])
    cab.door(-3.5, 3.5, 5.5, 18, 1.5)
    for y0, y1, zf, bz in ((21, 23, 4.5, 2.5), (23, 25, 7, 3), (25, 29.5, 9.2, 3)):
        cab.band(y0, y1, zf, -14.4, body=bz, front=[FILL('#1C1D22')])
    cab.band(29.5, 47, -6, -14.4, body=-6.5)
    cab.slope((29.8, 2.2), (46.9, -3.3), margin=0.8, depth=9.5, ext=(0.5, 1.5))
    cab.band(47, 53, -2.8, -14.4, colour=red, front=[DOTS(2, 1, 7, 4, '#5A0A0A'), DOTS(14, 1, 7, 4, '#5A0A0A')])
    games = ('#F08A1A', '#3A78E8', '#3AB04A', '#A04AD8')
    face = [R(1, 1, 19, 5, '#101014'), T('c', 1, 'FBNEO', '#FFFFFF')]
    face += [op for k, g in enumerate(games) for op in (R(1 + 5 * k, 7, 4, 2, g), H(2 + 5 * k, 7, 2, '#F4F4F4'))]
    marquee = cab.sign('marquee', (-10.5, 53, -10.5), (10.5, 63, -4.1), black, face)
    lamps = [lamp(marquee, f'game{k}', (-9.5 + 5 * k, 54, -4.6), (-5.5 + 5 * k, 56, -4.1),
                  [FILL('#FFF4C0'), H(1, 0, 2, g)], face='front') for k, g in enumerate(games)]
    bezel = cab.screen((29.8, 2.2), (46.9, -3.3), (16, 12), 9, sc_desert, '#0E0E10', below=[H(1, 1, 14, red)])
    sticks = [(-8.4, 9.8), (4.2, 9.8)]
    over = Art('#1E1E22', rect(-14, 3, 14, 4.4, red), *rings(sticks, 4, '#0A0A0E'), ring(-1.3, 6.4, 0.8, '#0A0A0E'),
               ring(1.3, 6.4, 0.8, '#0A0A0E'))
    panel = cab.panel(28.9, 14, 11, 28, black, art=over, h=3.5, tilt=6, ends=2, front=[H(0, 1, 24, red)])
    (s1, _), hit = controls(panel, 28.9, sticks, 4, ('#E8302A', '#F6D23A', '#30B050', '#3A78E8'), (red, red), hits=4)
    start = starts(panel, 28.9, [(-1.3, 6.4), (1.3, 6.4)])
    skimmer = figure(bezel, 'skimmer', 'skimmer', '#3A78E8', 1, 7)
    c = m.clip('focused', 5.2)
    for k in range(8):
        c.show(lamps[k % 4], [(0.1 + 0.15 * k, 0.23 + 0.15 * k)], lamps[k % 4].out)
    blink(c, lamps[2], 1.4, n=3, on=0.15, off=0.1)
    press_start(c, start, 1.5, n=2)
    c.squash(marquee, 1.4, 0.1, 0.4)
    c.path(skimmer, 2.3, 2.0, [(3, 1, 0), (6, 0, 0), (9, 1, 0), (6, 0, 0), (3, 1, 0)])
    for k, t in enumerate((2.5, 2.8, 3.1, 3.4)):
        c.press(hit[k], t, depth=0.35, dur=0.16)
    waggle(c, s1, 2.4, 1.8, amp=18, cycles=2)
    c.hop(cab.root, 4.4, dur=0.6, height=1.3, squash=0.1)
    return m


@card('consolearcade')
def consolearcade(mid):
    """A twin-monitor cabinet of a console arcade system (the Console theme's for Console Arcade), 650 x 800 x 1880 mm
    at about 30 mm a unit, wider than real: tall, black and plain, the game menu on a small monitor over the main one,
    each in its own bezel."""
    m = Model(mid, 'Console Arcade Systems', UPRIGHT, note=(
        'a tall black twin-monitor cabinet, CONSOLE ARCADE lit on its marquee, a game menu on its small upper monitor '
        'and a made-up platformer on the main one; its focused clip steps the menu cursor down to a game and flashes '
        'it, presses START, and hops the hero along the platforms'))
    black, white, red = '#101012', '#E8E8E4', '#C81E1E'
    art = Art(black, rect(-12, 14, 2, 58, '#A8A8AC'), *[rect(-11.4, 15.5 + 3.2 * k, 1.4, 16.9 + 3.2 * k, red)
                                                         for k in range(13)], edge=white)
    cab = Cabinet(m, 28, 1, black, art, front=white, setback=0.5)
    cab.band(0, 25.7, 10.7, -13.7, front=[R(0, -2, 26, 2, '#1C1C20')])
    cab.door(-3.3, 3.3, 8.7, 20, 10.2)
    cab.band(25.7, 31.7, 13, -13.7, body=8)
    cab.band(31.7, 33.5, 12, -13.7, body=7)
    cab.band(33.5, 53, -1, -13.7, body=-1.5)
    cab.slope((33.5, 6.5), (46, 2), margin=0.8, depth=8.5, ext=(0.5, 0.5))
    cab.slope((46.5, 2.6), (53.5, 1.3), margin=0.8, depth=5, ext=(0.5, 0.5), proud=0.04)
    mq = [R(0, 0, 28, 11, '#141418'), T('c', 0, 'CONSOLE', '#F2F2EE'), T('c', 6, 'ARCADE', '#FF5A5A')]
    cab.band(53, 64, 5, -13.7, full=True, front=mq, rim=False)
    off = cab.dimmer(cab.root, 'marquee_off', -14, 14, 53, 64, 5, mq)
    main = cab.screen((33.5, 6.5), (46, 2), (15, 11), 6.6, sc_platform, '#0A0A0C', recess=1.5)
    menu = cab.screen((46.5, 2.6), (53.5, 1.3), (10, 7), 3.6, sc_menu, '#0A0A0C', name='bezel_top')
    sticks = [(-7.5, 9.8), (2.5, 9.8)]
    over = Art(red, rect(-13, 7, 13, 7.6, '#141416'), rect(-13, 12.4, 13, 13, '#141416'),
               *rings(sticks, 3, '#141416'), ring(0.8, 7.9, 0.7, '#141416'))
    panel = cab.panel(31.7, 13, 6, 26, black, art=over, h=5, tilt=10, ends=0,
                      front=[STRIPES(0, 1, 26, ['#7A64C8', '#9A9AA0', '#3A9AE0'])])
    (s1, _), hit = controls(panel, 31.7, sticks, 3, ('#F6D23A',), ('#141416', '#141416'))
    start = starts(panel, 31.7, [(0.8, 7.9)], '#F2F2EE')
    x0, y0, _, _, z = menu.glass
    cursor = parts.pixels(menu, 'cursor', FIGURES['bar'], {'#': '#F8E040'}, x0 + 1, y0 + 5, z + 0.05)
    hero = figure(main, 'hero', 'hero', '#E8402A', 2, 7)
    c = m.clip('focused', 5.4)
    for t in (0.3, 0.75):
        push(c, s1, t - 0.05, 0.3, (18, 0, 0))
        c.tween(cursor, 'position', t, 0.2, (0, -2, 0), ease='out_back')
    c.hide(cursor, [(1.1, 1.2), (1.3, 1.4), (1.5, 1.6)])
    press_start(c, start, 1.1, n=2)
    c.show(off, [(1.75, 1.82), (1.9, 1.95)], off.out)
    for k, t in enumerate((2.1, 2.7, 3.3)):
        c.hop(hero, t, dur=0.55, height=4, squash=0.0)
        c.press(hit[k % 3], t, depth=0.35)
    c.path(hero, 2.1, 2.2, [(3, 0, 0), (6, 1, 0), (8, 0, 0)])
    c.tween(cursor, 'position', 4.4, 0.4, (0, 4, 0), ease='inout')
    c.hop(cab.root, 4.6, dur=0.6, height=1.2, squash=0.08)
    return m


# -- Taito ---------------------------------------------------------------------------------------------------------
@card('pcarcade')
def pcarcade(mid):
    """Taito's Vewlix (the Console theme's for PC Arcade), 790 x 800 x 1630 mm at about 27 mm a unit: a widescreen
    LCD's cabinet, black, a white slash down each side with a red stripe in it, the lit red header leaning back over the
    screen, the control panel's ends white."""
    m = Model(mid, 'PC Arcade Systems', UPRIGHT, note=(
        "Taito's Vewlix, black with a white slash and a red stripe down its side, PC ARCADE lit red on its header, a "
        'made-up HD fighter on its wide screen; its focused clip flickers the header on, rushes the fighters together '
        'as the white buttons are mashed and the stick rolled, the cabinet shaking at each clash'))
    black, white, red = '#121214', '#EEEAE0', '#C81E3A'
    slash = [(-5, 59.6), (-7.2, 37), (-13.5, 1)]
    art = Art(black, stroke(slash, 6.3, white), stroke(slash, 2, red), edge='#2A2A2E')
    cab = Cabinet(m, 30, 2, black, art)
    cab.band(0, 26, 6.5, -14.6, full=True, front=doors(30, '#2A2A2E', '#4A4A52', '#1A1A1E'))
    cab.band(26, 31.5, 2.8, -14.6, full=True, front=[FILL('#0A0A0C')])
    cab.band(31.5, 45, -3, -10.5, full=True)
    cab.band(45, 61, -3, -8, full=True)
    cab.band(26, 60.9, -10.6, -14.6, full=True, rot=8.6, origin=(26, -14.6))
    cab.slope((31.5, 2.8), (51.5, -0.2), margin=1.2, depth=7.5, ext=(1, 1))
    face = [R(0, 0, 30, 11, '#B01828'), H(0, 5, 30, '#D83A4A'), T('c', 0, 'PC', '#FFFFFF'),
            T('c', 6, 'ARCADE', '#FFFFFF')]
    header = cab.sign('header', (-15, 52.5, -5.5), (15, 63.5, -0.5), black, face, rot=-10, origin=(52.5, -0.5),
                      rim=False)
    bezel = cab.screen((31.5, 2.8), (51.5, -0.2), (24, 14), 10.5, sc_arena, '#0C0C0E', recess=0.5,
                       above=[R(2, 1, 8, 2, '#1A1A1E'), R(14, 1, 8, 2, '#1A1A1E')])
    sticks = [(-9.8, 9.8), (3.9, 9.8)]
    over = Art('#9A101C', rect(-15, 3, 15, 4.4, white), rect(-15, 3, -12.6, 15, white), rect(12.6, 3, 15, 15, white),
               *rings(sticks, 6, '#121214'), ring(-1.5, 6.5, 0.8, '#121214'), ring(1.5, 6.5, 0.8, '#121214'),
               rect(11.3, 4.9, 13.1, 6.5, '#2E3036'))
    panel = cab.panel(29.6, 15, 11.9, 30, black, art=over, h=4, tilt=5, ends=3, front=[H(0, 1, 24, '#2A2A2E')])
    (s1, _), hit = controls(panel, 29.6, sticks, 6, ('#F2F2EE',), (white, white))
    buttons(panel, 'start', [(-1.5, 6.5), (1.5, 6.5)], 29.6, '#F2F2EE', s=1.2)
    hero = figure(bezel, 'fighter', 'fighter', '#F4F4F0', 4, 10)
    rival = figure(bezel, 'rival', mirror(FIGURES['fighter']), '#E83A4A', 15, 10)
    c = m.clip('focused', 4.8)
    c.show(header.off, [(0.05, 0.25), (0.32, 0.42), (0.5, 0.55)], header.off.out)
    for t in (0.8, 2.5):
        c.path(hero, t, 0.9, [(3, 0, 0)])
        c.path(rival, t, 0.9, [(-3, 0, 0)])
        c.hop(hero, t + 0.3, dur=0.4, height=2, squash=0.0)
        c.shake(cab.root, t + 0.45, 0.3, amp=(0.35, 0, 0.25), cycles=3)
    for k, t in enumerate((1.0, 1.25, 1.5, 1.75, 2.0, 2.25)):
        c.press(hit[k % 3], t, depth=0.35, dur=0.14)
    waggle(c, s1, 0.9, 1.6, amp=20, cycles=2)
    c.wiggle(cab.root, 3.7, 0.8, amp=(0, 0, 2.5), cycles=2)
    return m


@card('type-x')
def type_x(mid):
    """Taito's Egret II (the Console theme's for Type X), 750 x 903 x 1764 mm at about 28 mm a unit: pale grey, its
    hood sweeping forward over a monitor turned upright into the marquee's lip, the POP sign standing on the hood, a
    magenta band down each side."""
    m = Model(mid, 'Type X', UPRIGHT, note=(
        "Taito's Egret II, pale grey with a magenta band down its side, TYPE X lit on its marquee under the POP sign, a "
        'made-up vertical shooter on its upright screen; its focused clip presses START, dodges the ship from side to '
        'side as the stick follows it and the buttons fire shots up the screen, and wobbles the POP sign'))
    grey, magenta = '#EEEEEA', '#C0206E'
    band = [(-14.7, 50.7), (-6.9, 22.1), (-6.6, -1)]
    slashes = [poly([(z, 46.4), (z - 1.1, 46.4), (z - 2.2, 50), (z - 1.1, 50)], magenta) for z in (-9, -10.6, -12.2)]
    art = Art(grey, stroke(band, 6.4, magenta), stroke([(z - 3.8, y) for z, y in band], 0.5, '#B0B0B8'), *slashes,
              *outlined('EGRET II', -4.6, 13, '#F4F4F2', magenta, up=True, lean=0.27), edge='#CACAC4')
    cab = Cabinet(m, 28, 3, grey, art)
    cab.band(0, 22, 5, -16.3, full=True, front=[R(0, -2, 28, 2, 'base-1.4'), F(2, 3, 14, 17, 'base-0.8'),
                                                P(14, 5, '#5A5A62')])
    cab.door(6.4, 12, 13.6, 19.8, 5, colour='#C8C8C2', entries=1)
    cab.band(22, 24.3, 5.1, -16.3, full=True, front=[FILL('#2A2A30')])
    cab.band(24.3, 34, -2, -16.3, full=True)
    cab.band(34, 44.5, -8, -16.3, full=True)
    cab.slope((24.3, 5.1), (45.1, -6.1), margin=1.5, depth=9, ext=(1, 1.5))
    cab.band(44.5, 47.5, -4.5, -16, full=True, front=[FILL('#2A2A30'), DOTS(3, 1, 7, 2, '#4A4A54'),
                                                     DOTS(18, 1, 7, 2, '#4A4A54')])
    mq = [R(0, 0, 28, 7, magenta), H(0, 0, 28, '#E860A0'), T('c', 1, 'TYPE X', '#FFFFFF'), H(0, 6, 28, '#8A1050')]
    cab.band(47.5, 54.5, -3.5, -14.4, full=True, front=mq)
    cab.dimmer(cab.root, 'marquee_off', -14, 14, 47.5, 54.5, -3.5, mq)
    poster = [R(1, 1, 14, 7, '#1A1050'), C(11, 3, 2, '#E86AC8'), R(4, 4, 3, 1, '#F4F4F4'), R(5, 3, 1, 3, '#F4F4F4'),
              H(2, 7, 12, '#F8D040')]
    pop = cab.sign('pop', (-8, 54.5, -9.4), (8, 63.5, -8.6), '#F4F4F2', poster)
    bezel = cab.screen((24.3, 5.1), (45.1, -6.1), (15, 20), 11.9, sc_shmup, '#45474A')
    sticks = [(-8.6, 11.4), (4.1, 11.4)]
    over = Art('#141216', rect(-14, 6.2, 14, 6.8, magenta), rect(-14, 6.8, 14, 7.4, '#F2F2EE'),
               rect(-14, 7.4, 14, 8, magenta), *rings(sticks, 6, '#000000'), ring(-1.2, 8.8, 0.8, '#000000'),
               ring(1.2, 8.8, 0.8, '#000000'))
    panel = cab.panel(23.2, 16, 10.9, 28, '#E8E8E4', art=over, h=2.5, tilt=4, ends=2)
    (s1, _), hit = controls(panel, 23.2, sticks, 6, ('#F2F2EE', '#3858A4', '#171415'), ('#F2F2EE', '#F2F2EE'))
    start = starts(panel, 23.2, [(-1.2, 8.8), (1.2, 8.8)], '#F2F2EE')
    ship = figure(bezel, 'ship', 'ship', '#F4F4F4', 5, 6)
    shots = [hidden(bezel, f'shot{k}', 'spark', '#5AE0F8', 6.5, 8) for k in range(2)]
    route = [(-4, 0, 0), (3, 1, 0), (-2, 2, 0), (4, 0, 0)]
    c = m.clip('focused', 5.0)
    press_start(c, start, 0.1, n=2)
    c.path(ship, 0.9, 3.0, route)
    steer(c, s1, 0.9, 3.0, route)
    for k in range(3):
        t = 0.9 + 0.6 * (k + 1)
        x, y, _ = route[k]
        shot = shots[k % 2]
        c.show(shot, [(t, t + 0.45)], (x, y, shot.out[2]))
        c.path(shot.fig, t, 0.9, [(0, 13, 0)])
        c.press(hit[k % 3], t - 0.05, depth=0.35)
    c.wiggle(pop, 3.6, 0.9, amp=(0, 0, 8), cycles=2.5)
    c.hop(cab.root, 4.3, dur=0.55, height=1.2, squash=0.08)
    return m
