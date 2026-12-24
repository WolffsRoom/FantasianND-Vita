"""Converte objetos serializados da Unity 2022.3 para a 2018.2.19f1.

converter(classe, dados, no_origem) -> dados na arvore da 2018 (ou None: a classe nao existe la).
A copia e por nome de campo; o que muda de significado esta em AJUSTES."""
import numpy as np
import collections, copy, struct
import serial18 as S
from UnityPy.helpers.TypeTreeHelper import TypeTreeNode

NUM = {'SInt8','UInt8','SInt16','UInt16','short','unsigned short','int','unsigned int','SInt32','UInt32','SInt64','UInt64',
       'long long','unsigned long long','char','FileSize'}
perdidos, faltando = collections.Counter(), collections.Counter()
# valores de campos que so existem na 2018 (classe, campo) -> valor
PADRAO = {('LightmapSettings', '.m_GISettings.m_TemporalCoherenceThreshold'): 1.0, ('LightmapSettings', '.m_UseShadowmask'): True}


def vazio(no):
    t = no.m_Type
    if t in NUM: return 0
    if t in ('float', 'double'): return 0.0
    if t == 'bool': return False
    if t == 'string': return ''
    if t == 'TypelessData': return b''
    if t.startswith('PPtr<'): return {'m_FileID': 0, 'm_PathID': 0}
    if no.m_Children and no.m_Children[0].m_Type == 'Array': return []
    if t == 'pair': return tuple(vazio(c) for c in no.m_Children)
    return {c.m_Name: vazio(c) for c in no.m_Children}


def copiar(v, de, para, classe, cam):
    t = para.m_Type
    if t in NUM: return int(v)
    if t in ('float', 'double', 'bool', 'string', 'TypelessData') : return v
    if t.startswith('PPtr<'): return v
    if para.m_Children and para.m_Children[0].m_Type == 'Array':
        a, b = de.m_Children[0].m_Children[1], para.m_Children[0].m_Children[1]
        if b.m_Type in NUM or b.m_Type in ('float', 'bool', 'string') or b.m_Type.startswith('PPtr<'): return v
        return [copiar(x, a, b, classe, cam + '[]') for x in v]
    if t == 'pair':
        return tuple(copiar(x, a, b, classe, cam + '.' + b.m_Name) for x, a, b in zip(v, de.m_Children, para.m_Children))
    fd = {c.m_Name: c for c in de.m_Children}
    out = {}
    for c in para.m_Children:
        k = cam + '.' + c.m_Name
        if c.m_Name in v and c.m_Name in fd: out[c.m_Name] = copiar(v[c.m_Name], fd[c.m_Name], c, classe, k)
        else:
            out[c.m_Name] = PADRAO.get((classe, k), vazio(c)); faltando[classe + k] += 1
    for n in fd:
        if n not in out: perdidos[classe + cam + '.' + n] += 1
    return out


# --- ajustes de significado -------------------------------------------------------------------------------
def material(d, o):
    d['m_ShaderKeywords'] = ' '.join(o.get('m_ValidKeywords', []) + o.get('m_InvalidKeywords', []))
    fl = dict(d['m_SavedProperties']['m_Floats'])
    for k, v in o['m_SavedProperties'].get('m_Ints', []): fl.setdefault(k, float(v))
    d['m_SavedProperties']['m_Floats'] = list(fl.items())


def malha(d, o):
    # VertexFormat ganhou outra numeracao na 2019: na 2018 ha 'Color' no indice 2
    for c in d['m_VertexData']['m_Channels']:
        if c['format'] >= 2: c['format'] += 1
    s = o.get('m_StreamData')
    if s and s['size']:     # a 2018.2 nao le vertices de .resS: voltam para dentro do objeto
        b = RESS[s['path'].split('/')[-1]][s['offset']:s['offset'] + s['size']]
        if len(b) != s['size']: raise ValueError('vertices fora do .resS')
        d['m_VertexData']['m_DataSize'] = b


    if d.get('m_IndexFormat') == 1: indices16(d)


