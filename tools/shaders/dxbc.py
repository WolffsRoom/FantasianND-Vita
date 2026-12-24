"""Le DXBC (SM4/SM5): assinaturas e instrucoes."""
import struct

OPS = """add and break breakc call callc case continue continuec cut default deriv_rtx deriv_rty discard div dp2 dp3 dp4 else emit
emitthencut endif endloop endswitch eq exp frc ftoi ftou ge iadd if ieq ige ilt imad imax imin imul ine ineg ishl ishr itof label ld ld_ms
log loop lt mad min max customdata mov movc mul ne nop not or resinfo ret retc round_ne round_ni round_pi round_z rsq sample sample_c
sample_c_lz sample_l sample_d sample_b sqrt switch sincos udiv ult uge umul umad umax umin ushr utof xor dcl_resource
dcl_constantbuffer dcl_sampler dcl_indexrange dcl_gsouttopology dcl_gsinprim dcl_maxvertexcount dcl_input dcl_input_sgv dcl_input_siv
dcl_input_ps dcl_input_ps_sgv dcl_input_ps_siv dcl_output dcl_output_sgv dcl_output_siv dcl_temps dcl_indexabletemp dcl_globalflags
reserved lod gather4 sample_pos sample_info""".split()
SM5 = {111: 'hs_decls', 118: 'bufinfo', 119: 'deriv_rtx_coarse', 120: 'deriv_rtx_fine', 121: 'deriv_rty_coarse', 122: 'deriv_rty_fine', 123: 'gather4_c', 124: 'gather4_po',
       125: 'gather4_po_c', 126: 'rcp', 127: 'f32tof16', 128: 'f16tof32', 129: 'uaddc', 130: 'usubb', 131: 'countbits', 132: 'firstbit_hi', 133: 'firstbit_lo', 134: 'firstbit_shi',
       135: 'ubfe', 136: 'ibfe', 137: 'bfi', 138: 'bfrev', 139: 'swapc', 161: 'dcl_resource_raw', 162: 'dcl_resource_structured', 163: 'ld_uav_typed', 165: 'ld_raw', 167: 'ld_structured'}
TIPOS = {0: 'r', 1: 'v', 2: 'o', 3: 'x', 4: 'imm', 6: 's', 7: 't', 8: 'cb', 9: 'icb', 12: 'depth', 13: 'null', 14: 'rasterizer'}


class Oper:
    __slots__ = 'tipo comps mascara swz ind neg abs imm'.split()

    def __repr__(s): return f'{"-" if s.neg else ""}{s.tipo}{s.ind}.{s.mascara or s.swz}{s.imm or ""}'


class Instr:
    __slots__ = 'op sat nz ops off ctl extra'.split()

    def __repr__(s): return f'{s.op}{"_sat" if s.sat else ""} {s.ops}'


def operando(w, p):
    t = w[p]; p += 1; o = Oper(); o.neg = o.abs = False; o.imm = None; o.mascara = o.swz = None; o.ind = []
    o.comps = (0, 1, 4, 0)[t & 3]; tipo = t >> 12 & 255; o.tipo = TIPOS.get(tipo, f'?{tipo}')
    if t & 3 == 2:
        m = t >> 2 & 3
        if m == 0: o.mascara = [i for i in range(4) if t >> 4 + i & 1]
        elif m == 1: o.swz = [t >> 4 + 2 * i & 3 for i in range(4)]
        else: o.swz = [t >> 4 & 3] * 4
    elif t & 3 == 1: o.mascara = [0]; o.swz = [0] * 4
    x = t >> 31
    while x:
        e = w[p]; p += 1; x = e >> 31
        if e & 63 == 1: m = e >> 6 & 255; o.neg, o.abs = bool(m & 1), bool(m & 2)
    if o.tipo == 'imm': n = o.comps; o.imm = list(w[p:p + n]) * (4 if n == 1 else 1); p += n; o.swz = [0, 1, 2, 3]
    for k in range(t >> 20 & 3):
        r = t >> 22 + 3 * k & 7
        if r == 0: o.ind.append((w[p], None)); p += 1
        elif r == 2: q, p = operando(w, p); o.ind.append((0, q))
        elif r == 3: b = w[p]; q, p = operando(w, p + 1); o.ind.append((b, q))
        else: raise NotImplementedError('indice 64')
    return o, p


def assinatura(b):
    n, _ = struct.unpack_from('<II', b); out = []
    for i in range(n):
        no, ix, sv, ct, reg, m, rw = struct.unpack_from('<IIIIIBB', b, 8 + 24 * i)
        out.append(dict(nome=b[no:b.index(b'\0', no)].decode().upper(), idx=ix, sv=sv, tipo=ct, reg=reg, mascara=m, rw=rw))
    return out


class Programa:
    def __init__(s, d):
        d = d[d.index(b'DXBC'):]; n, = struct.unpack_from('<I', d, 28); s.instr = []; s.icb = []; s.decl = []
        for i in range(n):
            o, = struct.unpack_from('<I', d, 32 + 4 * i); k = d[o:o + 4]; t, = struct.unpack_from('<I', d, o + 4); b = d[o + 8:o + 8 + t]
            if k == b'ISGN': s.entrada = assinatura(b)
            elif k == b'OSGN': s.saida = assinatura(b)
            elif k in (b'SHDR', b'SHEX'): w = struct.unpack(f'<{t // 4}I', b)
        s.versao = w[0]; s.estagio = {0: 'fp', 1: 'vp'}.get(w[0] >> 16, w[0] >> 16); p, fim = 2, w[1]
        while p < fim:
            t = w[p]; c = t & 0x7ff; op = SM5.get(c) or (OPS[c] if c < len(OPS) else f'?{c}')
            if op == 'customdata':
                n = w[p + 1]
                if t >> 11 == 3: s.icb = list(w[p + 2:p + n])
                p += n; continue
            q = p + (t >> 24 & 127); i = Instr(); i.op, i.sat, i.nz, i.ctl, i.off, i.ops, i.extra = op, bool(t >> 13 & 1), t >> 18 & 1, t >> 11 & 0x1fff, None, [], []
            p += 1; x = t >> 31
            while x:
                e = w[p]; p += 1; x = e >> 31
                if e & 63 == 1: i.off = [((e >> 9 + 4 * k & 15) ^ 8) - 8 for k in range(3)]
            if op.startswith('dcl_'):
                if op in ('dcl_temps', 'dcl_globalflags', 'dcl_indexabletemp'): i.extra = list(w[p:q])
                else:
                    o, p = operando(w, p); i.ops = [o]; i.extra = list(w[p:q])
                s.decl.append(i)
            else:
                while p < q: o, p = operando(w, p); i.ops.append(o)
                s.instr.append(i)
            p = q
