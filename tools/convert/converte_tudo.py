"""converte_tudo.py [n processos] [filtro...]: converte tudo que falta, em ordem de prioridade; retoma de onde parou."""
import sys,os,glob,time,collections,traceback,pickle
sys.path[:0]=['/root/w/conv','/root/w/gxm']
R='/root/w/menu/b/';O='/root/w/psp2/Media/StreamingAssets/StandaloneWindows64/';LOG='/tmp/conv_erros.log'
def prepara():
    import pacote as P,sombras_gxm as G,audio
    IX=pickle.load(open('/root/w/conv/indice.pkl','rb'))
    for v in IX.values():
        for x,y in zip((P.CAB,P.TIPO,P.REFS,P.MONOSCRIPT),v): x.update(y)
    P.ARVORE=False;G.usar_cache();P.SOMBRAS=G;P.PLATAFORMA=30;audio.HEVAG=True;P.VITA=True
    for k,r in P.REFS.items():
        if P.TIPO.get(k) in('Sprite','SpriteAtlas','Font'): P.X.SPRITES.update(q for q in r if P.TIPO.get(q)=='Texture2D')
def um(k):
    import pacote as P,reblocar as RB,substitutos as T
    t=time.time()
    try: d=P.bundle(open(R+k,'rb').read(),caminho=k); d=RB.S.bundle(RB.ler(d),16*1024,cru=True)
    except Exception as x:
        open(LOG,'a').write(f'## {k}\n{traceback.format_exc()}\n'); return k,0,0,f'{type(x).__name__} {str(x)[:80]}',time.time()-t,{}
    p=O+k;os.makedirs(os.path.dirname(p),exist_ok=True);open(p+'.n','wb').write(d);os.replace(p+'.n',p)
    for n,v in T.VIDEOS.items():
        q='/root/w/videos/'+os.path.basename(n)[:-4]+'.webm'
        if not os.path.exists(q): open(q,'wb').write(v)
    f={a:sorted(b)[:3] for a,b in P.SOMBRAS.faltas.items()}; P.SOMBRAS.faltas.clear()
    return k,os.path.getsize(R+k),len(d),None,time.time()-t,f
def prio(k):
    b='factory' in k or 'battle' in k
    return (not b, '/wav/' in k, {'asset':0,'anim':1,'obj':1,'prefab':2,'scenes':3,'png':4}.get(k.split('/')[1],1), k)
if __name__=='__main__':
    from multiprocessing import get_context
    a=[x for x in sys.argv[1:] if not x.isdigit()]; n=next((int(x) for x in sys.argv[1:] if x.isdigit()),2)
    fs=[os.path.relpath(f,R) for f in glob.glob(R+'packA/**/*',recursive=True) if os.path.isfile(f)]
    fs=[k for k in fs if not os.path.exists(O+k) and (not a or any(x in k for x in a))]; fs.sort(key=prio)
    print(len(fs),'a converter',flush=True); t=time.time(); prepara(); print('pronto',round(time.time()-t),flush=True); er=collections.Counter(); E=S=0; tp=collections.Counter(); fal=collections.Counter()
    with get_context('fork').Pool(n,maxtasksperchild=60) as p:
        for i,(k,e,s,x,dt,f) in enumerate(p.imap_unordered(um,fs,1)):
            E+=e;S+=s;tp[k.split('/')[1]]+=dt
            if x: er[x]+=1
            for q in f: fal[str(q)[:80]]+=1
            if i%20==19: print(i+1,f'{E>>20}->{S>>20} MB',round(time.time()-t),'s',dict(tp.most_common(4)) if i%500==499 else '',dict(er.most_common(3)),flush=True)
    print('FIM',len(fs),f'{E>>20}->{S>>20} MB',round(time.time()-t),'s erros',dict(er),'faltas',fal.most_common(20))
