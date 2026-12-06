import json,gzip,os,collections,math,sys,pickle
R='/tmp/lab46/audit/native/lab46/raw'
rows=[]
for f in sorted(os.listdir(R)):
    d=json.load(gzip.open(os.path.join(R,f)))
    dr=d['drive']; fp=d['first_play']; c=d['contact']; a=d['archer']['B'] if d['archer']['B']['arrows'] or d['archer']['A']['arrows']==0 else d['archer']['A']
    # defending archer = the side with arrows (attack is A in lab)
    ab=d['archer']['B']
    rows.append(dict(spot=d['scenario'],arm=d['arm'],off=d['offense'],dfn=d['defense'],mir=d['mirror'],seed=d['seed'],
      pts=dr['points'],end=dr['end_reason'],live=dr['live_ms'],m=dr['metres'],passes=dr['passes'],
      fpm=fp['metres'],fpend=fp['end_reason'],fppts=fp['points'],
      arrows=ab['arrows'],cfz=ab['carrier_freezes'],ffum=ab['freeze_fumbles'],ftov=ab['freeze_turnovers'],
      blocks=c['blocks_engaged'],sheds=c['block_outcomes'].get('shed',0),offball=c['offball_contacts'],hs=c['hit_sticks'],
      broken=len(c['broken_tackles']),tke=c['tackle_engagements_ended'],strips=len(c['strips'])))
pickle.dump(rows,open('/tmp/lab46/rows.pkl','wb'))
print(len(rows))
