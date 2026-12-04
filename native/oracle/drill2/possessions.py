"""Score possession starts from the official tracker; sample live x on the transition tick."""
from native.rulebook.fatigue_rotation import possession_start


def start_key(port, team, events):
    s = port.m.s
    award = next((e for e in reversed(events) if e['event']=='restart_awarded' and
                  e['data']['team']==team), None)
    x = award['data']['spot'][0] if award else s.ball.x
    along = x if s.attack_sign(team)>0 else 100.-x
    return f"{team}/{min(4,max(0,int(along//20)))}/{'restart' if award else 'turnover'}"


class PossessionLog:
    def __init__(self,port):
        self.port=port
        self.tracker=None
        self.offset=0
        self.current=None
        self.rows=[]

    def finish(self):
        if self.current:
            team,key,score,at=self.current
            s=self.port.m.s
            self.rows.append(dict(key=key,net=s.score[team]-s.score[s.other(team)]-score,
                                  start_ms=at,end_ms=s.now))
            self.current=None

    def sample(self,events):
        engine=self.port.m.e
        s=self.port.m.s
        tracker=engine.possession
        if self.tracker is not tracker:
            self.tracker=tracker
            self.offset=0
        for row in tracker.ledger[self.offset:]:
            if possession_start(row):
                self.finish()
                team=row['team']
                starts=events if row['event']=='restart_awarded' else ()
                key=start_key(self.port,team,starts)
                self.current=team,key,s.score[team]-s.score[s.other(team)],row['t_ms']
        self.offset=len(tracker.ledger)
        if any(e['event']=='period_end' for e in events):
            self.finish()

    def verify(self):
        engine = self.port.m.e
        official = [r for r in engine.possession_history+engine.possession.ledger if possession_start(r)]
        observed = [(r['start_ms'], r['key'].split('/')[0]) for r in self.rows]
        if observed != [(r['t_ms'],r['team']) for r in official]:
            raise ValueError('continuation sample disagrees with official possession starts')
        margin = sum(r['net']*(1 if r['key'].startswith('A/') else -1) for r in self.rows)
        if margin != engine.s.score['A']-engine.s.score['B']:
            raise ValueError('continuation possession points disagree with the final score')
