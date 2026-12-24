"""Shader da 2022.3 (D3D11) -> Shader da 2018.2 para PSP2: cada variante e traduzida de DXBC para Cg (gxm/traduz.py),
compilada pelo psp2cgc e embrulhada com as ligacoes tiradas da tabela de parametros do GXP.
O formato do registro e das ligacoes segue o tools/builder do the-drifter-vita (MIT, xob0t)."""
import collections, hashlib, json, struct, sys
from pathlib import Path
import lz4.block
import serial18 as S, converter as C, sombras as Z
sys.path += ['/root/w/gxm', '/root/w/drifter/tools/builder']
from gxp import params

GPU = {'progVertex': 26, 'progFragment': 27}
CANAL = {11: (0, 0), 9: (1, 1), 13: (2, 9), 6: (3, 3), 15: (3, 3)}     # semantica do GXP -> (canal, componente) da Unity
DIM = {'2D': 2, '3D': 3, 'CUBE': 4}
PROGRAMA = None     # (dxbc, cbs, lig) -> (gxp, {uniforme: (matriz, colunas, vetor)}, {sampler: dimensao}) ou None
estat = collections.Counter()
faltas = collections.defaultdict(set)
SEM_COPIA = {'Fantasian/PostEffect/FogPrepass'}


def ligacoes(g, uni, dims):
    canais, vet, mat, tex, nomes = [], [], [], [], []
    ps = params(g)
    for p in ps:
        if p['cat'] == 'attr': canais.append((4 + p['semidx'], 5 + p['semidx']) if p['sem'] == 14 else CANAL[p['sem']])
    for p in reversed(ps):
        if p['cat'] == 'uniform':
            i = len(nomes); nomes.append(p['name']); m, col, arr = uni[p['name']]
            (mat if m else vet).append(dict(name=p['name'], index=i, arr=arr if arr > 1 else 0, cols=4 if m or col > 1 else 1))
        elif p['cat'] == 'sampler': tex.append(dict(name=p['name'], index=p['res'], dim=DIM[dims[p['name']]]))
        elif p['cat'] != 'attr': raise ValueError(p)
    canais = list(dict.fromkeys(canais))
    return dict(canais=canais, mapa=sum(1 << c for c, _ in canais), vet=vet, mat=mat, tex=tex, nomes=nomes)


def registro(tipo, chaves, g, b):
    extra = b''.join(struct.pack('<II', 0, len(n) + 1) + n.encode() + b'\0' for n in b['nomes'])
    cod = struct.pack('<III', b['mapa'], len(g), len(extra)) + g + extra
    o = struct.pack('<Ii4I', Z.VERSAO, tipo, 0, 0, 0, 0) + struct.pack('<I', len(chaves)) + b''.join(Z.txt(k) for k in chaves)
    o += struct.pack('<I', len(cod)) + cod + b'\0' * (-len(cod) % 4)
    o += struct.pack('<II', b['mapa'], len(b['canais'])) + b''.join(struct.pack('<ii', *c) for c in b['canais']) + struct.pack('<III', 1, 0, 0)
    o += struct.pack('<I', len(b['vet']) + len(b['mat']))
    for k, m in ((b['vet'], 0), (b['mat'], 1)):
        for c in k: o += Z.txt(c['name']) + struct.pack('<6i', 0, 4 if m else 1, c['cols'], m, c['arr'], c['index'])
    o += struct.pack('<II', 0, len(b['tex']))
    for t in b['tex']: o += Z.txt(t['name']) + struct.pack('<4i', 0, t['index'], t['index'], 2 * t['dim'])
    return o


def subprograma(ib, tipo, chaves, b, ni):
    frag = tipo == 27
    return {'m_BlobIndex': ib, 'm_Channels': {'m_Channels': [] if frag else [{'source': a, 'target': c} for a, c in b['canais']], 'm_SourceMap': 0 if frag else b['mapa']},
        'm_KeywordIndices': [ni(k) for k in chaves], 'm_ShaderHardwareTier': 3, 'm_GpuProgramType': tipo,
        'm_VectorParams': [{'m_NameIndex': ni(v['name']), 'm_Index': v['index'], 'm_ArraySize': v['arr'], 'm_Type': 0, 'm_Dim': v['cols']} for v in b['vet']],
        'm_MatrixParams': [{'m_NameIndex': ni(v['name']), 'm_Index': v['index'], 'm_ArraySize': v['arr'], 'm_Type': 0, 'm_RowCount': 4} for v in b['mat']],
        'm_TextureParams': [{'m_NameIndex': ni(t['name']), 'm_Index': t['index'], 'm_SamplerIndex': t['index'], 'm_MultiSampled': False, 'm_Dim': t['dim']} for t in b['tex']],
        'm_BufferParams': [], 'm_ConstantBuffers': [], 'm_ConstantBufferBindings': [], 'm_UAVParams': [], 'm_Samplers': [], 'm_ShaderRequirements': 227}


