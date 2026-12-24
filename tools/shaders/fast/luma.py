# Troca a matriz de saturacao/matiz (9 produtos) pela forma equivalente com luminancia: c = V*(Y + S*(c - Y)). Confere cada troca com numeros sorteados.
import re, random, itertools, math
class R:                                                       # avaliador minimo das linhas "rN.xyz = expressao;"
    def __init__(s,ini): s.v=ini; s.lidos=set(); s.escr=set()
    def le(s,n,sw):
        for c in sw:
            if (n,c) not in s.escr: s.lidos.add((n,c))
        return Vt([s.v.setdefault((n,c),random.uniform(.05,.95)) for c in sw])
class Vt(list):
    def _s(a,w): return Vt([a['xyzw'.index(c)] for c in w])
    def f(a,b,o):
        b=b if isinstance(b,Vt) else Vt([b]); n=max(len(a),len(b)); return Vt([o(a[i if len(a)>1 else 0],b[i if len(b)>1 else 0]) for i in range(n)])
    __add__=lambda a,b:a.f(b,lambda x,y:x+y); __sub__=lambda a,b:a.f(b,lambda x,y:x-y); __mul__=lambda a,b:a.f(b,lambda x,y:x*y); __truediv__=lambda a,b:a.f(b,lambda x,y:x/y); __neg__=lambda a:Vt([-x for x in a])
    __rmul__=lambda a,b:a*Vt([b])
def roda(L,r):
    for l in L:
        l=re.sub(r'/\*.*?\*/','',l).strip()
        if l.startswith('if (') and l.endswith('discard;'): continue
        m=re.fullmatch(r'(\w+)\.([xyzw]+) = (.*);',l)
        if not m: raise ValueError(l)
        e=re.sub(r'\)\.([xyzw]+)\b',r')._s("\1")',m[3]); e=re.sub(r'\b(float|half)[234]?\(',r'_v(',e); e=re.sub(r'\b([a-zA-Z_]\w*)\.([xyzw]+)\b',r'_l("\1","\2")',e)
        g={'_v':lambda *a:Vt([y for x in a for y in (x if isinstance(x,list) else [x])]),'_l':r.le,'saturate':lambda a:Vt([min(1,max(0,x)) for x in a]),**{k:.5 for k in re.findall(r'\b_[A-Z]\w*\b(?![."])',e)},'sqrt':lambda a:Vt([max(0,x)**.5 for x in a]),'rsqrt':lambda a:Vt([max(1e-9,x)**-.5 for x in a]),'log2':lambda a:Vt([math.log2(max(1e-9,x)) for x in a]),'exp2':lambda a:Vt([2**x for x in a]),'max':lambda a,b:a,'min':lambda a,b:a,'tex2D':lambda n,c:Vt([.3,.4,.5,.6]),'tex2Dproj':lambda n,c:Vt([.3,.4,.5,.6]),'texCUBE':lambda n,c:Vt([.3,.4,.5,.6]),'dot':lambda a,b:Vt([sum((a*b))])}
        x=eval(e,g); x=x if isinstance(x,Vt) else Vt([x])
        for i,c in enumerate(m[2]): r.v[(m[1],c)]=x[i if len(x)>1 else 0]; r.escr.add((m[1],c))
def comps(l):                                                 # (lidos, escritos) de uma linha
    m=re.fullmatch(r'\s+(\w+)\.([xyzw]+) = (.*);.*',l)
    if not m: return None
    return {(n,c) for n,w in re.findall(r'\b([rvo]\d+)\.([xyzw]+)\b',m[3]) for c in w},{(m[1],c) for c in m[2]}
def adianta(L,a,b):                                           # tira do bloco [a,b] as linhas que nao dependem dele (amostras de textura etc.); devolve o novo inicio
    fora=[]; fica=[]; lid=set(); esc=set()
    for l in L[a:b+1]:
        q=comps(l)
        if q and '_ColorGrading' not in l and not (q[0]&esc) and not (q[1]&(lid|esc)): fora.append(l); continue
        if q: lid|=q[0]; esc|=q[1]
        fica.append(l)
    L[a:b+1]=fora+fica; return a+len(fora)
