import struct
d=bytearray(open('/root/w/u18v/PlaybackEngines/PSP2Player/PSP2Player_Il2cpp.self','rb').read()) if __import__('os').path.exists('/root/w/u18v/PlaybackEngines/PSP2Player/PSP2Player_Il2cpp.self') else bytearray(open('/root/w/psp2/eboot.bin','rb').read())
T=0x1100; B=0x81000000; N=0x15cae80
from capstone import *
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
def dis(a,n=80):
    o=a-B+T
    for i in md.disasm(bytes(d[o:o+n]),a): print(hex(i.address),i.mnemonic,i.op_str)
def simbolos():
    import struct,os,pickle
    c='/root/w/vpk/simbolos.pkl'
    if os.path.exists(c): return pickle.load(open(c,'rb'))
    h=struct.unpack_from('<16sHHIIIIIHHHHHH',d,0xA0); so=h[6]+0x1000; S=[struct.unpack_from('<10I',d,so+40*i) for i in range(h[12])]
    r={}
    for s in S:
        if s[1]==2:
            st=S[s[6]]
            for k in range(0,s[5],16):
                n,v,z,i,o,sh=struct.unpack_from('<IIIBBH',d,s[4]+0x1000+k)
                a=st[4]+0x1000+n; e=d.find(b'\0',a); nm=bytes(d[a:e]).decode('latin1')
                if nm and v and i&15 in(1,2): r[nm]=(v,z,i&15)
    pickle.dump(r,open(c,'wb')); return r
