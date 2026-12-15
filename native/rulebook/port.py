"""RB engine driver; reuses Native's unchanged athlete decision implementation."""
from native.rulebook.formation import blanket_hold
from native.port import NativePort,body
from dataclasses import dataclass,fields,replace as dataclass_replace
from native import cognition as C
from native import blitz_archery as blitz
from .authorities import CREW

@dataclass(frozen=True)
class RulebookView(C.AthleteView):
    play_directive: tuple | None = None
    jet_wait: bool = False
    neutral_line: tuple | None = None
    snap_flight_receiver: tuple | None = None
    pending_strike_value: tuple[str, float] | None = None
    rb3_handoff_block_enabled: bool = False
    rb3_carrier_moves_enabled: bool = False
    release_cue: str | None = None
    release_cue_ms: int | None = None
    ladder_data: tuple = ()
    paired_fixes: tuple = ()
    ball_material: tuple | None = None        # RB-3.21 public: the ball material (k, h, e, a_roll) when the material model is on
    handed_by: tuple | None = None            # RB-3.20b own memory: (teammate who handed me the ball I hold, ms ago)
    read_handoff_given: tuple | None = None    # Own completed read exchange (receiver, age in ms).
    read_team_speeds: tuple = ()               # Nominal team scouting speeds for perceived teammates.
    read_team_drive: tuple = ()                # Nominal teammate acceleration and braking.
    read_run: tuple | None = None             # Own admitted run-by movement commitment.
    read_mesh: tuple | None = None            # Own admitted carrier mesh and read deadline.
    read_run_calls: tuple = ()               # Received teammate shouts addressed to me.
    read_mesh_answer: object | None = None   # Received answer to my own run call.
    read_ball_cue: tuple | None = None         # Delivered public custody cue (sample ms, mode, holder).
    read_ball_frame_ms: int | None = None     # Capture timestamp of the coarse rules status.
    read_ball_due_ms: int | None = None       # Perception delivery timestamp of the coarse status.
    rb319: str = ''                           # RB-3.19 public team instruction: enabled ball-in-play steps ('' = off)
    status_indicators: tuple = ()
    freezes_left: int | None = None
    officials: tuple = CREW
    # RB-3.6 (native-rb/3 only; None elsewhere): public team instruction and own-body memory
    defender_baseline: tuple | None = None   # (enabled, mark_distance_m, ball_leash_m)
    own_zone_exit_ms_ago: int | None = None  # live ms since I last left my own Keeper Zone
    own_control_ms: int | None = None         # RB-3.12 own body: ms since I gained control of the ball (None if I do not hold it)
    mate_zone_ms: tuple = ()                  # RB-3.12 public: (teammate id, live ms in the zone he attacks) for teammates inside it
    pass_release_ms: int = 250                # RB-3.14 compatibility spelling for own_release_ms
    own_release_ms: int | None = None          # RB/3 own unrestrained pass/shot delay (one source: port own_release_ms)
    body_reach: tuple = ()                    # Public arm reach (half span), keyed by player id; read only for perceived players
    body_height: tuple = ()                   # RB-3.15 public body size: (player id, height m); read only for perceived players
    snap_hold: bool = False                   # RB-3.13 public: the snap hold is in force (no arrow may be released)
    formation: tuple | None = None            # RB-3.9a public: (snapper, receiver, receiver_x, receiver_y, my_spot_x, my_spot_y)

from .config import RulebookConfig

