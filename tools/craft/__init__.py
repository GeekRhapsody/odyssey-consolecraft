"""ConsoleCraft's kit: cards built from boxes with pixel-art faces, written as glTF binaries for the launcher (and as
Blockbench projects, to look at), their screens playing as card videos."""
from . import parts
from .colour import NAMED, hexof, mix, rgb, shade
from .model import DESK, EMBLEM, TABLE, UPRIGHT, Model
from .paint import (BTN, C, DIAG, DOTS, DPAD, FILL, GRAD, KEYS, LABEL, LED, PICTURE, SCREEN, SLOT, SPRITES, STRIPES,
                    VENTS, WOOD, F, H, P, R, S, T, V)
