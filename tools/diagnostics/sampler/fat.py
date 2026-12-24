# fat.py <amostras> t0 t1 [filtro]: inclusivo da thread principal, so C# (nomes com _m) e grandes funcoes da engine
import sys,collections,re; sys.path.insert(0,'/root/w/diag/amostra'); from nomes import nome
t0,t1=float(sys.argv[2]),float(sys.argv[3]); L=[l.split() for l in open(sys.argv[1])]; L=[q for q in L if t0<=float(q[0])<=t1]
C=collections.Counter(q[1] for q in L); alvo=C.most_common(1)[0][0]; print('threads',C.most_common(5))
I=collections.Counter(); n=0
for q in L:
    if q[1]!=alvo: continue
    n+=1; w={nome(int(x,16)) for x in [q[2],q[3]]+q[5:]}
    for x in w:
        if x and re.search(r'_m\d{5,}',x): I[x]+=1
for a,b in I.most_common(45): print('%5.1f%% %s'%(100*b/n,a[:110]))
