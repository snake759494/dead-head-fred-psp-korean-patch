import struct
import numpy as np
FONTNAMES=[b'font_impact_DHF_sm',b'font_impact_DHF_med',b'font_benfont',b'font_impact_DHF_big']
def tables(b):
    """return list of (pos_of_count, n) for glyph tables"""
    out=[];i=0
    while True:
        i=b.find(b'\x00\x00\x88\x41\x00\x00\x70\x41',i+1)
        if i<0: break
        p=i+16; n=struct.unpack_from('<I',b,p)[0]
        if 100<n<5000: out.append((p,n))
    return out
def glyphs(b,p):
    n=struct.unpack_from('<I',b,p)[0]; G=[]
    for k in range(n): G.append(list(struct.unpack_from('<HHHBBbbBBB',b,p+4+13*k)))
    return G
def textures(b):
    """(start of pixel data) for dhfj1, dhfj2 : 512x512 8bpp swizzled + 1024 palette"""
    res=[]
    for nm in [b'font_impact_dhfj1',b'font_impact_dhfj2']:
        i=b.find(nm); j=b.find(b'\x01\x00\x00\x00\x01\x00\x02\x00\x02\x01\x00\x00',i)
        res.append(j+11)
    return res
def unswz(a,w=512,h=512):
    return a.reshape(h//8,w//16,8,16).transpose(0,2,1,3).reshape(h,w)
def swz(a,w=512,h=512):
    return a.reshape(h//8,8,w//16,16).transpose(0,2,1,3).reshape(-1)
