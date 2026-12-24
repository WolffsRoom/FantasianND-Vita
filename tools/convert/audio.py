"""AudioClip para o Vita: Vorbis original em OGG (mesmos pacotes, sem recodificar).

O FMOD do player PSP2 nao decodifica Vorbis dentro de FSB5, mas tem o codec de arquivo .ogg. A Unity entrega os
bytes do AudioClip ao FMOD, que reconhece o OGG pelo conteudo. PROVADO SO NO PLAYER DE PC; no Vita falta medir.

Musica e falas longas: OGG em streaming. Efeitos, falas curtas e loops com ponto interno: HEVAG em memoria."""
import struct
import fsb5

estat = {'ogg': [0, 0, 0], 'hevag pendente': [0, 0, 0]}


def cabecalho(raw):
    p = 60 if struct.unpack_from('<I', raw, 4)[0] == 1 else 64
    q = struct.unpack_from('<Q', raw, p)[0]; p += 8; n, mais, loop = q >> 34, q & 1, None
    while mais:
        c = struct.unpack_from('<I', raw, p)[0]; mais, tam, t = c & 1, (c >> 1) & 0xffffff, c >> 25; p += 4
        if t == 3: loop = struct.unpack_from('<II', raw, p)
        p += tam
    return n, loop


def adia(d, raw):
    """True = HEVAG. O FMOD abre OGG em memoria inteiro como PCM (medido no build de Vita: 2 min estereo = 24 MB), entao OGG so
    serve para streaming. Efeitos e falas curtas ficam em HEVAG, decodificado pelo hardware de som, sem custo de CPU."""
    n, loop = cabecalho(raw)
    interno = bool(loop and not (loop[0] == 0 and loop[1] >= n - 1))
    if d['m_LoadType'] == 2: return interno       # musica com loop interno: HEVAG em streaming guarda os pontos
    nome = d['m_Name'].upper()
    if nome.startswith('VO') and '_BT_' not in nome and d['m_Length'] >= 1: return False      # dialogos: uma por vez, em streaming (HEVAG ocuparia ~4x o disco)
    return d['m_Length'] <= 16 or interno


CRC = []
for i in range(256):
    c = i << 24
    for _ in range(8): c = (c << 1) ^ (0x04c11db7 if c & 0x80000000 else 0)
    CRC.append(c & 0xffffffff)


def fim_exato(o, n):
    """Ultima pagina termina na amostra n (o Vorbis anda em blocos; sem isto sobram ate 1023 amostras e o loop falha)."""
    i = o.rfind(b'OggS'); p = bytearray(o[i:]); p[5] |= 4; struct.pack_into('<q', p, 6, n); p[22:26] = bytes(4); c = 0
    for b in p: c = ((c << 8) & 0xffffffff) ^ CRC[(c >> 24) ^ b]
    struct.pack_into('<I', p, 22, c)
    return o[:i] + bytes(p)


HEVAG = False       # True: os adiados viram HEVAG (player PSP2)


def para_hevag(d, raw):
    """Decodifica o Vorbis e codifica em HEVAG com o encoder do the-drifter-vita; pontos de loop em multiplos de 28."""
    import hashlib, io, os, sys
    import numpy as np, soundfile
    guarda = '/root/w/hevag/' + hashlib.md5(d['m_Name'].encode() + raw).hexdigest(); os.makedirs('/root/w/hevag', exist_ok=True)
    if os.path.exists(guarda): e = estat.setdefault('hevag', [0, 0, 0]); b = open(guarda, 'rb').read(); e[0] += 1; e[1] += len(raw); e[2] += len(b); return b
    if '/root/w/drifter/tools/builder' not in sys.path: sys.path.append('/root/w/drifter/tools/builder')
    import hevag, importlib.util
    sp = importlib.util.spec_from_file_location('drifter_fsb5', '/root/w/drifter/tools/builder/fsb5.py'); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
    n, loop = cabecalho(raw); f = fsb5.FSB5(raw)
    pcm, taxa = soundfile.read(io.BytesIO(fim_exato(bytes(f.rebuild_sample(f.samples[0])), n)), dtype='int16', always_2d=True)
    pcm = pcm.T.astype(np.float32); q = hevag.frames_for(pcm.shape[1]); x = hevag.stretch(pcm, q); dados = hevag.encode([x])[0]
    b = B.bank(d['m_Name'], taxa, pcm.shape[0], q * 28, dados)
    if loop:
        k = q * 28 / pcm.shape[1]; a, z = round(loop[0] * k / 28) * 28, min(q, round((loop[1] + 1) * k / 28)) * 28 - 1
        i = B.HEADER; w, = struct.unpack_from('<Q', b, i); p = i + 8
        cab, tam = bytearray(b[:i]), struct.unpack_from('<I', b, 12)[0]
        if w & 1: raise ValueError('ja ha blocos')
        am = struct.pack('<QIII', w | 1, 8 << 1 | 3 << 25, a, z); novo = B.align(i + len(am)) - i
        struct.pack_into('<I', cab, 12, novo); b = bytes(cab) + am.ljust(novo, b'\0') + b[i + tam:]
    open(guarda, 'wb').write(b)
    e = estat.setdefault('hevag', [0, 0, 0]); e[0] += 1; e[1] += len(raw); e[2] += len(b)
    return b


def converter(d, raw):
    if HEVAG and raw[:4] == b'FSB5' and adia(d, raw): d['m_CompressionFormat'] = 5; return para_hevag(d, raw)
    if raw[:4] != b'FSB5' or adia(d, raw): e = estat['hevag pendente']; e[0] += 1; e[1] += len(raw); e[2] += len(raw); return None
    f = fsb5.FSB5(raw); o = fim_exato(bytes(f.rebuild_sample(f.samples[0])), cabecalho(raw)[0]); e = estat['ogg']; e[0] += 1; e[1] += len(raw); e[2] += len(o)
    d['m_LoadType'] = 2; d['m_PreloadAudioData'] = False
    return o
