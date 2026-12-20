import json,glob,os
R='/home/claude/cx6k/audit/native/cx/decisions/cx6k/replays/'
out=[]
for f in sorted(glob.glob(R+'*.json')):
    d=json.load(open(f)); T=d['trace']
    ids=list(T[0]['players']); P0=T[0]['players']
    meta=[{'id':i,'team':P0[i]['team'],'role':P0[i]['role'],'h':P0[i]['height']} for i in ids]
    poses=sorted({fr['players'][i]['pose'] for fr in T for i in ids})
    strs=[];si={}
    def S(x):
        if x not in si: si[x]=len(strs); strs.append(x)
        return si[x]
    frames=[];dec={i:[] for i in ids};seen=set()
    for fr in T:
        pl=[]
        for i in ids:
            p=fr['players'][i]; it=p.get('intent') or {}; a=it.get('action') or {}
            lab=f"{a.get('family','—')}" + (f" → {a.get('target')}" if a.get('target') else '')
            pl.append([round(p['x'],2),round(p['y'],2),round(p['z'],2),round(p['facing'],2),round(p.get('gaze') if p.get('gaze') is not None else p['facing'],2),poses.index(p['pose']),1 if p['carrier'] else 0,1 if p['frozen'] else 0,S(lab),S(it.get('movement') or '')])
            for dd in it.get('decisions') or []:
                key=(i,dd.get('ms'))
                if key in seen: continue
                seen.add(key); a2=dd.get('action') or {}
                alts=sorted(dd.get('alternatives') or [],key=lambda z:-(z.get('ranked') if z.get('ranked') is not None else z.get('ep') or 0))[:4]
                dec[i].append({'t':dd.get('ms'),'c':[a2.get('family'),a2.get('target'),round(a2.get('ep') or 0,3),a2.get('rating'),dd.get('movement')],'a':[[z.get('family'),z.get('target'),round(z.get('ep') or 0,3)] for z in alts]})
        frames.append({'t':fr['t_ms'],'b':[round(v,2) for v in fr['ball']],'p':pl})
    out.append({'name':os.path.basename(f)[:-5],'players':meta,'poses':poses,'strs':strs,'frames':frames,'dec':dec,
      'events':[{'t':e['t_ms'],'e':e['event'],'p':e['data'].get('player',''),'x':e['data'].get('target','')} for e in d['events']]})
s=json.dumps(out,separators=(',',':')); open('replays.json','w').write(s); print(len(s)/1e6,'MB')
o=out[0]; print(o['poses'], [ (k,len(v)) for k,v in o['dec'].items()][:6]); print(o['dec']['B:03'][:2])
