import os,sys,struct,pickle,re,collections; sys.path[:0]=['/root/w/gxm/rapidos/fonte','/root/w/gxm']
from concurrent.futures import ThreadPoolExecutor
from todos2 import *
import gera, m as mm
from luma import luma,inteiro,GRADE,GSIMPLES,GFIM
LUM=open('lum.txt').read()
mm.MATRIZ=LUM; mm.SIMPLES=mm.SIMPLES
gera.grade=lambda H,sai='c':'    { half3 lc = c; '+(GRADE if H else GSIMPLES)+'\n    '+GFIM+'\n    c = lc; }\n'
O='/root/w/gxm/rapidos/'; os.makedirs(O,exist_ok=True)
def params(b):
    n,o=struct.unpack_from('<II',b,0x24); p=0x28+o; r=[]
    for i in range(n):
        q=p+16*i; nm,fl,sem,arr,res=struct.unpack_from('<iHHIi',b,q); e=b.index(b'\0',q+nm); r.append((b[q+nm:e],fl,sem if fl&15!=2 else 0,arr,res))
    return sorted(r)
def extra(b): return struct.unpack_from('<I',b,0x68)[0], struct.unpack_from('<I',b,80)[0]      # tamanho do bloco de uniformes padrao; scratch
OP=[('-O3','-fastmath','-nofastint')]
def curto(s):       # custo com os ajustes neutros (o normal): tira os ramos
    s=re.sub(r'(?ms)^    if \(_ColorGradingBlackLevel\.x \* _ColorGradingBlackLevel\.z != 0\.0\) \{\n.*?^    \}( else ([^\n]*))?',lambda m:'    '+(m[2] or ''),s); s=re.sub(r'(?ms)^    if \(_ColorGradingBlackLevel\.w != 0\.5\) \{\n.*?^    \} else ([^\n]*)',lambda m:'    '+m[1],s); s=re.sub(r'(?m)^    if \(_ColorGradingBlackLevel.* else (lc = .*)$',r'    \1',s); return re.sub(r'(?m)^    if \(_ColorGradingBlackLevel.*$','',s)
def C(k,s,op):
    r=comp(k,s,*op); 
    if r.startswith('ERRO'): return None,None,r
    b=open('/tmp/ot/%s.gxp'%k,'rb').read(); return cyc(r),b,None
def um(s):
    k='z'+h(s); orig=open(D+h(s)+'f.gxp','rb').read(); c0=cyc(perf(D+h(s)+'f.gxp')); cand=[]
    l=luma(s)[0]
    for nm,t in (('ramo',s),('luma',l)):
        if t and (t is not s or '_ColorGradingBlackLevel' in t): cand.append((nm,ramifica(t)[0] if '_ColorGradingBlackLevel' in t else t))
    if '_ColorGradingBlackLevel' in s:
        t=inteiro(s)[0]
        if t: cand.append(('int',t))
    if s in gera.V:
        for vi in (0,):
            n=gera.novo(s,vi)
            if n and ('novo',n) not in cand: cand.append(('novo'+'b'*vi,n))
    if s in gera.V and '_VignetteColor;' in s and cand[-1][0]=='novo': cand=cand[-1:]        # vinheta com desvio por pixel: o analisador soma os dois lados, mas o miolo da tela pula
    if 'icb[' in s and '_BlurOffsets' in s:
        L4='\n'.join('{ float4 u = I.uv.xyxy + _BlurOffsets.xyxy * float4(%r, %r, %r, %r); s += tex2D(_MainTex, u.xy).rgb; s += tex2D(_MainTex, u.zw).rgb; }'%(icb[i]+icb[i+1]) for i in range(0,14,2))+'s += tex2D(_MainTex, I.uv + _BlurOffsets.xy * float2(%r, %r)).rgb;'%icb[14]
        cand.append(('voltas',B%L4))
    A='else lc = lc * (half3)_ColorGradingGainContrast.xyz + (half3)(_ColorGradingLift.xyz * _ColorGradingGainContrast.xyz);'; Z='else lc = (lc + (half3)_ColorGradingLift.xyz) * (half3)_ColorGradingGainContrast.xyz;'      # a segunda forma so entra se a primeira mudar a ordem dos uniformes
    best=None; er=''
    for nm,t in [y for n,t in cand for y in ([(n,t),(n+'z',t.replace(A,Z))] if A in t else [(n,t)])]:
        if nm[-1]=='z' and best and best[3].startswith(nm[:-1]): continue
        for op in OP:
            c,b,e=C(k+nm,curto(t),op)
            if c is None: er=e; continue
            c2,b,e=C(k+nm,t,op)
            if c2 is None: er=e; continue
            if extra(b)[1]: er='scratch'; continue
            if params(b)!=params(orig): er='params %s'%(set(params(orig))^set(params(b))); continue
            if best is None or c+.15*c2<best[0]+.15*best[1]: best=(c,c2,b,nm+' '+op[-1],t)
    return s,c0,best,er
from b import B,icb
if __name__=='__main__':
    F={v[0]:v for k,v in T.items() if v and k[3]=='gxm' and v[1]!='progVertex' and ('_ColorGradingBlackLevel' in v[0] or ('icb[' in v[0] and '_BlurOffsets' in v[0]) or v[0] in gera.V or '0.412999988' in v[0])}
    print(len(F),flush=True); R=[]
    with ThreadPoolExecutor(3) as P:
        for s,c0,best,er in P.map(um,F):
            if best: R.append((struct.unpack_from('<I',open(D+h(s)+'f.gxp','rb').read(16),12)[0],best[2],c0,best[0])); print(F[s][2],h(s),c0,'->',best[0],'(pior',best[1],')',best[3],flush=True)
            else: print('XXX',F[s][2],h(s),c0,er[:200],flush=True)
            pickle.dump(R,open(O+'lista.pkl','wb'))
