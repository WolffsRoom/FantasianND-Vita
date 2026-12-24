"""Shader da 2022.3 (D3D11) -> Shader da 2018.2 (D3D11), com o mesmo bytecode.

Nada e recompilado: o DXBC de cada variante passa intacto; so o formato em volta e as listas de
parametros sao regravados. O formato do registro da 2018 vem do tools/builder do the-drifter-vita (MIT, xob0t)."""
import collections, struct
import lz4.block
import serial18 as S, converter as C
from UnityPy.enums import ClassIDType
from UnityPy.helpers.Tpk import get_typetree_node
from UnityPy.helpers.UnityVersion import UnityVersion

VERSAO = 201802150
ESTEREO = {'STEREO_INSTANCING_ON', 'UNITY_SINGLE_PASS_STEREO', 'STEREO_MULTIVIEW_ON', 'STEREO_CUBEMAP_RENDER_ON',
           'INSTANCING_ON', 'PROCEDURAL_INSTANCING_ON', 'DOTS_INSTANCING_ON'}
NO22 = get_typetree_node(48, UnityVersion.from_str('2022.3.30f1'))
PROG = ('progVertex', 'progFragment', 'progGeometry', 'progHull', 'progDomain')
estat = collections.Counter()
TRADUZIDO = None        # teste: (dxbc, cbs, lig) -> dxbc refeito a partir da traducao


class Leitor:
    def __init__(self, b): self.b, self.p = b, 0
    def i(self):
        v, = struct.unpack_from('<i', self.b, self.p); self.p += 4; return v
    def s(self):
        n = self.i(); v = bytes(self.b[self.p:self.p + n]).decode(); self.p += n + (-n % 4); return v
    def d(self):
        n = self.i(); v = bytes(self.b[self.p:self.p + n]); self.p += n + (-n % 4); return v


def blobs(d):
    c = bytes(d['compressedBlob']); i = d['platforms'].index(4)
    seg = [lz4.block.decompress(c[a:a + b], uncompressed_size=n) for a, b, n in
           zip(d['offsets'][i], d['compressedLengths'][i], d['decompressedLengths'][i])]
    n, = struct.unpack_from('<I', seg[0]); out = []
    for k in range(n):
        a, b, s = struct.unpack_from('<III', seg[0], 4 + 12 * k); out.append(seg[s][a:a + b])
    return out


def parametros(l):
    """Grupos de constantes e ligacoes, no formato do registro: comum aos dois lados."""
    cbs = []
    for _ in range(l.i()):
        nome, tam = l.s(), l.i(); ps = []
        for _ in range(l.i()):
            n = l.s(); ps.append((n, *(l.i() for _ in range(6))))
        if l.i(): raise NotImplementedError('struct em cbuffer')
        cbs.append([nome, tam, ps])
    lig = []
    for _ in range(l.i()):
        n, k = l.s(), l.i(); lig.append((n, k, *(l.i() for _ in range(3 if k == 0 else 2))))
    return cbs, lig


def comuns(p, nomes):
    cbs = []
    for c in p['m_ConstantBuffers']:
        if c['m_StructParams']: raise NotImplementedError('struct em cbuffer')
        ps = [(nomes[v['m_NameIndex']], v['m_Type'], 1, v['m_Dim'], 0, v['m_ArraySize'], v['m_Index']) for v in c['m_VectorParams']]
        ps += [(nomes[v['m_NameIndex']], v['m_Type'], v['m_RowCount'], 4, 1, v['m_ArraySize'], v['m_Index']) for v in c['m_MatrixParams']]
        cbs.append([nomes[c['m_NameIndex']], c['m_Size'], ps])
    if p['m_VectorParams'] or p['m_MatrixParams']: raise NotImplementedError('uniforme solto')
    lig = [(nomes[t['m_NameIndex']], 0, t['m_Index'], t['m_SamplerIndex'], t['m_Dim'] * 2 + bool(t['m_MultiSampled'])) for t in p['m_TextureParams']]
    lig += [(nomes[t['m_NameIndex']], 1, t['m_Index'], 0) for t in p['m_ConstantBufferBindings']]
    lig += [(nomes[t['m_NameIndex']], 2, t['m_Index'], 0) for t in p['m_BufferParams']]
    lig += [(nomes[t['m_NameIndex']], 3, t['m_Index'], 0) for t in p['m_UAVParams']]
    lig += [('', 4, t['bindPoint'], t['sampler']) for t in p['m_Samplers']]
    return cbs, lig


def juntar(a, b):
    cbs = collections.OrderedDict()
    for nome, tam, ps in a[0] + b[0]:
        if not nome and not ps: continue
        if not nome: raise NotImplementedError('uniforme solto')
        g = cbs.setdefault(nome, [nome, tam, []]); g[1] = max(g[1], tam)
        g[2] += [p for p in ps if p not in g[2]]
    for g in cbs.values(): g[2].sort(key=lambda p: (p[4], p[6]))
    lig = sorted(dict.fromkeys(a[1] + b[1]), key=lambda x: x[1])
    return list(cbs.values()), lig


def txt(s):
    b = s.encode(); return struct.pack('<I', len(b)) + b + b'\0' * (-len(b) % 4)


