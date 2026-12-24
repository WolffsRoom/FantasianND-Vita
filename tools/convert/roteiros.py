# roteiros.py: os 1.515 bundles txt/ (Lua) -> StreamingAssets/roteiros.bin. Cada bundle aberto custa ~34 KB e o jogo mantem todos abertos.
import UnityPy, glob, os, struct, sys, pickle
R = '/root/w/menu/b/packA/txt/'; I = []
for f in sorted(glob.glob(R + '*')):
    o = [x.read_typetree() for x in UnityPy.load(f).objects if x.type.name == 'TextAsset']; assert len(o) == 1, f
    s = o[0]['m_Script']; I.append(('txt/' + os.path.basename(f), o[0]['m_Name'], s.encode('utf-8', 'surrogateescape')))
I.sort(key=lambda x: x[0].encode())
for n, _, s in I: s.decode('utf-8')
P = pickle.load(open('/tmp/packs.pkl', 'rb')); nomes = {n for n, _, _ in I}
print(len(I), sum(len(s) for *_, s in I), 'no indice', len(nomes & {a for a, *_ in P}), 'txt no indice', sum(a.startswith('txt/') for a, *_ in P), 'dependem de txt', sum(any(d.startswith('txt/') for d in ds) for _, _, ds in P), 'txt com dependencia', sum(bool(ds) for a, _, ds in P if a.startswith('txt/')))
ch = [n.encode() for n, _, _ in I]; no = [m.encode() for _, m, _ in I]
def ini(l, b=0):
    r = [b]
    for x in l: r.append(r[-1] + len(x))
    return struct.pack('<%dI' % len(r), *r)
cab = 16 + 4 * 3 * (len(I) + 1) + sum(map(len, ch)) + sum(map(len, no))
b = b'LUA1' + struct.pack('<3I', len(I), sum(map(len, ch)), sum(map(len, no))) + ini(ch) + ini(no) + ini([s for *_, s in I], cab) + b''.join(ch) + b''.join(no); assert len(b) == cab
b += b''.join(s for *_, s in I)
for d in sys.argv[1:]:
    if os.path.exists(d): os.remove(d)
    open(d, 'wb').write(b)
print(len(b), cab)
