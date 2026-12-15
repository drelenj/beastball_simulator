"""ATLAS random policy and the boundary between public coaching and the engine."""
from dataclasses import dataclass
import json
import random

from native.blitz_archery import PRIOR_POSSESSION_MS, PublicBudget
from . import playbook as book

TEAMS = ('A', 'B')


@dataclass(frozen=True, slots=True)
class PublicState:
    score: tuple
    period: int
    clock_ms: int
    play_ms: int
    restart: str
    distance: float
    tackles: int
    possession: str
    budget: PublicBudget
    frozen: tuple
    immune: tuple
    on_field: tuple
    history: tuple  # Immutable JSON results, never engine or box score objects.


@dataclass
class Coach:
    offence_rating: int = 100
    defence_rating: int = 100

    def choose(self, public_state, legal_calls, rng):
        raise NotImplementedError

    def observe(self, public_state, call, result):
        pass


class RandomCoach(Coach):
    def choose(self, public_state, legal_calls, rng):
        return rng.choice(legal_calls)


def stream(seed, team):
    return random.Random(f'beastball/atlas/1/{seed}/{team}')


def bucket(kind, distance, tackles):
    if kind == 'snap40':
        return kind
    if kind != 'scrim':
        return None
    band = next(label for limit, label in ((10,'<=10'), (20,'10-20'), (40,'20-40'),
                                           (60,'40-60'), (100,'>60')) if distance <= limit)
    return f'scrim/{band}/{tackles}'


def public_state(e, team, history):
    s = e.s
    r = s.restart
    elapsed, count = getattr(e, 'rb_possession_durations', {}).get(team, (PRIOR_POSSESSION_MS, 1))
    budget = PublicBudget(max(0, s.game_ms), tuple((t, *e.rb.remaining(t)) for t in TEAMS), elapsed/count)
    active = sorted((p for p in s.players.values() if p.active), key=lambda p:p.id)
    return PublicState(tuple(sorted(s.score.items())), s.period, s.game_ms, s.possession_ms,
                       r.kind, abs(s.attack_goal(r.team)-r.x), s.tackle_count, r.team, budget,
                       tuple(p.id for p in active if p.frozen(s.now)),
                       tuple(p.id for p in active if s.now <= p.immune_until),
                       tuple((p.team,p.id) for p in active), tuple(history))


def next_restart(s):
    r = s.restart
    if r is None:
        return None
    x = max(10., min(90., r.x)) if r.kind == 'scrim' else r.x
    d = abs(s.attack_goal(r.team)-x)
    return dict(restart_id=r.native_id, team=r.team, kind=r.kind, reason=r.reason,
                spot=[x,r.y if r.kind=='toss' else 50.], distance=d, tackles=s.tackle_count,
                bucket=bucket(r.kind,d,s.tackle_count))


def end_reason(reason, points, changed):
    if reason in ('period_end','match_end'):
        return reason
    if 'minor' in reason or 'foul' in reason or 'offside' in reason or reason.startswith('ZR-'):
        return 'foul/'+reason
    if reason == 'possession_expiry':
        return 'clock'
    if reason == 'goal' or any(points.values()):
        return 'score'
    if reason in ('first_tackle','retained_tackle'):
        return 'tackle'
    return ('turnover/' if changed else '') + reason


