"""Converte data.unity3d (globais, resources, level0) e monta o player Win64 Mono da 2018.2.19f1."""
import sys, os, json, shutil, glob, re
sys.path.insert(0, '/root/w/conv')
import UnityPy, substitutos as T, pacote as P, converter as C, serial18 as S, sombras
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
from UnityPy.helpers.TypeTreeHelper import TypeTreeNode
OUT = os.environ.get('SAIDA', '/root/w/player/'); DATA = OUT + 'F_Data/'
V = '/root/w/u18/PlaybackEngines/windowsstandalonesupport/Variations/win64_nondevelopment_mono/'
D = '/root/w/dll/'
if os.environ.get('TRAD'):
    sys.path.insert(0, '/root/w/gxm'); import compila
    def _tr(c, a, b):
        v = compila.T.get((c, repr(a), repr(b), 'hlsl')); f = v and compila.D + compila.h(v[0]) + 'd.dxbc'
        return open(f, 'rb').read() if f and os.path.exists(f) else None
    sombras.TRADUZIDO = _tr
TAM = {'int': 4, 'unsigned int': 4, 'float': 4, 'SInt64': 8, 'UInt64': 8, 'double': 8, 'UInt8': 1, 'SInt8': 1, 'bool': 1, 'char': 1, 'SInt16': 2, 'UInt16': 2, 'long long': 8, 'unsigned long long': 8, 'short': 2, 'unsigned short': 2}
VER = {'AnimationCurve': 2, 'Keyframe': 3, 'Rectf': 2, 'BitField': 2, 'Gradient': 2, 'AABB': 1, 'Hash128': 1}

def medidas(no):
    """A arvore gerada a partir das DLLs vem sem tamanhos e versoes."""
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
        if n.m_Type == 'Array' or n.m_Type == 'TypelessData': n.m_ByteSize = -1
        elif not t: n.m_ByteSize = TAM.get(n.m_Type, 4)
        else: n.m_ByteSize = -1 if -1 in t or any(c.m_MetaFlag & 0x4000 for c in n.m_Children) else sum(t)
        return n.m_ByteSize
    f(r); return r

def mesclar(d, molde, faltas, cam=''):
    for k in d:
        if cam + '.' + k in faltas: d[k] = molde[k]
        elif isinstance(d[k], dict) and isinstance(molde.get(k), dict): mesclar(d[k], molde[k], faltas, cam + '.' + k)

def fora(nome, ns, asm): return asm.startswith('Rewired') or ns.startswith('Rewired') or nome == 'RewiredTest'

PSP2 = 'psp2' in sys.argv
if PSP2:
    import sombras_gxm as G
    sys.path.insert(0, '/root/w/gxm'); G.usar_cache(); OUT = '/root/w/psp2/'; DATA = OUT + 'Media/'


def tabela_scripts():
    """scriptHashes: identidade do script -> hash do layout. A engine recusa bundle sem type tree cujo script nao esteja aqui."""
    import pickle, leiaute
    vistos = {}
    for t in pickle.load(open('/root/w/conv/indice.pkl', 'rb')).values():
        for asm, ns, cl in t[3].values(): vistos[(asm, ns, cl)] = 1
    out = {S.MD4.new((cl + ns + asm).encode()).digest(): leiaute.hash_layout(asm, ns, cl) for asm, ns, cl in vistos}
    out = {a: h for a, h in out.items() if h}; q = leiaute.em_dict
    print('scriptHashes', len(out), 'de', len(vistos)); return [(q(a), q(b)) for a, b in sorted(out.items(), key=lambda x: P.struct.unpack('<QQ', x[0]))]