def converter(d):
    f = d['m_ParsedForm']; bl = Z.blobs(d); kw = f['m_KeywordNames']; nome = f['m_Name']
    novo = C.copiar(d, Z.NO22, S.arvore(48), 'Shader', '')
    for p in novo['m_ParsedForm']['m_PropInfo']['m_Props']:
        if p['m_Type'] == 5: p['m_Type'] = 2
    regs = {}
    for ss, ns in zip(f['m_SubShaders'], novo['m_ParsedForm']['m_SubShaders']):
        for ps, np in zip(ss['m_Passes'], ns['m_Passes']):
            nomes = {i: n for n, i in ps['m_NameIndices']}; usados = {}; ni = lambda n: usados.setdefault(n, len(usados))
            np['m_HasInstancingVariant'] = np['m_HasProceduralInstancingVariant'] = False
            achou = {}
            for pr in Z.PROG:
                g = ps[pr]; achou[pr] = []; com = Z.comuns(g['m_CommonParameters'], nomes)
                for lista, pars in zip(g['m_PlayerSubPrograms'], g['m_ParameterBlobIndices']):
                    for sp, pi in zip(lista, pars):
                        chaves = [kw[k] for k in sp['m_KeywordIndices']]
                        if Z.ESTEREO & set(chaves): continue
                        l = Z.Leitor(bl[pi]); l.i(); extra = Z.parametros(l)
                        l = Z.Leitor(bl[sp['m_BlobIndex']]); l.i(); l.i(); [l.i() for _ in range(4)]
                        for _ in range(l.i()): l.s()
                        cod = l.d(); cbs, lig = Z.juntar(com, extra)
                        r = PROGRAMA(cod[cod.find(b'DXBC'):], cbs, lig) if pr in GPU else None
                        if r is None: faltas[nome].add(pr); estat['variante sem programa'] += 1; continue
                        achou[pr].append((chaves, r[0], ligacoes(*r)))
            # ou os dois estagios, ou nenhum: um passo pela metade nao desenha
            vivo = achou['progVertex'] and achou['progFragment'] and not (achou['progGeometry'] or ps['progHull']['m_PlayerSubPrograms'] and any(ps['progHull']['m_PlayerSubPrograms']))
            for pr in Z.PROG:
                subs = []
                for chaves, g, b in achou[pr] if vivo and pr in GPU else []:
                    k = regs.setdefault(registro(GPU[pr], chaves, g, b), len(regs))
                    for q in ('vet', 'mat', 'tex'):
                        for x in b[q]: ni(x['name'])
                    subs.append(subprograma(k, GPU[pr], chaves, b, ni)); estat['variantes'] += 1
                np[pr] = {'m_SubPrograms': subs}
            np['m_NameIndices'] = sorted(usados.items())
    if novo['m_ParsedForm']['m_Name'] in SEM_COPIA:      # o GrabPass sai; o fragmento le o proprio pixel (FRAGCOLOR), ver gxm/pixel_atual.py
        for ns in novo['m_ParsedForm']['m_SubShaders']: ns['m_Passes'] = [q for q in ns['m_Passes'] if q['m_Type'] != 2]
    tab, corpo, pos = b'', b'', 4 + 8 * len(regs)
    for r in regs: tab += struct.pack('<II', pos, len(r)); corpo += r; pos += len(r)
    cru = struct.pack('<I', len(regs)) + tab + corpo; c = lz4.block.compress(cru, mode='high_compression', store_size=False)
    novo.update(platforms=[10], offsets=[0], compressedLengths=[len(c)], decompressedLengths=[len(cru)], compressedBlob=list(c), m_ShaderIsBaked=True)
    estat['shaders'] += 1
    return novo


def usar_cache():
    """PROGRAMA a partir do que gxm/compila.py ja compilou."""
    global PROGRAMA
    import compila
    def prog(cod, cbs, lig):
        t = compila.T.get((cod, repr(cbs), repr(lig), 'gxm'))
        if not t: return None
        b = Path(compila.D + compila.h(t[0]) + ('v' if t[1] == 'progVertex' else 'f') + '.gxp')
        return (b.read_bytes(), t[3], t[4]) if b.exists() else None
    PROGRAMA = prog
