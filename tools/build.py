"""Full build: translations -> jap .loc files, Hangul font, ISO."""
import sys,os,json,glob,re
sys.path.insert(0,os.path.dirname(__file__))
import pak,chunk,font
ROOT=pak.ROOT
OUT=os.path.join(ROOT,'Dead Head Fred - Kubinashi Tantei no Akumu (Korean).iso')
JP=re.compile('[぀-ヿ一-鿿]')

def load_tr():
    src={e['id']:e['ja'] for e in json.load(open(os.path.join(ROOT,'translation/source.json'),encoding='utf-8'))}
    tr={}
    for fn in sorted(glob.glob(os.path.join(ROOT,'translation/out/*.json'))):
        try: d=json.load(open(fn,encoding='utf-8'))
        except Exception as e: print('skip',fn,e); continue
        for k,v in d.items(): tr[src[int(k)]]=v
    fx=os.path.join(ROOT,'translation/fixes.json')
    if os.path.exists(fx):
        for k,v in json.load(open(fx,encoding='utf-8')).items(): tr[src[int(k)]]=v
    return tr

HANGUL=re.compile('[가-힣]')
def norm(s):
    # engine word-wrap overflows on U+0020 in long lines (built for spaceless Japanese)
    if HANGUL.search(s): s=s.replace(' ',' ')
    return s

def main(out=OUT,extra=None,only=None,notext=False,nofont=False,onlyfiles=None,trfilter=None):
    tr=load_tr()
    if extra: tr.update(extra)
    tr={k:norm(v) for k,v in tr.items()}
    files,dirs=pak.listing(); f=open(pak.ISO,'rb')
    mods={}; used=set(); missing=0
    jidx=[k for k,x in enumerate(files) if x['path'].endswith('/jap') and (not only or x['path'].split('/')[1] in only)]
    if onlyfiles: jidx=[k for k in jidx if k in onlyfiles]
    for k in jidx:
        b=pak.read(files[k],f)
        if b[:4]!=b'\xaf\xfa\xaf\xfa': continue
        ed={}
        for p,s in chunk.strings(b):
            if s in tr and (not trfilter or eval(trfilter)): ed[p]=tr[s]; used.update(tr[s])
            elif JP.search(s): missing+=1
        if ed or font.tables(b): mods[k]=(b,ed)
    hangul=set(c for c in used if '가'<=c<='힣')
    print('strings missing translation:',missing,' hangul glyphs:',len(hangul))
    base=pak.read(files[5232],f)
    tab,pgs,_,pg,y=font.build(base,hangul); print('font pages used',pg,y)
    res={}
    for k,(b,ed) in mods.items():
        if ed and not notext: b=chunk.replace(b,ed)
        if font.tables(b) and not nofont: b=font.apply(b,tab,pgs if k==5232 else None)
        res[k]=b
    import logo
    lb=res.get(5243) or pak.read(files[5243],f)
    res[5243]=logo.build(lb)[0]
    upd=dict(chunk.ALLOC_UPDATES)
    print('alloc updates',len(upd))
    for k in res:
        bb=bytearray(res[k])
        for o,nw in upd.items():
            p=bb.find(o)
            while p>=0: bb[p:p+12]=nw; p=bb.find(o,p+12)
        res[k]=bytes(bb)
    pak.build(res,out)
    import refpatch
    print('ref patches',refpatch.apply(out,upd,pak.SKIP))
    import sfo; sfo.apply(out)
    print('built',out,os.path.getsize(out))

if __name__=='__main__':
    main(*(sys.argv[1:2]))
