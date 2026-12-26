"""Simpler copies of the soldiers for squads seen from far away (js/squad.js).   python blender/lod.py [names...]
Every moving part of a soldier in models/NAME.glb gets a copy called lo_PART with about a third of the triangles.
make.py does this for every soldier it builds; run this file alone to redo it without baking."""
import json, os, struct, sys
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'models'); GOAL = 560
CT = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]


def values(js, data, i):
    a = js['accessors'][i]; v = js['bufferViews'][a['bufferView']]; d = np.dtype(CT[a['componentType']]); n = NC[a['type']]; st = v.get('byteStride', d.itemsize * n)
    raw = np.frombuffer(data, np.uint8, count=st * a['count'], offset=v['byteOffset']).reshape(a['count'], st)
    return raw[:, :d.itemsize * n].copy().view(d).reshape(-1, n)


def simpler(pos, uv, idx, ratio):
    """one part, joined at its seams, reduced by collapsing edges; returns corners of the new triangles: position, normal, uv"""
    _, first, inv = np.unique(np.round(pos * 256).astype(np.int32), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); f = inv[idx]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, idx = f[ok], idx[ok]
    me = bpy.data.meshes.new('lod'); me.from_pydata(pos[first].tolist(), [], f.tolist()); lay = me.uv_layers.new(name='uv')
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); assert (lv.reshape(-1, 3) == f).all(); lay.data.foreach_set('uv', uv[idx.ravel()].astype(np.float32).ravel())
    ob = bpy.data.objects.new('lod', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me2.shade_smooth(); me2.set_sharp_from_angle(angle=.85); me2.calc_loop_triangles()
    nl = len(me2.loops); co = np.empty(len(me2.vertices) * 3, np.float32); me2.vertices.foreach_get('co', co); lv = np.empty(nl, np.int32); me2.loops.foreach_get('vertex_index', lv)
    cn = np.empty(nl * 3, np.float32); me2.corner_normals.foreach_get('vector', cn); u2 = np.empty(nl * 2, np.float32); me2.uv_layers[0].data.foreach_get('uv', u2)
    lt = np.empty(len(me2.loop_triangles) * 3, np.int32); me2.loop_triangles.foreach_get('loops', lt); bpy.data.objects.remove(ob)
    return co.reshape(-1, 3)[lv[lt]], cn.reshape(-1, 3)[lt], np.clip(u2.reshape(-1, 2)[lt], 0, 1)


def add(name):
    path = os.path.join(OUT, name + '.glb'); js, data = read(path)
    if not any(n['name'] == 'shinL' for n in js['nodes']): return None
    data = bytearray(data); nodes = [n for n in js['nodes'] if not n['name'].startswith('lo_')]
    if len(nodes) != len(js['nodes']):  # drop older simple copies: they are always the last thing in the file
        km = min(n['mesh'] for n in js['nodes'] if n['name'].startswith('lo_')); ka = min(min(js['meshes'][km]['primitives'][0]['attributes'].values()), js['meshes'][km]['primitives'][0]['indices'])
        kv = js['accessors'][ka]['bufferView']; del data[js['bufferViews'][kv]['byteOffset']:]; js['meshes'] = js['meshes'][:km]; js['accessors'] = js['accessors'][:ka]; js['bufferViews'] = js['bufferViews'][:kv]
    parts = [n for n in nodes if 'mesh' in n]; total = sum(js['accessors'][js['meshes'][n['mesh']]['primitives'][0]['indices']]['count'] // 3 for n in parts); ratio = min(1, GOAL / total); made = 0

    def buf(a, target, ct, typ, norm=False, stride=0):
        b = a.tobytes(); v = dict(buffer=0, byteOffset=len(data), byteLength=len(b), target=target); data.extend(b + b'\0' * (-len(b) % 4))
        if stride: v['byteStride'] = stride
        js['bufferViews'].append(v); d = dict(bufferView=len(js['bufferViews']) - 1, componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if typ == 'VEC3' and ct == 5126: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        js['accessors'].append(d); return len(js['accessors']) - 1
    for n in parts:
        p = js['meshes'][n['mesh']]['primitives'][0]; A = p['attributes']
        P, N, U = simpler(values(js, data, A['POSITION']).astype(np.float64), values(js, data, A['TEXCOORD_0']).astype(np.float64) / 65535, values(js, data, p['indices']).reshape(-1, 3).astype(np.int64), ratio)
        q = np.concatenate([np.round(P * 512), np.round(N * 100), np.round(U * 8192)], 1).astype(np.int32); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); ix = inv.ravel().astype('<u2'); made += len(ix) // 3
        nn = np.concatenate([np.round(np.clip(N[first], -1, 1) * 127), np.zeros((len(first), 1))], 1).astype(np.int8)
        at = dict(POSITION=buf(P[first].astype('<f4'), 34962, 5126, 'VEC3'), NORMAL=buf(nn, 34962, 5120, 'VEC3', True, 4), TEXCOORD_0=buf(np.round(U[first] * 65535).astype('<u2'), 34962, 5123, 'VEC2', True))
        js['meshes'].append(dict(name='lo_' + n['name'], primitives=[dict(attributes=at, indices=buf(ix, 34963, 5123, 'SCALAR'))])); nodes.append(dict(name='lo_' + n['name'], mesh=len(js['meshes']) - 1, translation=n['translation']))
    js['nodes'] = nodes; js['scenes'] = [dict(nodes=list(range(len(nodes))))]; js['buffers'] = [dict(byteLength=len(data))]
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(data)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(data), 0x004E4942) + data)
    return total, made


if __name__ == '__main__':
    for n in sys.argv[1:] or sorted(f[:-4] for f in os.listdir(OUT) if f.endswith('.glb')):
        r = add(n)
        if r: print(n, r[0], '->', r[1])
