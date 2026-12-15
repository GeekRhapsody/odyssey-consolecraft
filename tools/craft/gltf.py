"""A card as the glTF binary the launcher loads (models/systems/<id>.glb), written straight from its craft.Model.

- A node per part: its pivot less its parent's, and its rest turn (ZYX Euler, as Blockbench's groups have it). Each
  part's boxes are its node's one mesh, every face mapped to its painted region of the atlas. Parts that exist only
  to time a screen's pictures (Part.virtual) get no node.
- The atlas scaled up four times, nearest neighbour: the launcher samples textures smoothly, which would blur the
  pixel art, and four texels a pixel keep its edges sharp even when a card fills the details screen.
- Each clip sampled 30 times a second by the rules Blockbench's export followed, so the cards look as they did when it
  wrote them: offsets added to the rest position, turns added to the rest turn (written as the shorter way round
  between samples, so a whole turn never unwinds), scales multiplying 1 (0 becomes 1e-5). A part hidden at rest
  (Part.rest_scale) has its scale moves added to its rest scale instead. Samples a straight line between their
  neighbours stands in for are left out.
- The card's playing screen, if it has one (craft.video), as a quad just in front of its glass with the launcher's
  `video` material, its texture the screen's first frame.

The result is the same bytes for the same model.
"""
import io
import json
import math
import struct

from PIL import Image

from .model import FACES, Box, _rotate
from .motion import FPS

COMPONENT = {5126: ('f', 4), 5125: ('I', 4), 5123: ('H', 2), 5121: ('B', 1), 5122: ('h', 2), 5120: ('b', 1)}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
ROUGHNESS = 0.82        # a satin plastic
SCREEN_ROUGHNESS = 0.2  # glass
NORMAL = {'front': (0, 0, 1), 'back': (0, 0, -1), 'right': (1, 0, 0), 'left': (-1, 0, 0), 'top': (0, 1, 0),
          'bottom': (0, -1, 0)}
# Thinning: how far a left-out sample may be from the straight line between the samples kept round it (metres, as a
# fraction of the card's largest side, for positions; quaternion components; scale factors).
THIN = {'translation': 0.0004, 'rotation': 0.002, 'scale': 0.004}


# -- reading and writing glTF binaries ---------------------------------------------------------------------------
def read_glb(data):
    magic, version, _ = struct.unpack_from('<4sII', data, 0)
    if magic != b'glTF' or version != 2:
        raise ValueError('not a glTF 2.0 binary')
    n = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20 + n])
    binary = b''
    off = 20 + n
    if off < len(data):
        m = struct.unpack_from('<I', data, off)[0]
        binary = data[off + 8: off + 8 + m]
    return doc, binary


def accessor(doc, binary, i):
    a = doc['accessors'][i]
    view = doc['bufferViews'][a['bufferView']]
    fmt, size = COMPONENT[a['componentType']]
    width = WIDTH[a['type']]
    stride = view.get('byteStride', size * width)
    base = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    return [struct.unpack_from('<' + fmt * width, binary, base + k * stride) for k in range(a['count'])]


class Writer:
    """Collects buffer views and accessors for the binary chunk."""

    def __init__(self):
        self.blob = bytearray()
        self.views, self.accessors = [], []

    def view(self, data, target=None):
        while len(self.blob) % 4:
            self.blob.append(0)
        v = {'buffer': 0, 'byteOffset': len(self.blob), 'byteLength': len(data)}
        if target:
            v['target'] = target
        self.blob += data
        self.views.append(v)
        return len(self.views) - 1

    def accessor(self, values, ctype, kind, target=None, bounds=False):
        fmt, _ = COMPONENT[ctype]
        flat = [c for v in values for c in (v if isinstance(v, (tuple, list)) else (v,))]
        a = {'bufferView': self.view(struct.pack('<' + fmt * len(flat), *flat), target), 'componentType': ctype,
             'count': len(values), 'type': kind}
        if bounds:
            w = WIDTH[kind]
            rows = [v if isinstance(v, (tuple, list)) else (v,) for v in values]
            a['min'] = [min(r[i] for r in rows) for i in range(w)]
            a['max'] = [max(r[i] for r in rows) for i in range(w)]
        self.accessors.append(a)
        return len(self.accessors) - 1

    def png(self, img, factor):
        """An image, scaled up factor times (nearest neighbour), as a PNG buffer view."""
        if factor > 1:
            img = img.resize((img.width * factor, img.height * factor), Image.NEAREST)
        out = io.BytesIO()
        img.convert('RGB').save(out, 'PNG', optimize=True)
        return self.view(out.getvalue())


