"""Writes the theme's font, fonts/PixelifySans-SemiBold.ttf, from Pixelify Sans SemiBold as its authors publish it
(fonts/ttf/PixelifySans-SemiBold.ttf in https://github.com/eifetx/Pixelify-Sans), changed for reading at the
launcher's text sizes:

- its ligatures are turned off: its "fi" read as "A";
- its 2 and 5 are redrawn: its 2 read as an 8 ("20 games" as "80 games") and its 5 as an S.

    python tools/font.py <PixelifySans-SemiBold.ttf>

Needs Python 3.11+ and fontTools.
"""
import argparse
from pathlib import Path

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / 'fonts' / 'PixelifySans-SemiBold.ttf'

# The font draws its digits 5 pixels wide and 7 high, and its weight widens every pixel to the right and up: a glyph
# is the union of its widened pixels. These are the font's own edges, in font units (they rebuild its other digits
# point for point), so the new digits are drawn exactly as it draws its own.
LEFT = (61, 150, 238, 328, 417)
RIGHT = (179, 268, 358, 446, 536)
BOTTOM = (-11, 75, 163, 251, 337, 424, 511)
TOP = (113, 200, 288, 374, 461, 548, 636)

# As published, its 2 is its 8 less two pixels and its 5 its S with a step in it. These are the classic shapes, with
# its rounded corners.
DIGITS = {
    'two': ('.###.',
            '#...#',
            '....#',
            '...#.',
            '..#..',
            '.#...',
            '#####'),
    'five': ('#####',
             '#....',
             '####.',
             '....#',
             '....#',
             '#...#',
             '.###.'),
}


def outline(rows):
    """The contours of a digit's widened pixels: outer ones clockwise and holes anticlockwise, as TrueType draws them,
    with no points between two in line."""
    boxes = [(LEFT[c], BOTTOM[6 - r], RIGHT[c], TOP[6 - r])
             for r, line in enumerate(rows) for c, pixel in enumerate(line) if pixel == '#']
    xs = sorted({v for box in boxes for v in (box[0], box[2])})
    ys = sorted({v for box in boxes for v in (box[1], box[3])})
    filled = {(i, j) for i in range(len(xs) - 1) for j in range(len(ys) - 1)
              if any(box[0] < (xs[i] + xs[i + 1]) / 2 < box[2] and box[1] < (ys[j] + ys[j + 1]) / 2 < box[3]
                     for box in boxes)}
    # Every edge between a filled cell and an empty one, walked with the filled side on the right. Widened pixels
    # overlap their diagonal neighbours, so no two edges leave the same corner.
    after = {}
    for i, j in filled:
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
        for side, start, end in (((i - 1, j), (x0, y0), (x0, y1)), ((i, j + 1), (x0, y1), (x1, y1)),
                                 ((i + 1, j), (x1, y1), (x1, y0)), ((i, j - 1), (x1, y0), (x0, y0))):
            if side not in filled:
                assert start not in after, 'two edges leave one corner'
                after[start] = end
    contours = []
    while after:
        start = min(after)
        loop, point = [start], after.pop(start)
        while point != start:
            loop.append(point)
            point = after.pop(point)
        contours.append([p for k, p in enumerate(loop)
                         if not (loop[k - 1][0] == p[0] == loop[(k + 1) % len(loop)][0]
                                 or loop[k - 1][1] == p[1] == loop[(k + 1) % len(loop)][1])])
    return contours


def main():
    parser = argparse.ArgumentParser(description='Writes the theme\'s font from Pixelify Sans SemiBold.')
    parser.add_argument('source', help='PixelifySans-SemiBold.ttf as its authors publish it')
    font = TTFont(parser.parse_args().source, recalcTimestamp=False)  # the same file on every run
    for record in font['GSUB'].table.FeatureList.FeatureRecord:
        if record.FeatureTag == 'liga':
            record.Feature.LookupListIndex = []
            record.Feature.LookupCount = 0
    for name, rows in DIGITS.items():
        pen = TTGlyphPen(None)
        for contour in outline(rows):
            pen.moveTo(contour[0])
            for point in contour[1:]:
                pen.lineTo(point)
            pen.closePath()
        glyph = pen.glyph()
        glyph.recalcBounds(font['glyf'])
        font['glyf'][name] = glyph
        font['hmtx'][name] = (font['hmtx'][name][0], glyph.xMin)
    # Say in the font itself that it isn't its authors' as published (the OFL lets it keep its name: it reserves none).
    version = font['name'].getDebugName(5)
    font['name'].setName(f'{version}; ConsoleCraft: ligatures off, 2 and 5 redrawn', 5, 3, 1, 0x409)
    font.save(OUT)
    print(OUT)


if __name__ == '__main__':
    main()
