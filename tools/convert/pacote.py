"""Converte um AssetBundle (ou o data.unity3d) inteiro."""
import struct, sys, hashlib
import UnityPy
import serial18 as S, converter as C, sombras
import substitutos as T, texturas as X

SOMBRAS = sombras   # sombras_gxm para o PSP2
PLATAFORMA = 19     # 30 = PSP2
ARVORE = True       # False: sem type trees; cada script sai no layout das DLLs da 2018 (leiaute.py)
VITA = False       # True: aplica as reducoes de textura para 960x544
from UnityPy.helpers import TypeTreeHelper

HASH = {28: 'ee6c40817d2951929cdb4f5a60874f5d', 43: '6d698cb82bd752d1b83575c6e59915a8', 213: '314dede0713638b3fad1628f6329dc62'}
MONOSCRIPT = {}     # (cab minusculo, path_id) -> (assembly, namespace, classe)
FIXOS = {'library/unity default resources': bytes.fromhex('00000000000000000e00000000000000'),
         'resources/unity_builtin_extra': bytes.fromhex('00000000000000000f00000000000000')}


REFS = {}           # (cab, path_id) -> [(cab, path_id)] para onde o objeto aponta; e o tipo em TIPO
TIPO = {}
SEM_REFS = {'Texture2D', 'TextAsset', 'AudioClip', 'Mesh', 'MonoScript', 'AssetBundle', 'PreloadData', 'Cubemap'}


def dono(nome, s, fid):
    return (nome if fid == 0 else s.externals[fid - 1].path.split('/')[-1]).lower()


def casa_script(nome, s):
    """(cab, fid) onde fica o MonoScript de um substituto: numa cena, o .sharedAssets dela; senao, o proprio arquivo."""
    for i, e in enumerate(s.externals):
        if dono(nome, s, i + 1) == nome.lower() + '.sharedassets': return nome.lower() + '.sharedassets', i + 1
    return nome.lower(), 0


def ponteiros(v, out):
    if isinstance(v, dict):
        if 'm_PathID' in v and 'm_FileID' in v and len(v) == 2:
            if v['m_PathID']: out.add((v['m_FileID'], v['m_PathID']))
        else:
            for x in v.values(): ponteiros(x, out)
    elif isinstance(v, (list, tuple)) and v and not isinstance(v[0], (int, float, str, bytes)):
        for x in v: ponteiros(x, out)


def fecho(raizes):
    vistos, fila = set(), list(raizes)
    while fila:
        r = fila.pop()
        if r in vistos: continue
        vistos.add(r); fila += REFS.get(r, ())
    return vistos


def precarga(nome, s, a, raizes):
    """Tabela de pre-carga como a 2018 grava: tudo que a raiz alcanca, em qualquer bundle, MonoScripts primeiro.
    A 2022 lista menos e resolve o resto ao carregar."""
    n0 = nome.lower(); caminhos = {x[2].split('/')[-1].lower(): i + 1 for i, x in enumerate(a.externos)}
    itens = []
    for cab, pid in fecho(raizes):
        t = TIPO.get((cab, pid))
        if t is None and cab in CAB: continue
        if cab == n0: f = 0
        else:
            if cab not in caminhos:
                if cab not in CAB: continue
                real = CAB[cab]; a.externos.append((b'\0' * 16, 0, f'archive:/{real.split(".")[0]}/{real}')); caminhos[cab] = len(a.externos)
            f = caminhos[cab]
        itens.append((t != 'MonoScript', f, pid))
    return [{'m_FileID': f, 'm_PathID': p} for _, f, p in sorted(itens)]


CAB = {}
CENA = {}          # cab do sharedAssets -> tudo que a cena aponta fora dela


def registrar_scripts(nome, s):
    n0 = nome.lower(); CAB[n0] = nome
    for o in s.objects.values():
        t = TIPO[(n0, o.path_id)] = o.type.name
        if t == 'MonoScript':
            d = o.read_typetree()
            MONOSCRIPT[(n0, o.path_id)] = (C.assembly(d['m_AssemblyName']), d['m_Namespace'], d['m_ClassName'])
        elif t not in SEM_REFS and s._enable_type_tree:
            r = set(); ponteiros(o.read_typetree(), r)
            REFS[(n0, o.path_id)] = [(dono(nome, s, f), p) for f, p in r]
            if t in T.SCRIPT:
                k = (casa_script(nome, s)[0], T.SCRIPT[t]); TIPO[k] = 'MonoScript'; MONOSCRIPT[k] = (T.ASM, T.NS, t); REFS[(n0, o.path_id)].append(k)


