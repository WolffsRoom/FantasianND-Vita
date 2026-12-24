"""DXBC (SM4) -> Cg do PSP2 (alvo 'gxm') ou HLSL (alvo 'hlsl', para conferir contra o original no PC).

Registros viram float4. Inteiros sao guardados como numero em float e mascaras de comparacao como 1/0; o tipo de cada
componente (F, I, B) e inferido ao longo do programa, porque o DXBC nao o informa."""
import struct
from dxbc import Programa

L = 'xyzw'


class NaoSuporta(Exception): pass


def f32(b): return struct.unpack('<f', struct.pack('<I', b & 0xffffffff))[0]


def lit(b):
    """(texto, tipo) de um imediato de 32 bits."""
    if b == 0: return '0.0', '0'
    if b == 0xffffffff: return '1.0', 'B'
    e = b >> 23 & 255
    if e == 0 and b < 1 << 23: return f'{b}.0', 'I'
    if b >= 0xffff0000: return f'{b - (1 << 32)}.0', 'I'
    v = f32(b)
    if e == 255: return ('-' if b >> 31 else '') + '1e30', 'F'
    t = repr(float(f'{v:.9g}'))
    return (t if '.' in t or 'e' in t else t + '.0'), 'F'


def junta(ts):
    s = {t for t in ts if t != '0'}
    return s.pop() if len(s) == 1 else 'F' if s else '0'


SEM_IN = {'POSITION', 'NORMAL', 'TANGENT', 'COLOR', 'TEXCOORD'}


