import sys,base64,re,os;sys.path.insert(0,os.path.dirname(__file__));import emu
d=emu.dbg()
st=d.call('cpu.status');print(st)
r=d.call('cpu.getAllRegs');c=r['categories'][0];R={n:v for n,v in zip(c['registerNames'],c['uintValues'])}
print({k:hex(v) for k,v in R.items() if k in('pc','ra','sp','s0','s1','s2','a0','a1','a2')})
sp=R['sp']&~0xff
b=base64.b64decode(d.call('memory.read',address=sp-0x400,size=0x1000)['base64'])
for m in re.finditer(rb'/[A-Za-z]+/jap/[0-9A-F]+\.loc',b): print('path',m.group())
for m in re.finditer(rb'\x1c\x01\x01\x00(.{8})(.{4})',b,re.S): print('res',m.group(1).hex(),m.group(2)[::-1].hex())
