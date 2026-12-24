"""Todas as variantes de todos os shaders: traduz para os dois alvos e guarda."""
import sys; sys.path[:0]=['/root/w/conv','/root/w/gxm']
import pickle,UnityPy,collections
import sombras as Z
from traduz import Trad,NaoSuporta
def variantes(d):
    f=d['m_ParsedForm'];bl=Z.blobs(d);kw=f['m_KeywordNames']
    for a,ss in enumerate(f['m_SubShaders']):
        for b,ps in enumerate(ss['m_Passes']):
            nomes={i:n for n,i in ps['m_NameIndices']}
            for pr in Z.PROG:
                g=ps[pr];com=Z.comuns(g['m_CommonParameters'],nomes)
                for lista,pars in zip(g['m_PlayerSubPrograms'],g['m_ParameterBlobIndices']):
                    for sp,pi in zip(lista,pars):
                        ch=[kw[k] for k in sp['m_KeywordIndices']]
                        if Z.ESTEREO&set(ch): continue
                        l=Z.Leitor(bl[pi]);l.i();extra=Z.parametros(l)
                        l=Z.Leitor(bl[sp['m_BlobIndex']]);l.i();tipo=l.i();[l.i() for _ in range(4)]
                        for _ in range(l.i()): l.s()
                        cod=l.d();mapa=l.i();can=[(l.i(),l.i()) for _ in range(l.i())]
                        cbs,lig=Z.juntar(com,extra)
                        yield (a,b,pr,ch,cod[cod.find(b'DXBC'):],cbs,lig,can,sp['m_ShaderRequirements'],ps)
def shaders():
    nome=pickle.load(open('/tmp/shn.pkl','rb'));vistos=set()
    for n in sorted({v[1] for v in nome.values()})+['data.unity3d']:
        for o in UnityPy.load('/root/w/menu/b/'+n).objects:
            if o.type.name=='Shader':
                d=o.read_typetree();h=bytes(d['compressedBlob'])
                if h in vistos: continue
                vistos.add(h);yield n,d
if __name__=='__main__':
    er=collections.Counter();onde=collections.defaultdict(set);T={}
    for n,d in shaders():
        for v in variantes(d):
            nm=d['m_ParsedForm']['m_Name']
            for alvo in('gxm','hlsl'):
                k=(v[4],repr(v[5]),repr(v[6]),alvo)
                if k in T: continue
                try:
                    t=Trad(v[4],v[5],v[6],alvo);T[k]=(t.gerar(),v[2],nm,{x[0]:(x[4],x[3],x[5]) for x in t.uso.values()},{n:x[0] for n,x in t.amostras.items()}); er['ok '+alvo]+=1
                except NaoSuporta as x: er[f'{alvo} {x}']+=1;onde[str(x)].add(nm);T[k]=None
    pickle.dump(T,open('/root/w/gxm/T.pkl','wb'));print(*er.most_common(),sep='\n');print(*onde.items(),sep='\n')
