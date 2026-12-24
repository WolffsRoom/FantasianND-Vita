# perfil.py <amostras> <t0> <t1> [thread|principal]: tempo proprio e inclusivo por funcao
import sys,collections,subprocess; sys.path.insert(0,'/root/w/diag/amostra'); from nomes import nome
t0,t1=float(sys.argv[2]),float(sys.argv[3]); C=collections.Counter(); L=[]
for l in open(sys.argv[1]):
    q=l.split(); t=float(q[0])
    if t0<=t<=t1: C[q[1]]+=1; L.append(q)
print('amostras por thread',C.most_common(6)); alvo=C.most_common()[int(sys.argv[4]) if len(sys.argv)>4 else 0][0]
P=collections.Counter(); I=collections.Counter(); n=0
for q in L:
    if q[1]!=alvo: continue
    n+=1; w=[nome(int(x,16)) for x in [q[2],q[3]]+q[5:]]; w=[x for x in w if x and not x.startswith('0x')]
    if not w: continue
    P[w[0]]+=1
    for x in set(w): I[x]+=1
def f(x): return subprocess.run(['c++filt'],input='\n'.join(x),capture_output=True,text=True).stdout.split('\n')
for tit,c,k in (('proprio',P,25),('inclusivo',I,70)):
    m=c.most_common(k); print('==',tit,n)
    for (a,b),z in zip(m,f([a for a,b in m])): print('%5.1f%% %s'%(100*b/n,z[:120]))
