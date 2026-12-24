# com_shader.py <regex>: bundles de origem que contem shader com esse nome -> /tmp/comsh.txt
import sys,re,pickle; sys.path[:0]=['/root/w/conv','/root/w/gxm']
from multiprocessing import Pool
R='/root/w/menu/b/'; P=re.compile(sys.argv[1])
def um(k):
    import UnityPy
    return k,sorted({o.read_typetree()['m_ParsedForm']['m_Name'] for o in UnityPy.load(R+k).objects if o.type.name=='Shader'})
if __name__=='__main__':
    IX=pickle.load(open('/root/w/conv/indice.pkl','rb')); bs=sorted(k for k,v in IX.items() if 'Shader' in v[1].values()); del IX
    with Pool(2,maxtasksperchild=200) as p: r=dict(p.imap_unordered(um,bs,4))
    pickle.dump(r,open('/root/w/conv/shaders_por_bundle.pkl','wb')); a=[k for k,v in r.items() if any(P.search(n) for n in v)]; open('/tmp/comsh.txt','w').write('\n'.join(a)); print(len(bs),len(a))
