"""Find every (hash8+size4) reference in the original PAK and patch it in the output ISO."""
import numpy as np,mmap,os,sys
sys.path.insert(0,os.path.dirname(__file__))
import pak
def scan(keys):
    """keys: dict old12->new12. returns list of (abs_iso_offset,new)"""
    f=open(pak.ISO,'rb');m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    first={}
    for k in keys: first.setdefault(int.from_bytes(k[:4],'little'),[]).append(k)
    farr=np.array(sorted(first),dtype=np.uint32)
    start=pak.PAKBASE; end=len(m); CH=1<<26
    hits=[]
    pos=start
    while pos<end:
        n=min(CH+16,end-pos); buf=np.frombuffer(m[pos:pos+n],np.uint8)
        for a in range(4):
            L=(len(buf)-a)//4
            v=buf[a:a+4*L].view('<u4')
            idx=np.nonzero(np.isin(v,farr,assume_unique=False))[0]
            for i in idx:
                o=pos+a+4*int(i)
                if o-pos>=CH and pos+CH<end: continue
                for k in first[int(v[i])]:
                    if m[o:o+12]==k: hits.append((o,keys[k]))
        pos+=CH
    return hits
def apply(out_iso,keys,skip_ranges=()):
    hits=scan(keys)
    with open(out_iso,'r+b') as o:
        for off,new in hits:
            if any(a<=off<b for a,b in skip_ranges): continue
            o.seek(off); o.write(new)
    return len(hits)