class Trad:
    def __init__(s, codigo, cbs, lig, alvo, meia=False):
        """cbs: [[nome, tamanho, [(nome, tipo, linhas, colunas, matriz, vetor, offset)]]]; lig: ligacoes do registro."""
        s.p = Programa(codigo); s.alvo = alvo; s.vp = s.p.estagio == 'vp'; s.gxm = alvo == 'gxm'
        s.cb = {}; s.cbnome = {}
        for x in lig:
            if x[1] == 1:
                g = [c for c in cbs if c[0] == x[0]]
                if g: s.cb[x[2]] = g[0]
        s.tex = {x[2]: x for x in lig if x[1] == 0}
        s.dim = {}; s.uso = {}; s.amostras = {}; s.tk = {}; s.icb_uso = False; s.xr = {}
        s.linhas = []; s.nv = 1; s.sombra = set(); s.avisos = set()
        for d in s.p.decl:
            if d.op == 'dcl_resource': s.dim[d.ops[0].ind[0][0]] = d.ctl & 31
            if d.op == 'dcl_indexabletemp': s.xr[d.extra[0]] = d.extra[1]

    # --- constantes
    def var_cb(s, slot, linha, c):
        cb = s.cb.get(slot)
        if cb is None: raise NaoSuporta(f'cbuffer {slot} sem ligacao')
        off = 16 * linha + 4 * c
        for v in cb[2]:
            nome, tp, lin, col, mat, arr, ini = v; n = max(1, arr)
            if mat:
                if ini <= off < ini + 64 * n: d = off - ini; return v, d // 64, d % 64 // 16, d % 16 // 4
            else:
                d = off - ini
                if 0 <= d < 16 * (n - 1) + 4 * col and d % 16 < 4 * col: return v, d // 16, None, d % 16 // 4
        raise NaoSuporta(f'{cb[0]}[{off}] sem variavel')

    def ler_cb(s, o, comps):
        slot = o.ind[0][0]; base, rel = o.ind[1]
        ps = [s.var_cb(slot, base, c) for c in comps]
        for v, *_ in ps: s.uso[(slot, v[0])] = v
        r = s.valor(rel, [0])[0] if rel is not None else None
        def um(v, i, m, cs):
            nome, tp, lin, col, mat, arr, ini = v
            if mat:
                if r is not None: raise NaoSuporta('matriz com indice dinamico')
                return nome + (f'[{i}]' if arr else '') + '.' + ''.join(f'_m{c}{m}' for c in cs)
            t = nome
            if arr: t += f'[(int)({r}) + {i}]' if r is not None else f'[{i}]'
            elif r is not None: raise NaoSuporta('indice dinamico fora de vetor')
            return t if col == 1 else t + '.' + ''.join(L[c] for c in cs)
        if len({(v[0], i, m) for v, i, m, c in ps}) == 1:
            v, i, m, _ = ps[0]; t = um(v, i, m, [c for *_, c in ps])
            if v[3] == 1 and not v[4] and len(comps) > 1: t = f'float{len(comps)}({", ".join([t] * len(comps))})'
        else: t = f'float{len(comps)}({", ".join(um(v, i, m, [c]) for v, i, m, c in ps)})'
        return t

    # --- operandos: (texto, [tipo por componente])
    def valor(s, o, pos, bruto=False):
        if o.tipo == 'imm':
            vs = [lit(o.imm[c]) for c in pos]; txt = [v[0] for v in vs]; ks = [v[1] for v in vs]
            t = txt[0] if len(set(txt)) == 1 and len(txt) == 1 else f'float{len(txt)}({", ".join(txt)})'
        else:
            cs = [o.swz[c] for c in pos] if o.swz else list(pos); sw = '.' + ''.join(L[c] for c in cs)
            if o.tipo == 'cb': t = s.ler_cb(o, cs); ks = ['F'] * len(cs)
            elif o.tipo in 'rvo': n = f'{o.tipo}{o.ind[0][0]}'; t = n + sw; ks = [s.tk.get((n, c), 'F') for c in cs]
            elif o.tipo == 'x': t = f'x{o.ind[0][0]}[{s.indice(o.ind[1])}]' + sw; ks = ['F'] * len(cs)
            elif o.tipo == 'icb': s.icb_uso = True; t = f'icb[{s.indice(o.ind[0])}]' + sw; ks = ['F'] * len(cs)
            else: raise NaoSuporta('operando ' + o.tipo)
        if o.abs: t = f'abs({t})'
        if o.neg: t = f'(-{t})'
        if o.neg and 'B' in ks: ks = ['I' if k == 'B' else k for k in ks]    # -mascara = 1
        return t, ks

    def indice(s, i):
        b, r = i
        return str(b) if r is None else f'(int)({s.valor(r, [0])[0]}) + {b}'

    def grava(s, i, o, expr, ks, n=None):
        if o.tipo == 'null': return
        m = o.mascara
        if i.sat: expr = f'saturate({expr})'
        if o.tipo == 'x': d = f'x{o.ind[0][0]}[{s.indice(o.ind[1])}]'
        elif o.tipo == 'depth': s.linhas.append(f'{s.tab}oDepth = {expr};'); return
        elif o.tipo in 'ro': d = f'{o.tipo}{o.ind[0][0]}'
        else: raise NaoSuporta('destino ' + o.tipo)
        for c, k in zip(m, ks if len(ks) == len(m) else ks * len(m)): s.tk[(d, c)] = k
        if n == 1 and len(m) > 1: expr = f'({expr})' + '.' + 'x' * len(m) if s.alvo == 'hlsl' else f'float{len(m)}({expr})'
        s.linhas.append(f'{s.tab}{d}.{"".join(L[c] for c in m)} = {expr};')

    @property
    def tab(s): return '    ' * s.nv

    def cond(s, i): t, _ = s.valor(i.ops[0], [0]); return f'({t} {"!=" if i.nz else "=="} 0.0)'

    # --- texturas
    def textura(s, i):
        d, uv, t, sm = i.ops[:4]; reg = t.ind[0][0]
        if reg not in s.tex: raise NaoSuporta(f'textura {reg} sem ligacao')
        nome = s.tex[reg][0]; dim = {3: '2D', 5: '3D', 6: 'CUBE'}.get(s.dim[reg])
        if dim is None: raise NaoSuporta(f'dimensao {s.dim[reg]}')
        n = 2 if dim == '2D' else 3; samp = sm.ind[0][0]; s.amostras[nome] = (dim, reg, samp)
        c = s.valor(uv, list(range(n)))[0]
        if i.off and any(i.off): raise NaoSuporta('amostra com offset')
        depth = ('depth' in nome.lower() or 'shadow' in nome.lower()) and nome not in ('_CombineDepthTex', '_DepthOfFieldTex')   # estas duas sao coloridas: profundidade empacotada em RGBA e a imagem desfocada
        if i.op == 'sample_c_lz':
            s.sombra.add(nome); z = s.valor(i.ops[4], [0])[0]
            if s.gxm: e = f'tex{dim}<float>({nome}, float{n + 1}({c}, clamp({z}, 0.0, 0.999999)))'
            else: e = f'{nome}.SampleCmpLevelZero(sampler{nome}, {c}, {z})'
            return s.grava(i, d, e, ['F'], 1)
        if s.gxm:
            q = '<float>' if depth else ''; z4 = f'float4({c}, 0.0, %s)' if n == 2 else f'float4({c}, %s)'
            if i.op == 'sample': e = f'tex{dim}{q}({nome}, {c})'
            elif i.op == 'sample_b': e = f'tex{dim}bias{q}({nome}, {z4 % s.valor(i.ops[4], [0])[0]})'
            elif i.op == 'sample_l': e = f'tex{dim}lod{q}({nome}, {z4 % s.valor(i.ops[4], [0])[0]})'
            else: raise NaoSuporta(i.op)
            if q: return s.grava(i, d, e, ['F'], 1)
        else:
            e = {'sample': f'{nome}.Sample(sampler{nome}, {c})'}.get(i.op) or f'{nome}.Sample{"Bias" if i.op == "sample_b" else "Level"}(sampler{nome}, {c}, {s.valor(i.ops[4], [0])[0]})'
        sw = ''.join(L[t.swz[c]] for c in d.mascara)
        s.grava(i, d, f'({e}).{sw}', ['F'] * len(sw))

    # --- instrucoes
    def instr(s, i):
        op, o = i.op, i.ops; ln = s.linhas
        if op in ('ret',): s.saida(); return
        if op == 'nop': return
        if op == 'if': ln.append(f'{s.tab}if {s.cond(i)} {{'); s.nv += 1; s.pilha.append(dict(s.tk)); return
        if op == 'else': a = s.pilha.pop(); s.pilha.append(dict(s.tk)); s.tk = a; s.nv -= 1; ln.append(f'{s.tab}}} else {{'); s.nv += 1; return
        if op in ('endif', 'endloop', 'endswitch'):
            a = s.pilha.pop() if op != 'endswitch' else {}
            for k, v in a.items(): s.tk[k] = junta([v, s.tk.get(k, '0')])
            s.nv -= 1; ln.append(f'{s.tab}}}'); return
        if op == 'loop':
            s.nl += 1; ln.append(f'{s.tab}for (int l{s.nl} = 0; l{s.nl} < 1024; l{s.nl}++) {{'); s.nv += 1; s.pilha.append(dict(s.tk)); return
        if op == 'break': ln.append(f'{s.tab}break;'); return
        if op == 'breakc': ln.append(f'{s.tab}if {s.cond(i)} break;'); return
        if op == 'discard': ln.append(f'{s.tab}if {s.cond(i)} discard;'); return
        if op.startswith('sample'): return s.textura(i)
        d = o[0]; m = d.mascara or [0]; n = len(m)
        v = lambda k, ps=None: s.valor(o[k], m if ps is None else ps)
        bin_ = {'add': '+', 'mul': '*', 'div': '/', 'iadd': '+'}
        if op in bin_:
            (a, ka), (b, kb) = v(1), v(2); return s.grava(i, d, f'{a} {bin_[op]} {b}', ['I' if op == 'iadd' else 'F'] * n)
        if op in ('mad', 'imad'): return s.grava(i, d, f'{v(1)[0]} * {v(2)[0]} + {v(3)[0]}', ['I' if op == 'imad' else 'F'] * n)
        if op == 'mov': a, k = v(1); return s.grava(i, d, a, k)
        if op in ('dp2', 'dp3', 'dp4'): q = list(range(int(op[2]))); return s.grava(i, d, f'dot({v(1, q)[0]}, {v(2, q)[0]})', ['F'], 1)
        if op in ('max', 'min', 'imax', 'imin', 'umax', 'umin'): return s.grava(i, d, f'{op[-3:]}({v(1)[0]}, {v(2)[0]})', ['I' if len(op) > 3 else 'F'] * n)
        un = {'rsq': 'rsqrt', 'exp': 'exp2', 'log': 'log2', 'sqrt': 'sqrt', 'frc': 'frac', 'round_ni': 'floor', 'round_pi': 'ceil', 'round_ne': 'round', 'round_z': 'trunc',
              'deriv_rtx': 'ddx', 'deriv_rty': 'ddy'}
        if op in un:
            f = un[op]; a = v(1)[0]
            if f == 'trunc': return s.grava(i, d, f'trunc({a})' if not s.gxm else f'sign({a}) * floor(abs({a}))', ['F'] * n)
            if s.vp and f in ('ddx', 'ddy'): raise NaoSuporta('derivada no vertice')
            if f == 'ddy' and s.gxm: s.avisos.add('ddy')
            return s.grava(i, d, f'{f}({a})', ['F'] * n)
        if op == 'rcp': return s.grava(i, d, f'1.0 / {v(1)[0]}', ['F'] * n)
        if op in ('ftoi', 'ftou'): a = v(1)[0]; return s.grava(i, d, f'sign({a}) * floor(abs({a}))' if op == 'ftoi' else f'floor({a})', ['I'] * n)
        if op in ('itof', 'utof'):
            a, k = v(1)
            if 'B' in k: a = f'(-{a})'
            return s.grava(i, d, a, ['F'] * n)
        if op == 'ineg': return s.grava(i, d, f'(-{v(1)[0]})', ['I'] * n)
        cmp = {'lt': '<', 'ge': '>=', 'eq': '==', 'ne': '!=', 'ilt': '<', 'ige': '>=', 'ieq': '==', 'ine': '!=', 'ult': '<', 'uge': '>='}
        if op in cmp:
            (a, ka), (b, kb) = v(1), v(2); f = f'float{n if n > 1 else ""}'
            if op == 'ine' and 'B' in ka + kb and set(ka + kb) - {'B', '0'}: raise NaoSuporta('ine misto')
            return s.grava(i, d, f'{f}(({a}) {cmp[op]} ({b}))', ['B'] * n)
        if op == 'not':
            a, k = v(1)
            if set(k) != {'B'}: raise NaoSuporta('not inteiro')
            return s.grava(i, d, f'1.0 - {a}', ['B'] * n)
        if op in ('and', 'or'):
            (a, ka), (b, kb) = v(1), v(2); A, B = junta(ka), junta(kb)
            if op == 'and':
                if 'B' in (A, B): return s.grava(i, d, f'{a} * {b}', [('B' if x == y == 'B' else y if x == 'B' else x) for x, y in zip(ka, kb)])
                if '0' in (A, B): return s.grava(i, d, a if A == '0' else b, ['0'] * n)
                raise NaoSuporta(f'and {A}{B}')
            if A == B == 'B': return s.grava(i, d, f'max({a}, {b})', ['B'] * n)
            if 'I' not in (A, B) and 'B' not in (A, B): return s.grava(i, d, f'{a} + {b}', ['F'] * n)     # partes ja mascaradas
            raise NaoSuporta(f'or {A}{B}')
        if op == 'movc':
            (c, _), (a, ka), (b, kb) = v(1), v(2), v(3)
            return s.grava(i, d, f'({c} != 0.0) ? {a} : {b}' if s.alvo == 'hlsl' or n == 1 else f'lerp({b}, {a}, float{n}({c} != 0.0))', [junta(x) for x in zip(ka, kb)])
        if op == 'sincos':
            a = s.valor(o[2], (o[0].mascara or o[1].mascara))[0] if o[0].tipo != 'null' else None
            t = []
            for k, f in ((0, 'sin'), (1, 'cos')):
                if o[k].tipo != 'null': q = len(o[k].mascara); nm = f't{len(s.linhas)}_{f}'; ln.append(f'{s.tab}float{q if q > 1 else ""} {nm} = {f}({s.valor(o[2], o[k].mascara)[0]});'); t.append((k, nm, q))
            for k, nm, q in t: s.grava(i, o[k], nm, ['F'] * q)
            return
        if op in ('imul', 'umul'):
            if o[0].tipo != 'null': raise NaoSuporta('imul alto')
            m = o[1].mascara; return s.grava(i, o[1], f'{s.valor(o[2], m)[0]} * {s.valor(o[3], m)[0]}', ['I'] * len(m))
        if op == 'ishl': return s.grava(i, d, f'{v(1)[0]} * exp2({v(2)[0]})', ['I'] * n)
        raise NaoSuporta(op)

    def sem(s, e, entrada):
        """semantica no alvo, ou None para nao declarar."""
        n, k = e['nome'], e['idx']
        if e['sv'] == 1 or n == 'SV_POSITION':
            if s.vp and not entrada: return 'POSITION' if s.gxm else 'SV_POSITION'
            if not s.vp and entrada: return ('WPOS' if s.gxm else 'SV_POSITION')
        if n in ('SV_TARGET',): return f'COLOR{k}' if s.gxm else f'SV_Target{k}'
        if n == 'SV_DEPTH': return 'DEPTH' if s.gxm else 'SV_Depth'
        if n == 'SV_ISFRONTFACE':
            if s.gxm: return 'FACE'
            raise NaoSuporta('face')
        if n == 'TEXCOOR': n = 'TEXCOORD'      # erro de digitacao em shaders do jogo; o PC aceita qualquer nome
        if s.gxm and n in ('NORMAL', 'TANGENT') and not (s.vp and entrada): return 'TEXCOORD9' if n == 'NORMAL' else 'TEXCOORD8'
        if n not in SEM_IN: raise NaoSuporta('semantica ' + n)
        if n == 'TEXCOORD' and not (s.vp and entrada) and k > 9 and s.gxm: raise NaoSuporta(f'TEXCOORD{k}')
        return f'{n}{k}' if n in ('TEXCOORD', 'COLOR') or k else n

    def saida(s):
        for e, nome, m in s.outs:
            if e['nome'] == 'SV_DEPTH': s.linhas.append(f'{s.tab}O.{nome} = oDepth;')
            else: s.linhas.append(f'{s.tab}O.{nome} = o{e["reg"]}{m};')
        s.linhas.append(f'{s.tab}return O;')

    def gerar(s):
        T = lambda n: 'float' + (str(n) if n > 1 else ''); s.pilha = []; s.nl = 0
        ent, s.outs, si, so = [], [], [], []
        for lista, entrada in ((s.p.entrada, True), (s.p.saida, False)):
            for e in lista:
                cs = [c for c in range(4) if e['mascara'] >> c & 1]; nome = f'{e["nome"]}{e["idx"]}'.replace('SV_', 'S'); sm = s.sem(e, entrada)
                if s.gxm and entrada and not e['rw']: continue
                m = '' if e['nome'] == 'SV_DEPTH' else '.' + ''.join(L[c] for c in cs)
                (si if entrada else so).append(f'    {T(len(cs))} {nome} : {sm};')
                if entrada: ent.append(f'    v{e["reg"]}{m} = I.{nome};' if e['nome'] != 'SV_ISFRONTFACE' else f'    v{e["reg"]}{m} = I.{nome} > 0.0 ? 1.0 : 0.0;')
                else: s.outs.append((e, nome, m))
        regs = sorted({x['reg'] for x in s.p.entrada if x['rw'] or not s.gxm}); s.linhas = []
        for i in s.p.instr: s.instr(i)
        if s.p.instr[-1].op != 'ret': s.saida()
        corpo = s.linhas; nt = max([d.extra[0] for d in s.p.decl if d.op == 'dcl_temps'], default=0)
        cab = []
        if s.gxm:
            for (sl, n), v in sorted(s.uso.items()):
                _, tp, lin, col, mat, arr, ini = v
                cab.append(f'uniform {"float4x4" if mat else "float" if col == 1 else "float4"} {n}{f"[{arr}]" if arr else ""};')
            for n, (dim, r, sp) in sorted(s.amostras.items(), key=lambda x: x[1][1]): cab.append(f'uniform sampler{dim} {n} : TEXUNIT{r};')
        else:
            for sl in sorted({k[0] for k in s.uso}):
                cab.append(f'cbuffer cb{sl} : register(b{sl}) {{')
                for (q, n), v in sorted(s.uso.items(), key=lambda x: x[1][6]):
                    if q == sl:
                        _, tp, lin, col, mat, arr, ini = v
                        cab.append(f'    {"float4x4" if mat else T(col)} {n}{f"[{arr}]" if arr else ""} : packoffset(c{ini // 16}{"." + L[ini % 16 // 4] if ini % 16 else ""});')
                cab.append('};')
            for n, (dim, r, sp) in s.amostras.items():
                cab.append(f'{dict([("2D", "Texture2D"), ("3D", "Texture3D"), ("CUBE", "TextureCube")])[dim]} {n} : register(t{r}); {"SamplerComparisonState" if n in s.sombra else "SamplerState"} sampler{n} : register(s{sp});')
        if s.icb_uso:
            v = [lit(b)[0] for b in s.p.icb]; k = len(v) // 4
            cab.append(f'static const float4 icb[{k}] = {{ ' + ', '.join(f'float4({", ".join(v[4 * j:4 * j + 4])})' for j in range(k)) + ' };')
        if s.gxm: cab.insert(0, '#pragma warning (disable:7203)')
        t = cab + (['struct Ent {'] + si + ['};'] if si else []) + ['struct Sai {'] + so + ['};']
        t += [f'Sai main({"Ent I" if si else ""}) {{', '    Sai O;']
        z = ' = float4(0.0, 0.0, 0.0, 0.0)'
        t += [f'    float4 v{r}{z};' for r in regs] + ent
        t += [f'    float4 r{r}{z};' for r in range(nt)] + [f'    float4 o{r}{z};' for r in sorted({e["reg"] for e in s.p.saida if e['nome'] != 'SV_DEPTH'})]
        if any(e['nome'] == 'SV_DEPTH' for e in s.p.saida): t.append('    float oDepth = 0.0;')
        t += [f'    float4 x{k}[{n}];' for k, n in s.xr.items()]
        return '\n'.join(t + corpo + ['}', ''])
