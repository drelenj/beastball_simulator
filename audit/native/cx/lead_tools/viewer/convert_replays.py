import json,glob,os
B='/home/claude/cx6r/audit/native/cx/nulla-r/replays/'
sets=[(n,d+'/') for n,d in (('Passes caught in the air','air_bank'),('Old mixed passes','bank'),('Tackling','tackling'),('Evasion','evasion'),('Throwing','throwing'),('Ball skills','ball'),('Carrying','carrying'),('Strips','strips'),('Blocking','blocking'),('Running','locomotion'),('In the air','airborne'),('Contact','physics'),('Keeper','keeper'),('Archer','archer'))]
out=[]
def label(f):
    a,b,r=os.path.basename(f)[:-5].rsplit('-',2)
    q=a.split('_')
    if q[0] in('direct','loft') and len(q)==3: a=q[0]+', '+{'0':'standing','1':'led','2':'timed'}[q[1]]+', '+{'0':'facing','1':'side-on','2':'running away'}[q[2]]
    return a.replace('_',' ')+' ('+{'0':'small','1':'middle','2':'large'}[b]+' body, rating '+('1.0' if r=='10' else '0.'+r)+')'
import os as _o
files=[(setlab,f) for setlab,d in sets for f in sorted(glob.glob(B+d+'*.json'))]
for setlab,f in files:
    d=json.load(open(f)); T=d['trace']
    ids=list(T[0]['players']); P0=T[0]['players']
    meta=[{'id':i,'team':P0[i].get('team',i[0]),'role':P0[i].get('role','field'),'h':P0[i].get('height',2.4)} for i in ids]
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
    out.append({'name':setlab+' · '+label(f),'players':meta,'poses':poses,'strs':strs,'frames':frames,'dec':dec,
      'events':[{'t':e['t_ms'],'e':e['event'],'p':e['data'].get('player',''),'x':e['data'].get('target','')} for e in d['events']]})
s=json.dumps(out,separators=(',',':')); open('replays.json','w').write(s); print(len(s)/1e6,'MB')
o=out[0]; print(o['poses'], [ (k,len(v)) for k,v in o['dec'].items()][:6])
