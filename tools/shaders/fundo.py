"""fundo.py: as fotos de cenario com mascara (DXT1 de 1 bit, ver conv/texturas.py fundo) guardam a cor multiplicada pelo alfa; o shader desfaz depois do filtro."""
import pickle,re,os,collections
M='/* FUNDO */'
if __name__=='__main__':
    T=pickle.load(open('T.pkl','rb')); c=collections.Counter()
    for k,v in T.items():
        if v and k[3]=='gxm' and 'uniform sampler2D _BGTex' in v[0] and M not in v[0]:
            s,n=re.subn(r'(    (\w+)\.xyzw = \(tex2D\(_BGTex\d?, [^\n]*\n)',rf'\1    \2.xyz = \2.xyz / max(\2.w, 0.004); {M}\n',v[0]); assert n==v[0].count('tex2D(_BGTex'),v[0]
            T[k]=(s,)+tuple(v[1:]); c[v[2]]+=1
    pickle.dump(T,open('T.pkl.n','wb')); os.replace('T.pkl.n','T.pkl'); print(c)
