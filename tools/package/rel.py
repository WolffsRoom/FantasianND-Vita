"""rel.py: tabela de relocacoes do eboot -> quem referencia cada endereco."""
import struct,bisect,collections,pickle
from eb import simbolos
D=open('/root/w/u18v/PlaybackEngines/PSP2Player/PSP2Player_Il2cpp.self','rb').read()
def relocs(b=D):
    h=struct.unpack_from('<16sHHIIIIIHHHHHH',b,0xA0); seg=[struct.unpack_from('<8I',b,0xE0+i*32) for i in range(h[10])]
    for ph in seg:
        if ph[0]!=0x60000000: continue
        p,e=ph[1]+0x1000,ph[1]+0x1000+ph[4]
        while p<e:
            w,v=struct.unpack_from('<II',b,p); f=w&15
            if f==0:
                o=struct.unpack_from('<I',b,p+8)[0]; sy=(w>>4)&15; c=(w>>8)&255; ds=(w>>16)&15; c2=(w>>20)&255; d2=(w>>28)*2
                yield p,f,ds,o,sy,v,c,c2,d2; p+=12
            else:
                sy=(w>>4)&15; c=(w>>8)&255; ds=(w>>16)&15; o=(w>>20)|((v&1023)<<12); a=v>>10
                yield p,f,ds,o,sy,a,c,0,0; p+=8
if __name__=='__main__':
    import sys
    S=simbolos(); A=sorted((v[0]&~1,k) for k,v in S.items() if v[2]==2); K=[a[0] for a in A]
    don=lambda o:(A[bisect.bisect_right(K,o)-1][1][:100],hex(o))
    R=collections.defaultdict(list); cs=collections.Counter()
    for r in relocs(): cs[r[1],r[6],r[7],r[8]]+=1; R[r[4],r[5]].append(r)
    print(cs.most_common(20))
    for q in sys.argv[1:]:
        t=S[q][0]
        for a in (t,t&~1):
            for r in R.get((0,a),[]):
                print(q,hex(a),'fmt',r[1],'seg',r[2],don(r[3]) if r[2]==0 else hex(r[3]),r[6:])
            if t&1==0: break
