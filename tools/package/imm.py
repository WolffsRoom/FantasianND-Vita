# imm.py <hex>: funcoes que carregam a constante (mov.w / movs.w / movt com metade baixa 0)
import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]; a=sys.argv[1:]; sys.argv=[sys.argv[0]]
exec(open('/root/w/vpk/xref.py').read())
def modimm(v):
    for r in range(8,32):
        x=((v<<r)|(v>>(32-r)))&0xffffffff
        if 0x80<=x<=0xff: return (r<<7)|(x&0x7f)
h=T[:-1].astype(np.int64); l=T[1:].astype(np.int64)
for x in a:
    v=int(x,16); im=modimm(v); r=[]
    if im is not None:
        i=im>>11; i3=(im>>8)&7; i8=im&0xff
        for w in np.nonzero(((h==(0xF04F|i<<10))|(h==(0xF05F|i<<10)))&((l&0x70FF)==(i3<<12|i8)))[0]: r.append((dono(int(w)*2),hex(int(w)*2+0x81000000)))
    lo,hi=v&0xffff,v>>16; imm=((h&0xF)<<12)|(((h>>10)&1)<<11)|(((l>>12)&7)<<8)|(l&0xFF)
    for w in np.nonzero(((h&0xFBF0)==0xF2C0)&(imm==hi))[0]: 
        if lo==0: r.append((dono(int(w)*2),hex(int(w)*2+0x81000000),'movt'))
    print(x,len(r)); [print('  ',q) for q in r if len(q)==2]
