"""Possession samples for offline estimation. The engine never reads the samples."""
from math import hypot


class ValueMoments:
    def __init__(self, engine):
        self.engine = engine
        self.rows = []
        self.pending = []
        self.team = engine.possession.pp
        emit, sync = engine.emit, engine.native_sync

        def observed_emit(event, rule, **data):
            self.boundary()
            result = emit(event, rule, **data)
            if event == 'release':
                event = {'pass': 'pass', 'shot': 'shot'}.get(data['kind'])
            elif event in ('handoff_complete', 'handoff_fumble'):
                event = 'handoff'
            elif event == 'tackle_count':
                event = 'tackle'
            if event in ('control', 'pass', 'shot', 'handoff', 'tackle'):
                self.sample(event)
            return result

        def observed_sync():
            result = sync()
            self.boundary()
            return result

        engine.emit, engine.native_sync = observed_emit, observed_sync

    def sample(self, event):
        s = self.engine.s
        team = self.team or s.owner
        if team is None:
            return
        x, y = s.ball.x, s.ball.y
        nearest = min((hypot(p.x - x, p.y - y) for p in s.players.values()
                       if p.team != team and p.active), default=None)
        row = dict(event=event, live_ms=s.live_ms, team=team,
                   distance_m=round(hypot(s.attack_goal(team) - x, y - 50), 3),
                   lateral_m=round(abs(y - 50), 3), tackle_count=s.tackle_count,
                   clock_ms=s.possession_ms,
                   nearest_opponent_m=None if nearest is None else round(nearest, 3))
        self.pending.append((row, s.score[team]))

    def boundary(self):
        team = self.engine.possession.pp
        if team != self.team:
            # Opening control can precede the first passive possession.
            if self.team is not None:
                self.finish()
            self.team = team

    def finish(self):
        score = self.engine.s.score
        for row, before in self.pending:
            row['points'] = score[row['team']] - before
            self.rows.append(row)
        self.pending.clear()
        return self.rows
