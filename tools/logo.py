"""Redraw ui_logo (Maps/jap #5243): Japanese katakana + subtitle -> Korean, measured placement."""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(__file__))
import tex
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
HEAVY=os.path.join(ROOT,'NanumSquareNeo-eHv.ttf')
GAL7=os.path.join(ROOT,'Galmuri7.ttf')
OFF=140
SUB='목 없는 탐정의 악몽'
KATA=['데드','헤드','프레드']

def masks(a):
    r,g,al=a[...,0],a[...,1],a[...,3]
    red=(al>128)&(r>110)&(g<90); blk=(al>128)&(r<90)&(g<90)
    # subtitle: small red comps lower-right
    sub=red.copy(); sub[:155]=0; sub[:,:95]=0
    lab,n=nd.label(sub); sz=nd.sum(sub,lab,range(1,n+1))
    sm=np.isin(lab,[i+1 for i in range(n) if 3<sz[i]<500])
    # katakana: small black comps inside left red blob
    reg=np.zeros(blk.shape,bool); reg[112:148,48:103]=1
    lab,n=nd.label(blk&reg); sz=nd.sum(blk&reg,lab,range(1,n+1))
    km=np.isin(lab,[i+1 for i in range(n) if 1<sz[i]<200])
    return red,blk,sm,km

def erase(rgba,m,cond):
    """replace pixels in dilated m (where cond) with nearest pixel outside the dilated mask satisfying keep"""
    dm=nd.binary_dilation(m,iterations=1)&cond
    dm|=m
    src=~nd.binary_dilation(dm,iterations=1)
    _,(iy,ix)=nd.distance_transform_edt(~src,return_indices=True)
    out=rgba.copy(); out[dm]=rgba[iy[dm],ix[dm]]
    return out

def arc(pts,n=400):
    pts=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]
    px=np.polyfit(d,pts[:,0],3); py=np.polyfit(d,pts[:,1],3)
    return px,py,d[-1]

def glyph_rgba(ch,font,color,angle,S=8):
    W=font.size*3
    im=Image.new('L',(W,W),0); ImageDraw.Draw(im).text((W/2,W/2),ch,font=font,fill=255,anchor='mm')
    im=im.rotate(-angle,resample=Image.BICUBIC,center=(W/2,W/2))
    return im

