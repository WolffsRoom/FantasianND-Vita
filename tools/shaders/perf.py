import pickle,subprocess,collections,re
from compila import T,D,h,w
from concurrent.futures import ThreadPoolExecutor
def p(t):
    b=D+h(t[0])+('v' if t[1]=='progVertex' else 'f')
    r=subprocess.run(['w32','/root/w/sdk/host_tools/bin/psp2shaderperf.exe','-stats',w(b+'.gxp')],capture_output=True,text=True,errors='replace').stdout
    return t[2],t[1][4],r
if __name__=='__main__':
    import sys
    L=list({v[0]:v for k,v in T.items() if v and k[3]=='gxm' and any(q in v[2] for q in sys.argv[1:])}.values())
    with ThreadPoolExecutor(4) as P: R=list(P.map(p,L))
    print(R[0][2]); d=collections.defaultdict(list)
    for n,s,r in R:
        m=re.search(r'cycles[^\d]*(\d+)',r,re.I); d[n,s].append(int(m[1]) if m else -1)
    for k,v in sorted(d.items()): print(k,len(v),min(v),sorted(v)[len(v)//2],max(v))
