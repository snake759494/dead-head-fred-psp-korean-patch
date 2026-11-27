"""Patch PARAM.SFO TITLE inside an ISO in place."""
import pycdlib,struct,sys
TITLE='데드 헤드 프레드'
def apply(iso,title=TITLE):
    i=pycdlib.PyCdlib(); i.open(iso)
    rec=i.get_record(iso_path='/PSP_GAME/PARAM.SFO'); sec=rec.extent_location(); size=rec.get_data_length(); i.close()
    f=open(iso,'r+b'); f.seek(sec*2048); d=bytearray(f.read(size))
    kt,dt,n=struct.unpack_from('<III',d,8)
    for k in range(n):
        p=20+16*k; ko,fmt,ln,mx,do=struct.unpack_from('<HHIII',d,p)
        if d[kt+ko:d.index(b'\0',kt+ko)]==b'TITLE':
            v=title.encode('utf-8')+b'\0'; assert len(v)<=mx
            d[dt+do:dt+do+mx]=v+b'\0'*(mx-len(v)); struct.pack_into('<I',d,p+4,len(v))
    f.seek(sec*2048); f.write(d); f.close()
if __name__=='__main__': apply(sys.argv[1])
