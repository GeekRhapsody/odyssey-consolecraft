"""A card: parts (the glTF's nodes, Blockbench's groups) holding boxes (Blockbench's cubes), one texture atlas painted
face by face, and clips. craft.gltf writes it for the launcher; Model.bbmodel() writes a Blockbench project to look at
it in.

Units are pixels: one unit of a box is one pixel of its texture, as in Blockbench's own style. +Y is up and the front
is +Z (Blockbench's south), so the exported glTF faces the viewer. The root part turns the whole card by its yaw
(a three-quarter view, as the Console theme's cards have), and the export scale makes its largest side 1 m.
"""
import base64
import io
import math
import uuid as uuidlib

from . import paint
from .colour import rgb, shade

BB_FACE = {'front': 'south', 'back': 'north', 'right': 'east', 'left': 'west', 'top': 'up', 'bottom': 'down'}
FACES = tuple(BB_FACE)
NAMESPACE = uuidlib.UUID('6f1c3a52-9a0e-4c2e-8a51-3c0c0a7f4b21')
MAX_ATLAS = 256


def uid(*parts):
    """A stable uuid, so a model's .bbmodel only changes where the model does."""
    return str(uuidlib.uuid5(NAMESPACE, '/'.join(str(p) for p in parts)))


def _rot_matrix(rx, ry, rz):
    """Blockbench's (and three.js's) ZYX Euler rotation, in degrees: R = Rz * Ry * Rx."""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    rx_ = ((1, 0, 0), (0, ca, -sa), (0, sa, ca))
    ry_ = ((cb, 0, sb), (0, 1, 0), (-sb, 0, cb))
    rz_ = ((cc, -sc, 0), (sc, cc, 0), (0, 0, 1))

    def mul(m, n):
        return tuple(tuple(sum(m[i][k] * n[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz_, mul(ry_, rx_))


def _rotate(p, rot, pivot):
    if not rot or not any(rot):
        return p
    m = _rot_matrix(*rot)
    v = [p[i] - pivot[i] for i in range(3)]
    return tuple(sum(m[i][k] * v[k] for k in range(3)) + pivot[i] for i in range(3))


class Box:
    def __init__(self, part, frm, to, colour, faces, name, rot, origin, rim, flat, hide):
        self.part, self.colour, self.name = part, rgb(colour), name
        self.frm = tuple(float(min(a, b)) for a, b in zip(frm, to))
        self.to = tuple(float(max(a, b)) for a, b in zip(frm, to))
        self.faces = {f: (ops if isinstance(ops, (list, tuple)) else [ops]) for f, ops in faces.items()}
        unknown = set(self.faces) - set(FACES)
        if unknown:
            raise ValueError(f'{name}: unknown faces {unknown}')
        self.rot = tuple(rot) if rot else (0.0, 0.0, 0.0)
        self.origin = tuple(origin) if origin else tuple((a + b) / 2 for a, b in zip(self.frm, self.to))
        self.rim, self.flat, self.hide = rim, set(flat), set(hide)

    def size(self, face):
        dx, dy, dz = (b - a for a, b in zip(self.frm, self.to))
        if face in ('front', 'back'):
            return dx, dy
        if face in ('left', 'right'):
            return dz, dy
        return dx, dz

    def corners(self):
        for x in (self.frm[0], self.to[0]):
            for y in (self.frm[1], self.to[1]):
                for z in (self.frm[2], self.to[2]):
                    yield _rotate((x, y, z), self.rot, self.origin)

    def plane(self, face):
        """(axis, coordinate, sign) of a face's plane."""
        return {'front': (2, self.to[2], 1), 'back': (2, self.frm[2], -1), 'right': (0, self.to[0], 1),
                'left': (0, self.frm[0], -1), 'top': (1, self.to[1], 1), 'bottom': (1, self.frm[1], -1)}[face]


class Part:
    """A part of the card (a node in its glTF, a group in its Blockbench project): it turns about its pivot, and clips
    move, turn and scale it.

    rest_scale: its scale at rest, for a part hidden until a clip grows it (its scale moves are added to it).
    virtual: a part with no geometry whose clip channels only time a picture on a playing screen (craft.video)."""

    def __init__(self, model, name, pivot, parent, rot):
        self.model, self.parent = model, parent
        self.name = model.unique_name(name)
        self.pivot = tuple(float(v) for v in pivot)
        self.rot = tuple(float(v) for v in rot)
        self.children = []
        self.rest_scale = None
        self.virtual = False
        self.kind = None   # 'figure', 'lamp' or 'button' (craft.parts), for check.py
        self.screen_layers = []   # pictures a clip shows on a screen painted on this part (craft.video)

    def part(self, name, pivot=(0, 0, 0), rot=(0, 0, 0)):
        p = Part(self.model, name, pivot, self, rot)
        self.children.append(p)
        return p

    def box(self, frm, to, colour, name=None, rot=None, origin=None, rim=True, flat=(), hide=(), **faces):
        """A box from one corner to the other; faces= maps front/back/left/right/top/bottom to paint operations."""
        b = Box(self, frm, to, colour, faces, name or f'{self.name}_{len(self.children)}', rot, origin, rim, flat, hide)
        self.children.append(b)
        return b

    def blk(self, cx, y, cz, w, h, d, colour, **kw):
        """A box w x h x d centred on (cx, cz) across, standing on y."""
        return self.box((cx - w / 2, y, cz - d / 2), (cx + w / 2, y + h, cz + d / 2), colour, **kw)

    def boxes(self):
        for c in self.children:
            if isinstance(c, Box):
                yield c
            else:
                yield from c.boxes()

    def parts(self):
        yield self
        for c in self.children:
            if isinstance(c, Part):
                yield from c.parts()

    def chain(self):
        p = self
        while p is not None:
            yield p
            p = p.parent


# Poses, as the Console theme's cards have them: (yaw, pitch) in degrees. The card is turned by yaw about its upright
# axis (negative turns its front to the viewer's left, showing its right side), then tipped towards the viewer by
# pitch, so the camera sees its top.
TABLE = (-28, 25)      # a console lying on a table
DESK = (-26, 20)       # a computer, its monitor and keyboard
UPRIGHT = (-22, 9)     # a handheld standing up, a cabinet
EMBLEM = (-16, 6)      # an emblem or an object standing up


class Model:
    def __init__(self, id, title, pose=TABLE, note=''):
        self.id, self.title, self.note = id, title, note
        self._names = set()
        yaw, pitch = pose
        # two parts, so the pitch is about the viewer's axis and not the turned card's
        self.root = Part(self, 'root', (0, 0, 0), None, (pitch, 0, 0))
        self.turn = Part(self, 'turn', (0, 0, 0), self.root, (0, yaw, 0))
        self.root.children.append(self.turn)
        self.clips = []
        self.screens = {}   # its screens, registered as their faces are painted (craft.video.register)

    def unique_name(self, name):
        base, n = name, 2
        while name in self._names:
            name = f'{base}{n}'
            n += 1
        self._names.add(name)
        return name

    def part(self, name, pivot=(0, 0, 0), rot=(0, 0, 0)):
        return self.turn.part(name, pivot, rot)

    def clip(self, name='focused', length=4.0):
        from .motion import Clip
        c = Clip(self, name, length)
        self.clips.append(c)
        return c

    # -- geometry ------------------------------------------------------------------------------------------------
    def world_corners(self, box):
        for p in box.corners():
            for part in box.part.chain():
                p = _rotate(p, part.rot, part.pivot)
            yield p

    def bounds(self):
        pts = [p for b in self.root.boxes() for p in self.world_corners(b)]
        lo = tuple(min(p[i] for p in pts) for i in range(3))
        hi = tuple(max(p[i] for p in pts) for i in range(3))
        return lo, hi

    def export_scale(self):
        lo, hi = self.bounds()
        return round(max(hi[i] - lo[i] for i in range(3)), 3)

    def _covered(self, box, face):
        """Whether another box of the same part lies flush against this face and covers it (so it never shows)."""
        if any(box.rot):
            return False
        axis, coord, sign = box.plane(face)
        others = [o for o in box.part.children if isinstance(o, Box) and o is not box and not any(o.rot)]
        u, v = [i for i in range(3) if i != axis]
        for o in others:
            if abs((o.frm[axis] if sign > 0 else o.to[axis]) - coord) > 1e-6:
                continue
            if o.frm[u] <= box.frm[u] + 1e-6 and o.to[u] >= box.to[u] - 1e-6 and \
                    o.frm[v] <= box.frm[v] + 1e-6 and o.to[v] >= box.to[v] - 1e-6:
                return True
        return False

    # -- the atlas -----------------------------------------------------------------------------------------------
    def paint_atlas(self):
        """Paints every face; returns (image, {(box, face): (u1, v1, u2, v2)})."""
        jobs, regions, swatches = [], [], {}

        def swatch(colour):
            if colour not in swatches:
                r = paint.Region(1, 1)
                swatches[colour] = r
                regions.append(r)
            return swatches[colour]

        for box in self.root.boxes():
            for face in FACES:
                w, h = box.size(face)
                if w <= 0 or h <= 0:
                    continue
                if face in box.hide or self._covered(box, face):
                    jobs.append((box, face, swatch(shade(box.colour, -2)), None))
                    continue
                ops = box.faces.get(face, [])
                if face in box.flat or (face == 'bottom' and not ops):
                    jobs.append((box, face, swatch(shade(box.colour, paint.FACE_TINT[face])), None))
                    continue
                cw, ch = max(1, round(w)), max(1, round(h))
                cv = paint.Canvas(cw, ch, shade(box.colour, paint.FACE_TINT[face]), face)
                cv.box = box   # for a screen painted on it to find its glass (craft.video.register)
                for op in ops:
                    op(cv)
                if box.rim:
                    cv.rim(paint.RIM[face])
                r = paint.Region(cw, ch)
                regions.append(r)
                jobs.append((box, face, r, cv))
        W, H = paint.pack(regions)
        if W > MAX_ATLAS or H > MAX_ATLAS:
            raise ValueError(f'{self.id}: its faces need a {W}x{H} atlas, more than {MAX_ATLAS}: make it smaller')
        atlas = paint.new_atlas(W, H)
        for colour, r in swatches.items():
            atlas.paste(colour + (255,), (r.x - 1, r.y - 1, r.x + 2, r.y + 2))
        uvs = {}
        for box, face, r, cv in jobs:
            if cv is not None:
                paint.blit(atlas, r, cv)
                uvs[(box, face)] = (r.x, r.y, r.x + r.w, r.y + r.h)
            else:
                uvs[(box, face)] = (r.x + 0.25, r.y + 0.25, r.x + 0.75, r.y + 0.75)
        return atlas, uvs

    # -- the Blockbench project ----------------------------------------------------------------------------------
    def bbmodel(self):
        atlas, uvs = self.paint_atlas()
        buf = io.BytesIO()
        atlas.save(buf, 'PNG', optimize=True)
        source = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
        W, H = atlas.size

        elements = []
        for i, box in enumerate(self.root.boxes()):
            faces = {}
            for face in FACES:
                uv = uvs.get((box, face))
                if uv is None:
                    uv = (0, 0, 0, 0)
                faces[BB_FACE[face]] = {'uv': [round(v, 4) for v in uv], 'texture': 0}
            el = {'name': box.name, 'box_uv': False, 'rescale': False, 'locked': False, 'render_order': 'default',
                  'allow_mirror_modeling': True, 'from': list(box.frm), 'to': list(box.to), 'autouv': 0, 'color': 0,
                  'origin': list(box.origin), 'faces': faces, 'type': 'cube', 'uuid': uid(self.id, 'box', i, box.name)}
            if any(box.rot):
                el['rotation'] = list(box.rot)
            box.uuid = el['uuid']
            elements.append(el)

        groups, outliner = [], []
        for part in self.root.parts():
            if part.virtual:
                continue
            part.uuid = uid(self.id, 'part', part.name)
            g = {'name': part.name, 'origin': list(part.pivot), 'color': 0, 'uuid': part.uuid, 'export': True,
                 'mirror_uv': False, 'isOpen': part is self.root, 'locked': False, 'visibility': True, 'autouv': 0}
            if any(part.rot):
                g['rotation'] = list(part.rot)
            groups.append(g)

        def tree(part):
            node = {'uuid': part.uuid, 'isOpen': part is self.root, 'children': []}
            for c in part.children:
                if isinstance(c, Box):
                    node['children'].append(c.uuid)
                elif not c.virtual:
                    node['children'].append(tree(c))
            return node
        outliner.append(tree(self.root))

        scale = self.export_scale()
        name = f'craft_{self.id}'.replace('-', '_')
        model = {
            'meta': {'format_version': '5.0', 'model_format': 'free', 'box_uv': False},
            'name': self.id, 'model_identifier': '', 'visible_box': [1, 1, 0], 'variable_placeholders': '',
            'variable_placeholder_buttons': [], 'timeline_setups': [], 'unhandled_root_fields': {},
            'resolution': {'width': W, 'height': H},
            'elements': elements, 'groups': groups, 'outliner': outliner,
            'textures': [{
                'path': '', 'name': name, 'folder': '', 'namespace': '', 'id': '0', 'group': '',
                'width': W, 'height': H, 'uv_width': W, 'uv_height': H, 'particle': False, 'use_as_default': False,
                'layers_enabled': False, 'sync_to_project': '', 'render_mode': 'default', 'render_sides': 'auto',
                'pbr_channel': 'color', 'frame_time': 1, 'frame_order_type': 'loop', 'frame_order': '',
                'frame_interpolate': False, 'visible': True, 'internal': True, 'saved': True,
                'uuid': uid(self.id, 'texture'), 'source': source}],
            'animations': [c.bbmodel() for c in self.clips],
            'export_options': {'gltf': {'encoding': 'binary', 'scale': scale, 'embed_textures': True,
                                        'armature': False, 'animations': True}},
        }
        if not model['animations']:
            del model['animations']
        return model

    def stats(self):
        boxes = list(self.root.boxes())
        return {'boxes': len(boxes), 'parts': sum(1 for _ in self.root.parts()), 'triangles': 12 * len(boxes),
                'scale': self.export_scale()}