def indices16(d):
    """Malha com mais de 65.535 vertices (5 mapas): no Vita os indices sao de 16 bits. Os vertices desses mapas sao repetidos por triangulo;
    une os de mesma posicao e normal quase igual (o cenario e projecao de foto, so a posicao desenha). Primeiro sem perda, depois aproximando a normal."""
    vd = d['m_VertexData']; n = vd['m_VertexCount']; raw = bytes(vd['m_DataSize']); ch = [c for c in vd['m_Channels'] if c['dimension']]
    if any(c['stream'] for c in ch) or d['m_Skin'] if 'm_Skin' in d else any(c['stream'] for c in ch): raise NotImplementedError('malha de 32 bits com mais de um fluxo')
    st = len(raw) // n; a = np.frombuffer(raw[:n * st], np.uint8).reshape(n, st); ib = np.frombuffer(bytes(d['m_IndexBuffer']), '<u4'); nm = vd['m_Channels'][1]
    normal = a[:, nm['offset']:nm['offset'] + 6].copy().view('<f2').astype(np.float32) if nm['dimension'] and nm['format'] == 1 else None
    for q in (None, 64, 16, 6, 2, 0):
        k = a.copy() if q is None else np.hstack([a[:, :12], np.round(normal * q).astype(np.int8).view(np.uint8)]) if normal is not None and q else a[:, :12].copy()
        _, um, inv = np.unique(np.ascontiguousarray(k).view(f'V{k.shape[1]}').ravel(), return_index=True, return_inverse=True)
        if len(um) <= 65535: break
    else: print('fica em 32 bits', d['m_Name'], len(um)); return        # o player aceita; custa mais banda
    ordem = np.sort(um); novo = np.empty(len(um), np.int64); novo[np.argsort(um)] = np.arange(len(um)); ib2 = novo[inv.ravel()][ib].astype('<u2')
    vd['m_VertexCount'] = len(um); vd['m_DataSize'] = a[ordem].tobytes(); d['m_IndexBuffer'] = list(ib2.tobytes()) if isinstance(d['m_IndexBuffer'], list) else ib2.tobytes(); d['m_IndexFormat'] = 0
    for s in d['m_SubMeshes']: s['firstByte'] //= 2; s['baseVertex'] = s['firstVertex'] = 0; s['vertexCount'] = len(um)
    print('indices16', d['m_Name'], n, '->', len(um), 'normal', q, flush=True)


def animator(d, o):
    d['m_KeepAnimatorControllerStateOnDisable'] = bool(o.get('m_KeepAnimatorStateOnDisable', False))


def clipe(d, o):
    m, om = d['m_MuscleClip']['m_Clip']['data'], o['m_MuscleClip']['m_Clip']['data']
    # as curvas discretas (sprites, bools) vem logo depois das continuas; na 2018 e uma contagem so
    m['m_StreamedClip']['curveCount'] += om['m_StreamedClip'].get('discreteCurveCount', 0)
    # ValueArrayConstant do clipe: vazio nos clipes de player da 2018 (as ligacoes vao em m_ClipBindingConstant)


def fluxo(d, o):
    if d['m_StreamData']['offset'] >= 1 << 32: raise NotImplementedError('textura alem de 4 GB no .resS')


def assetbundle(d, o):
    pass


def particulas(d, o):
    d['useRigidbodyForVelocity'] = o.get('emitterVelocityMode', 0) == 1
    d['UVModule']['randomRow'] = o['UVModule'].get('rowMode', 1) == 1
    d['ExternalForcesModule']['multiplier'] = o['ExternalForcesModule']['multiplierCurve']['scalar']
    for i in range(6):
        for m, k, l in (('CollisionModule', 'plane%d', 'm_Planes'), ('TriggerModule', 'collisionShape%d', 'primitives')):
            v = o[m].get(l, [])
            if i < len(v): d[m][k % i] = v[i]
            if len(v) > 6: raise NotImplementedError('mais de 6 em ' + l)


AJUSTES = {'ParticleSystem': particulas, 'Material': material, 'Mesh': malha, 'Animator': animator, 'AnimationClip': clipe, 'Texture2D': fluxo, 'Cubemap': fluxo}
RESS = {}            # nome -> bytes dos .resS do bundle em conversao
NAO_EXISTE = {'LightingSettings', 'ParticleSystemForceField'}   # o segundo e da 2018.3: 3 efeitos de status perdem a atracao das particulas


