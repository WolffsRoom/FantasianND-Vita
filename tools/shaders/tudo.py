"""tudo.py: todas as variantes dos shaders de todos os bundles do jogo (2 processos). Acrescenta ao T.pkl; so guarda o alvo gxm."""
import sys; sys.path[:0]=['/root/w/conv','/root/w/gxm']
import pickle,collections,hashlib,os
from multiprocessing import Pool
R='/root/w/menu/b/'
def junta(k):
    import UnityPy; r=[]
    for o in UnityPy.load(R+k).objects:
        if o.type.name=='Shader':
            d=o.read_typetree(); r.append((hashlib.md5(bytes(d['compressedBlob'])+repr(d['m_ParsedForm']['m_KeywordNames']).encode()).digest(),d['m_ParsedForm']['m_Name'],k,o.path_id))
    return r
def traduz(a):
    import UnityPy; from todos import variantes; from traduz import Trad,NaoSuporta
    h,nm,k,pid=a; r={}; er=[]
    for o in UnityPy.load(R+k).objects:
        if o.path_id==pid and o.type.name=='Shader':
            for v in variantes(o.read_typetree()):
                c=(v[4],repr(v[5]),repr(v[6]),'gxm')
                if c in r: continue
                try: t=Trad(v[4],v[5],v[6],'gxm');r[c]=(t.gerar(),v[2],nm,{x[0]:(x[4],x[3],x[5]) for x in t.uso.values()},{n:x[0] for n,x in t.amostras.items()})
                except NaoSuporta as x: r[c]=None; er.append(str(x))
            break
    return a,r,er
if __name__=='__main__':
    IX=pickle.load(open('/root/w/conv/indice.pkl','rb')); bs=sorted(k for k,v in IX.items() if 'Shader' in v[1].values()); del IX; print(len(bs),'bundles',flush=True)
    U={}; CA='/root/w/gxm/unicos.pkl'; visto=set()
    if os.path.exists(CA): U,visto=pickle.load(open(CA,'rb'))
    with Pool(2,maxtasksperchild=100) as p:
        for k,l in zip([b for b in bs if b not in visto],p.imap(junta,[b for b in bs if b not in visto],4)):
            visto.add(k); [U.setdefault(h,(h,n,q,i)) for h,n,q,i in l]
    pickle.dump((U,visto),open(CA,'wb')); print('unicos',len(U),collections.Counter(u[1] for u in U.values()).most_common(12),flush=True)
    T=pickle.load(open('/root/w/gxm/T.pkl','rb')); n0=len(T); F='/root/w/gxm/feitos.pkl'; ja=pickle.load(open(F,'rb')) if os.path.exists(F) else set(); er=collections.Counter(); onde=collections.defaultdict(set)
    with Pool(2,maxtasksperchild=20) as p:
        for i,(a,r,e) in enumerate(p.imap_unordered(traduz,[u for h,u in U.items() if h not in ja],1)):
            for c,v in r.items(): T.setdefault(c,v)
            ja.add(a[0])
            for x in e: er[x]+=1; onde[x].add(a[1])
            if i%200==199: print(i+1,len(T),flush=True)
    pickle.dump(T,open('/root/w/gxm/T.pkl.n','wb')); os.replace('/root/w/gxm/T.pkl.n','/root/w/gxm/T.pkl'); pickle.dump(ja,open(F,'wb'))
    print('T',n0,'->',len(T),'erros',er.most_common(20)); print({k:sorted(v)[:6] for k,v in onde.items()})
