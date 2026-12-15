"""One command: python -m native.run --seed 1 --out result.json"""
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import time
from .port import NativePort, digest
from . import cognition


def reaction_deadline(now, previous, interval):
    """Keep the deliberate clock's phase across physics ticks.

    Restart the clock after a missed interval, for example after a freeze.
    """
    if previous is None or now - previous >= interval:
        return now + interval
    return previous + interval


class MatchDriver:
    """Resumable Native clock, with an optional caller-supplied decision observer."""

    def __init__(self, port, *, stats=False):
        self.port = port
        self.next_dec = {}
        self.reaction_due = {}
        self.next_sense = self.steps = 0
        self.last_progress = self.last_live_ms = self.last_live_at = 0
        if stats:
            self.enable_stats()

    def enable_stats(self):
        from .rulebook.stats_ledger import StatsLedger

        if self.steps or hasattr(self, 'stats_ledger') or not hasattr(self.port.m.e, 'rb_carry_attempt'):
            raise ValueError('the box score requires a fresh Rulebook driver')
        self.stats_ledger = ledger = StatsLedger(self.port)
        step = self.port.step

        def observed_step():
            ledger.before()
            step()
            ledger.sample()

        self.port.step = observed_step

    @property
    def final(self):
        return self.port.m.s.phase == self.port.types.Phase.FINAL

    def advance(self, select=None, *, prepared=None, progress=None, capture_context=False):
        """Advance one tick. A prepared turn resumes after its view was delivered."""
        port = self.port
        m, s = port.m, port.m.s
        if self.final:
            raise ValueError('match is already final')
        if prepared is None and getattr(port, 'intermission_pending', False):
            port.advance_intermission()
            self.last_live_at = s.now
            return
        now = s.now
        if prepared is None:
            interrupts={}
            release_times={}
            if getattr(port,'reflex_pending',None):
                interrupts={pid:reason for pid,(at,reason) in port.reflex_pending.items() if at<now}
                if 'blitz_release_course' in port.config.rb333:
                    release_times={pid:port.reflex_pending[pid][0] for pid in interrupts}
                for pid in interrupts:
                    del port.reflex_pending[pid]
                    self.next_dec.pop(pid,None)
                    self.reaction_due.pop(pid,None)
                if 'active_reflex_observers' in port.config.rb333:
                    interrupts = {pid:reason for pid,reason in interrupts.items() if s.players[pid].active}
            if now >= self.next_sense:
                port.capture(now)
                self.next_sense = now + port.config.sense_ms
            elif interrupts:
                port.capture(now,interrupts)
            for pid in interrupts:
                frame=port.frames[pid][-1]
                if frame.captured_ms==now and frame.ball_course:
                    from dataclasses import replace
                    port.reflex_observations[pid]=replace(frame.ball_course,delivered_ms=now)
            ids = port.active_ids()
        else:
            view, belief, remaining = prepared[:3]
            interrupts, release_times = prepared[3:] or ({}, {})
            ids = (view.athlete, *remaining)
        next_dec, reaction_due = self.next_dec, self.reaction_due
        learned_values = getattr(port,'learned_values',None)
        run_by_log = getattr(port,'run_by_log',None)
        for index, pid in enumerate(ids):
            if prepared is not None and index == 0:
                view, belief = prepared[:2]
            else:
                if now < next_dec.get(pid, 0):
                    continue
                view, belief = port.view(pid, now)
                if view is None:
                    continue
            if interrupts.get(pid)=='release_from_wrap' and 'abort_wrap' in port.config.rb333:
                from dataclasses import replace
                view=replace(view,release_cue=getattr(getattr(s.players[pid],'native_intent',None),'target',None),
                             release_cue_ms=release_times.get(pid))
            if select is None:
                if learned_values is None or not (view.holds_ball or
                        view.role == 'archer' and 'drill_v2' in port.paired_fixes):
                    intent, record = cognition.decide(view, belief)
                else:
                    intent, record = cognition.decide(view, belief, learned_values=learned_values)
            else:
                tail = tuple(ids[index + 1:])
                if capture_context:
                    intent, record = select(view, belief, tail, interrupts, release_times)
                else:
                    intent, record = select(view, belief, tail)
            if interrupts.get(pid)=='release_from_wrap' and 'abort_wrap' in port.config.rb333:
                m.e.emit('wrap_retarget' if intent.contact in ('wrap','takedown') else 'wrap_abort','RB-3.33',player=pid)
            if 'play_directive' in record:
                m.e.emit('play_directive_decision','RB-3.43',player=pid,team=view.team,
                         restart_id=port.active_play.restart_id,**record['play_directive'])
            if 'attack_read' in record:
                port.active_play.script.decision(record['attack_read'])
                m.e.emit('attack_read','RB-3.50b',actor=pid,**record['attack_read'])
            if 'planned_read' in record:
                m.e.emit('planned_read','RB-3.49c',actor=pid,**record['planned_read'])
            if 'contact_decision' in record:
                m.e.emit('contact_decision','RB-3.45',actor=pid,team=view.team,
                         **record['contact_decision'])
            if getattr(port,'reaction_clock',None):
                port.reaction_clock.perceive(view)
            mesh = record.get('read_handoff_mesh', {})
            mesh_commit = None
            if mesh:
                m.e.emit('read_handoff_mesh','RB-3.48b',actor=pid,team=view.team,**mesh)
            if run_by_log is not None and view.holds_ball:
                run_by_log.mesh_decision(view, belief, mesh)
            read = record.get('read_handoff')
            if read:
                m.e.emit('read_handoff_decision','RB-3.48',actor=pid,team=view.team,
                         issued_kind=intent.kind,**read)
                if read['choice'] == 'give' and intent.kind == 'handoff':
                    port.rb317.read_witness = next(r for r in read['reads'] if r['runner'] == intent.target)
                    if read['path']=='planned':
                        port.rb317.read_witness['kind'] = 'planned'
                    elif run_by_log is not None:
                        coordinated = read['path'] == 'called' and view.read_mesh.runner == intent.target
                        port.rb317.read_witness['kind'] = 'coordinated' if coordinated else 'opportunity'
                    if run_by_log is not None:
                        run_by_log.start_give(port, view, belief, intent, port.rb317.read_witness['kind'])
                if run_by_log is not None:
                    run_by_log.decision(pid, read, intent.target)
            admission = port.submit(intent)
            if run_by_log is not None:
                run_by_log.movement_admitted(port, intent, admission)
                if (read and read['choice'] == 'give' and intent.kind == 'handoff'
                        and admission['status'] != 'accepted'):
                    run_by_log.finish_give(pid, 'rejected_' + admission.get('reason', 'admission'))
                active_mesh = port.read_meshes.get(pid)
                reason = record.get('mesh_end')
                if active_mesh is not None:
                    if not reason and not record.get('mesh_continue'):
                        reason = 'read_due' if now >= active_mesh.read_ms else 'command_ended'
                    if not reason and admission['status'] != 'accepted':
                        reason = 'not_admitted'
                    if reason:
                        port.read_meshes.pop(pid)
                        if reason == 'read_due':
                            run_by_log.mesh_read_sample(s, view, belief)
                        run_by_log.end_mesh(pid, now, reason, read, intent.target)
                    else:
                        mesh_commit = active_mesh
                if mesh.get('chosen') is not None:
                    from .read_handoff import exchange_seconds, schedule_mesh

                    plan_mesh = schedule_mesh(view, mesh['chosen'], mesh['meet_in_ms'], mesh['call_id'])
                    run_by_log.start_mesh(view, belief, plan_mesh)
                    if intent.technique == 'mesh' and admission['status'] == 'accepted':
                        mesh_commit = port.read_meshes[pid] = plan_mesh
                        port.run_calls.send('answer', view.team, plan_mesh.runner, pid, plan_mesh.call_id,
                                            now, plan_mesh.read_ms + round(1000*exchange_seconds(view)),
                                            read_ms=plan_mesh.read_ms)
                    else:
                        run_by_log.end_mesh(pid, now, 'not_admitted')
                plan = record.get('run_by_plan')
                old_run = port.run_bys.get(pid)
                if old_run is not None:
                    from .read_handoff import run_release_status

                    outcome = ('ball_released' if record.get('run_by_end') == 'ball_released' else
                               'superseded' if plan and run_release_status(view,old_run) == 'superseded'
                               else None)
                    run_by_log.runner_view(s, view, old_run, outcome, port.read_ball_signals.latest)
                if reason := record.get('run_by_end'):
                    port.run_bys.pop(pid, None)
                    run_by_log.close(pid, now, reason)
                if plan is not None and intent.kind == 'support' and admission['status'] == 'accepted':
                    meet_ms = now + round(1000*plan.plan.travel_s)
                    plan = plan._replace(call_id=old_run.call_id if old_run and not reason else intent.intent_id)
                    if pid not in port.run_bys:
                        run_by_log.start(s, intent, plan)
                        run_by_log.runner_view(s, view, plan, None, None)
                    else:
                        run_by_log.renew(pid, plan)
                    port.run_calls.send('run', view.team, pid, plan.carrier, plan.call_id, now,
                                        plan.deadline_ms, exchange=plan.plan.exchange, exchange_ms=meet_ms)
                    port.run_bys[pid] = plan
                elif pid in port.run_bys:
                    del port.run_bys[pid]
                    run_by_log.close(pid, now, 'command_ended')
                if old_run is not None and (reason or pid not in port.run_bys):
                    port.run_calls.send('cancel', view.team, pid, old_run.carrier, old_run.call_id, now, now)
            if read:
                port.rb317.read_witness = None
            support = record.get('read_handoff_support')
            if support:
                m.e.emit('read_handoff_support','RB-3.48',actor=pid,team=view.team,**support,
                         intent_id=intent.intent_id, issued_kind=intent.kind, admission=admission['status'],
                         reason=admission.get('reason'))
            if (admission['status'] == 'accepted' and intent.kind == 'draw_release'
                    and 'drill_strike_value' in record):
                port.pending[pid]['drill_strike_value'] = record['drill_strike_value']
            if admission['status'] == 'rejected':
                if record.get('planned_read',{}).get('choice')=='give':
                    m.e.emit('planned_rejected','RB-3.49c',player=pid,reason=admission.get('reason','admission'))
                if intent.technique in ('jet_handoff','jet_toss'):
                    m.e.emit('jet_exchange_rejected','RB-3.43d',player=pid,reason=admission.get('reason','admission'))
                entry=(intent.intent_id+'/rejected','rejected_'+admission.get('reason','unknown')+':'+intent.kind,now)
                if 'reach_by_ability' in getattr(view,'paired_fixes',()) and intent.kind in ('pass','shoot','restart_pass'):
                    entry+=((intent.target,intent.aim,intent.speed),)
                port.feedback.setdefault(pid, []).append(entry)
            if port.individuation:
                from .prism_registry import commit_owner
                parent = record.get('prism_agent', view.role)
                port.prism_agents[parent] += 1
                child = record.get('archery_commit') or commit_owner(intent, core=port.prism_core)
                if child and (child != 'takedown' or view.own_hold_target is None) and admission['status'] == 'accepted':
                    port.prism_commits.append(dict(athlete=pid, action=intent.kind, parent=parent,
                                                  commit_ms=now, subagent=child, intent_id=intent.intent_id))
            if mesh_commit is not None:
                reaction_due.pop(pid, None)
                next_dec[pid] = mesh_commit.read_ms
            elif port.prism_core and child not in ('evasion', 'takedown'):
                reaction = dict(view.individual_ratings).get('reaction', .70)
                interval = port.config.decision_ms * (1 + .4 * (.70 - reaction))
                due = reaction_deadline(now, reaction_due.get(pid), interval)
                reaction_due[pid] = next_dec[pid] = due
            else:
                reaction_due.pop(pid, None)
                next_dec[pid] = now + port.prism_decision_interval_ms(pid, intent)
        m.pending_break = []
        witness_start = len(m.e.log) if run_by_log is not None and run_by_log.active else None
        port.step()
        closed_runs = []
        if run_by_log is not None:
            from .read_handoff import run_deadline

            port.run_calls.advance(s.now)
            port.read_ball_signals.advance(m.e.log, s.now)
            for pid, commit in tuple(port.run_bys.items()):
                answer = port.run_calls.answers.get(commit.call_id)
                deadline = run_deadline(commit, answer, s.now)
                run_by_log.renew(pid, commit._replace(deadline_ms=deadline))
                player = s.players[pid]
                reason = ('deadline' if s.now >= deadline else
                          'dead_ball' if s.phase != port.types.Phase.LIVE else
                          'runner_unavailable' if not player.eligible(s.now) else None)
                if reason:
                    port.run_bys.pop(pid)
                    port.run_calls.send('cancel', player.team, pid, commit.carrier, commit.call_id, s.now, s.now)
                    closed_runs.append((pid, reason))
        if witness_start is not None:
            run_by_log.observe(s, m.e.log[witness_start:])
        for pid, reason in closed_runs:
            run_by_log.close(pid, s.now, reason)
        if run_by_log is not None and port.read_meshes:
            for pid in tuple(port.read_meshes):
                reason = ('carrier_changed' if s.ball.carrier != pid else
                          'dead_ball' if s.phase != port.types.Phase.LIVE else
                          'carrier_unavailable' if not s.players[pid].eligible(s.now) else
                          'meet_passed' if s.now > port.read_meshes[pid].meet_ms else None)
                if reason:
                    port.read_meshes.pop(pid)
                    run_by_log.end_mesh(pid, s.now, reason)
        self.steps += 1
        if progress and s.live_ms-self.last_progress >= 60000:
            self.last_progress = s.live_ms
            progress(dict(seed=port.seed, period=s.period, live_ms=s.live_ms,
                          now=s.now, steps=self.steps, score=dict(s.score)))
        if s.now <= now and not self.final:
            raise RuntimeError('clock stalled')
        if getattr(port, 'intermission_pending', False):
            self.last_live_at = s.now
        if s.live_ms > self.last_live_ms:
            self.last_live_ms, self.last_live_at = s.live_ms, s.now
        elif not self.final and s.now-self.last_live_at > port.config.dead_stall_limit_ms:
            raise RuntimeError('restart stall: '+json.dumps({
                'now':s.now,'live_ms':s.live_ms,'restart':asdict(s.restart) if s.restart else None,
                'record':getattr(s.restart,'native_id',None),
                'players':{p.id:{'x':p.x,'y':p.y,'target':p.target,'role':p.role,'posture':p.posture,
                                 'launch':getattr(p,'c4c_launch',None),
                                 'intent':getattr(getattr(p,'native_intent',None),'kind',None)}
                           for p in s.players.values() if p.active},
                'pending':{pid:pend['cmd'].intent.kind for pid,pend in port.pending.items()}},sort_keys=True))
        if s.now > 100000000:
            raise RuntimeError('unbounded match / sudden death: no artificial winner supplied')

    def play(self, max_steps=None, progress=None):
        while not self.final:
            self.advance(progress=progress)
            if max_steps and self.steps >= max_steps:
                break

    def result(self, runtime_s=0.):
        port, steps = self.port, self.steps
        seed = port.seed
        m = port.m
        s, e = m.s, m.e
        trace = port.trace.copy()
        if s.phase==port.types.Phase.FINAL:
            for rid,status in list(e.restart_results.items()):
                if status=='pending':e.restart_results[rid]='match_end'
        trace.update(digest([asdict(o) for o in port.outcomes]).encode())
        trace.update(digest(e.log).encode())
        state=dict(config_digest=port.behavior_digest,public_rules=asdict(e.possession.public()),restart_results=dict(e.restart_results),now=s.now,period=s.period,phase=s.phase.value,game_ms=s.game_ms,play_ms=s.possession_ms,
                   score=dict(s.score),ball=asdict(s.ball),players={p.id:asdict(p) for p in s.players.values()})
        # Dynamic instance attrs (motor commitments) have separate execution records;
        # canonical dataclass state excludes Python object addresses.
        pending=sum(v=='pending' for v in e.restart_results.values())
        if s.phase==port.types.Phase.FINAL and pending:
            for rid,status in list(e.restart_results.items()):
                if status=='pending':e.restart_results[rid]='match_end'
            pending=0
        released=sum(v=='released' for v in e.restart_results.values());total=len(e.restart_results)
        result=dict(seed=seed,status='final' if s.phase==port.types.Phase.FINAL else 'partial',config=port.config.record(),
                    config_digest=port.config.digest,effective=port.verify_effective(),score=dict(s.score),period=s.period,
                    result=s.result,trace_hash=trace.hexdigest(),state_hash=digest(state),steps=steps,
                    live_ms=s.live_ms,end_ms=s.now,policy_params={t:p.as_dict() for t,p in port.policies.items()},
                    outcomes_by_status=dict(Counter(o.status for o in port.outcomes)),
                    rules={'ledger_by_row':dict(Counter(row['row'] for row in e.possession_history+e.possession.ledger))},
                    decisions_total=len(port.intents),decisions_by_kind=dict(port.decisions),
                    restart_awarded=total,restart_released=released,restart_closed=total-pending,
                    restart_completion_ratio=(total-pending)/total if total else 1.,restart_release_ratio=released/total if total else 1.,
                    restart_statuses=dict(Counter(e.restart_results.values())),invariants='passed',
                    restart_metric=port.restart_metric.summary(e.restart_results),contact_intents=dict(Counter(i.contact for i in port.intents if i.contact)),
                    foul_reasons=dict(Counter(row['data'].get('reason') for row in e.log if row['event']=='foul')),
                    engine_events=dict(Counter(row['event'] for row in e.log)),team_stats={t:dict(c) for t,c in e.native_stats.items()},
                    release_distances={t:{str(d):{'attempts':n,'goals':e.release_successes[t].get(d,0),'success_rate':e.release_successes[t].get(d,0)/n} for d,n in e.release_attempts[t].items()} for t in ('A','B')},
                    rules_ledger=dict(Counter(row['row'] for row in e.possession_history+e.possession.ledger)),
                    runtime_s=round(runtime_s,3))
        rotation = getattr(port, 'rotation', None)
        if rotation:
            result['rotation'] = rotation.record()
            result['fatigue_substitutions'] = [row for row in e.log if row['event'] == 'fatigue_substitution']
            result['required_rotation_substitutions'] = [row for row in e.log if row['event'] == 'rotation_substitution']
            state['rotation'] = result['rotation']
            state['rotation_due'] = sorted(rotation.due)
            state['rotation_restart'] = rotation.last_restart
            state['rotation_update_ms'] = rotation.next_output_ms
            if port.config.rotation_rhythm == 'PLANNED':
                result['rotation_plan'] = rotation.plan_record()
                state['rotation_override_benched'] = sorted(rotation.override_benched)
            if rotation.min_stint:
                state['rotation_stint_marks'] = rotation.stint_mark
                state['rotation_possessions'] = rotation.possessions
            result['state_hash'] = digest(state)
        if port.individuation:
            result['prism_agents'] = dict(port.prism_agents)
            result['prism_sources'] = port.prism_sources
            result['prism_commits'] = port.prism_commits
        ledger = getattr(self, 'stats_ledger', None)
        if ledger is not None:
            result['box_score'] = ledger.build(result)
        if hasattr(port, 'run_by_log'):
            state['run_bys'] = port.run_bys
            state['read_meshes'] = port.read_meshes
            state['run_calls'] = port.run_calls.state()
            ball_signals = port.read_ball_signals
            state['read_ball_signal'] = (ball_signals.delivered, list(ball_signals.pending))
            result['state_hash'] = digest(state)
            result['run_by_runs'] = port.run_by_log.result(s.now)
            result['mesh_runs'] = port.run_by_log.finished_meshes
            result['run_call_events'] = port.run_calls.audit
            result['called_forecasts'] = port.run_by_log.called_forecasts
            result['run_ball_status'] = port.run_by_log.ball_status_records
            result['read_gives'] = port.run_by_log.finished_gives + [
                dict(give, end_reason='sample_end') for give in port.run_by_log.gives.values()
            ]
        if hasattr(port,'atlas'):
            result['play_calls'] = port.atlas.records
            state['atlas'] = (port.atlas.records, port.atlas.pending,
                              {t:rng.getstate() for t,rng in port.atlas.streams.items()})
            result['state_hash'] = digest(state)
        return result


