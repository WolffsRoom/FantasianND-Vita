"""Escreve arquivos serializados (formato 17) e AssetBundles (UnityFS 6) da Unity 2018.2.19f1, com type trees.

Formato 17 e hashes conforme tools/builder do the-drifter-vita (MIT, xob0t)."""
import struct
from functools import lru_cache
import lz4.block
from Crypto.Hash import MD4
from UnityPy.helpers import Tpk
from UnityPy.helpers.TypeTreeHelper import write_typetree, TypeTreeNode
from UnityPy.helpers.UnityVersion import UnityVersion
from UnityPy.streams import EndianBinaryWriter

ALVO = UnityVersion.from_str('2018.2.19f1')
RAIZ = {241: 'AudioMixer', 243: 'AudioMixerGroup', 245: 'AudioMixerSnapshot'}


def achatar(no, nivel=0):
    yield nivel, no
    for f in no.m_Children:
        yield from achatar(f, nivel + 1)


@lru_cache(None)
def arvore(classe):
    no = Tpk.get_typetree_node(classe, ALVO)
    if classe == 243:
        for f in no.m_Children:
            if f.m_Name == 'm_Children': f.m_MetaFlag &= ~0x4000
    return no


def hash_tipo(no, classe):
    h = MD4.new()
    for i, (_, n) in enumerate(achatar(no)):
        t = RAIZ.get(classe, n.m_Type) if i == 0 else n.m_Type
        h.update(t.encode() + n.m_Name.encode())
        h.update(struct.pack('<iiii', n.m_ByteSize, t == 'Array', n.m_Version, n.m_MetaFlag & 0x4000))
    return h.digest()


def bloco_arvore(no):
    nos, txt, pos = bytearray(), bytearray(), {}
    def s(x):
        if x not in pos:
            pos[x] = len(txt); txt.extend(x.encode() + b'\0')
        return pos[x]
    n = 0
    for nivel, c in achatar(no):
        nos += struct.pack('<HBBIIiii', c.m_Version, nivel, c.m_Type == 'Array', s(c.m_Type), s(c.m_Name), c.m_ByteSize, n, c.m_MetaFlag)
        n += 1
    return struct.pack('<ii', n, len(txt)) + bytes(nos) + bytes(txt)


class Arquivo:
    def __init__(self, plataforma=19, com_arvore=True):
        self.plataforma, self.com_arvore = plataforma, com_arvore
        self.externos = []      # (guid16, tipo, caminho)
        self.objetos = []       # (path_id, chave, bytes)
        self.tipos = {}         # chave -> (classe, no, script_ref, script_id, hash)

    def tipo(self, chave, classe, no, script_ref=None, script_id=None):
        if chave not in self.tipos:
            self.tipos[chave] = (classe, no, script_ref, script_id, hash_tipo(no, classe))
        return chave

    def objeto(self, path_id, chave, dados):
        if not isinstance(dados, (bytes, bytearray)):
            w = EndianBinaryWriter(endian='<')
            write_typetree(dados, self.tipos[chave][1], w)
            dados = w.bytes
        self.objetos.append((path_id, chave, bytes(dados)))

    def escrever(self):
        m = bytearray()
        def al():
            m.extend(b'\0' * (-len(m) % 4))
        m += b'2018.2.19f1\0' + struct.pack('<iB', self.plataforma, self.com_arvore)
        usados = {o[1] for o in self.objetos}
        chaves = [k for k in self.tipos if k in usados]
        scripts = sorted({self.tipos[k][2] for k in chaves if self.tipos[k][2]})
        m += struct.pack('<i', len(chaves))
        for k in chaves:
            classe, no, ref, sid, h = self.tipos[k]
            m += struct.pack('<iBh', classe, 0, scripts.index(ref) if ref else -1)
            if classe == 114: m += sid
            m += h
            if self.com_arvore: m += bloco_arvore(no)
        ind = {k: i for i, k in enumerate(chaves)}
        regiao, linhas = bytearray(), []
        for pid, k, d in self.objetos:
            regiao += b'\0' * (-len(regiao) % 8)
            linhas.append((pid, len(regiao), len(d), ind[k])); regiao += d
        m += struct.pack('<i', len(linhas))
        for l in sorted(linhas):
            al(); m += struct.pack('<qIIi', *l)
        m += struct.pack('<i', len(scripts))
        for f, p in scripts:
            m += struct.pack('<i', f); al(); m += struct.pack('<q', p)
        m += struct.pack('<i', len(self.externos))
        for g, t, c in self.externos:
            m += b'\0' + g + struct.pack('<i', t) + c.encode() + b'\0'
        m += b'\0'
        # alinhamento do blob: os campos alinhados contam a partir do inicio do metadado (offset 20 = multiplo de 4)
        ini = max(4096, (20 + len(m) + 15) & ~15)
        cab = struct.pack('>IIII', len(m), ini + len(regiao), 17, ini) + b'\0\0\0\0'
        return cab + bytes(m) + b'\0' * (ini - 20 - len(m)) + bytes(regiao)


def bundle(arquivos, bloco=0x20000, cru=False):
    """arquivos: [(nome, bytes, flags)] -> UnityFS 6 com LZ4 por blocos (ChunkBased)."""
    dados = b''.join(d for _, d, _ in arquivos)
    blocos, corpo = [], []
    for i in range(0, len(dados), bloco):
        p = dados[i:i + bloco]; c = p if cru else lz4.block.compress(p, mode='high_compression', compression=9, store_size=False)
        if len(c) < len(p): blocos.append((len(p), len(c), 3)); corpo.append(c)
        else: blocos.append((len(p), len(p), 0)); corpo.append(p)
    info = bytearray(16) + struct.pack('>i', len(blocos))
    for b in blocos: info += struct.pack('>IIH', *b)
    info += struct.pack('>i', len(arquivos)); pos = 0
    for n, d, f in arquivos:
        info += struct.pack('>qqI', pos, len(d), f) + n.encode() + b'\0'; pos += len(d)
    ci = lz4.block.compress(bytes(info), mode='high_compression', store_size=False)
    corpo = b''.join(corpo)
    pre = b'UnityFS\0' + struct.pack('>I', 6) + b'5.x.x\0' + b'2018.2.19f1\0'
    total = len(pre) + 8 + 12 + len(ci) + len(corpo)
    return pre + struct.pack('>qIII', total, len(ci), len(info), 0x43) + ci + corpo
