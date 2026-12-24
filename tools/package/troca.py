"""troca.py <bundle>...: reconverte bundles e os grava dentro dos .pak ja montados (no lugar se couber, senao no fim do ultimo), atualizando o indice."""
import sys,os,struct; sys.path[:0]=['/root/w/conv','/root/w/gxm','/root/w/vpk']
import converte_tudo as C, dados as D
DD='/root/w/dados/'
def grava(ks):
    N={k:i for i,k in enumerate(D.nomes())}; ks=[k[6:] for k in ks]; b=bytearray(open(DD+'dados.idx','rb').read()); _,n,q=struct.unpack_from('<4sii',b,0); st=list(struct.unpack_from(f'<{n}I',b,12)); pk=b[12+4*n:]
    for k in ks:
        i=N[k]; d=open(C.O+'packA/'+k,'rb').read(); s=(len(d)+2047)>>11
        prox=min([st[j] for j in range(n) if pk[j]==pk[i] and st[j]>st[i]] or [os.path.getsize(DD+f'dados{pk[i]}.pak')>>11]) if pk[i]!=255 else 0
        if pk[i]!=255 and st[i]+s<=prox: a,p=pk[i],st[i]
        else: a=q-1; p=os.path.getsize(DD+f'dados{a}.pak')>>11
        with open(DD+f'dados{a}.pak','r+b') as f: f.seek(p<<11); f.write(d+bytes(-len(d)%2048))
        st[i]=p; pk[i]=a; print(k,len(d),'pak',a,'setor',p)
    b[12:12+4*n]=struct.pack(f'<{n}I',*st); b[12+4*n:]=pk; open(DD+'dados.idx','r+b').write(b)
if __name__=='__main__':
    C.prepara()
    for k in sys.argv[1:]:
        r=C.um(k); print(r[0],r[3],r[5])
        if r[3]: sys.exit(1)
    grava(sys.argv[1:])