def run_match(seed=1,config=None,policies=None,plumbing=True,max_steps=None,progress=None,port_factory=None,rosters=None,*,stats=False):
    started = time.perf_counter()
    factory = port_factory or NativePort
    port = factory(seed,config,policies,plumbing,rosters=rosters) if rosters is not None else factory(seed,config,policies,plumbing)
    driver = MatchDriver(port,stats=stats)
    driver.play(max_steps, progress)
    return driver.result(time.perf_counter()-started), port


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=1);ap.add_argument('--out');ap.add_argument('--max-steps',type=int);ap.add_argument('--progress',action='store_true');ap.add_argument('--plumbing-absent',action='store_true')
    ap.add_argument('--config-version',choices=('native-v0/2','native-v0/3','attr-map/1'));ap.add_argument('--arrow-speed-ratio',type=float)
    ap.add_argument('--roster-a');ap.add_argument('--roster-b')
    ap.add_argument('--config',help='named league configuration (default FINAL4_K10)')
    ap.add_argument('--nbl-a');ap.add_argument('--nbl-b');ap.add_argument('--book',type=Path)
    a=ap.parse_args()
    config=None
    rosters=None
    factory=None
    if a.config_version is None and a.arrow_speed_ratio is None:
        from audit.native.soak.run import CONFIGS, DEFAULT_CONFIG, DEFAULT_TEAMS, match_inputs
        from .rulebook.port import RulebookPort
        name = a.config or DEFAULT_CONFIG
        if name not in CONFIGS:
            ap.error(f'unknown league config {name}')
        if bool(a.nbl_a)!=bool(a.nbl_b):
            ap.error('both --nbl-a and --nbl-b are required together')
        if a.roster_a or a.roster_b:
            ap.error('CSV rosters require --config-version attr-map/1')
        config,rosters=match_inputs(name,(a.nbl_a,a.nbl_b) if a.nbl_a else DEFAULT_TEAMS,book=a.book)
        factory=RulebookPort
    elif a.config or a.nbl_a or a.nbl_b or a.book:
        ap.error('league options require a named league configuration without --config-version')
    elif a.config_version=='attr-map/1':
        if not a.roster_a or not a.roster_b:ap.error('attr-map/1 requires --roster-a and --roster-b')
        from .roster import load_csv
        rosters={t:load_csv(path,t) for t,path in (('A',a.roster_a),('B',a.roster_b))}
        from .config import AttrConfig
        config=AttrConfig(roster_digests=tuple(rosters[t].digest for t in ('A','B')))
    elif a.config_version!='native-v0/2' or a.arrow_speed_ratio is not None:
        from .config import config_for
        config=config_for(a.config_version or 'native-v0/2',**({'arrow_speed_ratio':a.arrow_speed_ratio} if a.arrow_speed_ratio is not None else {}))
    r,_=run_match(a.seed,config,plumbing=not a.plumbing_absent,max_steps=a.max_steps,rosters=rosters,port_factory=factory,
                  progress=(lambda row:print(json.dumps(row),flush=True)) if a.progress else None)
    if a.out:Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps(r,sort_keys=True))

if __name__=='__main__':main()
