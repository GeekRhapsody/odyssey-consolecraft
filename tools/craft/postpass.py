"""Finishes a .glb that Blockbench exported, for the launcher:

- Each box is its own mesh in Blockbench's export. The launcher draws a node per mesh while a clip plays (and builds
  every card's node tree when it loads), so each part's boxes are merged into one mesh on the part's own node.
- The texture is the pixel art itself (64 to 256 pixels across). The launcher samples textures with linear
  filtering, which would blur its pixels, so it's scaled up four times (nearest neighbour), to at most 1024.
- The material gets the texture's name and is made opaque and single-sided (Blockbench writes an alpha mask and
  double-sided faces, which the launcher draws opaque and single-sided anyway), with a roughness for a satin plastic.

The result is the same bytes for the same input.
"""
import io
import json
import struct

from PIL import Image

COMPONENT = {5126: ('f', 4), 5125: ('I', 4), 5123: ('H', 2), 5121: ('B', 1), 5122: ('h', 2), 5120: ('b', 1)}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read_glb(data):
    magic, version, length = struct.unpack_from('<4sII', data, 0)
    if magic != b'glTF' or version != 2:
        raise ValueError('not a glTF 2.0 binary')
    n, kind = struct.unpack_from('<I4s', data, 12)
    doc = json.loads(data[20:20 + n])
    binary = b''
    off = 20 + n
    if off < len(data):
        m, kind = struct.unpack_from('<I4s', data, off)
        binary = data[off + 8: off + 8 + m]
    return doc, binary


def accessor(doc, binary, i):
    a = doc['accessors'][i]
    view = doc['bufferViews'][a['bufferView']]
    fmt, size = COMPONENT[a['componentType']]
    width = WIDTH[a['type']]
    stride = view.get('byteStride', size * width)
    base = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    out = []
    for k in range(a['count']):
        out.append(struct.unpack_from('<' + fmt * width, binary, base + k * stride))
    return out


def view_bytes(doc, binary, v):
    view = doc['bufferViews'][v]
    off = view.get('byteOffset', 0)
    return binary[off: off + view['byteLength']]


def _quat_matrix(q):
    x, y, z, w = q
    return ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)),
            (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
            (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))


def _local(node):
    """A node's local transform as (3x3 linear part, translation)."""
    t = node.get('translation', (0, 0, 0))
    r = _quat_matrix(node.get('rotation', (0, 0, 0, 1)))
    s = node.get('scale', (1, 1, 1))
    m = tuple(tuple(r[i][j] * s[j] for j in range(3)) for i in range(3))
    return m, t


def _apply(m, t, p):
    return tuple(sum(m[i][k] * p[k] for k in range(3)) + t[i] for i in range(3))


def _normal(m, n):
    # cubes are only turned (no scale), so the linear part turns normals as it does positions
    v = tuple(sum(m[i][k] * n[k] for k in range(3)) for i in range(3))
    length = sum(c * c for c in v) ** 0.5 or 1
    return tuple(c / length for c in v)


class Writer:
    """Collects buffer views and accessors for a new binary chunk."""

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
        data = struct.pack('<' + fmt * len(flat), *flat)
        a = {'bufferView': self.view(data, target), 'componentType': ctype, 'count': len(values), 'type': kind}
        if bounds:
            w = WIDTH[kind]
            a['min'] = [min(v[i] for v in values) for i in range(w)]
            a['max'] = [max(v[i] for v in values) for i in range(w)]
        self.accessors.append(a)
        return len(self.accessors) - 1


def upscale_png(data, factor=4, limit=1024):
    """The texture scaled up factor times (nearest neighbour), less if that would pass limit on its longer side: four
    texels a pixel keep the pixels' edges sharp under linear filtering, even when a card fills the details screen,
    at a quarter of the memory eight would take."""
    img = Image.open(io.BytesIO(data)).convert('RGB')
    w, h = img.size
    k = factor
    while k > 1 and max(w, h) * k > limit:
        k //= 2
    if k > 1:
        img = img.resize((w * k, h * k), Image.NEAREST)
    out = io.BytesIO()
    img.save(out, 'PNG', optimize=True)
    return out.getvalue(), img.size


