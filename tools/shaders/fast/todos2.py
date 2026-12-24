from m import *
import gera, collections
from concurrent.futures import ThreadPoolExecutor
from t import perf
N=r'(r\d+)'
def ramifica(s):
    L=s.split('\n'); out=[]; i=0; nb=ng=0
    while i<len(L):
        l=L[i]; m=re.match(r'\s+(r\d+)\.(\w+) = \(-(r\d+)\.(\w+)\) \* \3\.\4 \+ \3\.\4;',l)
        if m:
            for j in range(i+1,min(i+14,len(L))):
                if re.match(r'\s+(r\d+)\.(\w+) = _ColorGradingBlackLevel\.zzz \* r\d+\.\w+ \+ ',L[j]): break
            else: j=0
            if j and any('_ColorGradingBlackLevel.x' in x for x in L[i:j]):
                d=re.match(r'\s+(r\d+\.\w+) = _ColorGradingBlackLevel\.zzz \* r\d+\.\w+ \+ (r\d+\.\w+);',L[j]); 
                resto=[x for x in L[i:j+1]]; out.append('    if (_ColorGradingBlackLevel.x * _ColorGradingBlackLevel.z != 0.0) {'); out+=resto; out.append('    }'+('' if d[1]==d[2] else ' else %s = %s;'%(d[1],d[2]))); nb+=1; i=j+1; continue
        m=re.match(r'\s+(r\d+\.\w+) = log2\((r\d+\.\w+)\);',l)
        if m:
            for j in range(i+1,min(i+8,len(L))):
                e=re.match(r'\s+(\w+\.\w+) = exp2\((r\d+\.\w+)\);',L[j])
                if e: break
            else: e=None
            if e and any('_ColorGradingBlackLevel.w + _ColorGradingBlackLevel.w' in x for x in L[i-3:j]):
                ex=[x for x in L[i:j+1]]; out.append('    if (_ColorGradingBlackLevel.w != 0.5) {'); out+=ex; out.append('    } else %s = max(%s, 0.0);'%(e[1],m[2])); ng+=1; i=j+1; continue
        out.append(l); i+=1
    return '\n'.join(out),nb,ng
if __name__=='__main__':
    F={v[0]:v for k,v in T.items() if v and k[3]=='gxm' and v[1]!='progVertex' and '_ColorGradingBlackLevel' in v[0]}
    c=collections.Counter()
    for s,v in F.items():
        n,a,b=ramifica(s); c[(v[2],a,b)]+=1
    print(c)
