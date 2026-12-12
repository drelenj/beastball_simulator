"""Observation-only witnesses for admitted run-by commands."""
from math import hypot

from native.read_handoff import closest_time, diagnosis, stride


def sample(state, runner, carrier):
    r, c = state.players[runner], state.players[carrier]
    return (state.now, (r.x-c.x, r.y-c.y, r.hand_height-c.hand_height),
            (r.vx,r.vy,c.vx,c.vy))


def closest(first, second, limit, top, sign):
    now, gap, velocities = first
    elapsed = second[0]-now
    end = second[1]
    fraction = closest_time(gap, tuple(y-x for x,y in zip(gap,end)),
                            max(0., min(1., (limit-now)/elapsed)) if elapsed > 0 else 0.)
    point = tuple(x + (y-x)*fraction for x,y in zip(gap,end))
    motion = tuple(x + (y-x)*fraction for x,y in zip(velocities,second[2]))
    speed, relative = stride(*motion)
    return dict(t_ms=now+fraction*elapsed, distance_m=hypot(*point),
                speed_share=speed/top, relative_mps=relative, forward_mps=sign*motion[0])


class RunByLog:
    def __init__(self):
        self.active = {}
        self.finished = []

    def start(self, state, intent, plan):
        athlete, carrier = intent.athlete, plan.carrier
        player = state.players[athlete]
        frame = sample(state,athlete,carrier)
        sign, top = state.attack_sign(player.team), player.a.maximum_speed
        self.active[athlete] = dict(id=intent.intent_id, runner=athlete, carrier=carrier,
                                    team=player.team, start_ms=state.now, deadline_ms=plan.deadline_ms,
                                    eligible=False, read=None, frame=frame, top=top, sign=sign,
                                    mesh_chosen=False, carrier_decisions=[],
                                    closest=closest(frame,frame,state.now,top,sign))

    def mesh_decision(self, view, belief, mesh):
        directed = [run for run in self.active.values() if run['carrier'] == view.athlete]
        if not directed:
            return
        fresh = {t.entity:t for t in belief.tracks
                 if 0 <= view.delivered_ms-t.captured_ms <= belief.max_track_age_ms}
        offered = mesh.get('offered', ())
        for run in directed:
            receiver = run['runner']
            track = fresh.get(receiver)
            measured = (diagnosis(view, track) if track is not None and view.body is not None else
                        dict(first_failure='unobserved', closest_s=None, closest_m=None))
            chosen = mesh.get('chosen') == receiver
            run['mesh_chosen'] |= chosen
            run['carrier_decisions'].append(dict(t_ms=view.delivered_ms, mesh_offered=receiver in offered,
                                                 mesh_chosen=chosen, **measured))

    def decision(self, actor, read, target):
        for pair in read['reads']:
            run = self.active.get(pair['runner'])
            if run is None or run['carrier'] != actor:
                continue
            run['eligible'] = True
            if read['choice'] == 'give' and target == pair['runner']:
                run['read'] = 'give'
            elif read['choice'] == 'keep' and run['read'] is None:
                run['read'] = 'keep'

    @staticmethod
    def record(run, now, reason):
        return {key:value for key,value in run.items() if key not in ('frame','top','sign')} | {
            'end_ms':now, 'end_reason':reason}

    def close(self, athlete, now, reason):
        run = self.active.pop(athlete, None)
        if run is not None:
            self.finished.append(self.record(run, now, reason))

    def observe(self, state, events):
        if not self.active:
            return
        releases = {row['data']['player']:row['t_ms'] for row in events if row['event']=='release'}
        for athlete, run in tuple(self.active.items()):
            carrier = run['carrier']
            end = min(state.now,run['deadline_ms'],releases.get(carrier,state.now))
            if state.phase.value == 'live':
                frame = sample(state,athlete,carrier)
                point = closest(run['frame'],frame,end,run['top'],run['sign'])
                if point['distance_m'] < run['closest']['distance_m']:
                    run['closest'] = point
                run['frame'] = frame
            if carrier in releases:
                self.close(athlete,end,'ball_released')
            elif state.ball.carrier != carrier:
                self.close(athlete,end,'carrier_changed')
            elif end >= run['deadline_ms']:
                self.close(athlete,end,'deadline')

    def result(self, now):
        return self.finished + [self.record(run, now, 'sample_end') for run in self.active.values()]