def write_glb(doc, blob):
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    blob += b'\0' * (-len(blob) % 4)
    length = 12 + 8 + len(text) + 8 + len(blob)
    return (struct.pack('<4sII', b'glTF', 2, length) + struct.pack('<I4s', len(text), b'JSON') + text +
            struct.pack('<I4s', len(blob), b'BIN\0') + blob)


# -- geometry ------------------------------------------------------------------------------------------------------
def face_corners(box, face):
    """A face's corners as seen from outside, top left, top right, bottom right, bottom left: the order the kit paints
    a face's canvas in (a top's front at its bottom edge, a bottom's at its top edge, a right's at its left edge)."""
    (x0, y0, z0), (x1, y1, z1) = box.frm, box.to
    return {
        'front': ((x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)),
        'back': ((x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)),
        'right': ((x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)),
        'left': ((x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)),
        'top': ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)),
        'bottom': ((x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)),
    }[face]


QUAD = (0, 3, 2, 0, 2, 1)   # top left, bottom left, bottom right; top left, bottom right, top right: anticlockwise


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def quat_zyx(rx, ry, rz):
    """The turn Rz * Ry * Rx (degrees) as a quaternion (x, y, z, w)."""
    hx, hy, hz = (math.radians(v) / 2 for v in (rx, ry, rz))
    qx = (math.sin(hx), 0.0, 0.0, math.cos(hx))
    qy = (0.0, math.sin(hy), 0.0, math.cos(hy))
    qz = (0.0, 0.0, math.sin(hz), math.cos(hz))
    return quat_mul(qz, quat_mul(qy, qx))


class Mesh:
    """A part's triangles, by material."""

    def __init__(self):
        self.by_material = {}

    def add(self, material, positions, normals, uvs, indices):
        b = self.by_material.setdefault(material, ([], [], [], []))
        base = len(b[0])
        b[0].extend(positions)
        b[1].extend(normals)
        b[2].extend(uvs)
        b[3].extend(base + i for i in indices)

    def primitives(self, w):
        prims = []
        for material, (pos, nor, uv, idx) in sorted(self.by_material.items()):
            prims.append({'attributes': {
                'POSITION': w.accessor(pos, 5126, 'VEC3', 34962, bounds=True),
                'NORMAL': w.accessor(nor, 5126, 'VEC3', 34962),
                'TEXCOORD_0': w.accessor(uv, 5126, 'VEC2', 34962)},
                'indices': w.accessor(idx, 5123 if len(pos) < 65536 else 5125, 'SCALAR', 34963),
                'mode': 4, 'material': material})
        return prims


def _box_faces(mesh, box, uvs, size, pivot, scale):
    W, H = size
    for face in FACES:
        region = uvs.get((box, face))
        w, h = box.size(face)
        if region is None or w <= 0 or h <= 0:
            continue
        u1, v1, u2, v2 = region
        corners = [_rotate(c, box.rot, box.origin) for c in face_corners(box, face)]
        normal = _rotate(NORMAL[face], box.rot, (0, 0, 0))
        mesh.add(0, [tuple((c[i] - pivot[i]) / scale for i in range(3)) for c in corners], [normal] * 4,
                 [(u1 / W, v1 / H), (u2 / W, v1 / H), (u2 / W, v2 / H), (u1 / W, v2 / H)], QUAD)


def _screen_quad(mesh, screen, pivot, scale):
    """The playing screen's quad, its texture spanning it whole, upright as seen from outside."""
    mesh.add(1, [tuple((c[i] - pivot[i]) / scale for i in range(3)) for c in screen.quad], [screen.normal] * 4,
             [(0, 0), (1, 0), (1, 1), (0, 1)], QUAD)


