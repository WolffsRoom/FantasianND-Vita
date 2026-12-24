# pacotes.py: packIdTable (resources.assets) -> StreamingAssets/pacotes.bin, sem as ~180 dependencias do Rewired
import UnityPy, struct, os, pickle
FORA = ('asset/2298418440_', 'asset/1975186577_', 'asset/3144540152_', 'prefab/896769009_rewired')
def gerar(entradas):
    e = sorted(((n.encode(), d) for n, _, d in entradas)); pos = {n: i for i, (n, _) in enumerate(e)}
    listas, qual = {}, []
    for n, d in e:
        t = tuple(pos[x.encode()] for x in d if not x.startswith(FORA)); qual.append(listas.setdefault(t, len(listas)))
    ini = [0]; nomes = b''.join(n for n, _ in e)
    for n, _ in e: ini.append(ini[-1] + len(n))
    il, deps = [0], []
    for t in listas: deps += t; il.append(len(deps))
    assert len(e) < 65536 and len(listas) < 65536
    f = lambda c, v: struct.pack('<%d%s' % (len(v), c), *v)
    return b'PKT1' + struct.pack('<4I', len(e), len(listas), len(deps), len(nomes)) + f('I', ini) + f('I', il) + f('H', qual) + f('H', deps) + nomes
if __name__ == '__main__':
    import sys
    b = gerar(pickle.load(open('/tmp/packs.pkl', 'rb')))
    for d in sys.argv[1:]:
        if os.path.exists(d): os.remove(d)
        open(d, 'wb').write(b)
    print(len(b))
