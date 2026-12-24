# indexar.py: acrescenta ao indice.pkl os bundles novos (2 processos), gravando a cada 300
import sys,os,glob,pickle; sys.path.insert(0,'/root/w/conv')
from multiprocessing import Pool
R='/root/w/menu/b/';CA='/root/w/conv/indice.pkl'
def um(k):
    import UnityPy,pacote as P
    G=(P.CAB,P.TIPO,P.REFS,P.MONOSCRIPT)
    for x in G: x.clear()
    try:
        for b in UnityPy.load(R+k).files.values():
            for n,s in b.files.items():
                if hasattr(s,'objects'): P.registrar_scripts(n,s)
    except Exception as e: return k,None,repr(e)[:100]
    return k,[dict(x) for x in G],None
def grava(IX): pickle.dump(IX,open(CA+'.n','wb'),4); os.replace(CA+'.n',CA)
if __name__=='__main__':
    IX=pickle.load(open(CA,'rb')); fs=[os.path.relpath(f,R) for f in glob.glob(R+'packA/**/*',recursive=True) if os.path.isfile(f)]
    fs=sorted((f for f in fs if f not in IX),key=lambda f:'/wav/' in f); print(len(fs),'novos',flush=True); er=0
    with Pool(2,maxtasksperchild=200) as p:
        for n,(k,v,e) in enumerate(p.imap_unordered(um,fs,4)):
            if v is None: er+=1; print(k,e,flush=True); continue
            IX[k]=v
            if n%1500==1499: grava(IX); print(n+1,flush=True)
    grava(IX); print('fim',len(IX),'erros',er)
