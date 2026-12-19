import json,re,subprocess,collections,datetime,sys
B='/Users/beomjun/develop/bench-team-exp'; R='/Users/beomjun/develop/demon-invasion-exorcism'
def git(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True,text=True).stdout
def T(s): return datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
def norm(txt):
    return [l.strip() for l in txt.splitlines() if l.strip() and not l.strip().startswith('//') and l.strip() not in('{','}') and not l.strip().startswith(('using ','namespace '))]
def analyze(rid,log,branch):
    tools=collections.Counter(); sub=collections.Counter(); res=None; t0=None; green=None; fails=0; agents=[]
    for l in open(log,encoding='utf-8'):
        try:o=json.loads(l)
        except: continue
        if o.get('timestamp'):
            t=T(o['timestamp']); t0=t0 or t
        if o.get('type')=='assistant':
            for b in o['message']['content']:
                if b.get('type')=='tool_use':
                    (sub if o.get('parent_tool_use_id') else tools)[b['name']]+=1
                    if b['name']=='Agent': agents.append(b['input'].get('name'))
        if o.get('type')=='user' and not o.get('parent_tool_use_id') and isinstance(o['message']['content'],list):
            for b in o['message']['content']:
                if b.get('type')=='tool_result':
                    c=b.get('content'); tx=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c if isinstance(x,dict))
                    if re.search(r'EditMode: total=\d+ passed=(\d+) failed=0',tx) and green is None and o.get('timestamp'): green=(T(o['timestamp'])-t0).total_seconds()
                    if 'run-tests' in tx and ('FAIL' in tx or 'error CS' in tx): fails+=1
        if o.get('type')=='result': res=o
    head=git('rev-parse','--short',branch).strip()
    fl=git('diff','--name-status','33a9b9a',branch).splitlines()
    cs=[l.split('\t') for l in fl if l.endswith('.cs')]; meta=[l for l in fl if l.endswith('.meta')]
    other=[l for l in fl if not l.endswith(('.cs','.meta'))]
    touched=[p for s,p in cs if s=='M']; added=[p for s,p in cs if s=='A']
    o=collections.Counter(); n=collections.Counter()
    for p in touched: o.update(norm(git('show',f'33a9b9a:{p}')))
    for p in touched+added: n.update(norm(git('show',f'{branch}:{p}')))
    lost=o-n; gained=n-o
    gained_nonpartial={k:v for k,v in gained.items() if 'partial class' not in k}
    lost_nonclass={k:v for k,v in lost.items() if 'class ' not in k}
    sizes=[len(git('show',f'{branch}:{p}').splitlines()) for p in touched+added]
    hdr=sum(1 for p in added if re.search(r'//[^\n]*\n\s*(public|internal)[^\n]*partial class', git('show',f'{branch}:{p}')) or re.search(r'///[^\n]*\n\s*(public|internal)[^\n]*partial class', git('show',f'{branch}:{p}')))
    mu=list(res['modelUsage'].values())[0] if res else {}
    return dict(id=rid,commit=head,wall=res and res['duration_ms']//1000,green=green,api=res and res['duration_api_ms']//1000,
        cost=res and round(res['total_cost_usd'],3),out=mu.get('outputTokens'),cache_create=mu.get('cacheCreationInputTokens'),cache_read=mu.get('cacheReadInputTokens'),
        turns=res and res['num_turns'],lead_tools=dict(tools),worker_tools=dict(sub),agents=agents,subagents=res and res['subagent_stats']['spawned'],
        classes=len(touched),added=len(added),meta=len(meta),other_files=other,maxlen=max(sizes) if sizes else 0,over800=sum(1 for s in sizes if s>800),
        header_comment=f'{hdr}/{len(added)}',lost=sum(lost_nonclass.values()),gained=sum(gained_nonpartial.values()),test_fail_rounds=fails,
        result=res and res['result'][:900])
runs=[a.split(':') for a in sys.argv[1:]]
for rid,log,br in runs:
    d=analyze(rid,log,br); r=d.pop('result')
    print(json.dumps(d,ensure_ascii=False)); print('  RESULT:',r.replace('\n',' / ')[:900]); print()
