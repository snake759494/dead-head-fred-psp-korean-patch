"""Rebuild the shared DHF glyph table + two 512x512 8bpp swizzled pages with Hangul."""
import sys,os,struct
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(__file__))
from fontfmt import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
TTF=os.path.join(ROOT,'NanumSquareNeo-bRg.ttf')
SS=4             # supersample
EMPX=14 ;EM=13.5          # pixel size of Hangul body
CELL_H=17        # glyph cell height incl. outline (kanji: 17)
BASE_FROM_TOP=15 # cell row of the game baseline (yoff=-2)
DRAW_BASE=13     # where the TTF baseline is drawn (Hangul sits low in NanumSquareNeo)

def keep_original(ch):
    c=ch
    if 0x3040<=c<=0x30ff or 0x4e00<=c<=0x9fff or c in (0x3005,): return False
    return True

def pal_lookup(pal):
    """map (gray,alpha) -> palette index; palette RGBA gray"""
    g=pal[:,0].astype(float); a=pal[:,3].astype(float)
    def f(gray,alpha):
        d=(g[None,:]-gray[:,None])**2+(a[None,:]-alpha[:,None])**2
        return d.argmin(1).astype(np.uint8)
    return f

def render_hangul(ch,font,lookup):
    """hinted 1-bit render at native size: every stroke on the pixel grid, 1px black outline"""
    W=CELL_H+6; H=CELL_H
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); d.fontmode='1'
    d.text((3,DRAW_BASE),ch,font=font,fill=255,anchor='ls')
    ink=np.asarray(im)>127
    from scipy import ndimage as nd
    ol=nd.binary_dilation(ink,structure=np.ones((3,3),bool))
    ol&=~(nd.binary_fill_holes(ink)&~ink)  # keep enclosed counters (ㅇ,ㅁ) clear
    gray=np.where(ink,255.0,0.0); alpha=np.where(ol,255.0,0.0)
    idx=lookup(gray.ravel(),alpha.ravel()).reshape(ink.shape)
    cols=np.where((idx>0).any(0))[0]
    if len(cols)==0: return None
    x0,x1=cols[0],cols[-1]+1
    return idx[:,x0:x1]

def build(orig_bytes,hangul):
    b=orig_bytes
    T=tables(b); G=glyphs(b,T[0][0])
    tx=textures(b)
    pages=[unswz(np.frombuffer(b[t:t+512*512],np.uint8)).copy() for t in tx]
    pal=np.frombuffer(b[tx[0]+512*512:tx[0]+512*512+1024],np.uint8).reshape(256,4)
    lookup=pal_lookup(pal)
    font=ImageFont.truetype(TTF,EMPX)
    items=[]  # (code, bitmap, meta(b5,b6,b7,b8))
    for g in G:
        if not keep_original(g[0]): continue
        ch,x,y,w,h,yo,lsb,iw,rsb,pg=g
        bm=pages[pg][y:y+h,x:x+w].copy() if w and h else np.zeros((0,0),np.uint8)
        items.append((ch,bm,(yo,lsb,iw,rsb)))
    for ch in sorted(hangul):
        bm=render_hangul(ch,font,lookup)
        w=bm.shape[1]
        items.append((ord(ch),bm,(BASE_FROM_TOP-CELL_H,1,w-3,3)))
    items.sort(key=lambda t:t[0])
    # pack: shelves sorted by height
    new=[np.zeros((512,512),np.uint8) for _ in range(2)]
    order=sorted(range(len(items)),key=lambda i:-items[i][1].shape[0] if items[i][1].size else 0)
    GAP=3;pos={};pg=0;x=GAP;y=GAP;rowh=0
    for i in order:
        bm=items[i][1]
        if bm.size==0: pos[i]=(0,0,0);continue
        h,w=bm.shape
        if x+w+GAP>512: x=GAP;y+=rowh+GAP;rowh=0
        if y+h+GAP>512:
            pg+=1;x=GAP;y=GAP;rowh=0
            if pg>=2: raise RuntimeError('font pages full at %d/%d'%(i,len(items)))
        new[pg][y:y+h,x:x+w]=bm; pos[i]=(pg,x,y); x+=w+GAP; rowh=max(rowh,h)
    tab=bytearray(struct.pack('<I',len(items)))
    for i,(ch,bm,(yo,lsb,iw,rsb)) in enumerate(items):
        pg,x,y=pos[i]; h,w=bm.shape if bm.size else (0,0)
        tab+=struct.pack('<HHHBBbbBBB',ch,x,y,w,h,yo,lsb,iw,rsb,pg)
    return bytes(tab),[swz(p).tobytes() for p in new],new,pg,y

def apply(b,tab,pgs=None):
    """replace every glyph table in b (and the two pages when given)"""
    import chunk
    ops=[]
    if pgs:
        tx=textures(b); ops=[(t,t+512*512,pgs[k]) for k,t in enumerate(tx)]
    for p,n in tables(b):
        assert n==1811,n
        end=p+4+13*n; oldpad=(-end)%4
        newend=p+len(tab); pad=(-newend)%4
        ops.append((p,end+oldpad,tab+b'\0'*pad))
    return chunk.splice(b,ops)

if __name__=='__main__':
    b=open(os.path.join(ROOT,'work/x/Games/jap/5232.bin'),'rb').read()
    hs=set(chr(c) for c in range(0xac00,0xac00+600))
    tab,pgs,new,pg,y=build(b,hs)
    print(len(tab)//13,pg,y)
    Image.fromarray(new[0]).save(os.path.join(ROOT,'work/newpage0.png'))
    Image.fromarray(new[1]).save(os.path.join(ROOT,'work/newpage1.png'))
