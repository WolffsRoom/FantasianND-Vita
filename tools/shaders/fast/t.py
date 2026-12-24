import subprocess,sys,re,os,struct
w=lambda p:'Z:'+p.replace('/','\\')
def comp(n,s,*op,prof='sce_fp_psp2'):
    open(f'/tmp/ot/{n}.cg','w').write(s)
    if os.path.exists(f'/tmp/ot/{n}.gxp'): os.remove(f'/tmp/ot/{n}.gxp')
    r=subprocess.run(['w32','/root/w/sdk/host_tools/bin/psp2cgc.exe',w(f'/tmp/ot/{n}.cg'),*(op or ('-O3','-fastmath','-nofastint')),'-W1','-fx','-profile',prof,'-entry','main','-o',w(f'/tmp/ot/{n}.gxp')],capture_output=True,text=True,errors='replace')
    if not os.path.exists(f'/tmp/ot/{n}.gxp'): return 'ERRO '+(r.stdout+r.stderr)[:900]
    return perf(f'/tmp/ot/{n}.gxp')
def perf(g):
    r=subprocess.run(['w32','/root/w/sdk/host_tools/bin/psp2shaderperf.exe','-stats',w(g)],capture_output=True,text=True,errors='replace').stdout
    return r
