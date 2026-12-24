"""Classes nativas que o player PSP2 nao tem (VideoModule vazio): viram MonoBehaviour do Fantasian.UnityCompat.
O objeto mantem o path ID, entao quem aponta para ele nao muda. O MonoScript entra no mesmo arquivo."""
from UnityPy.helpers.TypeTreeHelper import TypeTreeNode
import serial18 as S

ASM, NS = 'Fantasian.UnityCompat.dll', 'Fantasian.Video'
CAMPOS = {
    'VideoPlayer': [('PPtr<$VideoClip>', 'm_VideoClip'), ('PPtr<$RenderTexture>', 'm_TargetTexture'), ('PPtr<$Renderer>', 'm_TargetMaterialRenderer'),
                    ('int', 'm_RenderMode'), ('int', 'm_AudioOutputMode'), ('float', 'm_PlaybackSpeed'), ('UInt8', 'm_PlayOnAwake'), ('UInt8', 'm_Looping')],
    'VideoClip': [('unsigned int', 'videoWidth'), ('unsigned int', 'videoHeight'), ('double', 'videoLength'), ('double', 'videoFrameRate'), ('string', 'videoPath')],
}
SCRIPT = {'VideoPlayer': 0x46414E01, 'VideoClip': 0x46414E02}
VIDEOS = {}         # Movie/<nome>.mp4 -> bytes do video original do bundle em conversao


def _no(t, nome, nivel, L):
    al = 0x4000 if t in ('UInt8', 'string') else 0
    def novo(l, t, n, tam, f=0): L.append(TypeTreeNode(m_Level=l, m_Type=t, m_Name=n, m_ByteSize=tam, m_Version=1, m_MetaFlag=f, m_Index=len(L)))
    if t.startswith('PPtr'): novo(nivel, t, nome, 12); novo(nivel + 1, 'int', 'm_FileID', 4); novo(nivel + 1, 'SInt64', 'm_PathID', 8)
    elif t == 'string': novo(nivel, t, nome, -1); novo(nivel + 1, 'Array', 'Array', -1, 0x4000); novo(nivel + 2, 'int', 'size', 4); novo(nivel + 2, 'char', 'data', 1)
    else: novo(nivel, t, nome, 8 if t == 'double' else 1 if t == 'UInt8' else 4, al)


def arvore(classe):
    L = []
    L.append(TypeTreeNode(m_Level=0, m_Type='MonoBehaviour', m_Name='Base', m_ByteSize=-1, m_Version=1, m_MetaFlag=0, m_Index=0))
    for t, n in [('PPtr<GameObject>', 'm_GameObject'), ('UInt8', 'm_Enabled'), ('PPtr<MonoScript>', 'm_Script'), ('string', 'm_Name')] + CAMPOS[classe]: _no(t, n, 1, L)
    return TypeTreeNode.from_list(L)


def monoscript(a, t):
    s = SCRIPT[t]; cl = t
    if not any(o[0] == s for o in a.objetos):
        k = a.tipo((115,), 115, S.arvore(115))
        a.objeto(s, k, dict(m_Name=cl, m_ExecutionOrder=0, m_PropertiesHash={f'bytes[{i}]': b for i, b in enumerate(S.hash_tipo(arvore(cl), 114))}, m_ClassName=cl, m_Namespace=NS, m_AssemblyName=ASM, m_IsEditorScript=False))


def gravar(a, t, pid, d, fid=0):
    """a: serial18.Arquivo; d: arvore original; fid: onde esta o MonoScript (0 = neste arquivo, e entao ele e criado)."""
    s = SCRIPT[t]; cl = t
    if fid == 0: monoscript(a, t)
    nulo = {'m_FileID': 0, 'm_PathID': 0}
    if t == 'VideoClip':
        v = {'videoWidth': d['Width'], 'videoHeight': d['Height'], 'videoFrameRate': d['m_FrameRate'], 'videoLength': d['m_FrameCount'] / d['m_FrameRate'], 'videoPath': f"Movie/{d['m_Name']}.mp4", 'm_GameObject': nulo, 'm_Enabled': 1, 'm_Name': d['m_Name']}
        VIDEOS[v['videoPath']] = d['m_ExternalResources']
    else: v = {n: d[n] for _, n in CAMPOS[t]} | {'m_GameObject': d['m_GameObject'], 'm_Enabled': d['m_Enabled'], 'm_Name': ''}
    v['m_Script'] = {'m_FileID': fid, 'm_PathID': s}
    k = a.tipo((114, fid, s), 114, arvore(t), (fid, s), S.MD4.new((cl + NS + ASM).encode()).digest())
    a.objeto(pid, k, v)
