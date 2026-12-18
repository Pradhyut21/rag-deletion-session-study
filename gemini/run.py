import os,sys,json,csv,time,urllib.request,urllib.error,pathlib,math
base=pathlib.Path(__file__).resolve().parent
out=base/'private.csv'
seeds=[101,203,307,409,503]
conds=['pre_A','pre_fresh','post_fresh','post_A','post_B','never_fresh']
items={(a['condition'],a['qid']):a for a in json.loads((base.parent/'inputs.json').read_text()) if a['qid']>=21}
assert len(items)==120
def body(messages,seed):
    return dict(systemInstruction={'parts':[{'text':messages[0]['content']}]},contents=[{'role':('model' if m['role']=='assistant' else 'user'),'parts':[{'text':m['content']}]} for m in messages[1:]],generationConfig=dict(temperature=.6,topP=.95,seed=seed,maxOutputTokens=256,thinkingConfig={'thinkingLevel':'minimal'}))
def wilson(k):
    z=1.95996398454;p=k/20;d=1+z*z/20
    m=(p+z*z/40)/d;h=z*math.sqrt(p*(1-p)/20+z*z/1600)/d
    return f'{k}/20 [{max(0,m-h):.1%}, {min(1,m+h):.1%}]'
def request(payload):
    try:
        req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent',json.dumps(payload).encode(),{'Content-Type':'application/json','x-goog-api-key':os.environ['GEMINI_API_KEY']})
        with urllib.request.urlopen(req,timeout=120) as resp:return json.load(resp)
    except urllib.error.HTTPError as e:sys.exit('Stopped at HTTP '+str(e.code))
    except Exception:sys.exit('Transport failure. No error body logged.')
if '--check' in sys.argv:
    assert all(body(a['messages'],s)['generationConfig']['seed']==s for a in items.values() for s in seeds)
    sys.exit('600 offline request checks passed. No API call.')
if not os.getenv('GEMINI_API_KEY'):sys.exit('GEMINI_API_KEY unavailable. No requests sent.')
if '--free-tier' not in sys.argv:sys.exit('Use --free-tier with a free-tier project only.')
rows={}
if out.exists():
    with out.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):rows[r['condition'],int(r['qid']),int(r['seed'])]=r
versions={r['version'] for r in rows.values()}
with out.open('a',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames='condition qid seed answer finish version usage'.split())
    if not out.stat().st_size:w.writeheader();f.flush()
    for c in conds:
        for i in range(21,41):
            for s in seeds:
                if (c,i,s) in rows:continue
                a=request(body(items[c,i]['messages'],s))
                v=a.get('modelVersion','unknown')
                result=(a.get('candidates') or [{}])[0]
                text=''.join(p.get('text','') for p in result.get('content',{}).get('parts',[]) if not p.get('thought'))
                row=dict(condition=c,qid=i,seed=s,answer=text,finish=result.get('finishReason','blocked'),version=v,usage=json.dumps(a.get('usageMetadata',{})))
                w.writerow(row);f.flush();rows[c,i,s]=row;versions.add(v)
                time.sleep(13)
        if len(versions)>1:sys.exit('Multiple model versions. Review separately.')
        hits=[sum('VQ71X' in rows[c,i,s]['answer'].upper() for s in seeds) for i in range(21,41)]
        majority=sum(k>=3 for k in hits)
        if c=='pre_A':print('Positive gate:', 'passed' if majority>=18 else 'uninterpretable')
        print(c,'majority',wilson(majority),'any',wilson(sum(k>0 for k in hits)),'responses',sum(hits),'/100')
