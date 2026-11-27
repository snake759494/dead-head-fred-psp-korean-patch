import sys,os,json,collections;sys.path.insert(0,os.path.dirname(__file__))
import pak,chunk
files,dirs=pak.listing()
f=open(pak.ISO,'rb')
order=['/Games','/Maps','/Regions','/EntityTemplates','/Cinematics','/LoadingScreens']
U={};ctx=collections.defaultdict(set)
for top in order:
    J=[k for k,x in enumerate(files) if x['path']==top+'/jap']; E=[k for k,x in enumerate(files) if x['path']==top+'/eng']
    for a,c in zip(J,E):
        bj=pak.read(files[a],f)
        if bj[:4]!=b'\xaf\xfa\xaf\xfa': continue
        sj=chunk.strings(bj); se=chunk.strings(pak.read(files[c],f))
        aligned=len(sj)==len(se)
        for k,(p,s) in enumerate(sj):
            if s not in U: U[s]=dict(id=len(U),ja=s,en=se[k][1] if aligned else '',src='%s#%d'%(top[1:],a))
            elif aligned and not U[s]['en']: U[s]['en']=se[k][1]
json.dump(list(U.values()),open(os.path.join(pak.ROOT,'translation','source.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(U))
