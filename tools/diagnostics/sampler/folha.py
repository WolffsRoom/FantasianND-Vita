# folha.py <amostras> t0 t1: por amostra da principal, a funcao em execucao + o 1o metodo C# acima dela
import sys,collections,subprocess; sys.path.insert(0,'/root/w/diag/amostra'); from nomes import nome
t0,t1=float(sys.argv[2]),float(sys.argv[3]); L=[l.split() for l in open(sys.argv[1])]; al=collections.Counter(q[1] for q in L).most_common(1)[0][0]
A=collections.Counter(); B=collections.Counter(); n=0
for q in L:
    if q[1]!=al or not t0<=float(q[0])<=t1: continue
    n+=1; w=[nome(int(x,16)) or '?' for x in [q[2],q[3]]+q[5:]]; A[w[0].split('+')[0]]+=1
    cs=[x for x in w if '_m' in x and any(c.isdigit() for c in x[-9:])]; B[cs[0] if cs else '-']+=1
def d(x): return subprocess.run(['c++filt'],input='\n'.join(x),capture_output=True,text=True).stdout.split('\n')
print(n)
for t,c in(('EXECUTANDO',A),('C# MAIS PROXIMO',B)):
    m=c.most_common(34); print('==',t)
    for (a,b),z in zip(m,d([a for a,b in m])): print('%5.1f%% %s'%(100*b/n,z[:110]))
