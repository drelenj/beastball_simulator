import sys,csv,math,subprocess,os,shutil
sys.path.insert(0,'/home/claude/cxh3/engine/tests/decision')
from export_play import encode
from pathlib import Path
b=sys.argv[1];d=Path('/home/claude/tk/rp');shutil.rmtree(d,ignore_errors=True);d.mkdir()
subprocess.run([b,'engine/rules/section13.txt','engine/rules/epv-v2.txt',d,'ladder','TL1'],cwd='/home/claude/cxh3',env=dict(os.environ,CX_REPLAY=str(d),CX_EVEN_ONLY='1',CX_FAST_ONLY='1',CX_GRID='audit/native/cx/human/grid.csv'),stdout=subprocess.DEVNULL)
D={r['seed']:r for r in csv.DictReader(open(d/'drill.csv'))};mins=[]
for s in D:
    T=encode(d,s,0,2,'TL1')['trace'];g=lambda f:math.hypot(f['players']['A:01']['x']-f['players']['B:00']['x'],f['players']['A:01']['y']-f['players']['B:00']['y']);mins.append((s,min(map(g,T)),sum(g(f)<1.3 for f in T)*(T[1]['t_ms']-T[0]['t_ms'])))
    if s in sys.argv[2].split(','):
        print('== seed',s,D[s]['cause']);last=-1e9
        for i,f in enumerate(T):
            t=f['t_ms']
            if t-last>=float(sys.argv[3]):
                last=t;q=T[max(0,i-3)];dt=(t-q['t_ms'])/1000 or 1;a,c=f['players']['A:01'],f['players']['B:00'];v=lambda n:((f['players'][n]['x']-q['players'][n]['x'])/dt,(f['players'][n]['y']-q['players'][n]['y'])/dt);va,vb=v('A:01'),v('B:00');I=((c.get('intent')or{}).get('action')or{})
                print(t,f"A({a['x']:.1f},{a['y']:.1f}) v({va[0]:.1f},{va[1]:.1f}) | B({c['x']:.1f},{c['y']:.1f}) v({vb[0]:.1f},{vb[1]:.1f}) face {c['facing']:.1f} gaze {c['gaze']:.1f} rel({c['x']-a['x']:.1f},{c['y']-a['y']:.1f}) {I.get('family')}")
m=sorted(x[1] for x in mins);print('closest median',m[len(m)//2],'plays inside 1.3 m',sum(x[1]<1.3 for x in mins),'median ms inside 1.3 m',sorted(x[2] for x in mins)[len(m)//2])