class Atlas:
    def __init__(self, seed, switches=()):
        self.coaches = {t:RandomCoach() for t in TEAMS}
        self.streams = {t:stream(seed,t) for t in TEAMS}
        self.mirrors = dict.fromkeys(TEAMS, 'N')
        self.history = []
        self.records = []
        self.pending = None
        self.arrows = {}
        self.adaptive = 'atlas_adaptive' in switches
        self.deferred = None
        if self.adaptive:
            from .adaptive import AdaptiveCoach, load
            eb = 'atlas_eb' in switches
            if eb:
                cells, self.epv, weights = load(eb=True, v2='atlas_eb2' in switches, v3='atlas_eb3' in switches, v4='atlas_eb4' in switches, v5='atlas_eb5' in switches, v6='atlas_eb6' in switches)
            else:
                cells, self.epv = load()
                weights = None
            adaptive_side = 'A' if seed%2 else 'B'
            for t in TEAMS:
                if 'atlas_split' not in switches or t==adaptive_side:
                    self.coaches[t] = AdaptiveCoach(cells,weights=weights)
                elif eb:
                    self.coaches[t] = AdaptiveCoach(cells)

    def settle(self, following=None):
        """The reward after a toss becomes public at the next snap or period end."""
        row, views = self.deferred
        self.deferred = None
        team = row['team']
        points = row['result']['points']
        reward = points[team]-points['B' if team=='A' else 'A']-self.epv[row['bucket']]
        if following and following['period']==row['period']:
            reward += (1 if following['team']==team else -1)*self.epv[following['bucket']]
        row['reward'] = reward
        cell = row['bucket'],row['offence'][:2],row['defence']
        for t in TEAMS:
            role = 'offence' if t==team else 'defence'
            self.coaches[t].observe(views[t],row[role],dict(cell=cell,reward=reward))

    def end_period(self, state):
        if self.deferred and (state.period!=self.deferred[0]['period'] or state.phase.value=='final'):
            self.settle()


    def start(self, e, attackers, defenders, sid, rid, half):
        s, r = e.s, e.s.restart
        team, other = r.team, s.other(r.team)
        sides = (team, other)
        if self.deferred:
            self.settle(dict(period=s.period,team=team,
                             bucket=bucket(r.kind,abs(s.attack_goal(team)-r.x),s.tackle_count)))
        self.views = {t:public_state(e,t,self.history) for t in sides}
        v = self.views[team]
        legal = book.legal_calls(r.kind,v.distance,e.rb_port.paired_fixes)
        requested = tuple(self.coaches[t].choose(self.views[t], choices, self.streams[t])
                          for t,choices in zip(sides,legal))
        attack, defence = requested
        failures = {}
        if attack not in legal[0]:
            failures['offence'] = 'illegal_call'
            attack = legal[0][0]
        if defence not in legal[1]:
            failures['defence'] = 'illegal_call'
            defence = legal[1][0]
        from . import book22
        sheets = 'playbook22' in e.rb_port.paired_fixes
        problem = None
        if len(attackers)!=11 or len(defenders)!=11 or sid not in attackers or rid not in attackers or sid==rid:
            problem = 'unavailable_slots'
        elif sheets and attack[0]!='OPEN':
            if half>min(abs(y-50) for y in book22.SHEETS[attack[0]].rails):
                problem = 'snap_lane'
            elif v.distance < (20 if r.kind=='snap40' else 5)+2:
                problem = 'front_clearance'
        elif attack[0]!='OPEN' and half > min(abs(y-50.) for side in ('strong','weak')
                                                for y in book.FORMATIONS[attack[0]][side]):
            problem = 'snap_lane'
        if problem:
            failures.update(offence=problem, defence=problem)
            attack, defence = legal[0][0], legal[1][0]
            if 'playbook3' in e.rb_port.paired_fixes:
                # No placement or binding on a personnel fallback.
                attack = ('OPEN','FREE',attack[2])
                defence = ('OPEN','FREE','ARCHER_DEFAULT')
        self.mirrors[team] = attack[2]
        self.pending = dict(version=book.VERSION, restart_id=r.native_id, team=team,
                            t_ms=s.now, period=s.period, spot=[r.x,r.y], kind=r.kind,
                            distance=v.distance, tackles=s.tackle_count,
                            bucket=bucket(r.kind,v.distance,s.tackle_count),
                            requested=requested, fallbacks=failures, adjustments=[],
                            offence=attack, defence=defence,
                            codex_proposed=dict(offence=attack[1] in book.OFFENCE and book.OFFENCE[attack[1]].codex_proposed,
                                                defence=defence[-2] in book.DEFENCE and book.DEFENCE[defence[-2]].codex_proposed))
        if 'playbook2' in e.rb_port.paired_fixes:
            self.pending['version'] = 'atlas/2'
            if attack[1]=='READ':
                self.pending['read'] = dict(mesh=None,meet=None,decision=None,handoff=None)
        if len(defence)==3:
            self.pending.update(version='atlas/3', formation=attack[0], alignment=defence[0])
            self.pending['codex_proposed']['formation'] = book.FORMATIONS.get(attack[0],{}).get('codex_proposed',False)
        if 'playbook4' in e.rb_port.paired_fixes:
            self.pending.update(version='atlas/4',switch_calls=[],
                                owner_manual=dict(offence=book.MANUAL.get(attack[1]),
                                                  defence=book.MANUAL.get(defence[1])))
        if sheets:
            form = book22.name(attack[0],attack[2])
            label = attack[1] if attack[1] in book.MANUAL else form+' '+attack[1].replace('_',' ').title()
            scheme = defence[1] if defence[1] in book.CARDS else defence[0]+' '+defence[1].replace('_',' ').title()
            self.pending.update(version='atlas/5', mirror=attack[2], display_formation=form, defence_name=scheme,
                                offence_name=label, posture=defence[0], resolved_front=defence[0],
                                staging='cancelled' if failures else 'stationary')
        if self.adaptive:
            cell = self.pending['bucket'],attack[:2],defence
            coaching = self.pending['coaching'] = {}
            for t in sides:
                coach = self.coaches[t]
                if isinstance(coach,RandomCoach):
                    coaching[t] = dict(policy='random')
                else:
                    post = coach.cells[cell]
                    mean = post.weighted_mean(coach.last['n0']) if 'n0' in coach.last else post.mean
                    coaching[t] = dict(coach.last,posterior_mean=mean,n=post.n)
        self.cursor = len(e.log)
        self.ledger_cursor = len(e.possession.ledger)
        self.loss = None
        self.changes = []
        self.usage = {t:dict(arrows=0,freezes=0) for t in TEAMS}
        return None if problem else (attack,defence)

    @staticmethod
    def record_read(read, event):
        kind, data = event['event'],event['data']
        key = {'planned_mesh':'mesh','planned_meet':'meet','planned_read':'decision'}.get(kind)
        if key:
            read[key] = dict(t_ms=event['t_ms'],**data)
        elif kind=='planned_rejected':
            read['rejection'] = dict(t_ms=event['t_ms'],**data)
        elif kind=='handoff_start' and data.get('kind')=='planned':
            read['handoff'] = dict(start_ms=event['t_ms'],command_id=data['command_id'])
        elif (kind in ('handoff_complete','handoff_fumble') and read['handoff']
              and read['handoff']['command_id']==data['command_id']):
            read['handoff'].update(outcome=kind,end_ms=event['t_ms'],
                                   catch_speed_mps=data.get('catch_speed_mps'))

    def advance(self, e):
        s = e.s
        row = self.pending
        for event in e.log[self.cursor:]:
            kind, data = event['event'], event['data']
            if 'read' in row:
                self.record_read(row['read'],event)
            if kind in ('release', 'restart_release'):
                self.loss = {'pass':'interception','shot':'shot_recovery','loose':'fumble'}.get(data.get('kind'))
            elif kind in ('strip','c3_strip_in_wind_up','handoff_fumble'):
                self.loss = 'strip' if 'strip' in kind else 'fumble'
            elif kind == 'control' and s.players[data['player']].team == row['team']:
                self.loss = None
            if kind == 'arrow_release':
                t = self.arrows[data['arrow']] = s.players[data['player']].team
                self.usage[t]['arrows'] += 1
            elif kind == 'freeze':
                t = self.arrows.get(data.get('arrow'), s.other(s.players[data['player']].team))
                self.usage[t]['freezes'] += 1
        self.cursor = len(e.log)
        for entry in e.possession.ledger[self.ledger_cursor:]:
            if entry['event']=='passive_possession' and entry.get('previous'):
                self.changes.append(dict(team=entry['team'], t_ms=entry['t_ms'],
                                         reason=self.loss or 'opponent_control'))
                self.loss = None
        self.ledger_cursor = len(e.possession.ledger)
        ended = s.period != row['period'] or s.phase.value == 'final'
        if not ended and (s.restart is None or s.restart.native_id == row['restart_id']):
            return
        nxt = None if ended else next_restart(s)
        team = row['team']
        before = dict(self.views[team].score)
        points = {t:s.score[t]-before[t] for t in TEAMS}
        reason = nxt['reason'] if nxt else 'period_end'
        result = dict(points=points, end_ms=s.now, next_restart=nxt, archers=self.usage,
                      changes=self.changes,
                      reason=('turnover/'+self.changes[0]['reason'] if self.changes else
                              end_reason(reason,points,nxt and nxt['team']!=team)))
        row['result'] = result
        if 'attack_card' in row and not row['attack_card']['end']:
            row['attack_card']['end']=result['reason']
        self.records.append(row)
        public = {k:v for k,v in row.items() if k not in ('coaching','read','attack_card')}
        self.history.append(json.dumps(public,sort_keys=True,separators=(',',':')))
        if self.adaptive:
            self.deferred = row,self.views
            if not nxt or nxt['bucket']:
                self.settle(dict(nxt,period=row['period']) if nxt else None)
        else:
            for t, role in ((team,'offence'),(s.other(team),'defence')):
                self.coaches[t].observe(self.views[t],row[role],json.loads(self.history[-1])['result'])
        self.pending = None