def registro(tipo, est, chaves, codigo, canais, cbs, lig):
    o = struct.pack('<Ii4i', VERSAO, tipo, *est) + struct.pack('<I', len(chaves)) + b''.join(txt(k) for k in chaves)
    o += struct.pack('<I', len(codigo)) + codigo + b'\0' * (-len(codigo) % 4)
    o += struct.pack('<II', canais[0], len(canais[1])) + b''.join(struct.pack('<ii', *c) for c in canais[1])
    o += struct.pack('<I', 1 + len(cbs)) + struct.pack('<4I', 0, 0, 0, 0)
    for nome, tam, ps in cbs:
        o += txt(nome) + struct.pack('<II', tam, len(ps)) + b''.join(txt(p[0]) + struct.pack('<6i', *p[1:]) for p in ps) + struct.pack('<I', 0)
    return o + struct.pack('<I', len(lig)) + b''.join(txt(x[0]) + struct.pack(f'<{len(x) - 1}i', *x[1:]) for x in lig)


def subprograma(indice, tipo, req, chaves, canais, cbs, lig, ni):
    g = lambda k: [x for x in lig if x[1] == k]
    return {'m_BlobIndex': indice, 'm_Channels': {'m_Channels': [{'source': a, 'target': b} for a, b in canais[1]], 'm_SourceMap': canais[0]},
        'm_KeywordIndices': [ni(k) for k in chaves], 'm_ShaderHardwareTier': 3, 'm_GpuProgramType': tipo, 'm_VectorParams': [], 'm_MatrixParams': [],
        'm_TextureParams': [{'m_NameIndex': ni(x[0]), 'm_Index': x[2], 'm_SamplerIndex': x[3], 'm_MultiSampled': bool(x[4] & 1), 'm_Dim': x[4] >> 1} for x in g(0)],
        'm_BufferParams': [{'m_NameIndex': ni(x[0]), 'm_Index': x[2]} for x in g(2)],
        'm_ConstantBuffers': [{'m_NameIndex': ni(n), 'm_Size': t, 'm_StructParams': [],
            'm_MatrixParams': [{'m_NameIndex': ni(p[0]), 'm_Index': p[6], 'm_ArraySize': p[5], 'm_Type': p[1], 'm_RowCount': p[2]} for p in ps if p[4]],
            'm_VectorParams': [{'m_NameIndex': ni(p[0]), 'm_Index': p[6], 'm_ArraySize': p[5], 'm_Type': p[1], 'm_Dim': p[3]} for p in ps if not p[4]]} for n, t, ps in cbs],
        'm_ConstantBufferBindings': [{'m_NameIndex': ni(x[0]), 'm_Index': x[2]} for x in g(1)],
        'm_UAVParams': [{'m_NameIndex': ni(x[0]), 'm_Index': x[2], 'm_OriginalIndex': x[2]} for x in g(3)],
        'm_Samplers': [{'sampler': x[3], 'bindPoint': x[2]} for x in g(4)], 'm_ShaderRequirements': req & 0x7fffffff}


def converter(d):
    f = d['m_ParsedForm']; bl = blobs(d); kw = f['m_KeywordNames']
    novo = C.copiar(d, NO22, S.arvore(48), 'Shader', '')
    for p in novo['m_ParsedForm']['m_PropInfo']['m_Props']:
        if p['m_Type'] == 5: p['m_Type'] = 2        # Integer -> Float
    regs = {}
    for ss, ns in zip(f['m_SubShaders'], novo['m_ParsedForm']['m_SubShaders']):
        for ps, np in zip(ss['m_Passes'], ns['m_Passes']):
            nomes = {i: n for n, i in ps['m_NameIndices']}; usados = {}
            ni = lambda n: usados.setdefault(n, len(usados))
            np['m_HasInstancingVariant'] = np['m_HasProceduralInstancingVariant'] = False
            for pr in PROG:
                g = ps[pr]; subs = []
                com = comuns(g['m_CommonParameters'], nomes)
                for camada, (lista, pars) in enumerate(zip(g['m_PlayerSubPrograms'], g['m_ParameterBlobIndices'])):
                    for sp, pi in zip(lista, pars):
                        chaves = [kw[k] for k in sp['m_KeywordIndices']]
                        if ESTEREO & set(chaves): estat['variante estereo/instancing fora'] += 1; continue
                        l = Leitor(bl[pi]); l.i(); extra = parametros(l)
                        l = Leitor(bl[sp['m_BlobIndex']]); l.i(); tipo = l.i(); est = [l.i() for _ in range(4)]
                        for _ in range(l.i()): l.s()
                        cod = l.d(); mapa = l.i(); canais = (mapa, [(l.i(), l.i()) for _ in range(l.i())])
                        k = cod.find(b'DXBC')
                        if k < 0: raise NotImplementedError('sem DXBC')
                        cod = b'\x01' + cod[1:5] + b'\0' + cod[k:]; k = 6
                        cbs, lig = juntar(com, extra)
                        if TRADUZIDO is not None:
                            t = TRADUZIDO(cod[k:], cbs, lig)
                            if t: cod = cod[:k] + t; estat['traduzido'] += 1
                            else: estat['sem traducao'] += 1
                            k = cod.find(b'DXBC')
                        r = registro(tipo, est, chaves, cod, canais, cbs, lig)
                        subs.append(subprograma(regs.setdefault(r, len(regs)), tipo, sp['m_ShaderRequirements'], chaves, canais, cbs, lig, ni))
                        estat['variantes'] += 1
                np[pr] = {'m_SubPrograms': subs}
            np['m_NameIndices'] = sorted(usados.items())
    tab, corpo, pos = b'', b'', 4 + 8 * len(regs)
    for r in regs: tab += struct.pack('<II', pos, len(r)); corpo += r; pos += len(r)
    cru = struct.pack('<I', len(regs)) + tab + corpo
    c = lz4.block.compress(cru, mode='high_compression', store_size=False)
    novo.update(platforms=[4], offsets=[0], compressedLengths=[len(c)], decompressedLengths=[len(cru)], compressedBlob=list(c), m_ShaderIsBaked=True)
    estat['shaders'] += 1
    return novo
