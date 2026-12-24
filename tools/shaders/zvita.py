"""zvita.py: os programas do jogo foram compilados para D3D11 (Z invertido, recorte em 0..1). No Vita o Z cresce com a distancia e o recorte vai de -1 a 1.
Corrige no T.pkl: 1) CombineDepth, que lineariza a profundidade supondo Z invertido; 2) z/w interpolado usado com _ZBufferParams.x/y (Linear01Depth da propria superficie);
3) desvio e corte do ShadowCaster. Texto ja corrigido leva a marca ZVITA e nao e tocado de novo. As texturas _CameraDepthTexture usam .z/.w com os valores da engine e ja estao certas."""
import pickle,re,collections
M='/* ZVITA */'
def corrige(s,vert,nome):
    if M in s or nome.startswith('Hidden/'): return s,None
    o=s; q=[]
    if nome=='Fantasian/PostEffect/CombineDepth' and not vert:
        s,n=re.subn(r'    r0\.x = r0\.y \* r0\.x \+ 1\.0;',f'    r0.x = r0.y * (1.0 - r0.x) + 1.0; {M}',s); assert n==1,s; q.append('combine')
    if not vert:                                     # z/w vem do vertice: so quando o componente e o z de uma coordenada de tela
        s,n=re.subn(r'_ZBufferParams\.x \* (r\d+\.z) \+ _ZBufferParams\.y',rf'_ZBufferParams.x * (\1 * 0.5 + 0.5) + _ZBufferParams.y {M}',s)
        s,k=re.subn(r'((r\d+)\.xyz = v\d+\.zxy / v\d+\.www;\n    r\d+\.z = )_ZBufferParams\.x \* \2\.x \+ _ZBufferParams\.y',rf'\1_ZBufferParams.x * (\2.x * 0.5 + 0.5) + _ZBufferParams.y {M}',s); n+=k
        if n: q.append(f'z/w {n}')
    elif '_ZBufferParams.x' in s:
        s,n=re.subn(r'(r\d+\.x) = \1 / (r\d+\.y);\n    \1 = _ZBufferParams\.x \* \1 \+ _ZBufferParams\.y',rf'\1 = \1 / \2;\n    \1 = _ZBufferParams.x * (\1 * 0.5 + 0.5) + _ZBufferParams.y {M}',s); assert n,s; q.append('z/w vert')
    if vert and 'unity_LightShadowBias' in s:
        s,n=re.subn(r'(    (r\d+\.\w) = unity_LightShadowBias\.x / r\d+\.w;\n)    \2 = min\(\2, 0\.0\);\n    \2 = max\(\2, -1\.0\);',rf'\1    \2 = saturate(\2); {M}',s)
        s,k=re.subn(r'(    r\d+\.x = )min\((r\d+)\.w, \2\.z\);',rf'\1max(-\2.w, \2.z); {M}',s)
        if not k: s,k=re.subn(r'(    r\d+\.x = )min\((r\d+)\.z, \2\.w\);',rf'\1max(-\2.w, \2.z); {M}',s)
        assert k,(nome,s); q.append(f'sombra {n} {k}')
    return s,(' '.join(q) if s!=o else None)
if __name__=='__main__':
    T=pickle.load(open('T.pkl','rb')); c=collections.Counter()
    for k,v in T.items():
        if v and k[3]=='gxm':
            s,q=corrige(v[0],v[1]=='progVertex',v[2])
            if q: T[k]=(s,)+tuple(v[1:]); c[(v[2],q)]+=1
    pickle.dump(T,open('T.pkl.n','wb')); import os; os.replace('T.pkl.n','T.pkl')
    for a,n in sorted(c.items()): print(n,*a)
