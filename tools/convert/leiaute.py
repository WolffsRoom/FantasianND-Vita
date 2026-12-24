"""Layout de cada script como a 2018.2.19f1 o serializa, tirado das DLLs finais. Com ele os bundles podem ir sem type trees."""
import functools
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
from UnityPy.helpers.TypeTreeHelper import TypeTreeNode
import serial18 as S

DLLS = "/root/w/player960/F_Data/Managed"
TAM = {'int': 4, 'unsigned int': 4, 'float': 4, 'SInt64': 8, 'UInt64': 8, 'double': 8, 'UInt8': 1, 'SInt8': 1, 'bool': 1, 'char': 1, 'SInt16': 2, 'UInt16': 2, 'long long': 8, 'unsigned long long': 8, 'short': 2, 'unsigned short': 2}
VER = {'AnimationCurve': 2, 'Keyframe': 3, 'Rectf': 2, 'BitField': 2, 'Gradient': 2}
_g = [None]


def gerador():
    if _g[0] is None: _g[0] = TypeTreeGenerator('2018.2.19f1'); _g[0].load_local_dll_folder(DLLS)
    return _g[0]


def medidas(no):
    L = []
    def novo(l, t, nome, f): L.append(TypeTreeNode(m_Level=l, m_Type=t, m_Name=nome, m_ByteSize=0, m_Version=VER.get(t, 1), m_MetaFlag=f, m_Index=len(L)))
    for l, n in S.achatar(no):
        t = n.m_Type
        if t == 'string' and n.m_Children and n.m_Children[0].m_Children[1].m_Type != 'char': t = 'vector'
        novo(l, 'MonoBehaviour' if l == 0 else t, n.m_Name, n.m_MetaFlag | (0x4000 if l == 1 and n.m_Name == 'm_Enabled' else 0))
        if t == 'string' and not n.m_Children: novo(l + 1, 'Array', 'Array', 0x4000); novo(l + 2, 'int', 'size', 0); novo(l + 2, 'char', 'data', 0)
    r = TypeTreeNode.from_list(L)
    def f(n):
        t = [f(c) for c in n.m_Children]
        if n.m_Type in ('Array', 'TypelessData'): n.m_ByteSize = -1
        elif not t: n.m_ByteSize = TAM.get(n.m_Type, 4)
        else: n.m_ByteSize = -1 if -1 in t or any(c.m_MetaFlag & 0x4000 for c in n.m_Children) else sum(t)
        return n.m_ByteSize
    f(r); return r


@functools.lru_cache(None)
def arvore(asm, ns, cl):
    return medidas(gerador().get_nodes_up(asm, f'{ns}.{cl}' if ns else cl))


EQ = {'SInt32': 'int', 'UInt32': 'unsigned int', 'long long': 'SInt64', 'unsigned long long': 'UInt64', 'bool': 'UInt8', 'short': 'SInt16', 'unsigned short': 'UInt16', 'staticvector': 'vector'}


def forma(no, cam=''):
    """Lista (caminho, tipo, alinha) para comparar layouts; ignora nomes de tipo de struct."""
    out = []
    for c in no.m_Children:
        k = f'{cam}.{c.m_Name}'; t = EQ.get(c.m_Type, c.m_Type)
        if t.startswith('PPtr<'): out.append((k, 'PPtr')); continue
        if t == 'string': out.append((k, 'string')); continue
        out.append((k, 'S' if c.m_Children else t)); out += forma(c, k)
    return out


@functools.lru_cache(None)
def hash_layout(asm, ns, cl):
    """Hash do layout, usado em tres lugares que a engine compara: tipo no arquivo, MonoScript.m_PropertiesHash e scriptHashes."""
    import converter as C, substitutos as T
    if asm == T.ASM and ns == T.NS: return S.hash_tipo(T.arvore(cl), 114)
    if asm.startswith('Rewired') or ns.startswith('Rewired'): return None
    try: return S.hash_tipo(C.no_script(arvore(asm, ns, cl)), 114)
    except Exception: return None


def em_dict(h): return {f'bytes[{i}]': b for i, b in enumerate(h)}