def ref_externa(caminho):
    b = caminho.lower()
    if b in FIXOS: return FIXOS[b], b
    return b'\0' * 16, caminho


def arquivo(nome, s, plataforma, ambiente, trocar=None):
    a = S.Arquivo(PLATAFORMA, ARVORE)
    for e in s.externals:
        g, c = ref_externa(e.path); a.externos.append((g, e.type, c))
    trocas = {}; mortos = set()
    if not ARVORE:
        import leiaute
        for q, o in s.objects.items():
            if o.type.value == 114:
                f_, sp_ = struct.unpack_from('<iq', o.get_raw_data(), 16)
                if leiaute.hash_layout(*MONOSCRIPT[(dono(nome, s, f_), sp_)]) is None: mortos.add(q)
    if VITA and 'spriteatlas/' in BUNDLE[0]:
        import atlas
        lidos = {q: (o.type.name, o.read_typetree(o.serialized_type.node or o._get_typetree_node())) for q, o in s.objects.items() if o.type.name in ('Texture2D', 'SpriteAtlas')}
        trocas = atlas.repack(lidos, C.RESS); mapas = {q: d['m_RenderDataMap'] for q, (t, d) in lidos.items() if t == 'SpriteAtlas'}
    dims = {}
    if VITA:
        for q, o in s.objects.items():
            if o.type.name == 'Texture2D': x = o.read_typetree(o.serialized_type.node or o._get_typetree_node()); dims[q] = (x['m_TextureFormat'], x['m_Width'], x['m_Height'])
    for t in T.SCRIPT:
        if (nome.lower(), T.SCRIPT[t]) in MONOSCRIPT: T.monoscript(a, t)
    for pid, o in s.objects.items():
        t, v = o.type.name, o.type.value
        if t in C.NAO_EXISTE: continue
        if v == 114:
            bruto = o.get_raw_data(); fid, spid = struct.unpack_from('<iq', bruto, 16)
            asm, ns, cl = MONOSCRIPT[(dono(nome, s, fid), spid)]
            no = o.serialized_type.node or o._get_typetree_node() if hasattr(o, '_get_typetree_node') else o.serialized_type.node
            d = o.read_typetree(no)
            if (r := C.dicionarios(no, d)) is not None: no, d = r
            if not ARVORE:
                import leiaute
                if pid in mortos: continue      # Rewired: a classe nao existe mais
                y = leiaute.arvore(asm, ns, cl); d = C.copiar({**{c.m_Name: C.vazio(c) for c in C.no_script(no).m_Children}, **d}, C.no_script(no), y, cl, ''); no = y
            k = a.tipo((114, fid, spid), 114, C.no_script(no), (fid, spid), S.MD4.new((cl + ns + asm).encode()).digest())
            if trocar and (r := trocar(nome, pid, cl, d)) is not None: d = r
            a.objeto(pid, k, {**{c.m_Name: C.vazio(c) for c in a.tipos[k][1].m_Children}, **d})
            continue
        no = o.serialized_type.node or o._get_typetree_node()
        d = o.read_typetree(no)
        if t in T.SCRIPT: T.gravar(a, t, pid, d, casa_script(nome, s)[1]); continue
        if t == 'MonoScript':
            d['m_AssemblyName'] = C.assembly(d['m_AssemblyName'])
            if not ARVORE:
                import leiaute
                h = leiaute.hash_layout(d['m_AssemblyName'], d['m_Namespace'], d['m_ClassName'])
                if h: d['m_PropertiesHash'] = leiaute.em_dict(h)
        if t == 'SpriteAtlas' and trocas: d['m_RenderDataMap'] = mapas[pid]
        d = SOMBRAS.converter(d) if t == 'Shader' else C.converter(t, v, d, no)
        if t == 'GameObject': d['m_Component'] = [c for c in d['m_Component'] if TIPO.get((nome.lower(), c['component']['m_PathID'])) not in C.NAO_EXISTE and c['component']['m_PathID'] not in mortos]
        if VITA and t == 'AudioClip' and d['m_Resource']['m_Size']:
            import audio
            r = d['m_Resource']; de = r['m_Source'].split('/')[-1]; raw = C.RESS[de][r['m_Offset']:r['m_Offset'] + r['m_Size']]; raw = audio.converter(d, raw) or raw
            n_ = NOVO_RESS.setdefault(de, bytearray()); n_ += b'\0' * (-len(n_) % 32)
            d['m_Resource'] = {**r, 'm_Offset': len(n_), 'm_Size': len(raw)}; n_ += raw
        if VITA and t in ('Texture2D', 'Cubemap'):
            sd = d['m_StreamData']; de = sd['path'].split('/')[-1]
            dados = C.RESS[de][sd['offset']:sd['offset'] + sd['size']] if sd['size'] else bytes(d['image data'])
            r = trocas.get(pid) or (X.reduzir((nome.lower(), pid), BUNDLE[0], d, dados) if t == 'Texture2D' else X.cubo(d, dados))
            if r: d.update(r[0]); dados = r[1]
            if sd['size']:
                n_ = NOVO_RESS.setdefault(de, bytearray()); n_ += b'\0' * (-len(n_) % 16)
                d['m_StreamData'] = {**sd, 'offset': len(n_), 'size': len(dados)}; n_ += dados
            elif r: d['image data'] = dados
        if VITA and t == 'Sprite' and (tm := dims.get(d['m_RD']['texture']['m_PathID'] if d['m_RD']['texture']['m_FileID'] == 0 else None)) and X.npot(*tm):
            sx, sy = X.pot(tm[1]) / tm[1], X.pot(tm[2]) / tm[2]; q, u = d['m_RD']['textureRect'], d['m_RD']['uvTransform']
            q['x'] *= sx; q['width'] *= sx; q['y'] *= sy; q['height'] *= sy; u['x'] *= sx; u['y'] *= sx; u['z'] *= sy; u['w'] *= sy
        if t == 'PreloadData': d['m_Assets'] = precarga(nome, s, a, [(dono(nome, s, p['m_FileID']), p['m_PathID']) for p in d['m_Assets']] + CENA.get(nome.lower(), []))
        if t == 'AssetBundle':
            nova = []
            for _, i in d['m_Container']:
                t0 = precarga(nome, s, a, [(dono(nome, s, p['m_FileID']), p['m_PathID']) for p in d['m_PreloadTable'][i['preloadIndex']:i['preloadIndex'] + i['preloadSize']]] + ([(dono(nome, s, i['asset']['m_FileID']), i['asset']['m_PathID'])] if i['asset']['m_PathID'] else []))
                i['preloadIndex'], i['preloadSize'] = len(nova), len(t0); nova += t0
            d['m_PreloadTable'] = nova
        if VITA and t == 'Font':
            import fontes
            if r := fontes.reduzir(bytes(x & 255 for x in d['m_FontData'])): d['m_FontData'] = list(r)
        if trocar and (r := trocar(nome, pid, t, d)) is not None: d = r
        k = a.tipo((v,), v, S.arvore(v))
        if v in HASH: a.tipos[k] = a.tipos[k][:4] + (bytes.fromhex(HASH[v]),)
        a.objeto(pid, k, d)
    return a.escrever()


