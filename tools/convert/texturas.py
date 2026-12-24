"""Texturas para 960x544. So mexe em textura lida por UV normalizado (materiais); sprite, atlas e fonte ficam como estao.

Teto do maior lado, por uso:
  cor de PC e chefe               1024     normal, oclusao, emissao e mascara deles  512
  cor dos outros modelos           512     dados deles                               256
  foto de cenario                 2048     modelo quadrado dentro de cena      1024 / 512
  efeito em grade ou desenho       512     efeito de ruido, onda, brilho; matcap     256
Com mips, descarta os niveis de cima (os blocos restantes sao os originais). Sem mips, reduz por area e recomprime.
BC7 e DXT Crunched nao existem no GXM: viram DXT1/DXT5 em qualquer tamanho."""
import re
import cv2, etcpak, numpy as np, texture2ddecoder

RGB24, RGBA32, DXT1, DXT5, BC7, DXT5C = 3, 4, 10, 12, 25, 29
COR, DADO, CENARIO, EFEITO = 1024, 512, 2048, 512
SEM_LIMITE = 1 << 20
SPRITES = set()         # (cab, path id) das texturas usadas por Sprite, atlas ou fonte
estat = {}


def limite(bundle, nome, w=1, h=2):
    b, n = bundle.lower(), nome.lower(); cena = 'scenes/' in b; grande = re.match(r'(pc\d{3}|enb)', n)
    if 'matcap' in n or n.endswith('_mc'): return 256
    if n.startswith('t_ef') or '_ef_' in n or 'noise' in n: return 256 if re.search(r'noise|wave|blur|smoke_\d|cloud', n) and not re.search(r'grid|atlas|sheet|\dx\d', n) else EFEITO
    if w == h:                                              # modelos; as fotos de cenario sao 2:1
        if re.search(r'_(n|o|e|s|m|r|g|ao|mask|nrm|normal|roughness)\d*$', n): return DADO if cena or grande else 256
        if re.search(r'_a\d*$', n): return 1024 if cena or grande else 512
    if cena: return 1024 if w == h and re.search(r'/(field|battle)scene', b) else CENARIO
    if re.search(r'_(n|o|e|s|m|mask|nrm|normal)\d*$', n): return DADO
    return COR


def tam_nivel(f, w, h):
    if f in (DXT1, DXT5): return max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * (8 if f == DXT1 else 16)
    return w * h * (3 if f == RGB24 else 4)


def pixels(f, dados, w, h):
    if f == RGBA32: return np.frombuffer(dados, np.uint8, w * h * 4).reshape(h, w, 4).copy()
    if f == RGB24: return np.dstack([np.frombuffer(dados, np.uint8, w * h * 3).reshape(h, w, 3), np.full((h, w), 255, np.uint8)])
    fn = {DXT1: texture2ddecoder.decode_bc1, DXT5: texture2ddecoder.decode_bc3, BC7: texture2ddecoder.decode_bc7}[f]
    return np.frombuffer(fn(dados, w, h), np.uint8).reshape(h, w, 4)[..., [2, 1, 0, 3]].copy()


def comprimir(px, alfa):
    h, w = px.shape[:2]
    d = np.ascontiguousarray(px)
    return etcpak.compress_bc3(d.tobytes(), w, h) if alfa else etcpak.compress_bc1(d.tobytes(), w, h)


def opaco(dados):
    """DXT5 sem transparencia -> DXT1 com os mesmos blocos de cor (metade da memoria, sem perda). None se algum alfa < 255."""
    b = np.frombuffer(dados, np.uint8).reshape(-1, 16)
    if not ((b[:, 0] == 255) & ((b[:, 1] == 255) | ~b[:, 2:8].any(1))).all(): return None
    c = b[:, 8:].copy(); e = c[:, :4].view('<u2'); i = c[:, 4:].view('<u4')
    t = e[:, 0] < e[:, 1]; e[t] = e[t][:, ::-1]; i[t] ^= 0x55555555      # DXT1 so tem 4 cores com c0 > c1
    i[e[:, 0] == e[:, 1]] = 0                                           # iguais: modo de 3 cores, o indice 3 seria preto
    return c.tobytes()