def dados(plataforma=30 if PSP2 else 19):
    e = UnityPy.load('/root/w/menu/b/data.unity3d'); g = TypeTreeGenerator('2022.3.30f1'); g.load_local_dll_folder(D + 'orig'); e.typetree_generator = g
    fs = list(e.files.values())[0].files
    molde = {o.type.name: o.read_typetree() for o in list(UnityPy.load('/root/w/nh/Media/globalgamemanagers').files.values())[0].objects.values() if o.type.name not in ('UnityConnectSettings',)}
    orig = {}
    for n, s in fs.items():
        if not hasattr(s, 'objects'): continue
        for o in s.objects.values():
            if o.type.name == 'MonoScript': 
                d = o.read_typetree(); orig[(n.lower(), o.path_id)] = (d['m_AssemblyName'], d['m_Namespace'], d['m_ClassName'])
        P.registrar_scripts(n, s)
    ref = {}
    if PSP2:    # shaders internos da engine: os que a propria Unity 2018.2.19f1 compilou para o PSP2
        ref = {p: o.read_typetree() for p, o in list(UnityPy.load('/root/w/nh/Media/Resources/unity_builtin_extra').files.values())[0].objects.items() if o.type.name == 'Shader'}
    managed = sorted(os.path.basename(f) for f in glob.glob(DATA + 'Managed/*.dll'))
    engine = [m for m in managed if m.startswith('UnityEngine') and m not in ('UnityEngine.UI.dll',) ]
    user = ['UnityEngine.UI.dll', 'Unity.TextMeshPro.dll', 'BytesHelper.dll', 'DOTween.dll', 'Fantasian.Controles.dll', 'Fantasian.Firstpass.dll', 'Fantasian.Game.dll', 'Fantasian.UnityCompat.dll', 'Fantasian.Diag.dll']
    if PSP2:
        engine = [x for x in molde['MonoManager']['m_AssemblyNames'] if x.startswith('UnityEngine') and x not in ('UnityEngine.UI.dll', 'UnityEngine.Timeline.dll', 'UnityEngine.Networking.dll')]; user = user[:-1]
    rel = {}
    for n, s in fs.items():
        if not hasattr(s, 'objects'): continue
        a = S.Arquivo(plataforma)
        for x in s.externals:
            b = x.path.lower()
            a.externos.append((P.FIXOS.get(b, b'\0' * 16), x.type, b if b in P.FIXOS else x.path))
        if n == 'globalgamemanagers.assets':
            for t in T.SCRIPT: T.monoscript(a, t)
        for pid, o in s.objects.items():
            t, v = o.type.name, o.type.value
            if t in C.NAO_EXISTE or t == 'VFXManager': continue
            if v == 114:
                fid, spid = P.struct.unpack_from('<iq', o.get_raw_data(), 16)
                dono = n if fid == 0 else s.externals[fid - 1].path.split('/')[-1]
                k0 = (dono.lower(), spid)
                if k0 not in orig: rel['sem script'] = rel.get('sem script', 0) + 1; continue
                asm0, ns, cl = orig[k0]
                if fora(cl, ns, asm0): rel['rewired fora'] = rel.get('rewired fora', 0) + 1; continue
                asm = C.assembly(asm0); vazio = cl == 'PackIdTable'    # vira StreamingAssets/pacotes.bin (pacotes.py)
                try: no = medidas(g.get_nodes_up(asm0, ns + '.' + cl if ns else cl))
                except Exception as x: rel.setdefault('sem arvore', set()).add((cl, str(x)[:60])); continue
                try: d = o.read_typetree(no)
                except Exception as x: rel.setdefault('nao leu', set()).add((cl, str(x)[:80])); continue
                if vazio: d['bundleData'] = []
                if d.get('m_Name') in ('VoiceInfoTable', 'SoundTuneInfoTable'): d['items'] = []    # viram StreamingAssets/sons.bin (sons.py)
                k = a.tipo((114, fid, spid), 114, C.no_script(no), (fid, spid), S.MD4.new((cl + ns + asm).encode()).digest())
                a.objeto(pid, k, {**{c.m_Name: C.vazio(c) for c in a.tipos[k][1].m_Children}, **d}); continue
            no = o._get_typetree_node(); d = o.read_typetree(no)
            if t in T.SCRIPT: T.gravar(a, t, pid, d, [x[2] for x in a.externos].index('globalgamemanagers.assets') + 1); continue
            if t == 'MonoScript':
                if fora(d['m_ClassName'], d['m_Namespace'], d['m_AssemblyName']) or d['m_AssemblyName'].startswith('com.rlabrecque') : continue
                d['m_AssemblyName'] = C.assembly(d['m_AssemblyName'])
            if t == 'Shader': d = ref[pid] if n == 'unity_builtin_extra' and pid in ref else (G if PSP2 else sombras).converter(d)
            else:
                antes = dict(C.faltando); d = C.converter(t, v, d, no)
                if n == 'globalgamemanagers' and t in molde:
                    fal = {k[len(t):] for k in C.faltando if k.startswith(t + '.') and C.faltando[k] != antes.get(k, 0) and '[]' not in k}
                    mesclar(d, molde[t], fal)
            if t == 'BuildSettings':
                d.update(m_Version='2018.2.19f1', m_GraphicsAPIs=[12 if PSP2 else 2], scenes=['Assets/App/Scenes/BootScene.unity'], enabledVRDevices=[], preloadedPlugins=[], scriptHashes=tabela_scripts(), isDebugBuild=False, buildTags=[])
                d['runtimeClassHashes'] = [(c, {f'bytes[{i}]': x for i, x in enumerate(bytes.fromhex(P.HASH[c]) if c in P.HASH else S.hash_tipo(S.arvore(c), c))}) for c, _ in molde[t]['runtimeClassHashes'] if c != 114]
            if t == 'MonoManager':
                vivos = [p for p in d['m_Scripts'] if (q := orig.get(((s.externals[p['m_FileID'] - 1].path if p['m_FileID'] else n).lower(), p['m_PathID']))) and not fora(q[2], q[1], q[0]) and not q[0].startswith('com.rlab')]
                vivos += [{'m_FileID': [x[2] for x in a.externos].index('globalgamemanagers.assets') + 1, 'm_PathID': x} for x in T.SCRIPT.values()]
                d.update(m_Scripts=vivos, m_AssemblyNames=engine + user, m_AssemblyTypes=[2] * len(engine) + [16] * len(user))
            if t == 'GraphicsSettings':
                d['m_LegacyDeferred'] = {'m_Mode': 0, 'm_Shader': {'m_FileID': 0, 'm_PathID': 0}}
                d['m_ShaderDefinesPerShaderCompiler'] = [{'shaderPlatform': 10 if PSP2 else 4, **{f'defines_Tier{i}': [71438600 if PSP2 else 147179008] for i in (1, 2, 3)}}]
            if t == 'QualitySettings' and PSP2:
                for q in d['m_QualitySettings']: q.update(asyncUploadBufferSize=4, asyncUploadTimeSlice=2)    # 32 MB de pico por textura no original
            if t == 'PlayerSettings' and PSP2:
                d.update(m_MTRendering=False, gpuSkinning=False, defaultScreenWidth=960, defaultScreenHeight=544, psp2PowerMode=0)
            if t == 'RuntimeInitializeOnLoadManager':
                L = [('Sonda', 'Fantasian.Diag', 'Iniciar', 1), ('AppDelegate', '', 'RuntimeInitializeApplication', 1), ('SteamManager', '', 'InitOnPlayMode', 1), ('AutoInitialize', 'SRDebugger', 'OnLoadBeforeScene', 1), ('AutoInitialize', 'SRDebugger', 'OnLoad', 0)]
                if PSP2: L[0] = ('Registro', 'Fantasian.Port', 'Iniciar', 1)
                dono_ = {'Fantasian.Diag': 'Fantasian.Diag', 'Fantasian.Port': 'Fantasian.UnityCompat'}
                cl = list(dict.fromkeys(x[:2] for x in L)); m = [(cl.index(x[:2]), x[2], x[3]) for x in sorted(L, key=lambda x: cl.index(x[:2]) if False else [y[:2] for y in L].index(x[:2]))]
                nsp = ['', 'SRDebugger', L[0][1]]
                d.update(m_AssemblyNames=['Fantasian.Game', dono_[L[0][1]]], m_NamespaceNames=nsp,
                    m_ClassInfos=[{'m_AssemblyNameIndex': int(q == L[0][1]), 'm_NamespaceIndex': nsp.index(q), 'm_ClassName': c, 'm_NumOfMethods': sum(x[0] == i for x in m), 'm_MethodIndex': min(j for j, x in enumerate(m) if x[0] == i), 'm_IsUnityClass': False} for i, (c, q) in enumerate(cl)],
                    m_ClassMethodInfos=[{'m_ClassIndex': c, 'm_MethodName': x, 'm_OrderNumber': 0} for c, x, _ in m],
                    m_BeforeUnityMethodExecutionOrders=[], m_AfterUnityMethodExecutionOrders=[],
                    m_BeforeMethodExecutionOrders=[i for i, x in enumerate(m) if x[2] == 1], m_AfterMethodExecutionOrders=[i for i, x in enumerate(m) if x[2] == 0])
            if t == 'Font' and PSP2:
                import fontes
                if r := fontes.reduzir(bytes(x & 255 for x in d['m_FontData'])): d['m_FontData'] = list(r)
            k = a.tipo((v,), v, S.arvore(v))
            if v in P.HASH: a.tipos[k] = a.tipos[k][:4] + (bytes.fromhex(P.HASH[v]),)
            a.objeto(pid, k, d)
        os.makedirs(os.path.dirname(DATA + n), exist_ok=True); open(DATA + n, 'wb').write(a.escrever())
    for n, s in fs.items():
        if not hasattr(s, 'objects'): open(DATA + n, 'wb').write(bytes(s.view if hasattr(s, 'view') else s.bytes))
    print(rel)

