# fixo.py <amostras> t0 t1 [n]: perfil da thread principal (executando / C# mais proximo / C# inclusivo / nativo inclusivo)
import sys,collections,subprocess; sys.path.insert(0,'/root/w/diag/amostra'); from nomes import nome
t0,t1=float(sys.argv[2]),float(sys.argv[3]); N=int(sys.argv[4]) if len(sys.argv)>4 else 40
L=[l.split() for l in open(sys.argv[1])]; al=collections.Counter(q[1] for q in L).most_common(1)[0][0]
A,B,I,V=[collections.Counter() for _ in range(4)]; n=0; c={}
def nm(x):
    if x not in c: c[x]=(nome(int(x,16)) or '?').split('+')[0]
    return c[x]
for q in L:
    if q[1]!=al or not t0<=float(q[0])<=t1: continue
    n+=1; w=[nm(x) for x in [q[2],q[3]]+q[5:]]; A[w[0]]+=1; cs=[x for x in w if '_m' in x and any(k.isdigit() for k in x[-9:])]; B[cs[0] if cs else '-']+=1
    for x in set(cs): I[x]+=1
    for x in set(w)-set(cs): V[x]+=1
def d(x): return subprocess.run(['c++filt'],input='\n'.join(x),capture_output=True,text=True).stdout.split('\n')
print(n,'amostras')
for t,k in(('EXECUTANDO',A),('C# MAIS PROXIMO',B),('C# INCLUSIVO',I),('NATIVO INCLUSIVO',V)):
    m=k.most_common(N); print('==',t)
    for (a,b),z in zip(m,d([a for a,b in m])): print('%5.1f%% %s'%(100*b/n,z[:120]))
