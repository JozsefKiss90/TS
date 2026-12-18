import re,os,glob,json
root='/home/jozsef/Code/TS/hermes-sdk-lab'
E={}
for f in sorted(glob.glob(root+'/[0-9][0-9]-*/src/*.ts')):
    if f.endswith('.test.ts'): continue
    src=open(f).read(); me=os.path.relpath(f,root)
    for m in re.finditer(r'(import|export)\s+(type\s+)?([^;]*?)\s*from\s+"([^"]+)"',src,re.S):
        kw,tkw,spec,t=m.groups()
        if t.startswith('node:'): continue
        if t.startswith('.'):
            t=os.path.relpath(os.path.normpath(os.path.join(os.path.dirname(f),t)).replace('.js','.ts'),root)
        else: t='npm:'+t
        if tkw: to=True
        elif kw=='export': to=False
        else:
            spec=spec.strip()
            b=re.search(r'\{(.*)\}',spec,re.S)
            default=re.sub(r'\{.*\}','',spec,flags=re.S).strip().strip(',').strip()
            if default: to=False
            elif b:
                items=[x.strip() for x in b.group(1).split(',') if x.strip()]
                to=all(x.startswith('type ') for x in items)
            else: to=False
        k=me+'|'+t
        E[k]=E.get(k,True) and to
json.dump(E,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'typeonly.json'),'w'),indent=1)
print(len(E))
for k,v in E.items():
    if k.endswith('07-tool-loop/src/gateway.ts'): print(v,k)
