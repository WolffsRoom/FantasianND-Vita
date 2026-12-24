# reblocar.py <pasta> <bloco KB> <cru ate KB>: regrava os bundles com outro tamanho de bloco; ate N KB vai sem compressao
import sys, os, glob, struct, lz4.block
from concurrent.futures import ProcessPoolExecutor
import serial18 as S
def ler(b):
    p = b.index(b'\0', b.index(b'\0', 12) + 1) + 1
    _, ci, ui, _ = struct.unpack_from('>qIII', b, p); p += 20
    i = lz4.block.decompress(b[p:p + ci], uncompressed_size=ui); p += ci; n, = struct.unpack_from('>i', i, 16); q = 20; out = []
    for _ in range(n):
        u, c, f = struct.unpack_from('>IIH', i, q); q += 10; d = b[p:p + c]; p += c; out.append(lz4.block.decompress(d, uncompressed_size=u) if f & 63 else d)
    d = b''.join(out); n, = struct.unpack_from('>i', i, q); q += 4; r = []
    for _ in range(n):
        o, t, f = struct.unpack_from('>qqI', i, q); q += 20; e = i.index(b'\0', q); r.append((i[q:e].decode(), d[o:o + t], f)); q = e + 1
    return r
def um(a):
    f, bl, cru = a; r = ler(open(f, 'rb').read()); t = sum(len(x[1]) for x in r); n = S.bundle(r, bl * 1024, cru=t <= cru * 1024); os.remove(f); open(f, 'wb').write(n); return t, len(n)
if __name__ == '__main__':
    fs = [f for f in glob.glob(sys.argv[1] + '/**/*', recursive=True) if os.path.isfile(f)]
    with ProcessPoolExecutor() as e: r = list(e.map(um, [(f, int(sys.argv[2]), int(sys.argv[3])) for f in fs], chunksize=50))
    print(len(r), 'bundles', sum(x[0] for x in r) / 1e6, 'MB abertos', sum(x[1] for x in r) / 1e6, 'MB no disco')
