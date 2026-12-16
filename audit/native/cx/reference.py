"""C0 measures only the frozen Native driver. Run under CPython 3.13."""
import cProfile, gzip, hashlib, json, platform, sys, time
from pathlib import Path
from audit.native.soak import run
from native import run as native

OUT = Path(__file__).parent / "data"
ROOT = Path.cwd().as_posix() + '/'
F, E, P = 'FINAL5_K10','FINAL4_K10_ATLAS_EB7','FINAL4_K10_PC7'
JOBS = [(F,1),(F,2),(E,1),(E,2),(P,1)]

def dump(key, row):
    OUT.mkdir(exist_ok=True)
    (OUT / (key+'.json')).write_text(json.dumps(row, sort_keys=True, indent=1)+'\n')

def measure(fn):
    p = cProfile.Profile()
    start = time.perf_counter()
    r = p.runcall(fn)
    elapsed = time.perf_counter()-start
    calls = []
    for x in p.getstats():
        c = x.code
        src = ['builtin',0,c] if isinstance(c,str) else [
            c.co_filename.removeprefix(ROOT), c.co_firstlineno,c.co_name]
        calls.append([*src,x.callcount,x.totaltime,x.inlinetime])
    return r, dict(wall=elapsed, calls=sorted(calls),python=platform.python_version())

def driver(name,seed):
    d = run.Build(seed,*run.match_inputs(name)).create(record=False)
    d.enable_stats()
    return d

def short(key):
    d = driver(P,1)
    t = time.perf_counter()
    d.play(500)
    elapsed = time.perf_counter()-t
    other = driver(P,1)
    _, profile = measure(lambda: other.play(500))
    assert other.result()['state_hash']==d.result()['state_hash']
    dump(key,dict(profile,plain=elapsed,steps=d.steps,decisions=len(d.port.intents)))

def check(g, name, seed):
    assert g['status']=='final' and g['invariants']=='passed'
    row = {k:g[k] for k in ['score','state_hash','trace_hash','config_digest','steps']}
    if seed==1:
        ref = run.preflight_reference(name,run.BOOK)
        assert all(row[k]==ref[k] for k in row if k!='steps'), row
    return row

def harvest(d, job):
    p=d.port
    s=p.m.s
    seen=set()
    count=0
    def snap():
        saved=[]
        original=native.digest
        def intercept(x):
            if isinstance(x,dict) and 'config_digest' in x and 'players' in x:
                saved.append(json.dumps(x,sort_keys=True,separators=(',',':'),default=str).encode())
            return original(x)
        native.digest=intercept
        try:
            result=d.result()
        finally:
            native.digest=original
        body=saved[-1]
        assert hashlib.sha256(body).hexdigest()==result['state_hash']
        return body,result['state_hash']
    t0=time.perf_counter()
    OUT.mkdir(exist_ok=True)
    while not d.final:
        d.advance()
        if count>=25:
            continue
        tags={s.ball.mode.value,s.phase.value}
        if s.restart: tags.add(s.restart.kind)
        if s.engagements: tags.add('contact')
        if any(a.frozen(s.now) for a in s.players.values()): tags.add('freeze')
        if getattr(getattr(p,'atlas',None),'pending',None): tags.add('call')
        if s.ball.z>s.ball.radius and not s.ball.carrier: tags.add('airborne')
        if not tags-seen and d.steps<900*count: continue
        seen |= tags
        body,h=snap()
        header=dict(job=job,step=d.steps,tags=sorted(tags),state_hash=h)
        with gzip.GzipFile(str(OUT/f'{job}-{count:02}.gz'),'wb',mtime=0) as f:
            f.write(json.dumps(header,sort_keys=True).encode()+b'\n'+body)
        count+=1
    assert count==25
    return dict(wall=time.perf_counter()-t0,decisions=len(p.intents),tags=sorted(seen))

def main(job):
    if job in ('hosted','local'): return short(job)
    if job=='plain':
        d=driver(F,1)
        t=time.perf_counter()
        d.play()
        wall=time.perf_counter()-t
        dump(job, dict(check(d.result(),F,1),wall=wall,decisions=len(d.port.intents)))
        return
    name,seed = JOBS[int(job[-1])]
    if job.startswith('snap'):
        d=driver(name,seed)
        stats=harvest(d,int(job[-1]))
        g=d.result()
    else:
        g,stats=measure(lambda:run.play(name, seed=seed))
    dump(job,dict(check(g,name,seed),name=name,seed=seed,switches=run.CONFIGS[name],**stats))

if __name__=='__main__': main(sys.argv[1])