# -- the card ------------------------------------------------------------------------------------------------------
def card(model, screen=None, texture_factor=4, screen_factor=8):
    """The card's glTF binary. screen is its playing screen (craft.video.Screen), if it has one."""
    atlas, uvs = model.paint_atlas()
    s = model.export_scale()
    w = Writer()
    images = [{'mimeType': 'image/png', 'bufferView': w.png(atlas, texture_factor)}]
    materials = [{'name': 'craft', 'pbrMetallicRoughness': {'metallicFactor': 0.0, 'roughnessFactor': ROUGHNESS,
                                                            'baseColorTexture': {'index': 0}}}]
    if screen is not None:
        images.append({'mimeType': 'image/png', 'bufferView': w.png(screen.first_frame(), screen_factor)})
        materials.append({'name': 'video', 'pbrMetallicRoughness': {
            'metallicFactor': 0.0, 'roughnessFactor': SCREEN_ROUGHNESS, 'baseColorTexture': {'index': 1}}})

    parts = [p for p in model.root.parts() if not p.virtual]
    node_of = {p: i for i, p in enumerate(parts)}
    nodes, meshes = [], []
    for part in parts:
        node = {'name': part.name}
        parent_pivot = part.parent.pivot if part.parent else (0.0, 0.0, 0.0)
        t = tuple((a - b) / s for a, b in zip(part.pivot, parent_pivot))
        if any(abs(v) > 1e-12 for v in t):
            node['translation'] = list(t)
        if any(part.rot):
            node['rotation'] = list(quat_zyx(*part.rot))
        if part.rest_scale is not None:
            node['scale'] = [part.rest_scale] * 3
        kids = [node_of[c] for c in part.children if c in node_of]
        if kids:
            node['children'] = kids
        mesh = Mesh()
        for box in (c for c in part.children if isinstance(c, Box)):
            _box_faces(mesh, box, uvs, atlas.size, part.pivot, s)
        if screen is not None and screen.part is part:
            _screen_quad(mesh, screen, part.pivot, s)
        if mesh.by_material:
            meshes.append({'name': part.name, 'primitives': mesh.primitives(w)})
            node['mesh'] = len(meshes) - 1
        nodes.append(node)

    doc = {'asset': {'version': '2.0', 'generator': 'ConsoleCraft (tools/craft/gltf.py)'},
           'scene': 0, 'scenes': [{'name': model.id, 'nodes': [node_of[model.root]]}],
           'nodes': nodes, 'meshes': meshes, 'materials': materials,
           'textures': [{'sampler': 0, 'source': k} for k in range(len(images))],
           'samplers': [{'magFilter': 9728, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
           'images': images}
    animations = [_clip(clip, node_of, s, w) for clip in model.clips]
    if animations:
        doc['animations'] = animations
    doc.update({'accessors': w.accessors, 'bufferViews': w.views, 'buffers': [{'byteLength': len(w.blob)}]})
    return write_glb(doc, bytes(w.blob))


def _clip(clip, node_of, s, w):
    channels, samplers = [], []
    tracks = clip.tracks()
    for (part, channel), keys in sorted(tracks.items(), key=lambda kv: (kv[0][0].name, kv[0][1])):
        if part not in node_of:
            continue
        held = keys[0][2] == 'step'
        n = round(clip.length * FPS)
        times = [k[0] for k in keys] if held else [min(i / FPS, clip.length) for i in range(n + 1)]
        values = [k[1] for k in keys] if held else [clip.value(part, channel, t) for t in times]
        if not held:
            # the ends are the rest pose (a whole number of turns, for turns), as tracks() makes them
            values[0], values[-1] = keys[0][1], keys[-1][1]
        path, kind, out = _convert(part, channel, values, s)
        samples = list(zip(times, out))
        if not held:
            samples = clip._thin(samples, THIN[path])
        inp = w.accessor([t for t, _ in samples], 5126, 'SCALAR', bounds=True)
        samplers.append({'input': inp, 'output': w.accessor([v for _, v in samples], 5126, kind),
                         'interpolation': 'STEP' if held else 'LINEAR'})
        channels.append({'sampler': len(samplers) - 1, 'target': {'node': node_of[part], 'path': path}})
    return {'name': clip.name, 'channels': channels, 'samplers': samplers}


def _convert(part, channel, values, s):
    """A channel's values as glTF has them: (its path, its accessor type, the values)."""
    if channel == 'position':
        parent_pivot = part.parent.pivot if part.parent else (0.0, 0.0, 0.0)
        return 'translation', 'VEC3', [tuple((part.pivot[i] - parent_pivot[i] + v[i]) / s for i in range(3))
                                       for v in values]
    if channel == 'rotation':
        out = [quat_zyx(*(part.rot[i] + v[i] for i in range(3))) for v in values]
        for k in range(1, len(out)):
            if sum(a * b for a, b in zip(out[k - 1], out[k])) < 0:
                out[k] = tuple(-c for c in out[k])
        return 'rotation', 'VEC4', out
    if part.rest_scale is not None:
        return 'scale', 'VEC3', [tuple(max(1e-5, part.rest_scale + c - 1) for c in v) for v in values]
    return 'scale', 'VEC3', [tuple(c or 1e-5 for c in v) for v in values]
