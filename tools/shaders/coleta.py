import sys; sys.path[:0]=['/root/w/conv','/root/w/gxm']
import pickle,UnityPy,collections,struct
import sombras as Z, converter as C
from dxbc import Programa
nome=pickle.load(open('/tmp/shn.pkl','rb'))
prog={}; ops=collections.Counter(); usos=collections.defaultdict(set); err=collections.Counter()
def olha(d,onde):
    f=d['m_ParsedForm'];bl=Z.blobs(d)
    for ss in f['m_SubShaders']:
        for ps in ss['m_Passes']:
            for pr in Z.PROG:
                for l in ps[pr]['m_PlayerSubPrograms']:
                    for sp in l:
                        kw=[f['m_KeywordNames'][k] for k in sp['m_KeywordIndices']]
                        if Z.ESTEREO&set(kw): continue
                        L=Z.Leitor(bl[sp['m_BlobIndex']]);L.i();L.i();[L.i() for _ in range(4)]
                        for _ in range(L.i()): L.s()
                        c=L.d(); c=c[c.find(b'DXBC'):]
                        usos[c].add((f['m_Name'],pr))
if __name__=='__main__':
    vistos=set()
    for n in sorted({v[1] for v in nome.values()}):
        for o in UnityPy.load('/root/w/menu/b/'+n).objects:
            if o.type.name=='Shader':
                d=o.read_typetree(); h=hash(bytes(d['compressedBlob']))
                if h in vistos: continue
                vistos.add(h); olha(d,n)
    for o in UnityPy.load('/root/w/menu/b/data.unity3d').objects:
        if o.type.name=='Shader': olha(o.read_typetree(),'data')
    pickle.dump(dict(usos),open('/root/w/gxm/usos.pkl','wb'))
    for c in usos:
        try:
            p=Programa(c)
            for i in p.instr+p.decl: ops[i.op]+=1
            err['ok']+=1
            if p.versao>>4&15==5: err['sm5']+=1
        except Exception as x: err[repr(x)[:80]]+=1
    print(len(vistos),len(usos),err); print(ops)