# --- scripts ----------------------------------------------------------------------------------------------
RENOMEAR = {'Assembly-CSharp': 'Fantasian.Game', 'Assembly-CSharp-firstpass': 'Fantasian.Firstpass'}


def assembly(nome):
    nome = nome[:-4] if nome.lower().endswith('.dll') else nome
    return RENOMEAR.get(nome, nome) + '.dll'


CAMPOS = ('m_ByteSize', 'm_Index', 'm_Version', 'm_MetaFlag', 'm_Type', 'm_Name')


def no_script(no):
    """Arvore de um MonoBehaviour: a base da 2018 com os campos do script como estao no arquivo."""
    base = S.arvore(114); nomes = {c.m_Name for c in base.m_Children}
    L = [(0, base)] + [x for c in base.m_Children for x in S.achatar(c, 1)]
    for c in no.m_Children:
        if c.m_Name not in nomes: L += list(S.achatar(c, 1))
    out, pular, grad = [], None, None
    for nivel, n in L:
        if pular is not None and nivel > pular: continue
        pular = None
        if grad is not None and nivel <= grad: grad = None
        if n.m_Type == 'Gradient': grad = nivel
        if grad is not None and n.m_Name == 'm_ColorSpace': pular = nivel; continue
        out.append(TypeTreeNode(m_Level=nivel, **{k: getattr(n, k) for k in CAMPOS}))
        out[-1].m_Index = len(out) - 1
    return TypeTreeNode.from_list(out)


def e_dicionario(n):
    """EditableSerializedDictionary do jogo: um campo 'entries' com pares key/value."""
    c = n.m_Children
    if len(c) != 1 or c[0].m_Name != 'entries' or not c[0].m_Children or c[0].m_Children[0].m_Type != 'Array': return False
    return [x.m_Name for x in c[0].m_Children[0].m_Children[1].m_Children] == ['key', 'value']


def dicionarios(no, d):
    """Regrava esses dicionarios como keyList/valueList (ver PatchPlataforma.cs). Devolve (no, dados) ou None."""
    achou = [False]
    def dados(n, v):
        if e_dicionario(n):
            achou[0] = True; k, vv, ja = [], [], set()
            for e in v['entries']:
                if e['key'] not in ja: ja.add(e['key']); k.append(e['key']); vv.append(e['value'])
            return {'keyList': k, 'valueList': vv}
        if isinstance(v, dict) and n.m_Children and not n.m_Type.startswith('PPtr<'): return {c.m_Name: dados(c, v[c.m_Name]) for c in n.m_Children}
        if isinstance(v, list) and n.m_Children and n.m_Children[0].m_Type == 'Array' and n.m_Children[0].m_Children[1].m_Children and n.m_Type != 'string':
            return [dados(n.m_Children[0].m_Children[1], x) for x in v]
        return v
    d = dados(no, d)
    if not achou[0]: return None
    L = []
    def por(l, n, nome=None, tipo=None, flag=None):
        L.append(TypeTreeNode(m_Level=l, m_Type=tipo or n.m_Type, m_Name=nome or n.m_Name, m_ByteSize=n.m_ByteSize, m_Version=n.m_Version, m_MetaFlag=n.m_MetaFlag if flag is None else flag, m_Index=len(L)))
    def copia(l, n, nome=None):
        por(l, n, nome)
        if e_dicionario(n):
            ent = n.m_Children[0]; arr = ent.m_Children[0]
            for lista, i in (('keyList', 0), ('valueList', 1)):
                el = arr.m_Children[1].m_Children[i]
                por(l + 1, ent, lista, 'vector'); por(l + 2, arr); por(l + 3, arr.m_Children[0]); copia(l + 3, el, 'data')
        else:
            for c in n.m_Children: copia(l + 1, c)
    copia(0, no)
    return TypeTreeNode.from_list(L), d


def converter(tipo, valor, dados, no):
    if tipo in NAO_EXISTE: return None
    para = S.arvore(valor)
    d = copiar(dados, no, para, tipo, '')
    if tipo in AJUSTES: AJUSTES[tipo](d, dados)
    return d
