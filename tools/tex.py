"""DHF texture: 8bpp swizzled, mip chain, 256x4 palette at end."""
import struct,numpy as np
def unswz(a,w,h):
    if w<16 or h<8: return a.reshape(h,w)
    return a.reshape(h//8,w//16,8,16).transpose(0,2,1,3).reshape(h,w)
def swz(a,w,h):
    if w<16 or h<8: return a.reshape(-1)
    return a.reshape(h//8,8,w//16,16).transpose(0,2,1,3).reshape(-1)
def info(b,o):
    """o = start of match (first bebebebe). returns dict"""
    fm=b[o+4]; w,h=struct.unpack_from('<HH',b,o+7)
    mips=b[o+37]; d=o+39
    sizes=[(max(w>>i,1),max(h>>i,1)) for i in range(mips)]
    pal=d+sum(x*y for x,y in sizes)
    return dict(fmt=fm,w=w,h=h,mips=mips,data=d,pal=pal,sizes=sizes)
def decode(b,o):
    t=info(b,o); w,h=t['w'],t['h']
    idx=unswz(np.frombuffer(b[t['data']:t['data']+w*h],np.uint8),w,h)
    pal=np.frombuffer(b[t['pal']:t['pal']+1024],np.uint8).reshape(256,4)
    return idx,pal,t
