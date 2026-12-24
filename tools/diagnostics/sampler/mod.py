# mod.py <amostras> t0 t1: tempo proprio por modulo/func + quem chama a libc
import sys,collections; sys.path.insert(0,'/root/w/diag/amostra'); from nomes import nome
import subprocess
t0,t1=float(sys.argv[2]),float(sys.argv[3]); L=[l.split() for l in open(sys.argv[1])]; L=[q for q in L if t0<=float(q[0])<=t1]
C=collections.Counter(q[1] for q in L); alvo=C.most_common(int(sys.argv[4]) if len(sys.argv)>4 else 1)[-1][0]
P=collections.Counter(); Q=collections.Counter(); n=0
def dem(x): return subprocess.run(['c++filt'],input='\n'.join(x),capture_output=True,text=True).stdout.split('\n')
for q in L:
    if q[1]!=alvo: continue
    n+=1; w=[nome(int(x,16)) or '?' for x in [q[2],q[3]]+q[5:]]
    a=w[0]; P[a.split('+')[0] if '+' in a else a]+=1
    if a.startswith('libc') or 'Heap' in a or 'Mutex' in a:
        b=[x for x in w[1:] if not x.startswith(('libc','0x','?','sceHeap','sceKernel','pthread','fios'))][:1]; Q[b[0] if b else '?']+=1
print(n,'amostras')
for c,k in ((P,28),(Q,22)):
    print('=='); m=c.most_common(k)
    for (a,b),z in zip(m,dem([a for a,b in m])): print('%5.1f%% %s'%(100*b/n,z[:130]))