def luma(s):
    L=s.split('\n'); a=[i for i,l in enumerate(L) if '_ColorGradingHSV.z * _ColorGradingHSV.w' in l]; b=[i for i,l in enumerate(L) if 'saturate' in l and '0.217637643' in l]
    if len(a)!=1 or len(b)!=1 or b[0]<a[0]: return None,'forma'
    a,b=a[0],b[0]; a=adianta(L,a,b); hue='_ColorGradingHSV.xyxy' in '\n'.join(L[a:b]) or '_ColorGradingHSV.x' in '\n'.join(L[a:b+1]); u={}
    for i in range(b,a-1,-1):                                  # separa linhas que nada tem com a cor
        if re.match(r'\s+o0\.w = ',L[i]): pass
    m=re.fullmatch(r'\s+(\w+)\.(\w{3}) = saturate\(.*',L[b]); saida=[(m[1],c) for c in m[2]]
    def uni(): 
        U={('_ColorGradingHSV',c):random.uniform(.7,1.2) for c in 'zw'}; U['_ColorGradingHSV','x']=random.uniform(-.4,.4) if hue else 0.; U['_ColorGradingHSV','y']=random.uniform(.6,1.); U['_ColorGradingGainContrast','w']=random.uniform(.8,1.2); return U
    try: r=R(uni()); roda(L[a:b+1],r)
    except Exception as e: return None,'avaliar %s'%e
    ent=sorted(x for x in r.lidos if not x[0].startswith('_')); base={}
    # quais tres entradas afetam a saida?
    ef=[]
    for x in ent:
        U=uni(); U.update({y:.5 for y in ent}); q=R(dict(U)); roda(L[a:b+1],q); U[x]=.7; q2=R(dict(U)); roda(L[a:b+1],q2)
        d=[q2.v[o]-q.v[o] for o in saida]
        if max(map(abs,d))>1e-6: ef.append(x)
    if len(ef)!=3: return None,'entradas %s'%ef
    def novo(U,c):
        Y=.299*c[0]+.587*c[1]+.114*c[2]; z,w,g=U['_ColorGradingHSV','z'],U['_ColorGradingHSV','w'],U['_ColorGradingGainContrast','w']; cs=U['_ColorGradingHSV','y'] if hue else 1; sn=U['_ColorGradingHSV','x']
        M=((.168,.330,-.497),(-.328,.035,.292),(1.25,-1.05,-.203))
        return [min(1,max(0,(w*(Y+z*(cs*(c[i]-Y)+(sn*sum(M[i][j]*c[j] for j in range(3)) if hue else 0)))-.217637643)*g+.217637643)) for i in range(3)]
    for p in itertools.permutations(range(3)):
      for ps in itertools.permutations(range(3)):
        pior=0
        for _ in range(40):
            U=uni(); c=[random.random() for _ in range(3)]
            for y in ent: U[y]=random.random()
            for i in range(3): U[ef[p[i]]]=c[i]
            q=R(dict(U)); roda(L[a:b+1],q); n=novo(U,c); pior=max(pior,max(abs(q.v[saida[ps[i]]]-n[i]) for i in range(3)))
            if pior>.004: break
        if pior<=.004: break
      else: continue
      break
    else: return None,'nao bate'
    e=[ef[p[i]] for i in range(3)]; o=[saida[ps[i]] for i in range(3)]
    ind='    '; pre=ind+'half3 lc = half3(%s);'%', '.join('%s.%s'%x for x in e)
    t=ind+'{ half Y = dot(lc, half3(0.299, 0.587, 0.114)); '
    if hue: t+='half2 k = (half2)float2(_ColorGradingHSV.y * _ColorGradingHSV.z, 1.0 - _ColorGradingHSV.y * _ColorGradingHSV.z) * (half)(_ColorGradingHSV.w * _ColorGradingGainContrast.w); half3 lq = lc * k.x + (Y * k.y + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w)); if (_ColorGradingHSV.x != 0.0) lq += half3(dot(lc, half3(0.168, 0.330, -0.497)), dot(lc, half3(-0.328, 0.035, 0.292)), dot(lc, half3(1.25, -1.05, -0.203))) * (half)(_ColorGradingHSV.x * _ColorGradingHSV.z * _ColorGradingHSV.w * _ColorGradingGainContrast.w); lc = saturate(lq); }'
    else: t+='half2 k = (half2)float2(_ColorGradingHSV.z, 1.0 - _ColorGradingHSV.z) * (half)(_ColorGradingHSV.w * _ColorGradingGainContrast.w); lc = saturate(lc * k.x + (Y * k.y + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w))); }'
    pos=ind+' '.join('%s.%s = lc.%s;'%(*o[i],'xyz'[i]) for i in range(3))
    L[b:b+1]=[t,pos]; L[a:a]=[pre]; return '\n'.join(L),'matiz' if hue else 'ok'

