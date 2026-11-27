import sys,os,time,json;sys.path.insert(0,os.path.dirname(__file__))
import emu,build
def run(tag,wait=45,seq=('start','w4','start','w5','start','w6'),**kw):
    emu.stop(); time.sleep(1)
    build.main('work/test.iso',**kw)
    emu.start('work/test.iso',wait)
    d=emu.dbg()
    for a in seq:
        if a.startswith('w'): time.sleep(float(a[1:]))
        else: emu.press(a,d)
    st=d.call('cpu.status'); ok=not (st['stepping'] and st['pc']==0)
    print(tag,'OK' if ok else 'CRASH',st['pc'])
    if ok: print(emu.shot(tag,d))
    return ok
if __name__=='__main__':
    a=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
    run(sys.argv[1],**a)
