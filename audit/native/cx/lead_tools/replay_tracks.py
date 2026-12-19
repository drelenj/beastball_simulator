import json,sys,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
R='/home/claude/cx6j/audit/native/cx/decisions/cx6j/replays/'
clips=sys.argv[1:]
fig,axs=plt.subplots(2,2,figsize=(14,12)); axs=axs.ravel()
for ax,c in zip(axs,clips):
    d=json.load(open(R+c+'.json')); T=d['trace']; ids=list(T[0]['players'])
    xs=[p['x'] for f in T for k,p in f['players'].items() if p['role']=='field']
    ys=[p['y'] for f in T for k,p in f['players'].items() if p['role']=='field']
    for p in ids:
        X=[f['players'][p]['x'] for f in T]; Y=[f['players'][p]['y'] for f in T]
        col='tab:blue' if p.startswith('A') else 'tab:red'
        ax.plot(X,Y,'-',color=col,lw=1,alpha=.8); ax.plot(X[0],Y[0],'o',color=col,ms=4,alpha=.5); ax.plot(X[-1],Y[-1],'s',color=col,ms=4)
        ax.text(X[-1]+.2,Y[-1]+.2,p[2:],fontsize=8)
        for i,f in enumerate(T):
            if f['players'][p]['pose'] in ('prone','diving'): ax.plot(f['players'][p]['x'],f['players'][p]['y'],'x',color='k',ms=3)
    BX=[f['ball'][0] for f in T]; BY=[f['ball'][1] for f in T]; ax.plot(BX,BY,'-',color='orange',lw=2)
    for e in d['events']:
        f=min(T,key=lambda f:abs(f['t_ms']-e['t_ms'])); p=f['players'].get(e['data'].get('player'))
        if p and 'contact' in e['event']: ax.plot(p['x'],p['y'],'*',color='m',ms=9)
    ax.set_xlim(min(xs)-3,max(xs)+3); ax.set_ylim(min(ys)-3,max(ys)+3); ax.set_aspect('equal'); ax.grid(alpha=.3)
    ax.set_title(f"{c}  {T[-1]['t_ms']} ms  events: "+','.join(e['event'] for e in d['events'])[:60],fontsize=8)
plt.tight_layout(); plt.savefig('tracks.png',dpi=90)
