import struct,sys
b=open(sys.argv[1],'rb').read()
# FSELF: ELF em elf_offset; segmentos conforme segment_info
elfo,pho,_,sio,_=struct.unpack_from('<5Q',b,0x40) if b[:4]==b'SCE\0' else (0,0,0,0,0)
print('cab',hex(elfo),hex(pho),hex(sio))
ent=struct.unpack_from('<I',b,elfo+24)[0]; n=struct.unpack_from('<H',b,elfo+44)[0]; P=[struct.unpack_from('<8I',b,pho+32*i) for i in range(n)]; SI=[struct.unpack_from('<4Q',b,sio+32*i) for i in range(n)]
print('entry',hex(ent),[ [hex(x) for x in p[:6]] for p in P[:2]],[hex(s[0]) for s in SI[:2]])
s=ent>>30; off=ent&0x3fffffff; F=[x[0] for x in SI]; mo=F[s]+off; print('mod',b[mo+4:mo+31]); et,ee,it,ie=struct.unpack_from('<4I',b,mo+36); print('imports',hex(it),hex(ie))
def rd(a,k):
    for p,f in zip(P[:2],F): 
        if p[2]<=a<p[2]+p[4]: return b[f+a-p[2]:f+a-p[2]+k]
    return b''
i=it; c=0
while i<ie and c<80:
    h=b[F[s]+i:F[s]+i+52]; sz=h[0]; c+=1
    if sz not in(0x34,0x24): print('fim',sz); break
    ver,at,nf,nv,nt=struct.unpack_from('<HHHHH',h,2)
    nid,nm=struct.unpack_from('<2I',h,16) if sz==0x34 else struct.unpack_from('<2I',h,12)
    ft,fe=struct.unpack_from('<2I',h,28) if sz==0x34 else struct.unpack_from('<2I',h,20)
    nome=rd(nm,28).split(b'\0')[0]; N=[hex(x) for x in struct.unpack('<%dI'%min(nf,20),rd(ft,4*min(nf,20)))]
    print(sz,'at',hex(at),'nf',nf,hex(nid),nome,N if b'ower' in nome else ''); i+=sz
