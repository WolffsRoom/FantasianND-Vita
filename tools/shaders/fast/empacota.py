import struct,pickle
R=sorted(pickle.load(open('/root/w/gxm/rapidos/lista.pkl','rb'))); base=8+12*len(R); idx=b''; dat=b''
for g,b,_,_ in R:
    b=b+b'\0'*(-len(b)%16); idx+=struct.pack('<III',g,base+len(dat),len(b)); dat+=b
open('/root/w/native/sombras.bin','wb').write(b'FSHD'+struct.pack('<I',len(R))+idx+dat); print(len(R),len(dat))