def build(b):
    global OFF
    import re; OFF=re.search(rb'\xbe\xbe\xbe\xbe.{8}\xbe\xbe\xbe\xbe.\xff\x00\x00\xbb\xbb\xbb\xbb',b,re.S).start()
    idx,pal,t=tex.decode(b,OFF)
    rgba=pal[idx].astype(np.float32)
    a=rgba.astype(int)
    red,blk,sm,km=masks(a)
    # --- subtitle measurement: per-char centers by along-arc clustering
    # measured per-glyph centers / ink heights (首 な し 探 偵 の 悪 夢)
    cent=[(105.5,202.5),(120.5,205.5),(137.5,206),(154,204),(170.5,199),(184.5,192.5),(195.5,180.5),(205,168)]
    hts=[13,13,13,14,14,12,13,13]
    subcol=np.median(a[sm][:,:3],0)
    print('subtitle centers',np.round(cent,1).tolist(),'heights',hts,'color',subcol)
    # erase subtitle (reddish pixels -> surrounding black)
    rgba=erase(rgba,sm,(a[...,0]>45)&(a[...,3]>128))
    # erase katakana (darkish pixels -> surrounding red)
    ys,xs=np.where(km); print('kata bbox',xs.min(),xs.max(),ys.min(),ys.max())
    dm=km|(nd.binary_dilation(km,iterations=2)&(a[...,0]>=60)&(a[...,0]<188))
    reg=np.zeros(km.shape,bool); reg[112:148,48:103]=1
    bred=np.median(a[reg&(a[...,0]>=188)&(a[...,1]<60)],0)
    print('blob red',bred)
    rgba[dm]=bred
    kcol=np.median(a[km][:,:3],0)
    img=Image.fromarray(np.clip(rgba,0,255).astype(np.uint8),'RGBA')
    # --- subtitle draw along fitted arc
    px,py,L=arc(cent)
    # one Korean syllable per original glyph slot; words pulled together slightly
    d0=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(cent,float),axis=0).T))]
    syl=[c for c in SUB if c!=' ']; words=SUB.split(' ')
    shift=[]
    for w in words:
        n=len(w); shift+=[(n-1)/2-i for i in range(n)]
    pos=[(ch,d0[i]+1.6*shift[i]) for i,ch in enumerate(syl)]
    target=float(np.median(hts))-0.5
    size=12
    for s_ in range(8,30):
        f=ImageFont.truetype(HEAVY,s_*4); bb=f.getbbox('탐')
        if (bb[3]-bb[1])/4>target: break
        size=s_
    print('subtitle size',size,'target',target)
    S=4; f=ImageFont.truetype(HEAVY,size*S)
    big=Image.new('L',(256*S,256*S),0)
    for ch,d in pos:
        x=np.polyval(px,d); y=np.polyval(py,d)
        dx=np.polyval(np.polyder(px),d); dy=np.polyval(np.polyder(py),d)
        ang=0.8*np.degrees(np.arctan2(dy,dx))
        W=f.size*3; g=Image.new('L',(W,W),0)
        ImageDraw.Draw(g).text((W/2,W/2),ch,font=f,fill=255,anchor='mm',stroke_width=1,stroke_fill=255)
        g=g.rotate(-ang,resample=Image.BICUBIC,center=(W/2,W/2))
        big.paste(255,(int(round(x*S-W/2)),int(round(y*S-W/2))),g)
    cov=np.asarray(big.resize((256,256),Image.BOX),np.float32)/255
    out=np.asarray(img).astype(np.float32)
    col=np.array(list(subcol)+[255],np.float32)
    out=out*(1-cov[...,None])+col*cov[...,None]
    # --- katakana replacement: Galmuri9 (pixel font), staggered lines like original
    gf=ImageFont.truetype(GAL7,8)
    lines=[((54,72),(121,130),(119,127)),((61,79),(128,133),(124,132)),((66,93),(136,143),(132,140))]
    ink=np.zeros((256,256),bool)
    LY=[123.5,131.5,139.5]
    for li,(txt,((x0,x1),(ya0,ya1),(yb0,yb1))) in enumerate(zip(KATA,lines)):
        n=len(txt); w=0
        ims=[]
        for ch in txt:
            m=Image.new('1',(16,16),0); ImageDraw.Draw(m).text((2,2),ch,font=gf,fill=1)
            arr=np.asarray(m); cols=np.where(arr.any(0))[0]; rows=np.where(arr.any(1))[0]
            arr=arr[:,cols[0]:cols[-1]+1]
            arr=arr|np.pad(arr,((0,0),(1,0)))[:,:-1]  # faux bold like the heavy original
            ims.append(arr)
        tw=sum(x.shape[1] for x in ims)+(n-1)
        cx=(x0+x1)/2; x=int(round(cx-tw/2))
        yc0=(ya0+ya1)/2; yc1=(yb0+yb1)/2  # line rises left->right
        for i,arr in enumerate(ims):
            fr=(x+arr.shape[1]/2-x0)/max(x1-x0,1)
            yc=LY[li]+(yc1-yc0)*0.5*(min(max(fr,0),1)-0.5)
            rows=np.where(arr.any(1))[0]; arr=arr[rows[0]:rows[-1]+1]
            y=int(round(yc-arr.shape[0]/2))
            ink[y:y+arr.shape[0],x:x+arr.shape[1]]|=arr
            x+=arr.shape[1]+1
    out[ink]=np.array(list(kcol)+[255],np.float32)
    out=np.clip(out,0,255)
    # map to existing palette
    P4=pal.astype(np.float32)
    flat=out.reshape(-1,4)
    d=((flat[:,None,:]-P4[None,:,:])**2).sum(-1)
    nidx=d.argmin(1).astype(np.uint8).reshape(256,256)
    nb=bytearray(b); nb[t['data']:t['data']+256*256]=tex.swz(nidx,256,256).tobytes()
    return bytes(nb),pal[nidx]

if __name__=='__main__':
    import pak
    F,D=pak.listing(); b=pak.read(F[5243])
    nb,prev=build(b)
    im=Image.fromarray(prev,'RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
    bg.resize((1024,1024),Image.NEAREST).save(os.path.join(ROOT,'work/logo_kr4x.png'))