GRADE='{ half Y = dot(lc, half3(0.299, 0.587, 0.114)); half2 k = (half2)float2(_ColorGradingHSV.z, 1.0 - _ColorGradingHSV.z) * (half)(_ColorGradingHSV.w * _ColorGradingGainContrast.w); lc = saturate(lc * k.x + (Y * k.y + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w))); }'
GMATIZ='{ half Y = dot(lc, half3(0.299, 0.587, 0.114)); half2 k = (half2)float2(_ColorGradingHSV.y * _ColorGradingHSV.z, 1.0 - _ColorGradingHSV.y * _ColorGradingHSV.z) * (half)(_ColorGradingHSV.w * _ColorGradingGainContrast.w); half3 lq = lc * k.x + (Y * k.y + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w)); if (_ColorGradingHSV.x != 0.0) lq += half3(dot(lc, half3(0.168, 0.330, -0.497)), dot(lc, half3(-0.328, 0.035, 0.292)), dot(lc, half3(1.25, -1.05, -0.203))) * (half)(_ColorGradingHSV.x * _ColorGradingHSV.z * _ColorGradingHSV.w * _ColorGradingGainContrast.w); lc = saturate(lq); }'
GSIMPLES='lc = saturate(lc * (half)(_ColorGradingHSV.w * _ColorGradingGainContrast.w) + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w));'
# preto (BlackLevel.x*z) e gama (BlackLevel.w) quase sempre neutros: um desvio so, so com uniformes crus, para nao gastar registradores secundarios
GFIM='if (_ColorGradingBlackLevel.x * _ColorGradingBlackLevel.z != 0.0 || _ColorGradingBlackLevel.w != 0.5) { half l = saturate(dot(lc, half3(0.219999999, 0.707000017, 0.0710000023)) / (half)_ColorGradingBlackLevel.y); half k = (half)_ColorGradingBlackLevel.x * (half)_ColorGradingBlackLevel.z * ((half)1.0 - l); lc += (lc - lc * lc) * k; lc = (lc + (half3)_ColorGradingLift.xyz) * (half3)_ColorGradingGainContrast.xyz; lc = pow(max(lc, (half3)0.0), (half)_ColorGradingBlackLevel.w * (half)2.0); } else lc = lc * (half3)_ColorGradingGainContrast.xyz + (half3)(_ColorGradingLift.xyz * _ColorGradingGainContrast.xyz);'
def inteiro(s):
    L=s.split('\n'); hs='0.412999988' in s
    a=[i for i,l in enumerate(L) if ('_ColorGradingHSV.z * _ColorGradingHSV.w' if hs else '_ColorGradingHSV.www + float3(-0.217637643') in l]; b=[i for i,l in enumerate(L) if ' = exp2(' in l]; m0=[i for i,l in enumerate(L) if '_ColorGradingBlackLevel.w + _ColorGradingBlackLevel.w' in l]
    if len(a)!=1 or len(m0)!=1: return None,'forma %d %d'%(len(a),len(m0))
    a=a[0]; b=[i for i in b if i>m0[0]-3 and i<m0[0]+6]
    if len(b)!=1 or b[0]<a: return None,'exp2'
    b=b[0]; a=adianta(L,a,b); bl='\n'.join(L[a:b+1]); hue='_ColorGradingHSV.xyxy' in bl or '_ColorGradingHSV.x' in bl
    m=re.fullmatch(r'\s+(\w+)\.(\w{3}) = exp2\(.*',L[b])
    if not m: return None,'saida '+L[b]
    saida=[(m[1],c) for c in m[2]]
    def uni():
        U={('_ColorGradingHSV',c):random.uniform(.7,1.2) for c in 'zw'}; U['_ColorGradingHSV','x']=random.uniform(-.4,.4) if hue else 0.; U['_ColorGradingHSV','y']=random.uniform(.6,1.)
        for c in 'xyzw': U['_ColorGradingGainContrast',c]=random.uniform(.8,1.2); U['_ColorGradingLift',c]=random.uniform(0,.1); U['_ColorGradingBlackLevel',c]=random.uniform(.2,.9)
        if random.random()<.5: U['_ColorGradingBlackLevel','x']=0.; U['_ColorGradingBlackLevel','w']=.5
        return U
    try: r=R(uni()); roda(L[a:b+1],r)
    except Exception as e: return None,'avaliar %s'%e
    ent=sorted(x for x in r.lidos if not x[0].startswith('_')); ef=[]
    for x in ent:
        U=uni(); U.update({y:.5 for y in ent}); q=R(dict(U)); roda(L[a:b+1],q); U[x]=.7; q2=R(dict(U)); roda(L[a:b+1],q2)
        if max(abs(q2.v[o]-q.v[o]) for o in saida)>1e-6: ef.append(x)
    if len(ef)!=3: return None,'entradas %s'%ef
    def novo(U,c):
        g=lambda n,k:U['_ColorGrading'+n,k]; Y=.299*c[0]+.587*c[1]+.114*c[2]; z,w,G=g('HSV','z') if hs else 1,g('HSV','w'),g('GainContrast','w'); cs=g('HSV','y') if hue else 1; sn=g('HSV','x') if hue else 0
        M=((.168,.330,-.497),(-.328,.035,.292),(1.25,-1.05,-.203)); c=[min(1,max(0,(w*(Y+z*(cs*(c[i]-Y)+sn*sum(M[i][j]*c[j] for j in range(3))))-.217637643)*G+.217637643)) for i in range(3)]
        l=min(1,max(0,(.22*c[0]+.707*c[1]+.071*c[2])/g('BlackLevel','y'))); k=g('BlackLevel','x')*g('BlackLevel','z')*(1-l); c=[x+(x-x*x)*k for x in c]
        return [max(1e-9,(c[i]+g('Lift','xyz'[i]))*g('GainContrast','xyz'[i]))**(2*g('BlackLevel','w')) for i in range(3)]
    ok=None
    for p in itertools.permutations(range(3)):
      for ps in itertools.permutations(range(3)):
        for _ in range(60):
            U=uni(); c=[random.random() for _ in range(3)]
            for y in ent: U[y]=random.random()
            for i in range(3): U[ef[p[i]]]=c[i]
            q=R(dict(U)); roda(L[a:b+1],q); n=novo(U,c)
            if max(abs(q.v[saida[ps[i]]]-n[i]) for i in range(3))>.005: break
        else: ok=(p,ps); break
      if ok: break
    if not ok: return None,'nao bate'
    e=[ef[ok[0][i]] for i in range(3)]; o=[saida[ok[1][i]] for i in range(3)]
    L[a:a]=['    half3 lc = half3(%s);'%', '.join('%s.%s'%x for x in e)]; b+=1
    L[b]='    '+(GMATIZ if hue else GRADE if hs else GSIMPLES)+'\n    '+GFIM+'\n    '+' '.join('%s.%s = lc.%s;'%(*o[i],'xyz'[i]) for i in range(3))
    s='\n'.join(L)
    s=re.sub(r'    (r\d+)\.x = dot\((v\d+)\.xyz, \2\.xyz\);\n    \1\.x = rsqrt\(\1\.x\);\n    \1\.xyz = \1\.xxx \* \2\.xyz;\n((?:    [^\n]*\n)?    r\d+\.xyzw = \(texCUBE\(_SkyCube, )\1\.xyz',r'\3\2.xyz',s)      # direcao de cubemap dispensa normalizar
    s=re.sub(r'    (r\d+)\.xy = (v\d+)\.xy / \2\.ww;\n    (r\d+)\.xyzw = \(tex2D\(_BGTex2, \1\.xy\)\)\.xyzw;\n    \3\.xyz = \3\.xyz / max\(\3\.w, 0\.004\);[^\n]*',r'    { half4 ht = tex2Dproj(_BGTex2, \2.xyw); \3.w = ht.w; \3.xyz = ht.xyz / max(ht.w, (half)0.004); }',s)
    return s,'matiz' if hue else 'ok'
if __name__=='__main__':
    from faz import *
    F={v[0]:v for k,v in T.items() if v and k[3]=='gxm' and v[1]!='progVertex' and '0.412999988' in v[0]}
    print(collections.Counter(luma(s)[1] for s in F))
    F=[v[0] for k,v in T.items() if v and k[3]=='gxm' and v[1]!='progVertex' and '_ColorGradingBlackLevel' in v[0]]; print(collections.Counter(inteiro(s)[1] for s in set(F)))
    for x in ('834fab90e311d738','ba76b0682dee919f','c638d592500adc71','b90176747df14496'):
        n=inteiro([s for s in F if h(s)==x][0])[0]; c,b,e=C('q',curto(n),OP[0]); print(x,c,C('q',n,OP[0])[0],e,'tex2Dproj' in n)
