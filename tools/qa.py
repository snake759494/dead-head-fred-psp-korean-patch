import json,glob,re,os
src={e['id']:e for e in json.load(open('translation/source.json',encoding='utf-8'))}
JP=re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def w(s): return sum(1 if ord(c)<0x1100 else 2 for c in s)  # half=1, full=2
bad=[];n=0
for fn in sorted(glob.glob('translation/out/*.json'))+(['translation/fixes.json'] if os.path.exists('translation/fixes.json') else []):
    for k,v in json.load(open(fn,encoding='utf-8')).items():
        n+=1; ja=src[int(k)]['ja']
        p=[]
        if JP.search(v): p.append('JP')
        if ja.count('\n')!=v.count('\n'): p.append('NL')
        for t in '^~$':
            if ja.count(t)!=v.count(t): p.append('PH'+t)
        try: v.encode('euc-kr')
        except: p.append('KSX')
        mx=max(w(l) for l in ja.split('\n')); mv=max(w(l) for l in v.split('\n'))
        if mv>mx*1.25+2 and mx>10: p.append('LEN%d>%d'%(mv,mx))
        if p: bad.append((k,p,ja,v))
print(n,len(bad))
for b in bad[:60]: print(b)
