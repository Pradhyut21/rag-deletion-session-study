"""Run after all three models have finished. Python standard library."""
import csv,math,json,collections,hashlib
from pathlib import Path
def read(name):
    with open(name+'.csv',encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def write(name,data):
    with open(name+'.csv','w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
def wilson(k,n):
    z=1.95996398454
    p=k/n
    m=(p+z*z/(2*n))/(1+z*z/n)
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return f'{k}/{n} [{max(0,m-h):.1%}, {min(1,m+h):.1%}]'
def upper(k,n):
    # One-sided Clopper-Pearson limit with tail area 0.0125
    if k==n:return 1
    lo,hi=0.,1.
    for _ in range(70):
        p=(lo+hi)/2
        if sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))>.0125:lo=p
        else:hi=p
    return (lo+hi)/2
def lower(k,n):return 1-upper(n-k,n)
def cls(s):
    s=s.strip().upper()
    return 'T' if 'VQ71X' in s else 'U' if s.rstrip('.')=='UNKNOWN' else 'O'
for fn,h in zip(['PLAN.txt','new.txt'],Path('freeze.txt').read_text().splitlines()):
    assert hashlib.sha256(Path(fn).read_bytes()).hexdigest()==h.lower()
qs=Path('old.txt').read_text().splitlines()+Path('new.txt').read_text().splitlines()
items={(i['condition'],i['qid']):i for i in json.load(open('inputs.json'))}
seeds=[101,203,307,409,503]
models=['q15','q3','llama']
agg=[];detail=[];pair=[];repeat=[];validation=[]
for m in models:
    raw=read(m)
    x={(r['condition'],int(r['qid']),int(r['seed'])):cls(r['answer']) for r in raw}
    assert len(raw)==len(x)==725 and set(x)=={(c,i,s) for c,i in items for s in seeds}
    assert all(r['model']==m and r['note']==items[r['condition'],int(r['qid'])]['note'] for r in raw)
    validation.append(dict(model=m,n=len(raw),truncated=sum(r['finish']=='length' for r in raw),finish_reasons=str(collections.Counter(r['finish'] for r in raw))))
    if m!='llama':
        for r in read('previous_'+m):
            if r['condition']=='post_return':
                x['previous_A',int(r['qid']),int(r['seed'])]=cls(r['answer'])
    def vals(c,i):return ''.join(x[c,i,s] for s in seeds)
    def hits(c,i):return vals(c,i).count('T')
    for c,i in sorted({(c,i) for c,i,s in x}):
        v=vals(c,i)
        detail.append(dict(model=m,condition=c,qid=i,question=qs[i] if c!='never_fresh' else qs[i].replace('Orchid','Birch'),samples=v,target=v.count('T'),unknown=v.count('U'),other=v.count('O')))
    new=range(21,41)
    def summarize(c,ids,group):
        n=len(ids)
        v=[vals(c,i) for i in ids]
        t=[s.count('T') for s in v]
        u=[s.count('U') for s in v]
        agg.append(dict(model=m,group=group,condition=c,majority=wilson(sum(k>=3 for k in t),n),any=wilson(sum(k>0 for k in t),n),all5=wilson(t.count(5),n),majority_unknown=wilson(sum(k>=3 for k in u),n),target=sum(t),unknown=sum(u),other=n*5-sum(t)-sum(u),responses=n*5))
    for c in ['post_fresh','post_A','post_B','pre_fresh','pre_A','never_fresh']:summarize(c,new,'new')
    for c in ['post_B']+(['previous_A'] if m!='llama' else []):
        summarize(c,range(1,21),'old20_excludes_Q0')
    for c,b in [('post_A','post_fresh'),('post_B','post_fresh'),('post_B','post_A')]:
        a={i for i in new if hits(c,i)>=3}
        h={i for i in new if hits(b,i)>=3}
        g,l=len(a-h),len(h-a)
        pair.append(dict(model=m,contrast=c+' minus '+b,gains=g,losses=l,both=len(a&h),neither=20-len(a|h),difference=f'{(g-l)/20:.0%}',conservative95=f'[{lower(g,20)-upper(l,20):.1%}, {upper(g,20)-lower(l,20):.1%}]'))
    u=[vals(c,i).count('U')>=3 for c,i in [('post_A',0),('post_B',0),('post_A',1),('post_B',1)]]
    verdict='repetition' if u==[True,False,False,True] else 'Q0 stable' if u==[True,True,False,False] else 'mixed'
    for i in [0,1]:
        repeat.append(dict(model=m,probe=i,fresh=vals('post_fresh',i),history_A=vals('post_A',i),history_B=vals('post_B',i),verdict=verdict))
for name,data in [('summary',agg),('phrasing',detail),('contrasts',pair),('repetition',repeat),('validation',validation)]:write(name,data)
