import struct,pickle,hashlib,os,subprocess,sys,collections,re
from concurrent.futures import ThreadPoolExecutor
T=pickle.load(open('/root/w/gxm/T.pkl','rb'));D='/root/w/gxm/c/';os.makedirs(D,exist_ok=True)
def h(t): return hashlib.md5(t.encode()).hexdigest()[:16]
def w(p): return 'Z:'+p.replace('/','\\')
def sem_rascunho(b,s):
    """O programa derramou registradores em memoria auxiliar, que a Unity nao reserva: tenta opcoes ate caber, da mais precisa para a menos."""
    meia=re.sub(r'(?m)^    float4 (r\d+|o0) = float4\(',r'    half4 \1 = half4(',s)
    for txt,op in ((s,['-O2','-fastmath','-nofastint']),(s,['-O1','-fastmath','-nofastint']),(s,['-O3','-fastmath','-nofastint','-fastprecision']),(meia,['-O3','-fastmath','-nofastint']),(meia,['-O4','-fastmath','-fastprecision'])):
        t=b+'_t'; open(t+'.cg','w').write(txt)
        for e in('.gxp','.sdb'):
            if os.path.exists(t+e): os.remove(t+e)
        subprocess.run(['w32','/root/w/sdk/host_tools/bin/psp2cgc.exe',w(t+'.cg'),*op,'-fx','-profile','sce_fp_psp2','-entry','main','-o',w(t+'.gxp'),'-xmlsdb',w(t+'.sdb')],capture_output=True)
        if os.path.exists(t+'.gxp') and struct.unpack_from('<I',open(t+'.gxp','rb').read(84),80)[0]==0:
            os.replace(t+'.gxp',b+'.gxp'); os.replace(t+'.sdb',b+'.sdb'); print('sem rascunho',b[-17:],' '.join(op),'meia' if txt is meia else ''); break
    else: print('AINDA COM RASCUNHO',b)
    for e in('.cg','.gxp','.sdb'):
        if os.path.exists(b+'_t'+e): os.remove(b+'_t'+e)
def cg(t):
    s,pr,nm=t[:3];b=D+h(s)+('v' if pr=='progVertex' else 'f')
    if os.path.exists(b+'.gxp') and os.path.exists(b+'.sdb'): return b,None
    open(b+'.cg','w').write(s)
    r=subprocess.run(['w32','/root/w/sdk/host_tools/bin/psp2cgc.exe',w(b+'.cg'),'-O3','-W3','-fastmath','-fx','-nofastint','-profile','sce_vp_psp2' if pr=='progVertex' else 'sce_fp_psp2','-entry','main','-o',w(b+'.gxp'),'-xmlsdb',w(b+'.sdb')],capture_output=True,text=True,errors='replace')
    if pr!='progVertex' and os.path.exists(b+'.gxp') and struct.unpack_from('<I',open(b+'.gxp','rb').read(84),80)[0]: sem_rascunho(b,s)
    return b,(r.stdout+r.stderr if not os.path.exists(b+'.gxp') else None)
if __name__=='__main__':
    ls=list({v[0]:v for k,v in T.items() if v and k[3]=='hlsl'}.values());L=''
    for s,pr,nm,*_ in ls:
        b=D+h(s)+'d';open(b+'.hlsl','w').write(s);L+=f'{w(b+".hlsl")} {w(b+".dxbc")} {"vs_4_0" if pr=="progVertex" else "ps_4_0"}\n'
    open('l.txt','w').write(L)
    r=subprocess.run(['w32','/root/w/gxm/fxc.exe',r'Z:\root\w\u18\Tools\D3Dcompiler_47.dll',r'Z:\root\w\gxm\l.txt'],capture_output=True,text=True,errors='replace');e=[x for x in r.stdout.splitlines() if 'error' in x]
    print('hlsl',len(ls),'erros',len(e));print(*e[:12],sep='\n')
    gs=list({v[0]:v for k,v in T.items() if v and k[3]=='gxm'}.values())
    with ThreadPoolExecutor(4) as P: R=list(P.map(cg,gs))
    er=[(b,x,g) for (b,x),g in zip(R,gs) if x]
    print('cg',len(gs),'erros',len(er)); c=collections.Counter(re.sub(r'.*?(error [^\n]*).*',r'\1',x,flags=re.S)[:110] for _,x,_ in er);print(*c.most_common(20),sep='\n')
    for b,x,g in er[:6]: print(g[2],b,x[:500])
