"""dados.py <pasta de saida>: junta os bundles convertidos em dadosN.pak + dados.idx (ver Fantasian.Arquivo.cs).
Bundles que carregam juntos ficam perto: a ordem segue o tipo e o prefixo do nome (o prefixo e o hash da pasta original)."""
import os,struct,sys
from pathlib import Path
SA=Path('/root/w/psp2/Media/StreamingAssets'); R=SA/'StandaloneWindows64/packA'; LIM=380<<20
def nomes():
    b=(SA/'pacotes.bin').read_bytes(); n,nl,nd,nb=struct.unpack_from('<4i',b,4); p=20
    ini=struct.unpack_from(f'<{n+1}i',b,p); p+=4*(n+1)+4*(nl+1)+2*n+2*nd; t=b[p:p+nb]
    return [t[ini[i]:ini[i+1]].decode() for i in range(n)]
def main(saida):
    saida=Path(saida); saida.mkdir(parents=True,exist_ok=True); N=nomes(); ix={k:i for i,k in enumerate(N)}
    for f in saida.glob('dados*'): f.unlink()
    st=[0]*len(N); pk=bytearray(b'\xff'*len(N)); k=0; o=open(saida/'dados0.pak','wb'); pos=0; n=0; fora=[]
    for f in sorted((p for p in R.rglob('*') if p.is_file()),key=lambda p:p.relative_to(R).as_posix()):
        r=f.relative_to(R).as_posix()
        if r not in ix: fora.append(r); continue
        d=f.read_bytes()
        if pos+len(d)>LIM: o.close(); k+=1; o=open(saida/f'dados{k}.pak','wb'); pos=0
        i=ix[r]; st[i]=pos>>11; pk[i]=k; o.write(d); z=-len(d)%2048; o.write(bytes(z)); pos+=len(d)+z; n+=1
    o.close(); (saida/'dados.idx').write_bytes(struct.pack('<4sii',b'FNDA',len(N),k+1)+struct.pack(f'<{len(N)}I',*st)+bytes(pk))
    print(n,'bundles em',k+1,'arquivo(s)',sum(f.stat().st_size for f in saida.glob('dados*'))>>20,'MB; fora do indice',len(fora),fora[:3])
if __name__=='__main__': main(sys.argv[1])