def finish(data, material_name='craft', roughness=0.82, texture_factor=4, texture_limit=1024):
    doc, binary = read_glb(data)
    nodes = doc['nodes']
    animated = {c['target']['node'] for a in doc.get('animations', []) for c in a['channels']}

    converted = set()  # nodes whose 'mesh' is now an index into new_meshes

    def is_leaf_mesh(i):
        # a part already merged keeps its own mesh: its index is into new_meshes, not the export's meshes
        n = nodes[i]
        return 'mesh' in n and not n.get('children') and i not in animated and i not in converted

    w = Writer()
    new_meshes = []
    merged_away = set()

    def merge_into(owner, leaves, own_mesh=None):
        """One mesh for owner made of the leaves' meshes (each placed by its node) and its own mesh, if it had one."""
        by_material = {}
        sources = [(i, _local(nodes[i])) for i in leaves]
        if own_mesh is not None:
            sources.insert(0, (None, (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0, 0, 0))))
        for i, (m, t) in sources:
            mesh = doc['meshes'][own_mesh if i is None else nodes[i]['mesh']]
            for prim in mesh['primitives']:
                attrs = prim['attributes']
                pos = accessor(doc, binary, attrs['POSITION'])
                nor = accessor(doc, binary, attrs['NORMAL']) if 'NORMAL' in attrs else [(0, 1, 0)] * len(pos)
                uv = accessor(doc, binary, attrs['TEXCOORD_0']) if 'TEXCOORD_0' in attrs else [(0, 0)] * len(pos)
                idx = [v[0] for v in accessor(doc, binary, prim['indices'])] if 'indices' in prim else list(range(len(pos)))
                bucket = by_material.setdefault(prim.get('material'), ([], [], [], []))
                base = len(bucket[0])
                bucket[0].extend(_apply(m, t, p) for p in pos)
                bucket[1].extend(_normal(m, n) for n in nor)
                bucket[2].extend(uv)
                bucket[3].extend(base + k for k in idx)
        prims = []
        for material in sorted(by_material, key=lambda x: -1 if x is None else x):
            pos, nor, uv, idx = by_material[material]
            ctype = 5123 if len(pos) < 65536 else 5125
            prim = {'attributes': {
                'POSITION': w.accessor(pos, 5126, 'VEC3', 34962, bounds=True),
                'NORMAL': w.accessor(nor, 5126, 'VEC3', 34962),
                'TEXCOORD_0': w.accessor(uv, 5126, 'VEC2', 34962)},
                'indices': w.accessor(idx, ctype, 'SCALAR', 34963), 'mode': 4}
            if material is not None:
                prim['material'] = material
            prims.append(prim)
        new_meshes.append({'name': nodes[owner].get('name', 'part'), 'primitives': prims})
        nodes[owner]['mesh'] = len(new_meshes) - 1

    for i, n in enumerate(nodes):
        leaves = [c for c in n.get('children', []) if is_leaf_mesh(c)]
        if not leaves:
            continue
        merge_into(i, leaves, n.get('mesh'))
        converted.add(i)
        merged_away.update(leaves)
        n['children'] = [c for c in n['children'] if c not in leaves]
        if not n['children']:
            del n['children']
    # anything else still holding one of the old meshes (a box with no part, say) gets its own converted copy
    for i, n in enumerate(nodes):
        if 'mesh' in n and i not in converted and i not in merged_away:
            merge_into(i, [], n['mesh'])
            converted.add(i)
    # nodes keep their order, minus the merged leaves
    keep = [i for i in range(len(nodes)) if i not in merged_away]
    remap = {old: new for new, old in enumerate(keep)}
    out_nodes = []
    for old in keep:
        n = dict(nodes[old])
        if 'children' in n:
            n['children'] = [remap[c] for c in n['children']]
        out_nodes.append(n)
    doc_scene = doc['scenes'][doc.get('scene', 0)]
    doc_scene['nodes'] = [remap[i] for i in doc_scene['nodes'] if i in remap]

    # animations: copy their accessors
    out_anims = []
    for a in doc.get('animations', []):
        samplers = []
        for s in a['samplers']:
            inp = accessor(doc, binary, s['input'])
            outp = accessor(doc, binary, s['output'])
            kind = doc['accessors'][s['output']]['type']
            samplers.append({'input': w.accessor([v[0] for v in inp], 5126, 'SCALAR', bounds=False),
                             'output': w.accessor(list(outp), 5126, kind),
                             'interpolation': s.get('interpolation', 'LINEAR')})
            ia = w.accessors[samplers[-1]['input']]
            ia['min'], ia['max'] = [min(v[0] for v in inp)], [max(v[0] for v in inp)]
        channels = [{'sampler': c['sampler'], 'target': {'node': remap[c['target']['node']], 'path': c['target']['path']}}
                    for c in a['channels']]
        out_anims.append({'name': a.get('name', 'clip'), 'channels': channels, 'samplers': samplers})

    # images: scaled up
    out_images = []
    for im in doc.get('images', []):
        png, size = upscale_png(view_bytes(doc, binary, im['bufferView']), texture_factor, texture_limit)
        out_images.append({'mimeType': 'image/png', 'bufferView': w.view(png)})

    materials = []
    for m in doc.get('materials', []):
        pbr = m.get('pbrMetallicRoughness', {})
        mat = {'name': material_name, 'pbrMetallicRoughness': {'metallicFactor': 0.0, 'roughnessFactor': roughness}}
        if 'baseColorTexture' in pbr:
            mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': pbr['baseColorTexture']['index']}
        if 'baseColorFactor' in pbr:
            mat['pbrMetallicRoughness']['baseColorFactor'] = pbr['baseColorFactor']
        materials.append(mat)

    out = {'asset': {'version': '2.0', 'generator': 'Blockbench (three.js GLTFExporter), ConsoleCraft post-pass'},
           'scene': 0, 'scenes': [{'name': doc_scene.get('name', 'scene'), 'nodes': doc_scene['nodes']}],
           'nodes': out_nodes, 'meshes': new_meshes, 'materials': materials,
           'textures': [{'sampler': 0, 'source': t['source']} for t in doc.get('textures', [])],
           'samplers': [{'magFilter': 9728, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
           'images': out_images, 'accessors': w.accessors, 'bufferViews': w.views,
           'buffers': [{'byteLength': len(w.blob)}]}
    if out_anims:
        out['animations'] = out_anims
    if not out['textures']:
        for k in ('textures', 'samplers', 'images'):
            del out[k]
    return write_glb(out, bytes(w.blob))


def write_glb(doc, blob):
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    blob += b'\0' * (-len(blob) % 4)
    length = 12 + 8 + len(text) + 8 + len(blob)
    return (struct.pack('<4sII', b'glTF', 2, length) + struct.pack('<I4s', len(text), b'JSON') + text +
            struct.pack('<I4s', len(blob), b'BIN\0') + blob)
