import re,os,glob,json,sys
from collections import defaultdict
root='/home/jozsef/Code/TS/hermes-sdk-lab'
G=defaultdict(set); T={}
for f in sorted(glob.glob(root+'/[0-9][0-9]-*/src/*.ts')):
    if f.endswith('.test.ts'): continue
    src=open(f).read()
    me=os.path.relpath(f,root)
    for m in re.finditer(r'(?:import|export)\s+(type\s+)?[^;]*?from\s+"([^"]+)"',src,re.S):
        t=m.group(2)
        if t.startswith('.'):
            p=os.path.normpath(os.path.join(os.path.dirname(f),t)).replace('.js','.ts')
            G[me].add(os.path.relpath(p,root))
        elif not t.startswith('node:'):
            G[me].add('npm:'+t)
# cycles
def cycles():
    res=[];idx={};low={};st=[];on=set();i=[0]
    def sc(v):
        idx[v]=low[v]=i[0];i[0]+=1;st.append(v);on.add(v)
        for w in G.get(v,()):
            if w not in idx: sc(w);low[v]=min(low[v],low[w])
            elif w in on: low[v]=min(low[v],idx[w])
        if low[v]==idx[v]:
            c=[]
            while True:
                w=st.pop();on.discard(w);c.append(w)
                if w==v:break
            if len(c)>1:res.append(c)
    for v in list(G): 
        if v not in idx: sc(v)
    return res
print("CYCLES",cycles())
json.dump({k:sorted(v) for k,v in G.items()},open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'deps.json'),'w'),indent=1)
for k in sys.argv[1:]:
    print(k, sorted(G[k]))