BUNDLE = ['']
NOVO_RESS = {}


def bundle(dados, plataforma=19, caminho=''):
    BUNDLE[0] = caminho; NOVO_RESS.clear()
    e = UnityPy.load(dados); b = list(e.files.values())[0]
    for n, f in b.files.items():
        if hasattr(f, 'objects') and n.lower() not in CAB: registrar_scripts(n, f)
    for n, f in b.files.items():
        if n.endswith('.sharedAssets'):
            c = n[:-len('.sharedAssets')]; cl = c.lower()
            CENA[n.lower()] = [r for pid in b.files[c].objects for r in REFS.get((cl, pid), ()) if r[0] != cl]
    C.RESS.clear(); C.RESS.update({n: bytes(f.view if hasattr(f, 'view') else f.bytes) for n, f in b.files.items() if not hasattr(f, 'objects')})
    saida = []; T.VIDEOS.clear()
    for n, f in b.files.items():
        if hasattr(f, 'objects'): saida.append((n, arquivo(n, f, plataforma, e), 4))
        else: saida.append((n, bytes(f.view if hasattr(f, 'view') else f.bytes), 0))
    saida = [(n, bytes(NOVO_RESS[n]) if n in NOVO_RESS else d, f) for n, d, f in saida]
    for k, r in list(T.VIDEOS.items()):
        f = r['m_Source'].split('/')[-1]; T.VIDEOS[k] = C.RESS[f][r['m_Offset']:r['m_Offset'] + r['m_Size']]
        saida = [x for x in saida if x[0] != f]       # o video sai do bundle e vira arquivo em Movie/
    return S.bundle(saida)