def cubo(d, dados, lado=512):
    """Cubemap BC7 (nao existe no GXM) -> DXT1/DXT5, faces de ate 512."""
    f, w, n, k = d['m_TextureFormat'], d['m_Width'], d['m_MipCount'], len(dados) // 6
    if f not in (BC7, DXT1, DXT5) or (f != BC7 and w <= lado): return None
    P = [pixels(f, dados[i * k:(i + 1) * k], w, w) for i in range(6)]; alfa = any((p[..., 3] < 255).any() for p in P); l = min(w, lado); m = l.bit_length() if n > 1 else 1; novo = b''
    for p in P:
        for q in range(m): novo += comprimir(cv2.resize(p, (max(4, l >> q),) * 2, interpolation=cv2.INTER_AREA), alfa)
    e = estat.setdefault('cubo', [0, 0, 0]); e[0] += 1; e[1] += len(dados); e[2] += len(novo)
    return dict(m_Width=l, m_Height=l, m_TextureFormat=DXT5 if alfa else DXT1, m_MipCount=m, m_CompleteImageSize=len(novo) // 6), novo


def pot(n):
    """potencia de 2 para a tela do Vita: a interface e feita para 1280x720 (75% na tela); aceita ate 15% a menos."""
    alvo, p = n * 0.75, 4
    while p < alvo * 0.85: p *= 2
    return min(p, 2048)


def npot(f, w, h):
    """imagem que precisa ir para potencia de 2: qualquer DXT fora dela e as grandes sem compressao"""
    n = w & (w - 1) or h & (h - 1); return n and (f in (DXT1, DXT5, BC7, DXT5C) or f in (RGB24, RGBA32) and max(w, h) >= 400)


def quadrar(d, dados):
    """O player PSP2 completa DXT fora de potencia de 2 ate a proxima e o desenho encolhe. Aqui a imagem e redimensionada;
    o Sprite que a usa tem o retangulo ajustado em pacote.py."""
    f, w, h = d['m_TextureFormat'], d['m_Width'], d['m_Height']
    if f == DXT5C: dados = texture2ddecoder.unpack_unity_crunch(dados); f = DXT5
    px = pixels(f, dados, w, h); nw, nh = pot(w), pot(h); px = cv2.resize(px, (nw, nh), interpolation=cv2.INTER_AREA)
    alfa = bool((px[..., 3] < 255).any()); novo = comprimir(px, alfa); e = estat.setdefault('npot', [0, 0, 0]); e[0] += 1; e[1] += len(dados); e[2] += len(novo)
    return dict(m_Width=nw, m_Height=nh, m_TextureFormat=DXT5 if alfa else DXT1, m_MipCount=1, m_CompleteImageSize=len(novo)), novo


FUNDOS = None           # fotos de cenario com mascara de ceu (CameraImageInfoTable), conv/fundos.pkl


def bc1_furado(px, dura):
    """DXT1 com alfa de 1 bit: bloco opaco pelo etcpak (4 cores), bloco com furo em modo de 3 cores (c0 <= c1, indice 3 = transparente)."""
    h, w = px.shape[:2]; c = np.frombuffer(etcpak.compress_bc1(np.ascontiguousarray(px).tobytes(), w, h), np.uint8).reshape(-1, 8).copy()
    e = c[:, :4].view('<u2'); i = c[:, 4:].view('<u4'); t = e[:, 0] < e[:, 1]; e[t] = e[t][:, ::-1]; i[t] ^= 0x55555555; i[e[:, 0] == e[:, 1]] = 0
    B = lambda a: a.reshape(h // 4, 4, w // 4, 4, -1).swapaxes(1, 2).reshape(-1, 16, a.shape[2] if a.ndim == 3 else 1)
    V = B(dura)[..., 0]; k = np.where(~V.all(1))[0]
    if len(k):
        P = B(px[..., :3])[k].astype(np.float32); m = V[k][..., None].astype(np.float32); n = np.maximum(m.sum(1, keepdims=True), 1)
        md = (P * m).sum(1, keepdims=True) / n; D = (P - md) * m; C = np.einsum('kij,kil->kjl', D, D); v = np.ones((len(k), 3, 1), np.float32)
        for _ in range(8): v = C @ v; v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-6
        q = (D @ v)[..., 0]; vis = V[k]; lo = np.where(vis, q, 1e9).min(1); hi = np.where(vis, q, -1e9).max(1); z = ~vis.any(1); lo[z] = hi[z] = 0
        E = np.stack([md[:, 0] + lo[:, None] * v[..., 0], md[:, 0] + hi[:, None] * v[..., 0]], 1).clip(0, 255)
        q565 = lambda a: (np.round(a[..., 0] * 31 / 255).astype(np.uint32) << 11) | (np.round(a[..., 1] * 63 / 255).astype(np.uint32) << 5) | np.round(a[..., 2] * 31 / 255).astype(np.uint32)
        u = q565(E); u.sort(axis=1); r = np.stack([(u >> 11) * 255 / 31, (u >> 5 & 63) * 255 / 63, (u & 31) * 255 / 31], -1).astype(np.float32)
        pal = np.stack([r[:, 0], r[:, 1], (r[:, 0] + r[:, 1]) / 2], 1); ix = ((P[:, :, None] - pal[:, None]) ** 2).sum(-1).argmin(-1).astype(np.uint32); ix[~vis] = 3
        e[k] = u.astype(np.uint16); i[k, 0] = (ix << (2 * np.arange(16, dtype=np.uint32))).sum(1, dtype=np.uint64).astype(np.uint32)
    return c.tobytes()


def fundo(d, dados):
    """Foto de cenario com mascara. Mascara dura: DXT1 de 1 bit; suave: DXT5. A cor sai multiplicada pelo alfa e o shader divide (gxm/fundo.py): sem borda escura no contorno."""
    f, w, h = d['m_TextureFormat'], d['m_Width'], d['m_Height']
    if f == DXT5C: dados = texture2ddecoder.unpack_unity_crunch(dados); f = DXT5
    px = pixels(f, dados, w, h); a = px[..., 3]
    if a.min() > 247: return None
    nw, nh = w, h
    while max(nw, nh) > CENARIO: nw //= 2; nh //= 2
    q = px.astype(np.float32); q[..., :3] *= q[..., 3:] / 255
    if (nw, nh) != (w, h): q = cv2.resize(q, (nw, nh), interpolation=cv2.INTER_AREA)
    A = q[..., 3]; suave = float(((A >= 32) & (A <= 223)).mean()); k = 'fundo 1 bit' if suave < 0.015 else 'fundo suave'
    if suave < 0.015:
        cor = np.dstack([(q[..., :3] * 255 / np.maximum(A[..., None], 1)).clip(0, 255), np.full(A.shape, 255, np.float32)]).round().astype(np.uint8); novo = bc1_furado(cor, A >= 128); nf = DXT1
    else: novo = comprimir(q.round().clip(0, 255).astype(np.uint8), True); nf = DXT5
    e = estat.setdefault(k, [0, 0, 0]); e[0] += 1; e[1] += len(dados); e[2] += len(novo)
    return dict(m_Width=nw, m_Height=nh, m_TextureFormat=nf, m_MipCount=1, m_CompleteImageSize=len(novo)), novo


def reduzir(chave, bundle, d, dados):
    """(campos novos, bytes novos) ou None para manter."""
    f, w, h, n = d['m_TextureFormat'], d['m_Width'], d['m_Height'], d['m_MipCount']
    global FUNDOS
    if FUNDOS is None: import pickle, os; FUNDOS = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fundos.pkl'), 'rb'))
    if chave in FUNDOS and f in (DXT5, DXT5C, BC7, RGBA32) and d.get('m_ImageCount', 1) == 1 and not (w & (w - 1) or h & (h - 1)) and (r := fundo(d, dados)): return r
    if npot(f, w, h) and d.get('m_ImageCount', 1) == 1: return quadrar(d, dados)
    if f == DXT5C:      # Crunched: abre para DXT5 e segue como os outros
        dados = texture2ddecoder.unpack_unity_crunch(dados); r = reduzir(chave, bundle, {**d, 'm_TextureFormat': DXT5}, dados)
        return r or (dict(m_TextureFormat=DXT5, m_CompleteImageSize=len(dados)), dados)
    if f == DXT5 and chave not in SPRITES and (q := opaco(dados)) is not None:
        r = reduzir(chave, bundle, {**d, 'm_TextureFormat': DXT1}, q); e = estat.setdefault('dxt5 opaco', [0, 0, 0]); e[0] += 1; e[1] += len(dados); e[2] += len(q)
        return r or (dict(m_TextureFormat=DXT1, m_CompleteImageSize=len(q)), q)
    cru = f in (RGB24, RGBA32) and chave not in SPRITES and min(w, h) >= 128 and not d.get('m_IsReadable') and not re.search(r'lut|ramp|grad|curve', d['m_Name'].lower())
    if f not in (DXT1, DXT5, BC7) and not cru or d.get('m_ImageCount', 1) != 1: return None
    teto = SEM_LIMITE if chave in SPRITES else limite(bundle, d['m_Name'], w, h)
    corte = 0
    while max(w, h) >> corte > teto and min(w, h) >> (corte + 1) >= 4: corte += 1
    if not corte and f != BC7 and not cru: return None
    nw, nh = w >> corte, h >> corte
    if f != BC7 and not cru and n > corte:
        pula = sum(tam_nivel(f, max(1, w >> i), max(1, h >> i)) for i in range(corte)); novo, nf, nn = dados[pula:], f, n - corte
    else:
        px = pixels(f, dados, w, h); alfa = f == DXT5 or f == RGBA32 and bool((px[..., 3] < 255).any()) or bool((px[..., 3] < 255).any()); nf = DXT5 if alfa else DXT1
        if corte: px = cv2.resize(px, (nw, nh), interpolation=cv2.INTER_AREA)
        novo, nn = b'', n if (f == BC7 or cru) and n > 1 else 1
        if nn > 1: nn = max(1, n - corte)
        a, b = nw, nh
        for i in range(nn):
            q = px if i == 0 else cv2.resize(px, (max(1, a), max(1, b)), interpolation=cv2.INTER_AREA)
            if min(q.shape[:2]) < 4: q = cv2.resize(q, (max(4, q.shape[1]), max(4, q.shape[0])), interpolation=cv2.INTER_NEAREST)
            novo += comprimir(q, alfa); a, b = a // 2, b // 2
    k = 'sprite' if chave in SPRITES else str(teto); e = estat.setdefault(k, [0, 0, 0]); e[0] += 1; e[1] += len(dados); e[2] += len(novo)
    return dict(m_Width=nw, m_Height=nh, m_TextureFormat=nf, m_MipCount=nn, m_CompleteImageSize=len(novo)), novo
