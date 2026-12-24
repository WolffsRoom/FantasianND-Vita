import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]; a=sys.argv[1:]; sys.argv=[sys.argv[0]]
exec(open('/root/w/vpk/xref.py').read())
h=T[:-1].astype(np.int64); l=T[1:].astype(np.int64); imm=((h&0xF)<<12)|(((h>>10)&1)<<11)|(((l>>12)&7)<<8)|(l&0xFF); mw=((h&0xFBF0)==0xF240); mt=((h&0xFBF0)==0xF2C0)
for x in a:
    va=int(x,16); r=set(); ts=np.nonzero(mt&(imm==va>>16))[0]
    for w in np.nonzero(mw&(imm==(va&0xffff)))[0]:
        j=np.searchsorted(ts,w-12)
        if j<len(ts) and ts[j]<w+14: r.add(dono(int(w)*2)[0])
    print(x,sorted(r))
