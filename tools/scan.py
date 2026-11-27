import sys,mmap
f=open(sys.argv[1],'rb');m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
for lab,pat in [('u16','フレッド'.encode('utf-16le')),('sjis','フレッド'.encode('cp932')),('utf8','フレッド'.encode('utf8')),('u16b','スタート'.encode('utf-16le')),('sjisb','スタート'.encode('cp932'))]:
    i=m.find(pat);c=0
    while i!=-1 and c<5: print(lab,hex(i));c+=1;i=m.find(pat,i+1)
