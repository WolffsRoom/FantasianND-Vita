# custo.py <log>: custo estimado de pixel por quadro (ciclos por pixel de tela), com os shaders originais e reescritos, para cada linha [gpu]
import re,sys,struct,glob,pickle,os,subprocess
P=pickle.load(open('/root/w/gxm/rapidos/lista.pkl','rb')); R={g:(a,b) for g,_,a,b in P}; R.update({struct.unpack_from('<I',n,12)[0]:(a,b) for g,n,a,b in P})
C='/root/w/gxm/custos.pkl'; K=pickle.load(open(C,'rb')) if os.path.exists(C) else {}
def custo(g):
    if g in R: return R[g]
    return K.get(g,(None,None))
L=open(sys.argv[1],errors='replace').read().split('\n'); dim=None; vis=set()
for l in L:
    if '[teste] OK' in l: print(l[:90])
    m=re.search(r'cenas \d+: (.*)',l)
    if m: dim=[tuple(map(int,x)) for x in re.findall(r'\[\d+ (\d+)x(\d+)',m[1])]; continue
    if '[gpu] programas' in l and dim:
        a=b=0; det=[]
        for s,g,n,x,i in re.findall(r'(\d+):([0-9a-f]{8}) s(\d+) x(\d+) i(\d+)',l):
            s=int(s); g=int(g,16); n=int(n); c0,c1=custo(g)
            if c0 is None: c0=c1=n; 
            if s>=len(dim): continue
            f=dim[s][0]*dim[s][1]/522240
            if s==len(dim)-1: f*=0 if n<6 else .15
            elif int(i)>6 or int(x)>1: f*= (1 if int(i)>40000 else .02) if s==3 else .15      # malhas: nao cobrem a tela toda
            a+=c0*f; b+=c1*f; det.append((c1*f,s,'%08x'%g,c0,c1))
        k=tuple(dim)
        if k in vis: continue
        vis.add(k); det.sort(reverse=True)
        for nome,v in (('antes',a),('depois',b)): print('  %-6s %5.0f ciclos/pixel = %4.1f ms a 222 MHz'%(nome,v,v*522240/16/222e3))
        print('   ',' '.join('%d:%s %g->%g(%.0f)'%(s,g,c0,c1,c) for c,s,g,c0,c1 in det[:9]))
