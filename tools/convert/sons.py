# sons.py: VoiceInfoTable (20.704 vozes) e SoundTuneInfoTable (23.312 volumes) -> StreamingAssets/sons.bin (Fantasian.Sons.cs)
import struct, pickle, os, sys
def gerar(voz, tune):
    for x in voz: assert (x['name'], x['loop'], x['loadCategory'], x['type'], x['seCategory'], x['sheet'], x['links']) == ('', 0, 0, 3, 3, 'Voice', []) and x['path'].rsplit('/', 1)[1] == x['id'], x
    dirs = sorted({x['path'].rsplit('/', 1)[0] for x in voz}); v = {x['id'].encode(): dirs.index(x['path'].rsplit('/', 1)[0]) + 1 for x in voz}
    ts = sorted({(x['volume'], x['pitchMin'], x['pitchMax']) for x in tune}); t = {x['id'].encode(): ts.index((x['volume'], x['pitchMin'], x['pitchMax'])) + 1 for x in tune}
    ids = sorted(set(v) | set(t)); ini = [0]
    for i in ids: ini.append(ini[-1] + len(i))
    d = '\n'.join(dirs).encode()
    f = lambda c, l: struct.pack('<%d%s' % (len(l), c), *l)
    return b'SOM1' + struct.pack('<4I', len(ids), len(ts), len(d), ini[-1]) + f('I', ini) + f('H', [t.get(i, 0) for i in ids]) + f('B', [v.get(i, 0) for i in ids]) + b''.join(f('f', x) for x in ts) + d + b''.join(ids)
if __name__ == '__main__':
    s = pickle.load(open('/tmp/sons.pkl', 'rb')); b = gerar(s['VoiceInfoTable']['items'], s['SoundTuneInfoTable']['items'])
    for d in sys.argv[1:]:
        if os.path.exists(d): os.remove(d)
        open(d, 'wb').write(b)
    print(len(b), struct.unpack_from('<4I', b, 4))
