"""Observation-only witnesses for admitted run-by commands."""
from math import hypot

from native.read_handoff import (body_sizes, call_offer_failure, called_motion, closest_time,
                                 current_call, diagnosis, forecast_call, stride, top_speed)
from native.turnovers import projected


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
        self.meshes = {}
        self.finished_meshes = []
        self.gives = {}
        self.finished_gives = []
        self.movements = {}
        self.called_forecasts = []
        self.ball_status_records = []

    def start_mesh(self, view, belief, commit):
        call = current_call(view, commit.runner)
        runner = self.fresh_tracks(view, belief).get(commit.runner)
        forecast = called_motion(view, call, runner, commit.read_ms)
        self.meshes[view.athlete] = dict(carrier=view.athlete, runner=commit.runner,
                                    chosen_ms=commit.chosen_ms, forecast_meet_ms=commit.meet_ms,
                                    scheduled_read_ms=commit.read_ms, call_id=commit.call_id,
                                    path='called', forecast_at_read=dict(
                                        speed_share=forecast.speed_share,
                                        relative_mps=forecast.relative_mps,
                                        gap_m=forecast.meet.gap if forecast.meet else None))

    @staticmethod
    def fresh_tracks(view, belief):
        return {t.entity:t for t in belief.tracks
                if 0 <= view.delivered_ms-t.captured_ms <= belief.max_track_age_ms}

    def mesh_read_sample(self, state, view, belief):
        mesh = self.meshes[view.athlete]
        runner = self.fresh_tracks(view, belief).get(mesh['runner'])
        believed = None
        if runner is not None and view.body is not None:
            x, y = projected(runner, view)
            _, height = body_sizes(view, runner.entity)
            gap = hypot(x-view.x, y-view.y, .62*(height-view.body.height))
            speed, relative = stride(runner.vx, runner.vy, view.body.vx, view.body.vy)
            believed = dict(speed_share=speed/top_speed(view,runner), relative_mps=relative, gap_m=gap)
        _, gap, motion = sample(state, mesh['runner'], view.athlete)
        speed, relative = stride(*motion)
        mesh['at_read'] = dict(
            t_ms=state.now, believed=believed, true=dict(
                speed_share=speed/state.players[mesh['runner']].a.maximum_speed,
                relative_mps=relative, gap_m=hypot(*gap)),
        )

    def runner_view(self, state, view, commit, outcome, last_event):
        signal = dict(status=view.signals.ball_status, captured_ms=view.read_ball_frame_ms,
                      delivery_due_ms=view.read_ball_due_ms, view_delivered_ms=view.delivered_ms,
                      cue=view.read_ball_cue)
        if view.athlete in self.active:
            self.active[view.athlete]['last_signal'] = signal
        if outcome:
            ball = state.ball
            self.ball_status_records.append(dict(
                source='decision', outcome=outcome, run_id=commit.call_id,
                runner=view.athlete, carrier=commit.carrier, t_ms=state.now,
                signal=signal, true_ball_mode=ball.mode.value, true_holder=ball.carrier,
                true_control_ms=ball.control_time if ball.carrier else None,
                last_ball_event=last_event,
            ))

    def end_mesh(self, carrier, now, reason, read=None, target=None):
        mesh = self.meshes.pop(carrier)
        at_read = reason == 'read_due'
        matched = at_read and read and any(pair['runner'] == mesh['runner'] for pair in read['reads'])
        outcome = read['choice'] if matched else 'none'
        if outcome == 'give' and target != mesh['runner']:
            outcome = 'other'
        self.finished_meshes.append(dict(mesh, end_ms=now, actual_read_ms=now if matched else None,
                                        read_decision_ms=now if at_read else None, outcome=outcome,
                                        end_reason='read_unavailable' if at_read and not matched else reason))

    def start_give(self, port, view, belief, intent, kind):
        giver, receiver = view.athlete, intent.target
        command = intent.intent_id + '/command'
        track = next(t for t in belief.tracks if t.entity == receiver)
        self.gives[giver] = dict(giver=giver, receiver=receiver, command_id=command, kind=kind,
                                 movement_at_read=self.movements.get(receiver),
                                 movement_changes=[])
        self.exchange_sample(port, giver, 'read', track, belief.max_track_age_ms)

    def movement_admitted(self, port, intent, admission):
        command = admission.get('command')
        if command is None or command.resource != 'locomotion':
            return
        after = dict(kind=intent.kind, target=intent.target, aim=intent.aim, technique=intent.technique)
        self.movements[intent.athlete] = after
        for give in self.gives.values():
            if give['receiver'] != intent.athlete:
                continue
            changes = give['movement_changes']
            before = changes[-1]['command'] if changes else give['movement_at_read']
            if before != after:
                changes.append(dict(t_ms=port.m.s.now, command=after))

    def exchange_sample(self, port, giver, stage, track=None, max_age_ms=None):
        record = self.gives.get(giver)
        if record is None:
            return
        state = port.m.s
        first, second = (state.players[record[key]] for key in ('giver', 'receiver'))
        speed, relative = stride(second.vx, second.vy, first.vx, first.vy)
        if stage == 'read':
            record['max_age_ms'] = max_age_ms
        else:
            # Access the carrier's last delivered frame without consuming a new view.
            frame = next((f for f in reversed(port.frames.get(giver, ()))
                          if f.captured_ms <= state.now - port.config.latency_ms), None)
            fresh = next((t for t in frame.tracks if t.entity == second.id), None) if frame else None
            remembered = port.memory.get(giver, {}).get(second.id)
            track = max((t for t in (fresh, remembered) if t is not None),
                        key=lambda t: t.captured_ms, default=None)
        believed = None
        age = state.now - track.captured_ms if track is not None else None
        if age is not None and 0 <= age <= record['max_age_ms']:
            vs, past = stride(track.vx, track.vy, first.vx, first.vy)
            believed = dict(speed_share=vs/port.team_run_speeds[second.id], relative_mps=past,
                            track_age_ms=age)
        record[stage] = dict(t_ms=state.now, believed=believed,
                             true=dict(speed_share=speed/second.a.maximum_speed, relative_mps=relative,
                                       forward_mps=second.vx*state.attack_sign(first.team),
                                       top_speed=second.a.maximum_speed))

    def finish_give(self, giver, result):
        give = self.gives.pop(giver, None)
        if give is not None:
            give.pop('max_age_ms')
            self.finished_gives.append(dict(give, end_reason=result))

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
        calls = view.read_run_calls
        if not directed and not calls:
            return
        fresh = self.fresh_tracks(view, belief)
        offered = mesh.get('offered', ())
        tracks = tuple(fresh.values())
        for call in calls:
            prediction = forecast_call(view, call, fresh.get(call.runner), tracks)
            self.called_forecasts.append(dict(
                t_ms=view.delivered_ms, carrier=view.athlete, runner=call.runner, call_id=call.run_id,
                called_ms=call.exchange_ms, speed_share=prediction.speed_share,
                relative_mps=prediction.relative_mps, gap_m=prediction.meet.gap if prediction.meet else None,
                first_failure=call_offer_failure(view, prediction) or 'none',
                mesh_offered=call.runner in offered, mesh_chosen=mesh.get('chosen') == call.runner,
            ))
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

    def renew(self, athlete, commit):
        if athlete in self.active:
            self.active[athlete]['deadline_ms'] = commit.deadline_ms

    def observe(self, state, events):
        if not self.active:
            return
        releases = {row['data']['player']:row for row in events if row['event']=='release'}
        for athlete, run in tuple(self.active.items()):
            carrier = run['carrier']
            release = releases.get(carrier)
            end = min(state.now,run['deadline_ms'],release['t_ms'] if release else state.now)
            if state.phase.value == 'live':
                frame = sample(state,athlete,carrier)
                point = closest(run['frame'],frame,end,run['top'],run['sign'])
                if point['distance_m'] < run['closest']['distance_m']:
                    run['closest'] = point
                run['frame'] = frame
            if release:
                self.ball_status_records.append(dict(
                    source='physics', outcome='ball_released', run_id=run['id'], runner=athlete,
                    carrier=carrier, t_ms=release['t_ms'], signal=run.get('last_signal'),
                    true_ball_mode=release['ball_mode'], true_holder=release['carrier'],
                    true_control_ms=None, last_ball_event={
                        k:release[k] for k in ('id','event','t_ms','ball_mode','carrier')},
                ))
                self.close(athlete,end,'ball_released')
            elif state.ball.carrier != carrier:
                self.close(athlete,end,'carrier_changed')
            elif end >= run['deadline_ms']:
                self.close(athlete,end,'deadline')

    def result(self, now):
        return self.finished + [self.record(run, now, 'sample_end') for run in self.active.values()]