class RulebookPort(NativePort):
    def __init__(self,seed=1,config=None,policies=None,plumbing=True,rosters=None):
        self.blitz_archery = frozenset(getattr(config,'rb333',())).intersection(blitz.SWITCHES)
        self.public_archery_budget = bool(self.blitz_archery.intersection((blitz.BUDGET,blitz.PRICE,blitz.AGENTS)))
        self.reflex_pending = {}
        self.reflex_observations = {}
        self.learned_values = None
        if 'ep_currency' in getattr(config,'rb333',()):
            from native.ep_currency import knowledge
            knowledge()
        self.tactics = {'A':None,'B':None}
        self.play_mirror = 'N'
        self.active_play = None
        self.paired_fixes = tuple(name for name in ('pass_clearance','carry_finish','fresh_takedown','boundary_guard')
                                  if getattr(config, f'rb332_{name}', False))
        self.paired_fixes += getattr(config,'rb333',())
        path = getattr(config,'drill_values_path',None)
        if 'drill_v2' in self.paired_fixes:
            if path is None or not config.drill_values_sha256:
                raise ValueError('DRILL v2 requires a pinned, pre-match artifact')
            from native.drill2_values import read_corrections
            self.learned_values = read_corrections(
                path, config.drill_values_sha256, refit='drill_v2_refit' in self.paired_fixes,
                hand_units='drill_v2_hand_units' in self.paired_fixes)
        elif path is not None:
            from native.learned_values import read_model

            self.learned_values = read_model(path,config.drill_values_sha256)
        super().__init__(seed,config or RulebookConfig(),policies,plumbing,rosters=rosters)
        if 'pass_speed' in self.paired_fixes:
            self.team_catching = {p.id:p.a.catching for p in self.m.s.players.values()}
            self.team_spans = {p.id:p.a.reach for p in self.m.s.players.values()}
        if 'read_handoff' in self.paired_fixes:
            from .run_by import RunByLog
            from .run_calls import RunCalls
            from .read_ball import ReadBallSignals

            self.team_run_speeds = {p.id:p.a.maximum_speed for p in self.m.s.players.values()}
            self.team_run_drive = {p.id:(p.a.acceleration,p.a.braking) for p in self.m.s.players.values()}
            self.run_bys = {}
            self.read_meshes = {}
            self.run_by_log = RunByLog()
            self.run_calls = RunCalls(self.config.latency_ms)
            self.read_ball_signals = ReadBallSignals(self.config.latency_ms)
        self.setup={p.id:(abs(p.x-self.m.s.ends[p.team]),p.y) for p in self.m.s.players.values()}
        self.last_reset_period=1
        self.m.e.rb_port=self
        if 'play_calls' in self.paired_fixes:
            from .atlas import Atlas
            self.atlas = Atlas(seed, self.paired_fixes)
        if self.attr:
            self.m.e.rb_designated={team:{role:tuple(q.id for q in self.m.s.players.values() if q.team==team and q.role==role)
                                         for role in ('keeper','archer')} for team in ('A','B')}
        for team in ("A","B"):
            bench=next(p for p in self.m.s.players.values() if p.team==team and not p.active and p.role=='field')
            assert self.m.e.rb_substitute(None,bench.id,setup=True)
            if self.attr:
                reserve=next(p for p in self.m.s.players.values() if p.team==team and not p.active and p.role=='keeper')
                self.m.e.rb_reserves[team]=reserve.id
        self.platform_motor(0)
        if self.config.version == 'native-rb/3' and self.config.rb3_handoff_block_enabled:
            from .handoff_block import HandoffBlock
            self.rb317 = HandoffBlock(self)
        if self.config.version == 'native-rb/3' and self.config.rb3_carrier_moves_enabled:
            from .carrier_moves import CarrierMoves
            self.rb318 = CarrierMoves(self)
        if getattr(self.config, 'fatigue_rotation', False):
            from .fatigue_rotation import FatigueRotation
            if self.config.rotation_rhythm == 'PLANNED':
                from .planned_rotation import PlannedRotation

                self.rotation = PlannedRotation(self, rosters)
            else:
                self.rotation = FatigueRotation(self, rosters)

    @property
    def intermission_pending(self):return self.m.e.rb_pause is not None

    def advance_intermission(self):
        e=self.m.e
        rotation = getattr(self, 'rotation', None)
        if rotation:
            s = e.s
            now, live, active = s.now, s.live_ms, {p.id for p in s.players.values() if p.active}
        e.elapse(e.rb_pause['until']-self.m.s.now)
        if rotation:
            rotation.advance(now, live, active)
        if self.last_reset_period!=self.m.s.period:
            # PLACEHOLDER procedural reset: reuse legal initial scatter, no formation.
            for p in self.m.s.players.values():
                if p.role=='archer':continue
                depth,y=self.setup[p.id];p.x=self.m.s.ends[p.team]+self.m.s.attack_sign(p.team)*depth;p.y=y
                p.z=p.vx=p.vy=p.vz=0.;p.target=(p.x,p.y)
            self.move.clear();self.pending.clear();self.keeper_intents.clear()
            self.platform_motor(0);self.last_reset_period=self.m.s.period

    def step(self):
        actions = getattr(self, 'rb317', None)
        moves = getattr(self, 'rb318', None)
        if self.intermission_pending:
            if actions:
                actions.update_blocks()
            self.advance_intermission()
            return
        e=self.m.e;s=self.m.s
        rotation = getattr(self, 'rotation', None)
        if rotation:
            rotation.rotate()
            now, live, active = s.now, s.live_ms, {p.id for p in s.players.values() if p.active}
        if s.phase==self.types.Phase.DEAD:
            for team in ('A','B'):
                if e.rb_timeout(team):
                    # Yield a positive dead-time step; the driver then consumes
                    # the remaining official pause and resets only its watchdog.
                    e.elapse(1)
                    if rotation:
                        rotation.advance(now, live, active)
                    return
        if s.phase==self.types.Phase.OPENING:e.rb_hunt_release()
        self.m.rb_previous_positions={p.id:(p.x,p.y,p.z) for p in s.players.values()}
        if self.config.version=='native-rb/3':e.rb_hold_step(self) # RB-3.10 snap hold
        if moves:
            moves.update()
        if actions:
            actions.update_blocks()
        play = getattr(self,'active_play',None)
        event_start = len(e.log) if play is not None else None
        if play is not None and (play.jet or hasattr(play,'script')):
            event_start = play.observed_to if play.observed_to is not None else event_start
        super().step()
        if play is not None:
            if getattr(play,'card',None):
                from .manual import deliver
                deliver(play.card,self.m.s.now)
            play.update(e,e.log[event_start:])
            if play.jet or hasattr(play,'script'):
                play.observed_to = len(e.log)
        if actions:
            actions.update_blocks(steer=False)
        if moves:
            moves.update(execute=False)
        if rotation:
            rotation.advance(now, live, active)
            rotation.rotate()
        atlas = getattr(self,'atlas',None)
        if atlas and atlas.deferred:
            atlas.end_period(s)
        if atlas and atlas.pending:
            atlas.advance(e)
            if atlas.pending is None:
                self.active_play = None
        if self.config.version=='native-rb/3':e.rb_form_restart() # RB-3.9a scrimmage formation

    def fill_cover(self):
        self.m.e.rb_fill_slots()

    def assert_invariants(self):
        self.m.e.assert_invariants()
        assert all(sum(p.team==team for p in self.m.s.players.values())==22 for team in ('A','B'))
        assert 0<=self.m.s.tackle_count<getattr(self.config,'tackles_per_possession',2)

    def capture(self,now,observers=None):
        super().capture(now,observers)
        if self.prism_core:
            self.capture_core_metadata(now)
            return
        if not hasattr(self,'indicator_frames'):self.indicator_frames={}
        if self.individuation and not hasattr(self, 'visible_bodies'):
            self.visible_bodies = {}
        for pid,frames in self.frames.items():
            f=frames[-1]
            if f.captured_ms!=now:continue
            visible={t.entity for t in f.tracks}|{pid}
            self.indicator_frames[f.frame_id]=tuple((q.id,'red' if q.frozen(now) else 'amber' if now<=q.immune_until else 'off') for q in self.m.s.players.values() if q.id in visible)

            if self.individuation:
                self.visible_bodies[f.frame_id] = tuple(
                    (q.id, round(q.a.reach, 4), round(q.a.height, 4))
                    for q in self.m.s.players.values() if q.id in visible)
        keep={f.frame_id for frames in self.frames.values() for f in frames}
        self.indicator_frames={i:v for i,v in self.indicator_frames.items() if i in keep}
        if self.individuation:
            self.visible_bodies = {i:v for i,v in self.visible_bodies.items() if i in keep}

    def capture_core_metadata(self, now):
        """Read each public size and status once per sensing tick."""
        if not hasattr(self, 'indicator_frames'):
            self.indicator_frames = {}
            self.visible_bodies = {}
        metadata = {
            q.id: ('red' if q.frozen(now) else 'amber' if now <= q.immune_until else 'off',
                   round(q.a.reach, 4), round(q.a.height, 4))
            for q in self.m.s.players.values() if q.active
        }
        for pid, frames in self.frames.items():
            f = frames[-1]
            if f.captured_ms != now or ('active_reflex_observers' in self.config.rb333 and pid not in metadata):
                continue
            ids = sorted({t.entity for t in f.tracks if t.entity in metadata} | {pid})
            self.indicator_frames[f.frame_id] = tuple((who,metadata[who][0]) for who in ids)
            self.visible_bodies[f.frame_id] = tuple((who,*metadata[who][1:]) for who in ids)
        cutoff = now - 21*self.config.sense_ms
        for store in (self.indicator_frames, self.visible_bodies):
            if len(store) > 500:
                for frame_id in tuple(store):
                    if int(frame_id.split('/',2)[1]) < cutoff:
                        del store[frame_id]

    def view(self,pid,now,bench_role=None):
        v,b=super().view(pid,now,bench_role)
        if v is None:return v,b
        f=next((f for f in reversed(self.frames.get(pid,())) if f.captured_ms<=now-self.config.latency_ms),None)
        states=self.indicator_frames.get(f.frame_id,()) if f and hasattr(self,'indicator_frames') else ()
        extra={}
        if self.config.version=='native-rb/3':
            c=self.config;exits=getattr(self.m.e,'rb35',{}).get('own_exit',{})
            extra=dict(defender_baseline=(c.defender_baseline,c.defender_mark_distance_m,c.defender_ball_leash_m),
                       own_zone_exit_ms_ago=self.m.s.live_ms-exits[pid] if pid in exits else None,
                       rb3_handoff_block_enabled=c.rb3_handoff_block_enabled)
            if c.rb333:
                extra['ladder_data'] = (c.latency_ms+c.sense_ms+c.dt_ms,c.carry_points,c.release_bands,c.carry_release_radius_m)
                if 'pass_speed' in c.rb333:
                    teammates = tuple((a.id,self.team_catching[a.id]) for a in self.m.s.players.values() if a.team==v.team and a.active)
                    extra['ladder_data'] += (teammates,self.m.assume['ball_mass_kg'])
                    if {'pass_range_by_ability','reach_by_ability','throw_speed_search'}.intersection(c.rb333):
                        extra['ladder_data'] += (tuple((who,self.team_spans[who]) for who,_ in teammates),self.m.s.players[pid].native_throw_error_base_deg)
            if self.paired_fixes:
                extra['paired_fixes'] = self.paired_fixes
            extra['rb3_carrier_moves_enabled'] = c.rb3_carrier_moves_enabled
            extra['rb319'] = c.rb319_parts if c.rb319_ball_in_play_enabled else ''
            extra['ball_material'] = (c.rb321_ball_drag_k, c.rb321_ball_bounce_h, c.rb321_ball_restitution, c.rb321_ball_roll_decel) if c.rb321_ball_material_enabled else None
            hb_ = getattr(self, 'rb317', None); got_ = hb_.last_handoff.get(pid) if hb_ is not None else None
            extra['handed_by'] = (got_[0], self.m.s.now - got_[1]) if got_ and self.m.s.ball.carrier == pid else None
            if 'read_handoff' in self.paired_fixes and v.role != 'archer':
                extra['read_run'] = self.run_bys.get(pid)
                extra['read_mesh'] = self.read_meshes.get(pid)
                own = extra['read_run']
                if own is not None:
                    self.read_ball_signals.advance(self.m.e.log, now)
                    extra['read_ball_cue'] = self.read_ball_signals.cue(f)
                if f is not None:
                    extra['read_ball_frame_ms'] = f.captured_ms
                    extra['read_ball_due_ms'] = f.captured_ms + self.config.latency_ms
                extra['read_run_calls'], extra['read_mesh_answer'] = self.run_calls.heard(
                    v.team, pid, now, own.call_id if own else None)
                extra['read_team_speeds'] = tuple((t.entity, self.team_run_speeds[t.entity])
                                                  for t in b.tracks if t.team == v.team
                                                  and t.entity in self.team_run_speeds)
                if extra['read_run_calls']:
                    extra['read_team_drive'] = tuple(
                        (who, self.team_run_drive[who]) for who, _ in extra['read_team_speeds'])
                given = hb_.read_gives.get(pid) if hb_ is not None else None
                if given:
                    extra['read_handoff_given'] = given[0], now - given[1]
            r=self.m.s.restart;fm=r.rs.get('formation') if r is not None and hasattr(r,'rs') else None
            extra['formation']=(fm['snapper'],fm['receiver'],fm['receiver_xy'][0],fm['receiver_xy'][1],*fm['spots'].get(pid,(None,None))) if fm else None
            sb=self.m.s.ball
            extra['own_control_ms']=self.m.s.now-sb.control_time if sb.carrier==pid else None
            me_=self.m.s.players[pid];e_=self.m.e;res=getattr(e_,'residence',{});covered=self.m.s.own_zone(self.m.s.other(me_.team)) if e_.possession.pp==me_.team else None
            extra['mate_zone_ms']=tuple(sorted((q.id,self.m.s.live_ms-res[q.id]) for q in self.m.s.players.values()
                                               if covered is not None and q.active and q.team==me_.team and q.id!=pid and q.role=='field'
                                               and q.id in res and e_.zone(q.x,q.y)==covered)) if not self.individuation and covered is not None else ()
            hold=getattr(self.m.e,'rb310_hold',None);extra['snap_hold']=blanket_hold(self.m.e)
            if hold and hold.get('neutral_only'):
                snap = hold['restart']
                zone = snap.rs['formation']['zone']
                sign = self.m.s.attack_sign(snap.team)
                extra['neutral_line'] = (snap.x if v.team==snap.team else snap.x+sign*zone,
                                         -sign if v.team==snap.team else sign)
            play = getattr(self,'active_play',None)
            if ('read_handoff' in self.paired_fixes and play is not None and play.jet
                    and play.jet_stage != 'freelance' and play.attack == v.team
                    and not (play.offense=='READ' and pid==play.receiver and v.holds_ball)):
                extra['paired_fixes'] = tuple(flag for flag in self.paired_fixes if flag != 'read_handoff')
            script = getattr(play,'script',None)
            if (script and v.team==play.attack and v.signals.phase=='live' and
                    v.signals.passive_team==v.team and v.role in ('keeper','archer')):
                extra['play_directive']=('CENTRAL_RETURN' if v.role=='keeper' else 'SAVE_BUDGET',None,())
            if (v.role=='archer' and play and v.team!=play.attack and v.signals.phase=='live'
                    and getattr(play,'front',None) and play.front not in ('OPEN','10-1-0 Set')):
                extra['play_directive'] = ('ARCHER_FRONT',play.front,(play.flank,
                    tuple((n,p) for p,n in play.numbers.items()),tuple((m,p) for p,m in play.marks.items())))
            if play is not None and v.role=='field':
                if r is not None and play.restart_id == r.native_id and play.jet:
                    extra['play_directive'] = play.presnap(pid)
                    if pid == fm['snapper']:
                        extra['jet_wait'] = play.jet_stage == 'set'
                else:
                    job = play.directive(pid,sb.carrier)
                    if getattr(play,'card',None) and v.signals.phase=='live' and not extra['snap_hold']:
                        from .manual import assignment
                        job = assignment(play,pid,v,b,job,now,c.latency_ms,states)
                    if job and not extra['snap_hold'] and v.signals.phase=='live':
                        if job[0]=='ZONE' and 'zone_pursuit' in self.paired_fixes:
                            from ..play_options import zone_job
                            job = zone_job(play,pid,v,b,job)
                        elif job[0]=='MAN' and getattr(play,'front',None) not in ('OPEN','10-1-0 Set',None):
                            from .book22 import front_job
                            job = front_job(play,pid,v,b.tracks)
                    if script and v.team==play.attack:
                        job = script.job(play,v,b,now,self.decision_interval_ms(pid))
                        if job and job[0]=='ATTACK':
                            extra['paired_fixes']=tuple(self.paired_fixes)
                    exchange = (job is not None and job[0] in ('JET_EXCHANGE','READ_EXCHANGE','ATTACK')
                                and job[1] is not None and v.holds_ball)
                    if exchange:
                        # Own control establishes live play. The catch reaction
                        # can use its current sighting of the assigned runner.
                        latest = self.frames[pid][-1] if self.frames.get(pid) else None
                        runner = next((t for t in latest.tracks if t.entity==job[1]),None) if latest and latest.captured_ms==now else None
                        if runner is not None:
                            tracks = tuple(t for t in b.tracks if t.entity!=runner.entity)+(runner,)
                            v,b = dataclass_replace(v,tracks=tracks),dataclass_replace(b,tracks=tracks)
                        v = dataclass_replace(v,restart=None,signals=dataclass_replace(v.signals,phase='live'))
                    if not extra['snap_hold'] and v.signals.phase=='live':
                        extra['play_directive'] = job
                    if play.snap_in_flight and extra.get('play_directive') is not None:
                        extra['snap_flight_receiver'] = (play.receiver,play.attack,*play.receiver_spot)
            extra['own_release_ms'] = extra['pass_release_ms'] = self.own_release_ms(me_)
            if self.public_archery_budget:
                law = e_.rb
                horizon = max(0,self.m.s.game_ms)
                scene_end = getattr(self,'archer_scene_end_live_ms',None)
                if scene_end is not None:
                    horizon = min(horizon,max(0,scene_end-self.m.s.live_ms),self.m.s.possession_ms)
                elapsed, count = getattr(e_,'rb_possession_durations',{}).get(v.team,(blitz.PRIOR_POSSESSION_MS,1))
                v = dataclass_replace(v,archery_budget=blitz.PublicBudget(horizon,
                    tuple((team,*law.remaining(team)) for team in ('A','B')),elapsed/count))
            elif c.archer_budget:
                law = e_.rb
                horizon = self.m.s.game_ms
                if c.archer_budget == 'match':
                    horizon += max(0,c.periods-self.m.s.period) * c.period_seconds * 1000
                v = dataclass_replace(v,archer_budgets=(c.archer_budget,horizon,
                                       tuple((team,*law.remaining(team)) for team in ('A','B'))))
            if v.role == 'archer' and blitz.AGENTS in self.blitz_archery:
                ratings = dict(v.registry_ratings)
                inherited = ratings.get('disruption',.70)
                ratings.update(archery=inherited,suppression=inherited)
                v = dataclass_replace(v,registry_ratings=tuple(ratings.items()),
                    own_skills=tuple(('bow_accuracy' if key=='archery_accuracy' else key,value)
                                     for key,value in v.own_skills))
            if v.role == 'archer' and c.archer_cycle:
                if 'drill_v2' in self.paired_fixes:
                    extra['pending_strike_value'] = self.pending.get(pid, {}).get('drill_strike_value')
                from native.archer_cycle import cycle_ms
                v = dataclass_replace(v,archer_cycle_ms=cycle_ms(me_.a.strength,blitz.bow_accuracy(me_.a)),
                                      arrows_loaded=None if self.public_archery_budget else e_.rb.remaining(v.team)[0])
                extra['freezes_left'] = None if self.public_archery_budget else e_.rb.remaining(v.team)[1]
            if self.individuation:
                sizes = getattr(self, 'visible_bodies', {}).get(f.frame_id, ()) if f else ()
                kept = {t.entity for t in v.tracks} | {pid}
                extra['body_reach'] = tuple(sorted((who, reach) for who, reach, _ in sizes if who in kept))
                extra['body_height'] = tuple(sorted((who, height) for who, _, height in sizes if who in kept))
                states = tuple(row for row in states if row[0] in kept)
                if v.role == 'archer':
                    extra['freezes_left'] = None if self.public_archery_budget else self.m.e.rb.remaining(v.team)[1]
            else:
                extra['body_reach']=tuple(sorted((q.id,round(q.a.reach,4)) for q in self.m.s.players.values() if q.active))
                extra['body_height']=tuple(sorted((q.id,round(q.a.height,4)) for q in self.m.s.players.values() if q.active))
            if fm is None and hold:   # RB-3.11: the designated receiver stays public during the snap hold (until the catch)
                extra['formation']=(hold['snapper'],hold['receiver'],hold['receiver_xy'][0],hold['receiver_xy'][1],None,None)
        return RulebookView(**{f.name:getattr(v,f.name) for f in fields(C.AthleteView)},status_indicators=states,**extra),b

    def _submit_intent(self,intent):
        p=self.m.s.players.get(intent.athlete)
        if self.intermission_pending:return {'status':'rejected','reason':'official_pause'}
        if p and not self.m.e.rb_can_enter(p):return {'status':'rejected','reason':'ineligible'}
        recovery_move=bool(p and intent.kind in ('position','restart_position','pursue','search') and intent.aim and self.m.s.attack_sign(p.team)*(p.x-intent.aim[0])>0)
        if p and self.m.e.rb_recovery_blocked(p) and not recovery_move:
            return {'status':'rejected','reason':'freeze_recovery'}
        return super()._submit_intent(intent)

    def archer_motor(self):
        m,s=self.m,self.m.s
        for pid,pend in list(self.pending.items()):
            if pend['cmd'].intent.kind!='draw_release':continue
            if getattr(self.config,'archer_cycle',False) and (pend['period']!=s.period or s.phase!=self.types.Phase.LIVE or blanket_hold(m.e)):
                self.resolve(pid,'interrupted');continue
            if blitz.DRAW_LIMIT in self.blitz_archery and s.now-pend['cmd'].start_ms>=pend['max_hold_ms']:
                m.e.emit('archer_let_down','BLITZ-1',player=pid,reason='draw_limit')
                self.resolve(pid,'draw_limit');continue
            if s.now<pend['due']:continue
            p=s.players[pid]
            if pend['period']!=s.period or not p.eligible(s.now):self.resolve(pid,'interrupted');continue
            if 'release_intent' not in pend:continue
            i=pend['release_intent'];age=(s.now-i.decided_ms)/1000;vx,vy=i.aim_vel or (0,0)
            if blitz.LEAD in self.blitz_archery:
                from math import hypot
                age += hypot(i.aim[0]+vx*age-p.x,i.aim[1]+vy*age-p.y)/self.config.arrow_speed
            target=(i.aim[0]+vx*age,i.aim[1]+vy*age,1.6)
            ans=self.geom.ballistic((p.x,p.y,p.z+.72*p.a.height),target,self.config.arrow_speed,9.81)
            if ans is None:self.resolve(pid,'rejected_geometry');continue
            velocity = ans[0]
            if self.individuation:
                from native.individuation import yaw_velocity
                velocity = yaw_velocity(velocity, m.rng['arrow'].uniform(-1., 1.) * (1 - blitz.bow_accuracy(p.a)))
            ok=m.e.shoot_arrow(pid,i.target,velocity);self.resolve(pid,'arrow_released' if ok else 'rejected_by_engine')

    @staticmethod
    def view_from_json(payload):
        from copy import deepcopy
        data=deepcopy(payload);status=data['view'].pop('status_indicators',());officials=data['view'].pop('officials',CREW)
        from native.ladder import freeze_tuple
        baseline=data['view'].pop('defender_baseline',None);exit_ago=data['view'].pop('own_zone_exit_ms_ago',None);form=data['view'].pop('formation',None);ctl=data['view'].pop('own_control_ms',None);mz=data['view'].pop('mate_zone_ms',());sh=data['view'].pop('snap_hold',False);prm=data['view'].pop('pass_release_ms',250);br=data['view'].pop('body_reach',())
        own_release = data['view'].pop('own_release_ms', None);bh=data['view'].pop('body_height',())
        actions = data['view'].pop('rb3_handoff_block_enabled', False)
        moves = data['view'].pop('rb3_carrier_moves_enabled', False)
        r319 = data['view'].pop('rb319', '')
        hby = data['view'].pop('handed_by', None)
        read_given = data['view'].pop('read_handoff_given', None)
        read_speeds = tuple(tuple(row) for row in data['view'].pop('read_team_speeds', ()))
        read_drive = freeze_tuple(data['view'].pop('read_team_drive', ()))
        read_run = freeze_tuple(data['view'].pop('read_run', None))
        read_mesh = data['view'].pop('read_mesh', None)
        raw_calls = tuple(data['view'].pop('read_run_calls', ()))
        raw_answer = data['view'].pop('read_mesh_answer', None)
        ball_cue = freeze_tuple(data['view'].pop('read_ball_cue', None))
        ball_frame_ms = data['view'].pop('read_ball_frame_ms', None)
        ball_due_ms = data['view'].pop('read_ball_due_ms', None)
        if raw_calls or raw_answer:
            from .run_calls import RunSignal

            def signal(raw):
                return RunSignal(**(raw | {'exchange': freeze_tuple(raw['exchange'])}))

            raw_calls = tuple(signal(raw) for raw in raw_calls)
            raw_answer = signal(raw_answer) if raw_answer else None
        if read_mesh is not None:
            from native.read_handoff import MeshCommit

            read_mesh = MeshCommit(*read_mesh)
        if read_run is not None:
            from native.read_handoff import RunCommit, RunPlan

            read_run = RunCommit(read_run[0], read_run[1], RunPlan(*read_run[2]), *read_run[3:])
        bmat = data['view'].pop('ball_material', None)
        cue = data['view'].pop('release_cue',None)
        cue_ms = data['view'].pop('release_cue_ms',None)
        ladder = freeze_tuple(data['view'].pop('ladder_data',()))
        fixes = tuple(data['view'].pop('paired_fixes', ()))
        freezes_left = data['view'].pop('freezes_left', None)
        strike_value = data['view'].pop('pending_strike_value', None)
        jet_wait = data['view'].pop('jet_wait',False)
        neutral_line = data['view'].pop('neutral_line',None)
        snap_receiver = data['view'].pop('snap_flight_receiver',None)
        play = data['view'].pop('play_directive',None)
        if play is not None:
            play = (play[0],play[1],tuple(play[2]))
        v,b=C.view_from_json(data)
        return RulebookView(**{f.name:getattr(v,f.name) for f in fields(C.AthleteView)},play_directive=play,jet_wait=jet_wait,neutral_line=tuple(neutral_line) if neutral_line is not None else None,snap_flight_receiver=tuple(snap_receiver) if snap_receiver is not None else None,pending_strike_value=tuple(strike_value) if strike_value is not None else None,status_indicators=tuple(tuple(x) for x in status),freezes_left=freezes_left,officials=tuple(officials),
                            defender_baseline=tuple(baseline) if baseline is not None else None,own_zone_exit_ms_ago=exit_ago,formation=tuple(form) if form is not None else None,own_control_ms=ctl,snap_hold=sh,pass_release_ms=prm,own_release_ms=own_release,body_height=tuple(tuple(x) for x in bh),body_reach=tuple(tuple(x) for x in br),mate_zone_ms=tuple(tuple(x) for x in mz),rb3_handoff_block_enabled=actions,
                            rb3_carrier_moves_enabled=moves,paired_fixes=fixes,ladder_data=ladder,release_cue=cue,release_cue_ms=cue_ms,rb319=r319,handed_by=tuple(hby) if hby is not None else None,ball_material=tuple(bmat) if bmat is not None else None,
                            read_team_speeds=read_speeds,read_team_drive=read_drive,
                            read_handoff_given=tuple(read_given) if read_given is not None else None,
                            read_run=read_run,read_mesh=read_mesh,read_run_calls=raw_calls,
                            read_mesh_answer=raw_answer,read_ball_cue=ball_cue,
                            read_ball_frame_ms=ball_frame_ms,read_ball_due_ms=ball_due_ms),b
