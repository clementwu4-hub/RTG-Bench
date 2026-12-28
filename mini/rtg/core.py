"""Single-operator, eight-input synthetic rule scoring."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns
import json,operator

BASE=Path(__file__).resolve().parents[1]/'fixtures'
PUBLIC='5a97d49e6520281ddc40981d09fbfab4d96e130acec70b0445d09b5eaf8bd590'
REFERENCE='e0b8a3676050c1396665e26a8ef3d8aa63231d9cff899f4850659b5e6d032e88'
OPS={'and':operator.and_,'or':operator.or_,'xor':operator.xor}
BUDGETS=(50,100,150,200)

def load(name,pin):
    raw=(BASE/name).read_bytes()
    if sha256(raw.replace(b'\r\n',b'\n')).hexdigest()!=pin:
        raise ValueError('fixture changed')
    return json.loads(raw)

def inputs():
    deck=load('public/inputs.json',PUBLIC)
    if len(deck)!=24 or len({x['id'] for x in deck})!=24 or any(set(x)!={'id','text'} for x in deck):
        raise ValueError('public schema')
    return deck

def reference():
    return load('evaluator/answers.json',REFERENCE)

def collect(predict,clock=perf_counter_ns):
    events=[]
    for item in inputs():
        text=item['text']
        start=clock()
        op=predict(text)
        op=op if type(op) is str and op in OPS else None
        elapsed=clock()-start
        events.append(dict(id=item['id'],op=op,elapsed_ns=elapsed))
    return events

def table(fields,op):
    a,b,c=map('abcdefgh'.index,fields)
    fn=OPS[op]
    return sum(((fn(s>>a,s>>b)^(s>>c))&1)<<s for s in range(256))

def timely(ns,ms):
    return ns<ms*1000000

def score(events,mode='measured'):
    if mode not in ('measured','replay'):raise ValueError('clock mode')
    refs=reference()
    if set(refs)!={r['id'] for r in inputs()}:raise ValueError('reference mismatch')
    index={}
    for e in events:
        if type(e) is not dict or set(e)!={'id','op','elapsed_ns'}:raise ValueError('event schema')
        key=e['id']
        if type(key) is not str or key not in refs or key in index:raise ValueError('event id')
        if type(e['elapsed_ns']) is not int or e['elapsed_ns']<0:raise ValueError('elapsed_ns')
        if e['op'] is not None and (type(e['op']) is not str or e['op'] not in OPS):
            raise ValueError('invalid event, use null for abstention')
        index[key]=e
    times=[]
    counts=Counter()
    hits=Counter()
    groups=Counter()
    paired={}
    for key,r in refs.items():
        e=index.get(key)
        if e is None:continue
        ns=r['replay_ns'] if mode=='replay' else e['elapsed_ns']
        times.append(ns)
        if e['op'] is None:continue
        layout,family=r['layout'],r['family']
        paired.setdefault((layout,r['bits']),{})[family]=e['op']
        if table(r['fields'],e['op'])==int(r['bits'],16):
            counts[family]+=1
            groups[layout,family]+=1
            for ms in BUDGETS:hits[ms]+=timely(ns,ms)
    times.sort()
    pairs=[x for x in paired.values() if len(x)==2]
    return dict(clock=mode,n=len(refs),dispatched=len(times),valid=sum(map(len,paired.values())),
                exact=sum(counts.values()),seen=counts['seen'],rewrite=counts['rewrite'],
                loss_pp=100*(counts['seen']-counts['rewrite'])/12,
                complete_triplets=sum(n==3 for n in groups.values()),
                valid_pairs=len(pairs),flips=sum(x['seen']!=x['rewrite'] for x in pairs),
                timely={str(ms):hits[ms] for ms in BUDGETS},
                latency_ns={str(p):times[(p*len(times)+99)//100-1] if times else None for p in (50,95,99)})
