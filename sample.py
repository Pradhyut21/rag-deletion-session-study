import sys,json,csv,time,subprocess,urllib.request,concurrent.futures,pathlib
label,exe,model=sys.argv[1:]
root='http://127.0.0.1:18761'
def sample(pair):
    item,seed=pair
    body=dict(messages=item['messages'],temperature=0.6,seed=seed,max_tokens=32,model=label,top_p=0.95)
    req=urllib.request.Request(root+'/v1/chat/completions',json.dumps(body).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=600) as r: a=json.load(r)['choices'][0]
    return [label,item['condition'],item['qid'],seed,item['note'],a['message']['content'],a['finish_reason']]
if __name__=='__main__':
    path=pathlib.Path(label+'.csv')
    done={(r['condition'],int(r['qid']),int(r['seed'])) for r in csv.DictReader(path.open())} if path.exists() else set()
    jobs=[(i,s) for i in json.load(open('inputs.json')) for s in [101,203,307,409,503] if (i['condition'],i['qid'],s) not in done]
    if not jobs:sys.exit(0)
    with open(''+label+'.log','w') as log:
        proc=subprocess.Popen([exe,'-m',model,'--host','127.0.0.1','--port','18761','-c','5120','-np','20','-t','4','-tb','4','-a',label,'--no-warmup'],stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for k in range(180):
                if proc.poll()!=None:raise RuntimeError('server exited')
                try:
                    with urllib.request.urlopen(root+'/health',timeout=3) as r:break
                except OSError: time.sleep(1)
            with path.open('a',newline='',encoding='utf8') as f, concurrent.futures.ThreadPoolExecutor(20) as pool:
                w=csv.writer(f)
                if not path.stat().st_size:w.writerow('model condition qid seed note answer finish'.split())
                for row in pool.map(sample,jobs):
                    w.writerow(row)
                    f.flush()
        finally:
            proc.terminate()
            proc.wait()



