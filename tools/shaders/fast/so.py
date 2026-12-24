# so.py: refaz so os recusados no faz.log e junta a lista
import sys; from faz import *
F={h(v[0]):v[0] for k,v in T.items() if v and k[3]=='gxm' and v[1]!='progVertex'}
R=pickle.load(open(O+'lista.pkl','rb')); X=[l.split()[2] for l in open('faz.log') if l.startswith('XXX')]
for x in X:
    s,c0,best,er=um(F[x]); print(x,c0,best and (best[0],best[1],best[3]),er[:80],flush=True)
    if best: R.append((struct.unpack_from('<I',open(D+x+'f.gxp','rb').read(16),12)[0],best[2],c0,best[0]))
pickle.dump(R,open(O+'lista.pkl','wb')); print(len(R),len({r[0] for r in R}))
