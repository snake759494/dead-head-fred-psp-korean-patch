import struct
MK=b'\xbb\xbb\xbb\xbb'
def chunks(b):
    """chunk headers: 4-aligned marker, end within file, properly nested"""
    cand=[];i=b.find(MK)
    while i>=0:
        if i%4==0:
            e=struct.unpack_from('<I',b,i+4)[0]+8
            if i+8<=e<=len(b): cand.append((i,e))
        i=b.find(MK,i+1)
    out=[];stack=[(0,len(b))]
    for i,e in cand:
        while stack and i>=stack[-1][1]: stack.pop()
        if stack and e<=stack[-1][1]:
            out.append(i);stack.append((i,e))
    return out
def strings(b):
    res=[]
    for i in chunks(b):
        e=struct.unpack_from('<I',b,i+4)[0]+8
        if b[i+8:i+12]!=b'\x04\0\0\0': continue
        n=struct.unpack_from('<I',b,i+12)[0]
        if n==0 or i+16+2*n+4>e: continue
        raw=b[i+16:i+16+2*n]
        if raw[-2:]!=b'\0\0': continue
        try: s=raw[:-2].decode('utf-16le')
        except: continue
        res.append((i,s))
    return res
def replace(b,edits):
    """edits: {pos:newstr}. Rebuild buffer; fix all chunk end offsets."""
    hdr=chunks(b)
    segs=[];last=0;shifts=[]  # (editpoint_old, delta)
    for pos in sorted(edits):
        n=struct.unpack_from('<I',b,pos+12)[0]
        tail=pos+16+2*n          # idx,hash
        oldend=tail+4; oldend+=(-oldend)%4
        new=struct.pack('<I',len(edits[pos])+1)+(edits[pos]+'\0').encode('utf-16le')+b[tail:tail+4]
        st=pos+12; newend=st+len(new); pad=(-newend)%4; new+=b'\0'*pad
        segs.append(b[last:st]); segs.append(new); last=oldend
        shifts.append((st,len(new)-(oldend-st)))
    segs.append(b[last:]); out=bytearray(b''.join(segs))
    import bisect
    pts=[s for s,_ in shifts]; cum=[0]
    for _,d in shifts: cum.append(cum[-1]+d)
    def mp(x,strict=True):  # position after all edits with editpoint < x
        k=bisect.bisect_left(pts,x); return x+cum[k]
    for h in hdr:
        e=struct.unpack_from('<I',b,h+4)[0]+8
        nh=mp(h); ne=mp(e)
        assert out[nh:nh+4]==MK
        struct.pack_into('<I',out,nh+4,ne-8)
    fix_alloc(b,out,mp,edits)
    return bytes(out)

def splice(b,ops):
    """ops: list of (start,end,newbytes) non-overlapping. Fix chunk ends."""
    hdr=chunks(b)
    ops=sorted(ops); segs=[];last=0;pts=[];cum=[0]
    for s,e,nb in ops:
        segs.append(b[last:s]);segs.append(nb);last=e
        pts.append(s);cum.append(cum[-1]+len(nb)-(e-s))
    segs.append(b[last:]);out=bytearray(b''.join(segs))
    import bisect
    def mp(x):
        k=bisect.bisect_left(pts,x);return x+cum[k]
    for h in hdr:
        e=struct.unpack_from('<I',b,h+4)[0]+8
        nh=mp(h);ne=mp(e); assert out[nh:nh+4]==MK
        struct.pack_into('<I',out,nh+4,ne-8)
    fix_alloc(b,out,mp)
    return bytes(out)

import re as _re
RES=_re.compile(rb'\x01\x1c\x01\x01\x00')
def g16(n): return (2*n+4+15)&~15
def fix_alloc(b,out,mp,edits=None):
    """resource header: 01 tt tt tt 00 | hash8 | u32 allocsize | 01 00 00 | chunk.
    allocsize = C + sum(align16(2*nchars+4)) over its strings (nchars incl. terminator).
    The (hash8,size) pair is also referenced from other files -> recorded in ALLOC_UPDATES."""
    upd={}
    for j in chunks(b):
        i=j-20
        if not (i>=0 and b[i]==1 and b[i+4]==0 and b[j-3:j]==bytes([1,0,0])): continue
        e=struct.unpack_from('<I',b,j+4)[0]+8
        dg=0
        if edits:
            for p,s in edits.items():
                if j<p<e:
                    n=struct.unpack_from('<I',b,p+12)[0]
                    dg+=g16(len(s)+1)-g16(n)
        d=(mp(e)-mp(j))-(e-j)
        typ=b[i+1:i+4]
        if typ==bytes([0x1c,1,1]): delta=dg
        else: delta=max(dg,((d+15)&~15) if d>0 else 0,0)
        if delta:
            key=b[i+5:i+17]
            sz=struct.unpack_from('<I',b,i+13)[0]
            upd[key]=key[:8]+struct.pack('<I',sz+delta)
    ALLOC_UPDATES.update(upd)
    for k,v in upd.items():
        p=out.find(k)
        while p>=0:
            out[p:p+12]=v; p=out.find(k,p+12)
ALLOC_UPDATES={}
