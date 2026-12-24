"""SpriteAtlas para o Vita: cada sprite reamostrado para 75% (a UI e feita para 1280x720; a tela tem 960x544) e
reempacotado em paginas DXT5 de ate 2048. Usa o downscaleMultiplier, o mesmo recurso dos atlas variantes da Unity."""
import collections, itertools
import cv2, numpy as np, rectpack
import texturas as X

ESCALA, LADO, BORDA = 0.75, 2048, 2
estat = collections.Counter()


def pagina(n):
    return next(p for p in (64, 128, 256, 512, 1024, 2048) if n <= p)


def empacota(R):
    """Menor conjunto de ate 3 paginas (potencias de 2) em que tudo cabe: uma pagina de 2048x2048 meio vazia custava 4 MB de memoria de video."""
    T = [(512, 512), (512, 256), (512, 128), (256, 256), (256, 128), (128, 128)]; area = sum(w * h for w, h, _ in R); C = []
    for n in (1, 2, 3):
        for c in itertools.combinations_with_replacement(T, n):
            t = sum(w * h for w, h in c)
            if area * 1.01 <= t <= max(1.0, area / (512 * 512)) * 1.6 * 512 * 512: C.append((t + 2048 * n, n, c))
    for t, n, c in sorted(C):
        for alg in (rectpack.MaxRectsBssf, rectpack.SkylineBlWm):
            pk = rectpack.newPacker(rotation=False, sort_algo=rectpack.SORT_LSIDE, pack_algo=alg)
            for w, h, ch in R: pk.add_rect(w, h, ch)
            for w, h in c: pk.add_bin(w, h)
            pk.pack()
            if sum(len(b) for b in pk) == len(R): return pk
    pk = rectpack.newPacker(rotation=False, sort_algo=rectpack.SORT_LSIDE)
    for w, h, ch in R: pk.add_rect(w, h, ch)
    pk.add_bin(LADO // 4, LADO // 4, count=64); pk.pack(); return pk


def repack(objetos, res, escala=ESCALA):
    """objetos: {path id: (tipo, arvore)} do arquivo. Devolve {path id da textura: (campos, bytes)} e troca m_RenderDataMap no lugar."""
    tex = {p: d for p, (t, d) in objetos.items() if t == 'Texture2D'}; cache = {}
    def px(p):
        if p not in cache:
            d = tex[p]; f, w, h = d['m_TextureFormat'], d['m_Width'], d['m_Height']; s = d['m_StreamData']
            b = res[s['path'].split('/')[-1]][s['offset']:s['offset'] + s['size']] if s['size'] else bytes(d['image data'])
            if f == X.RGBA32: a = np.frombuffer(b, np.uint8, w * h * 4).reshape(h, w, 4)
            elif f == X.RGB24: a = np.dstack([np.frombuffer(b, np.uint8, w * h * 3).reshape(h, w, 3), np.full((h, w), 255, np.uint8)])
            else: a = X.pixels(f, b, w, h)
            cache[p] = a
        return cache[p]
    itens, pecas = [], {}
    for p, (t, d) in objetos.items():
        if t != 'SpriteAtlas': continue
        for k, r in d['m_RenderDataMap']:
            tp = r['texture']['m_PathID']
            if tp not in tex: raise ValueError('textura do atlas fora do arquivo')
            q = r['textureRect']; a = px(tp); H, W = a.shape[:2]
            x0, y0 = int(np.floor(q['x'] + 1e-3)), int(np.floor(q['y'] + 1e-3)); x1, y1 = min(W, int(np.ceil(q['x'] + q['width'] - 1e-3))), min(H, int(np.ceil(q['y'] + q['height'] - 1e-3)))
            ch = (tp, x0, y0, x1, y1)
            if ch not in pecas:
                c = a[y0:y1, x0:x1]; w, h = x1 - x0, y1 - y0
                c = cv2.copyMakeBorder(c, 0, -h % 4, 0, -w % 4, cv2.BORDER_REPLICATE).astype(np.float32); al = c[..., 3:] / 255   # multiplo de 4: 3/4 exatos
                nw, nh = c.shape[1] * 3 // 4, c.shape[0] * 3 // 4
                m = cv2.resize(np.dstack([c[..., :3] * al, c[..., 3:]]), (nw, nh), interpolation=cv2.INTER_AREA); A = m[..., 3:]
                cor = np.where(A > 0.5, m[..., :3] / np.maximum(A / 255, 1e-3), cv2.resize(c[..., :3], (nw, nh), interpolation=cv2.INTER_AREA))
                pecas[ch] = np.clip(np.round(np.dstack([cor, A])), 0, 255).astype(np.uint8)
            itens.append((r, ch, x0, y0, x1 - x0, y1 - y0))
    al4 = lambda v: (v + 2 * BORDA + 3) // 4
    pk = empacota([(al4(a.shape[1]), al4(a.shape[0]), ch) for ch, a in pecas.items()])
    lugar = {}
    for b, x, y, w, h, ch in pk.rect_list(): lugar[ch] = (b, 4 * x + BORDA, 4 * y + BORDA)
    if len(lugar) != len(pecas): raise ValueError('nao coube')
    livres = [p for p in sorted(tex, key=lambda p: -tex[p]['m_Width'] * tex[p]['m_Height'])]; novos = {}; tam = {}
    for b in range(len(pk)):
        us = [(ch, pecas[ch].shape) for ch in lugar if lugar[ch][0] == b]
        W = pagina(max(lugar[c][1] + s[1] + BORDA for c, s in us)); H = pagina(max(lugar[c][2] + s[0] + BORDA for c, s in us)); im = np.zeros((H, W, 4), np.uint8)
        for ch, _ in us:
            x, y = lugar[ch][1:]; e = cv2.copyMakeBorder(pecas[ch], BORDA, BORDA, BORDA, BORDA, cv2.BORDER_REPLICATE); im[y - BORDA:y - BORDA + e.shape[0], x - BORDA:x - BORDA + e.shape[1]] = e
        novo = X.comprimir(im, True); p = livres[b]; tam[b] = p; estat['paginas'] += 1; estat['bytes'] += len(novo)
        novos[p] = (dict(m_Width=W, m_Height=H, m_TextureFormat=X.DXT5, m_MipCount=1, m_CompleteImageSize=len(novo)), novo)
    for p in livres[len(pk):]: novos[p] = (dict(m_Width=4, m_Height=4, m_TextureFormat=X.DXT5, m_MipCount=1, m_CompleteImageSize=16), bytes(16))
    for r, ch, x0, y0, w, h in itens:
        b, nx, ny = lugar[ch]; q, u = r['textureRect'], r['uvTransform']; dx, dy = nx / escala - x0, ny / escala - y0
        # a engine multiplica tudo por downscaleMultiplier: aqui as medidas ficam na escala original
        u['y'] += dx; u['w'] += dy; q['x'] += dx; q['y'] += dy
        r['atlasRectOffset'] = {'x': q['x'], 'y': q['y']}; r['texture'] = {'m_FileID': 0, 'm_PathID': tam[b]}; r['downscaleMultiplier'] = escala
    return novos
