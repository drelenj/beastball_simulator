import json,glob,math,collections,sys
R='/home/claude/cx6j/audit/native/cx/decisions/cx6j/replays/'
rows=[]
for f in sorted(glob.glob(R+'*.json')):
    d=json.load(open(f)); T=d['trace']; ids=list(T[0]['players'])
    dt=(T[1]['t_ms']-T[0]['t_ms'])/1000
    maxsp=0; jitter=collections.Counter(); overlaps=0; minsep=9; poses=collections.Counter(); facejump=0; still=0
    for i in range(1,len(T)):
        for p in ids:
            a=T[i-1]['players'][p]; b=T[i]['players'][p]
            sp=math.hypot(b['x']-a['x'],b['y']-a['y'])/dt; maxsp=max(maxsp,sp)
            df=(b['facing']-a['facing']+math.pi)%(2*math.pi)-math.pi
            if abs(df)>math.radians(90): facejump+=1
            poses[b['pose']]+=1
        P=[T[i]['players'][p] for p in ids]
        for j in range(len(P)):
            for k in range(j+1,len(P)):
                s=math.hypot(P[j]['x']-P[k]['x'],P[j]['y']-P[k]['y']); minsep=min(minsep,s)
                if s<0.5: overlaps+=1
    # direction reversals per player
    rev=0
    for p in ids:
        for i in range(2,len(T)):
            a,b,c=(T[i-2]['players'][p],T[i-1]['players'][p],T[i]['players'][p])
            v1=(b['x']-a['x'],b['y']-a['y']); v2=(c['x']-b['x'],c['y']-b['y'])
            n1=math.hypot(*v1); n2=math.hypot(*v2)
            if n1*n2>0.05**2 and (v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)<-0.5: rev+=1
    print(f.split('/')[-1], 'frames',len(T),'dur',T[-1]['t_ms'],'maxsp',round(maxsp,1),'facejumps',facejump,'reversals',rev,'pairs<0.5m',overlaps,'minsep',round(minsep,2), dict(poses.most_common(4)), [e['event'] for e in d['events']][:8])
