# xref.py <nome>: quem chama (bl direto ou movw/movt+blx)
import sys,struct,re; sys.path.insert(0,'/root/w/vpk')
from eb import simbolos
from capstone import *
import numpy as np
D=open('/root/w/psp2/eboot.bin','rb').read(); s=simbolos(); A=sorted((v[0]&~1,v[1],k) for k,v in s.items() if v[2]==2)
import bisect; K=[a[0] for a in A]
T=np.frombuffer(D[0x1100:0x1100+0x131c000],'<u2')
def dono(o):
    i=bisect.bisect_right(K,o)-1; return A[i][2],o-A[i][0]
for q in sys.argv[1:]:
    k=[x for x in s if x.startswith(q) and s[x][2]==2][0]; alvo=s[k][0]&~1; print('==',k,hex(alvo+0x81000000))
    h=T[:-1].astype(np.int64); l=T[1:].astype(np.int64); pc=np.arange(len(h))*2+4
    m=((h&0xF800)==0xF000)&((l&0xC000)==0xC000)
    S=(h>>10)&1; J1=(l>>13)&1; J2=(l>>11)&1; I1=1-(J1^S); I2=1-(J2^S)
    im=(S<<24)|(I1<<23)|(I2<<22)|((h&0x3FF)<<12)|((l&0x7FF)<<1); im=np.where(S==1,im-(1<<25),im)
    for i in np.nonzero(m&((pc+im)&~3==alvo&~3))[0]: print('  bl ',dono(int(i)*2))
    va=(alvo|1)+0x81000000; lo,hi=va&0xffff,va>>16
    # movw imm: h=11110i100100imm4 l=0imm3 Rd imm8
    imm=((h&0xF)<<12)|(((h>>10)&1)<<11)|(((l>>12)&7)<<8)|(l&0xFF); mw=((h&0xFBF0)==0xF240); mt=((h&0xFBF0)==0xF2C0)
    ts=np.nonzero(mt&(imm==hi))[0]; ws=np.nonzero(mw&(imm==lo))[0]
    for w in ws:
        j=np.searchsorted(ts,w-10)
        while j<len(ts) and ts[j]<w+12: print('  mov',dono(int(w)*2)); break
