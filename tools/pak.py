import struct,os,shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
ISO=os.path.join(ROOT,'Dead Head Fred - Kubinashi Tantei no Akumu (Japan) (v1.03).iso')
PAKSEC=57616; PAKBASE=PAKSEC*0x800
HDRSZ=0xd000
def header():
    f=open(ISO,'rb');f.seek(PAKBASE);return f.read(61*0x800)
def parse(h):
    pos=0x800; nb=0x800+struct.unpack_from('<I',h,4)[0]
    def nm(o):
        p=nb+(o&0x7fffffff); return h[p:h.index(b'\0',p)].decode('latin1')
    files=[];dirs=[]
    def walk(path,d,dpos):
        nonlocal pos
        n,sec,nf,c,nd,e=d
        di=len(dirs); dirs.append(dict(path=path,sec=sec,pos=dpos,nf=nf))
        off=sec*0x800
        for i in range(nf):
            fn,sz=struct.unpack_from('<II',h,pos)
            files.append(dict(dir=di,path=path,name=fn,off=off,size=sz,pos=pos)); pos+=8
            off+=(sz+0x7ff)&~0x7ff
        subs=[]
        for i in range(nd):
            dd=struct.unpack_from('<6I',h,pos); subs.append((path+'/'+nm(dd[0]),dd,pos)); pos+=24
        for s in subs: walk(*s)
    root=struct.unpack_from('<6I',h,pos); pos+=24
    walk('',root,0x800)
    return files,dirs
def listing():
    h=header(); return parse(h)
def read(fi,f=None):
    f=f or open(ISO,'rb'); f.seek(PAKBASE+fi['off']); return f.read(fi['size'])
def build(mods,out):
    """mods: {file_index: bytes}. Copy ISO, relocate dirs with modified files to PAK end."""
    h=bytearray(header()); files,dirs=parse(bytes(h))
    src=open(ISO,'rb')
    shutil.copyfile(ISO,out)
    isosize=os.path.getsize(ISO)
    o=open(out,'r+b')
    pakend=isosize-PAKBASE  # append from end of iso (aligned)
    moddirs=sorted(set(files[i]['dir'] for i in mods))
    global SKIP
    SKIP=[]
    for di in moddirs:
        d=dirs[di]
        fl=[(k,fi) for k,fi in enumerate(files) if fi['dir']==di]
        oldspan=sum((fi['size']+0x7ff)&~0x7ff for k,fi in fl)
        newspan=sum(((len(mods[k]) if k in mods else fi['size'])+0x7ff)&~0x7ff for k,fi in fl)
        inplace=newspan<=oldspan
        base=d['sec']*0x800 if inplace else pakend
        SKIP.append((PAKBASE+d['sec']*0x800,PAKBASE+d['sec']*0x800+oldspan))
        if not inplace: struct.pack_into('<I',h,d['pos']+4,pakend//0x800)
        cur=base
        for k,fi in fl:
            x=mods.get(k)
            if x is None and cur==fi['off']:
                cur+=(fi['size']+0x7ff)&~0x7ff; continue
            if x is None: x=read(fi,src)
            o.seek(PAKBASE+cur); o.write(x); pad=(-len(x))%0x800; o.write(b'\0'*pad)
            cur+=len(x)+pad
            struct.pack_into('<I',h,fi['pos']+4,len(x))
        if inplace:
            o.seek(PAKBASE+cur); o.write(b'\0'*(base+oldspan-cur))
        else: pakend=cur
        print(d['path'],'inplace' if inplace else 'relocated')
    o.seek(PAKBASE); o.write(h)
    total=PAKBASE+pakend; o.truncate(total)
    paksize=pakend
    # ISO9660 fixups: volume size, DATA.PAK record
    o.seek(16*2048+80); o.write(struct.pack('<I',total//2048)+struct.pack('>I',total//2048))
    import pycdlib
    o.close()
    fix_iso_record(out,'/PSP_GAME/USRDIR/DATA.PAK',paksize)
def fix_iso_record(iso,path,size):
    import pycdlib
    i=pycdlib.PyCdlib(); i.open(ISO)
    rec=i.get_record(iso_path=path)
    parent=rec.parent; psec=parent.extent_location()
    i.close()
    f=open(iso,'r+b'); f.seek(psec*2048); blk=bytearray(f.read(2048))
    p=0
    while p<2048 and blk[p]:
        L=blk[p]; nl=blk[p+32]; name=blk[p+33:p+33+nl]
        if name.startswith(b'DATA.PAK'):
            struct.pack_into('<I',blk,p+10,size); struct.pack_into('>I',blk,p+14,size)
        p+=L
    f.seek(psec*2048); f.write(blk); f.close()
