"""Read-only PC3 observer. Assert the RB349D hashes before writing each file."""
import gzip
import json
import sys
from math import dist
from pathlib import Path
from native.rulebook.atlas import Atlas
from audit.native.soak.run import play

ROOT = Path(__file__).parent
advance = Atlas.advance


def observe(self,e):
    r,p,s = self.pending,e.rb_port,e.s
    for i in p.intents[self.intent_cursor if hasattr(self,'intent_cursor') else 0:]:
        last[i.athlete]=i.kind,i.target,i.aim
    self.intent_cursor=len(p.intents)
    pl = p.active_play
    key = r['restart_id']
    if pl and pl.restart_id==key and pl.anchors and key not in done:
        team = r['team']
        sign = s.attack_sign(team)
        line = r['spot'][0]
        z = samples.setdefault(key,dict(scheme=r['defence'][1],row=min(sign*(x-line) for x,y in pl.anchors.values()),
                                         catches=[],hold_ms=0,defender_ms=0))
        for event in e.log[self.cursor:]:
            k,d = event['event'],event['data']
            if k=='restart_release':
                z['snap']=event['t_ms']
            if k=='release':
                z['pass']=d.get('kind')=='pass'
            if k=='control':
                q=s.players[d['player']]
                if q.team!=team:
                    done.add(key)
                    break
                reception=z.pop('pass',False)
                depth=sign*(q.x-line)
                if 'snap' in z and depth>=z['row']:
                    z.setdefault('breakthrough',[event['t_ms']-z['snap'],depth,q.id])
                    if reception and z['breakthrough'][0]==event['t_ms']-z['snap']:
                        z['reception']=True
                if reception:
                    point=q.x,q.y
                    if min(dist(point,a) for a in pl.anchors.values())<=10:
                        z['catches'].append(dict(ms=event['t_ms'],player=q.id,
                            marked=any(last.get(i,(None,None))[1]==q.id for i in pl.marks),
                            nearest=min(dist(point,(s.players[i].x,s.players[i].y)) for i in pl.marks)))
        if 'snap' in z and key not in done:
            q=s.players.get(s.ball.carrier)
            dt=s.now-z.get('last',s.now)
            z['last']=s.now
            if q and q.team==team and s.phase.value=='live':
                depth=sign*(q.x-line)
                if depth>=z['row']:
                    z.setdefault('breakthrough',[s.now-z['snap'],depth,q.id])
                if depth>=0:
                    z['defender_ms']+=len(pl.anchors)*dt
                    for i,a in pl.anchors.items():
                        intent=last.get(i)
                        if intent and intent[0]=='position' and intent[2] and dist(intent[2],a)<.01:
                            z['hold_ms']+=dt
                if any(en.kind=='tackle' and en.target==q.id for en in s.engagements.values()):
                    z.setdefault('contact',[q.id,depth])
                if 'contact' in z and z['contact'][0]==q.id and 'lost' not in z:
                    z['after_m']=depth-z['contact'][1]
            if 'contact' in z and (not q or q.id!=z['contact'][0]):
                z['lost']=True
    return advance(self,e)


if __name__=='__main__':
    Atlas.advance=observe
    for seed in map(int,sys.argv[1:]):
        samples,done,last={},set(),{}
        row=play('FINAL4_K10_PC3',seed=seed)
        ref=json.loads(gzip.decompress((ROOT.parent/f'atlas49d/one/games/ga-s{seed:02d}.json.gz').read_bytes()))
        for k in ('score','trace_hash','state_hash','play_calls'):
            assert json.loads(json.dumps(row[k]))==ref[k], (seed,k)
        print(seed,len(samples),flush=True)
        (ROOT/f'zone-{seed}.json').write_text(json.dumps(dict(trace=row['trace_hash'],state=row['state_hash'],rows=samples),indent=1)+'\n')
