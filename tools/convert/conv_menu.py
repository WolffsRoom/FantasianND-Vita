import sys,os,glob,json,time,collections,traceback
sys.path.insert(0,'/root/w/conv')
import UnityPy,substitutos as T,pacote as P,converter as C,sombras
R='/root/w/menu/b/';O='/root/w/player/F_Data/StreamingAssets/StandaloneWindows64/'
fs=[f for f in glob.glob(R+'packA/**/*',recursive=True) if os.path.isfile(f)]
t=time.time()
import pickle
CA='/root/w/conv/indice.pkl'
IX=pickle.load(open(CA,'rb')) if os.path.exists(CA) else {}
n0=len(IX)
for f in fs:
    k=os.path.relpath(f,R)
    if k not in IX:
        a=[dict(x) for x in (P.CAB,P.TIPO,P.REFS,P.MONOSCRIPT)]
        for x in (P.CAB,P.TIPO,P.REFS,P.MONOSCRIPT): x.clear()
        for b in UnityPy.load(f).files.values():
            for n,s in b.files.items():
                if hasattr(s,'objects'): P.registrar_scripts(n,s)
        IX[k]=[dict(x) for x in (P.CAB,P.TIPO,P.REFS,P.MONOSCRIPT)]
        for x,y in zip((P.CAB,P.TIPO,P.REFS,P.MONOSCRIPT),a): x.clear();x.update(y)
    for x,y in zip((P.CAB,P.TIPO,P.REFS,P.MONOSCRIPT),IX[k]): x.update(y)
if len(IX)!=n0: pickle.dump(IX,open(CA,'wb'))
print('scripts',len(P.MONOSCRIPT),round(time.time()-t))
er=collections.Counter()
if '--plano' in sys.argv: P.ARVORE=False
if '--trad' in sys.argv:
    sys.path.insert(0,'/root/w/gxm');import compila
    def tr(c,a,b):
        v=compila.T.get((c,repr(a),repr(b),'hlsl'));f=v and compila.D+compila.h(v[0])+'d.dxbc'
        return open(f,'rb').read() if f and os.path.exists(f) else None
    sombras.TRADUZIDO=tr
if '--psp2' in sys.argv:
    import sombras_gxm as G, audio
    sys.path.insert(0,'/root/w/gxm');G.usar_cache();P.SOMBRAS=G;P.PLATAFORMA=30;audio.HEVAG=True;O='/root/w/psp2/Media/StreamingAssets/StandaloneWindows64/'
if '--vita' in sys.argv:
    P.VITA=True; O=O.replace('/player/','/playerT/' if '--trad' in sys.argv else '/player960/')
    for k,r in P.REFS.items():
        if P.TIPO.get(k) in('Sprite','SpriteAtlas','Font'): P.X.SPRITES.update(q for q in r if P.TIPO.get(q)=='Texture2D')
    print('texturas de sprite',len(P.X.SPRITES))
LV=set(open('/tmp/bt.txt').read().split())
import reblocar as RB;PSP2_='--psp2' in sys.argv
so=set(sys.argv[1:]);alvo=[x for x in sys.argv[1:] if not x.startswith('--')]
for f in fs:
    if '--vita' in so and '--psp2' not in so and '--plano' not in so and os.path.relpath(f,R) not in LV: continue
    if alvo and not any(x in f for x in alvo): continue
    if '--novos' in so and os.path.exists(O+os.path.relpath(f,R)): continue
    try: d=P.bundle(open(f,"rb").read(),caminho=os.path.relpath(f,R))
    except Exception as x:
        er[type(x).__name__+' '+str(x)[:90]]+=1
        if er.total()<4: traceback.print_exc()
        continue
    if PSP2_: d=RB.S.bundle(RB.ler(d),16*1024,cru=True)
    p=O+os.path.relpath(f,R);os.makedirs(os.path.dirname(p),exist_ok=True);os.path.exists(p) and os.remove(p);open(p,'wb').write(d)
    for k,v in T.VIDEOS.items():
        q='/root/w/videos/'+os.path.basename(k)[:-4]+'.webm';os.makedirs('/root/w/videos',exist_ok=True);open(q,'wb').write(v)
print('ok',len(fs)-er.total(),'erros',er,round(time.time()-t));print(sombras.estat,P.SOMBRAS.estat)
if '--psp2' in so:
    import audio;print(audio.estat,dict(P.SOMBRAS.faltas))
print('TEX',{k:(v[0],round(v[1]/1e6,1),round(v[2]/1e6,1)) for k,v in P.X.estat.items()})
print('PERDIDOS',{k:v for k,v in C.perdidos.most_common()  if not k.startswith(("Shader","Texture2D","ParticleSystem.")) and "ColorSpace" not in k});print('FALTANDO',dict(C.faltando))
