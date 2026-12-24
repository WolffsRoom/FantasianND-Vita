import sys,re,bisect; sys.path.insert(0,'/root/w/vpk'); import os; os.chdir('/root/w/vpk')
from eb import *
S=simbolos(); A=sorted((0x81000000+(v[0]&~1),v[1],k) for k,v in S.items() if v[2]==2 and v[0]<0x2000000)
IL=[]; eu=0
for l in open('/root/w/cpp/native/Il2CppAssemblies.map',errors='replace'):
    m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{8})\s+\d+\s+(\S+)$',l.rstrip())
    if m and int(m[2],16) and not m[3].startswith(('.','Z:')): IL.append((int(m[1],16)&~1,int(m[2],16),m[3]))
IL.sort(); KA=[a[0] for a in A]; KI=[a[0] for a in IL]; b0=IL[0][0]
BASEIL=0x83A00000; LIG=0x81000000
def nome(a):
    a&=~1
    if 0x81000000<=a<0x825cb000: K,L,x=KA,A,a
    elif BASEIL<=a<BASEIL+0x1660000: K,L,x=KI,IL,a-BASEIL+LIG
    elif 0x82700000<=a<0x82752000: return 'libc+%x'%(a-0x82700000)
    elif 0x82758000<=a<0x8275f000: return 'pthread+%x'%(a-0x82758000)
    elif 0x82760000<=a<0x8278d000: return 'fios+%x'%(a-0x82760000)
    else: return hex(a)
    i=bisect.bisect_right(K,x)-1
    if i<0 or (x-L[i][0]>=L[i][1] and L is not IL): return ''
    return L[i][2]
if __name__=='__main__':
    import subprocess
    print(hex(b0),IL[0][2])
    for l in open(sys.argv[1]):
        a,b=l.split('|',1); r=b.split('|')[1].split(); q=[nome(int(x,16)) for x in r[:2]+r[3:]]; q=[x for x in q if x]
        o=subprocess.run(['c++filt'],input='\n'.join(q),capture_output=True,text=True).stdout.split('\n')
        print(a,'\n    ','\n     '.join(x[:110] for x in o[:int(sys.argv[2])]))
