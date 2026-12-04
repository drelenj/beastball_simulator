"""Offline commitment of one Archer strike through the normal motor cycle."""
from dataclasses import replace

from native import cognition
from native.turnovers import planning_belief


class Strike:
    def __init__(self, port, force):
        self.port = port
        self.intent = force.intent
        self.record = force.record
        self.actor = force.athlete
        self.target = self.intent.target
        self.start_ms = port.m.s.now
        self.period = port.m.s.period
        self.arrow = None
        self.delay = None
        self.reason = None
        self.hit = self.froze = False
        self.holder = None

    def __call__(self, view, belief, remaining):
        if view.athlete != self.actor or self.reason:
            return cognition.decide(view, belief)
        pending = self.port.pending.get(self.actor)
        decision = view.observation_id + '/decision'
        if not pending or view.pending_target != self.target:
            self.reason = 'draw_missing'
            return cognition.decide(view, belief)
        engine = self.port.m.e
        checks = engine.rb_arrow_release_checks(self.actor, self.target)
        failed = next((key for key, passed in checks.items() if not passed), None)
        if not engine.rb.remaining(view.team)[0]:
            failed = 'arrow_budget'
        if failed:
            self.reason = failed
            kind = 'abort_draw'
        elif self.port.m.s.now >= pending['due']:
            kind = 'release_arrow'
        else:
            kind = 'continue_current'

        _, projected = planning_belief(view, belief)
        track = next((t for t in projected.tracks if t.entity == self.target), None)
        velocity = self.intent.aim_vel or (0., 0.)
        age = (view.delivered_ms - self.intent.decided_ms) / 1000
        aim = tuple(x + v * age for x, v in zip(self.intent.aim, velocity, strict=True))
        if track is not None:
            aim, velocity = (track.x, track.y), (track.vx, track.vy)
        return replace(self.intent, intent_id=decision+'/intent', decision_id=decision,
                       decided_ms=view.delivered_ms,
                       kind=kind, aim=aim, aim_vel=velocity,
                       related_command_id=view.pending_command_id), self.record

    def observe(self, events, outcomes):
        for event in events:
            data = event['data']
            kind = event['event']
            if self.reason is None and kind == 'arrow_release' and data['player'] == self.actor:
                self.arrow = data['arrow']
                self.delay = event['t_ms'] - self.start_ms
                self.reason = 'released'
            if self.arrow is not None and data.get('arrow') == self.arrow:
                if kind == 'arrow_geometry_impact':
                    self.hit = data['target'] != 'ball'
                    self.holder = event['carrier']
                elif kind == 'freeze':
                    self.froze = True
        if self.reason is not None:
            return
        if self.port.m.s.period != self.period or any(e['event'] == 'period_end' for e in events):
            self.reason = 'period_end'
        elif self.actor not in self.port.pending:
            command = self.intent.intent_id + '/command'
            outcome = next((o for o in outcomes if o.command_id == command), None)
            self.reason = outcome.status if outcome else 'draw_unadmitted'

    def result(self, terminal):
        return dict(released=self.arrow is not None, release_delay_ms=self.delay,
                    hit=self.hit, froze=self.froze, holder_at_impact=self.holder,
                    target_holds_at_impact=(self.hit and self.holder == self.target),
                    commitment_end=self.reason or terminal)
