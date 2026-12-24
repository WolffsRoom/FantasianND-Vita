import sys; sys.path.insert(0,'/root/w/vpk')
from eb import *
import struct
from capstone import *
D=open('/root/w/psp2/eboot.bin','rb').read(); s=simbolos(); por={}
for k,v in s.items(): por.setdefault(v[0]&~1,k)
B=0x81000000
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
def rd(va,n): o=va-B+0x1100; return D[o:o+n]
for q in sys.argv[1:]:
    k=[x for x in s if x.startswith(q) and s[x][2]==2][0]; a=s[k][0]; va=(a&~1); va=va if va>=B else va+B
    print('==',k,hex(va)); r={}
    for i in md.disasm(rd(va,s[k][1]),va):
        c=''
        if i.mnemonic in('movw','mov.w') and '#' in i.op_str:
            g,x=i.op_str.split(', #'); 
            try:r[g]=int(x,0)
            except: pass
        if i.mnemonic=='movt':
            g,x=i.op_str.split(', #'); r[g]=(r.get(g,0)&0xffff)|int(x,0)<<16; b=rd(r[g],60).split(b'\0')[0]; n=por.get((r[g]&~1)) or por.get((r[g]&~1)-B); c='%x %s'%(r[g],n if n else repr(b if b.isascii() else ''))
        if i.mnemonic.startswith('b') and '#' in i.op_str:
            t=int(i.op_str.split('#')[-1],0); c=por.get(t,por.get(t-B,''))[:90]
        print(hex(i.address)[-6:],i.mnemonic,i.op_str,' ;',c)