def pastas():
    os.makedirs(DATA + 'Managed', exist_ok=True); os.makedirs(DATA + 'Resources', exist_ok=True); os.makedirs(DATA + 'Plugins', exist_ok=True)
    shutil.copy(V + 'WindowsPlayer.exe', OUT + 'F.exe'); shutil.copy(V + 'UnityPlayer.dll', OUT)
    if not os.path.exists(OUT + 'MonoBleedingEdge'): shutil.copytree(V + 'MonoBleedingEdge', OUT + 'MonoBleedingEdge')
    for f in glob.glob(V + 'Data/Managed/*.dll'): shutil.copy(f, DATA + 'Managed')
    jit = '/root/w/u18/MonoBleedingEdge/lib/mono/unityjit/'
    for f in ('mscorlib', 'System', 'System.Core', 'System.Xml', 'System.Configuration', 'System.Security', 'Mono.Security', 'System.Numerics', 'System.Data', 'System.Runtime.Serialization', 'System.Xml.Linq', 'System.Transactions', 'System.Net.Http', 'System.EnterpriseServices', 'System.Diagnostics.StackTrace', 'System.Globalization.Extensions', 'System.IO.Compression', 'netstandard'):
        for q in (jit + f + '.dll', jit + 'Facades/' + f + '.dll'):
            if os.path.exists(q): shutil.copy(q, DATA + 'Managed'); break
    shutil.copy('/root/w/u18/UnityExtensions/Unity/GUISystem/Standalone/UnityEngine.UI.dll', DATA + 'Managed')
    for f in (D + 'out/BytesHelper.dll', D + 'out/DOTween.dll', D + 'out/Fantasian.Firstpass.dll', D + 'out/Fantasian.UnityCompat.dll', D + 'fin/pc/Fantasian.Game.dll', D + 'ctl/pc/Fantasian.Controles.dll', D + 'u18/Unity.TextMeshPro.dll'): shutil.copy(f, DATA + 'Managed')
    shutil.copy(os.environ['FANTASIAN_PC'] + '/FantasianND_Data/Plugins/x86_64/slua.dll', DATA + 'Plugins')
    shutil.copy(V + 'Data/Resources/unity default resources', DATA + 'Resources')
    open(DATA + 'app.info', 'w').write('Mistwalker\nFANTASIAN Neo Dimension')
    open(DATA + 'boot.config', 'w', newline='\n').write('wait-for-native-debugger=0\nscripting-runtime-version=latest\nvr-enabled=0\n')

if __name__ == '__main__':
    if not PSP2: pastas()
    dados()
    if PSP2: print(G.estat, dict(G.faltas))
