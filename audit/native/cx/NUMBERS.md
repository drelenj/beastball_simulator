# Numerical cross-check

Companion to DETAILS. Exact source lines with constants, comparisons and parameter selections in the decision and resolution paths. Read identifiers in their enclosing source. Legacy alternatives appear alongside active branches, so check ACTIVE_PATH and configuration before interpreting them. Kernel paths refer exclusively to patched_core_FINAL5.

## Keeper

|File|Line|Expression|
|---|---|---|
|native/cognition.py|31|`BALL = 'BALL'`|
|native/cognition.py|32|`BALL_KINDS = ('pass', 'shoot', 'draw_release', 'restart_pass')`|
|native/cognition.py|33|`FAILED = ('interrupted', 'release_failed')`|
|native/cognition.py|813|`trust = PRISM.forecast_factor(registry_rating(view, 'anticipation'))`|
|native/cognition.py|817|`d=hypot(course.x-view.own_goal_x,course.y-50);depth=max(1.,min(4.,d*.25))`|
|native/cognition.py|818|`lateral = (course.y-50)*depth/max(d,.01)`|
|native/cognition.py|819|`position=(view.own_goal_x+view.attack_sign*depth,50+lateral*(1+owned_effect(view, 'goalkeeping', .5, agent='goalkeeping')))`|
|native/cognition.py|826|`ki=E.decide_keeper(kv,course,gravity=9.81,drag=.015,restitution=.7745966692)`|
|native/cognition_rb3.py|18|`CLEARANCE_M = 1.6`|
|native/cognition_rb3.py|19|`SIDESTEP_M = 2.2`|
|native/cognition_rb3.py|20|`MOVES = ('position', 'carry', 'pursue', 'press', 'mark', 'support', 'receive', 'search', 'keeper_set', 'restart_position')`|
|native/cognition_rb3.py|56|`MARK_STANDOFF = .7`|
|native/cognition_rb3.py|57|`LEASH_STANDOFF = .9`|
|native/cognition_rb3.py|58|`REENTRY_BLOCK_MS = 3000`|
|native/cognition_rb3.py|59|`LOCOMOTION = ('position', 'mark', 'support', 'scan', 'search', 'pursue')`|
|native/cognition_rb3.py|184|`CARRY_BASE, CARRY_FREE_W, CARRY_FREE_MAX_M, CARRY_PATH_STEP_M = 2.0, 0.6, 15., .5`|
|native/cognition_rb3.py|185|`CARRY_CLOSE_M, CARRY_CLOSE_PENALTY = 3.0, 4.0`|
|native/cognition_rb3.py|186|`CARRY_GOAL_NEAR_M, CARRY_GOAL_FREE_M, CARRY_GOAL_BONUS = 25., 5., 2.0`|
|native/cognition_rb3.py|187|`PASS_BASE, PASS_GAIN_W, GAIN_MIN_M, GAIN_MAX_M = 0.5, 0.35, -15., 25.`|
|native/cognition_rb3.py|188|`PASS_CLEAR_W, PASS_CLEAR_BASE, PASS_SPACE_W, PASS_SPACE_BASE, PASS_DIST_W = 0.4, 3.0, 0.25, 3.0, 0.03`|
|native/cognition_rb3.py|189|`PASS_MIN_M, PASS_MAX_M = 3., 30.`|
|native/cognition_rb3.py|190|`PRESSURE_T_S, CLOSING_MIN_MS = .8, 1.0`|
|native/cognition_rb3.py|191|`ACQ_RADIUS_M, ACQ_EXTRA_M, ACQ_DEFAULT_REACH_M = .45, .2, 1.26431`|
|native/cognition_rb3.py|192|`LANE_MARGIN_M, LANE_SAMPLES = .5, 10`|
|native/cognition_rb3.py|193|`PRESSURED_SPACE_M, PRESSURED_BONUS, BACKWARD_W = 6.0, 3.0, 0.4`|
|native/cognition_rb3.py|194|`COMMIT_MS, COMMIT_GAIN_M, COMMIT_CLEAR_M = 600, 10., 4.0`|
|native/cognition_rb3.py|195|`RECEIVER_CLOCK_LIMIT_S, RECEIVER_CLOCK_PENALTY = 2.0, 6.0`|
|native/cognition_rb3.py|196|`TYPICAL_ACCEL, TYPICAL_TOP, CARRY_CONTACT_BUFFER_M = 8.75, .88 * 31.2928, 1.0`|
|native/cognition_rb3.py|197|`ESCAPE_ANGLES_DEG, ESCAPE_LEN_M = (45., -45., 90., -90.), 15.`|
|native/cognition_rb3.py|464|`BOUNDARY_MARGIN_M, PURSUERS, PURSUIT_STEP_S, PASS_EXIT_MIN_S = 2.0, 2, .1, 1.0`|
|native/cognition_rb3.py|475|`HANDOFF_FASTER_MS = 2.0`|
|native/cognition_rb3.py|476|`HANDBACK_MS = 2000`|
|native/cognition_rb3.py|477|`BLOCKERS, BLOCK_NEAR_M, BLOCK_FAR_M, BLOCK_THREAT_S = 2, 8., 10., 1.5`|
|native/cognition_rb3.py|478|`MOVE_REACT_S, FACING_GOAL_COS = .5, .5`|
|native/cognition_rb3.py|583|`SHOT_DY_M = (-2.4, -1.8, -1.2, -.6, 0., .6, 1.2, 1.8, 2.4)`|
|native/cognition_rb3.py|584|`SHOT_Z_M = (.4, 1.2, 2.0)`|
|native/cognition_rb3.py|585|`SHOT_BALL_R_M, SHOT_EDGE_M, SHOT_MIN_MARGIN_M = .1075, .3, .3`|
|native/cognition_rb3.py|586|`KEEPER_CENTRE_FRAC = .62`|
|native/cognition_rb3.py|587|`KEEPER_HAND_FRAC = .9`|
|native/cognition_rb3.py|588|`SHOT_MARGIN_W, SHOT_MARGIN_CAP = 1.5, 2.0`|
|native/cognition_rb3.py|649|`CARRY_APPROACH_M = 30.`|
|native/cognition_rb3.py|650|`CARRY_CLEAR_M = 5.`|
|native/cognition_rb3.py|651|`KEEPER_LANE_M = 2.5`|
|native/cognition_rb3.py|652|`ZONE_LIMIT_MS = 5000`|
|native/cognition_rb3.py|653|`ZONE_MARGIN_MS = 500`|
|native/cognition_rb3.py|654|`CARRY_SPEED_FRAC = .8`|
|native/cognition_rb3.py|655|`GOAL_AIM_INSET_M = 1.`|
|native/cognition_rb3.py|696|`ZONE_LIMIT_MS_RULE = 5000`|
|native/cognition_rb3.py|697|`EXIT_MARGIN_S = 1.5`|
|native/cognition_rb3.py|698|`CLOSE_LEAVE_WINDOW_S = .3`|
|native/cognition_rb3.py|699|`CLOSE_LEAVE_TIE_S = .05`|
|native/cognition_rb3.py|700|`MARK_REASON_NEAR_M = 5.`|
|native/cognition_rb3.py|701|`EXIT_SPEED_FRAC = .88`|
|native/cognition_rb3.py|702|`SUPPORT_DIST_M = 8.`|
|native/cognition_rb3.py|703|`CARRIER_NEAR_BALL_M = 1.8`|
|native/cognition_rb3.py|704|`SHOT_MIN_TIME_MS = 500`|
|native/cognition_rb3.py|705|`ARC_INSET_M = 1.`|
|native/cognition_rb3.py|706|`MARK_TRACK_AGE_MS = 600`|
|native/cognition_rb3.py|1032|`course = tuple(path((belief.x, belief.y, belief.z, belief.vx, belief.vy, belief.vz), tuple(material), belief.radius, 3., .01, -2., 102.))`|
|native/cognition_rb3.py|1037|`usable = tuple(p for p in course if p[0] <= cross[0] + 1e-12)`|
|native/cognition_rb3.py|1039|`intercept_window_ms=(view.now_ms, view.now_ms + int(math.ceil(cross[0] * 1000))),`|
|native/cognition_rb3.py|1050|`FINISH_CLOSE_DEPTH_M = 10.`|
|native/cognition_rb3.py|1051|`FINISH_DY_M = (-2.8, -2.65, *SHOT_DY_M, 2.65, 2.8)`|
|native/cognition_rb3.py|1052|`FINISH_LONG_RESERVE_M = .34`|
|native/cognition_rb3.py|1053|`FINISH_CLOSE_RESERVE_M = .18`|
|native/prism_core.py|14|`VERSION = 'individuation/2'`|
|native/prism_core.py|15|`FOCUS_BASE_CAPACITY = 20`|
|native/prism_core.py|16|`FOCUS_BASE_RETENTION_MS = 2000`|
|native/prism_core.py|18|`ERROR_WIDTH = .75`|
|native/prism_core.py|19|`SHOT_VALUE_OFFSET = -1.40`|
|native/prism_core.py|20|`EVADE_PRESSURE_VALUE = 2.5`|
|native/prism_core.py|21|`GOAL_CARRY_VALUE = 1.0`|
|native/prism_core.py|22|`AREA_DISTANCE_WEIGHT = .045`|
|native/prism_core.py|23|`AREA_INSIDE_VALUE = .85`|
|native/prism_core.py|24|`BLOCK_DISTANCE_M = 3.`|
|native/prism_core.py|25|`BLOCK_VALUE = .8`|
|native/prism_core.py|26|`SUPPORT_BLOCK_VALUE = 1.3`|
|native/prism_core.py|27|`PASS_WAIT_COST = .22`|
|native/prism_core.py|28|`PASS_ARC_COST = .25`|
|native/prism_core.py|29|`PASS_BOUNCE_COST = .65`|
|native/prism_core.py|30|`PASS_LANE_GAIN = .12`|
|native/prism_core.py|31|`PASS_WAIT_VELOCITY_MPS = 1.6`|
|native/prism_core.py|32|`KEEPER_SET_VALUE, KEEPER_SAVE_VALUE = 1., 1.15`|
|native/prism_core.py|33|`KEEPER_SAVE_TIME_VALUE = .6`|
|native/prism_core.py|34|`KEEPER_SHIFT_COST = .3`|
|native/prism_core.py|35|`ARCHER_WAIT_VALUE = .65`|
|native/prism_core.py|36|`PURSUIT_INTERCEPT_COST = .12`|
|native/prism_core.py|37|`ANTICIPATION_RANGE = .25`|
|native/prism_core.py|38|`STRETCH_BELIEVED_RANGE_MARGIN = .45`|
|native/prism_core.py|39|`STRETCH_VALUE = 13.`|
|native/prism_core.py|40|`GRIP_VALUE = .3`|
|native/prism_core.py|41|`GRIP_SPEED_WEIGHT = .06`|
|native/prism_core.py|42|`LATE_REFLEX_CLOSE_M = 2.5`|
|native/prism_core.py|43|`LATE_REFLEX_MAX_AGE_S = .6`|
|native/prism_core.py|44|`DODGE_RANGE_M = 1.6`|
|native/prism_core.py|45|`WRAP_TACKLE_DISTANCE_M = 2.2`|
|native/prism_core.py|46|`WRAP_TACKLE_VALUE = .35`|
|native/prism_core.py|646|`center = (view.own_goal_x + view.attack_sign * 2., 50.)`|
|native/prism_core.py|647|`if getattr(view,'play_directive',None) and view.play_directive[0]=='CENTRAL_RETURN' and original.kind!='save':`|
|native/prism_core.py|649|`return menu.choose('keeper',[Option(cover,KEEPER_SET_VALUE,'goalkeeping','play:CENTRAL_RETURN'),`|
|native/prism_core.py|650|`Option(base,0.,'goalkeeping','position')]).intent`|
|native/prism_core.py|652|`window = (original.intercept_window_ms[1]-view.delivered_ms)/1000.`|
|native/prism_core.py|654|`options = [Option(base, KEEPER_SAVE_VALUE + KEEPER_SAVE_TIME_VALUE * min(window,.6), 'goalkeeping','save'),`|
|native/prism_core.py|655|`Option(replace(base, auxiliary=poised), KEEPER_SET_VALUE,'goalkeeping','set')]`|
|native/prism_core.py|658|`command=plan_keeper_motor(original,view.body,now_ms=view.delivered_ms,reach_factor=.9,`|
|native/prism_core.py|659|`pushoff_fraction=.4,extension_fraction=.3,launch_min_s=.1,dive_hand_fraction=.3,match_lean=True)`|
|native/prism_core.py|661|`options=options[:1]`|
|native/prism_core.py|662|`if len(original.course)>2:`|
|native/prism_core.py|663|`later=replace(original,course=original.course[1:])`|
|native/prism_core.py|664|`options.append(Option(replace(base,auxiliary=later),options[0].value,'goalkeeping','next_intercept'))`|
|native/prism_core.py|667|`gap = hypot(original.target[0]-view.x,original.target[1]-view.y)`|
|native/prism_core.py|668|`options = [Option(base, KEEPER_SET_VALUE, 'goalkeeping','position'),`|
|native/prism_core.py|669|`Option(replace(base, auxiliary=resting),KEEPER_SET_VALUE-KEEPER_SHIFT_COST*min(3.,gap),`|
|native/prism_core.py|672|`options = [Option(base,KEEPER_SET_VALUE,'goalkeeping','hold')]`|
|native/prism_core.py|679|`depth=max(1.,min(4.,abs(x-view.own_goal_x)*.25))`|
|native/prism_core.py|680|`if hypot(x-view.own_goal_x,y-50.)<=40.:`|
|native/prism_core.py|681|`target=(view.own_goal_x+view.attack_sign*depth,50.+(y-50.)*depth/max(1.,abs(x-view.own_goal_x)))`|
|native/prism_core.py|686|`return menu.choose('keeper',[Option(planted,KEEPER_SET_VALUE,'goalkeeping','plant')]).intent`|
|native/prism_core.py|687|`if hypot(view.x-target[0],view.y-target[1])<.5:`|
|native/prism_core.py|689|`options=[Option(replace(base,auxiliary=replace(original,target=target)),KEEPER_SET_VALUE,'goalkeeping','settle')]`|
|native/prism_core.py|697|`factor = 1. - ANTICIPATION_RANGE * (.70-rating)`|
|native/prism_registry.py|5|`ALIASES = {`|
|native/prism_registry.py|15|`LEGACY_SOURCES = {`|
|native/prism_registry.py|23|`MANEUVERS = ('juke', 'spin', 'hurdle', 'stiff_arm', 'truck')`|
|native/prism_registry.py|24|`NEW_RATINGS = ('defending', 'zone_coverage', 'disruption', 'passing',`|
|native/prism_registry.py|26|`AGENTS = ('playmaking', 'defending', 'zone_coverage', 'goalkeeping',`|
|native/prism_registry.py|28|`SUBAGENTS = {`|
|native/prism_registry.py|32|`AVERAGE = .70`|
|native/prism_registry.py|95|`RADAR_BASE_M, RADAR_RANGE_M = 6., 8.`|
|native/prism_registry.py|96|`CLARITY_BASE_SD_M, CLARITY_OFFSET, CLARITY_RANGE = .04, 1.4, .6`|
|native/prism_registry.py|97|`RECOGNITION_MAX_ERROR, IN_FLIGHT_Z_M, SHOT_READ_SPEED = .20, .45, 35.`|
|native/prism_registry.py|98|`FOCUS_MIN_TRACKS, FOCUS_EXTRA_TRACKS = 4, 8`|
|native/prism_registry.py|99|`FOCUS_MIN_MS, FOCUS_EXTRA_MS, FOCUS_DRIFT_MPS = 1400, 600, .5`|
|native/prism_registry.py|100|`INSTINCT_CORRECTION, FORECAST_UNCERTAINTY = .6, .25`|
|native/prism_registry.py|101|`REFLEX_BASE_S, REFLEX_RANGE_S = .55, .35`|
|native/prism_registry.py|102|`PASS_SPEED_RANGE, PASS_ARC_RANGE_M = .20, .8`|
|native/prism_registry.py|103|`DISRUPTION_HOLD_WEIGHT, DISRUPTION_CARRIER_WEIGHT = 2., 1.5`|
|native/prism_registry.py|104|`TAKEDOWN_LOAD_THRESHOLD, TAKEDOWN_LOAD_RANGE = .5, .8`|
|native/prism_registry.py|142|`"""Conservative velocity estimate as forecast uncertainty increases."""`|
|native/prism_registry.py|143|`return 1 - FORECAST_UNCERTAINTY * (1 - anticipation)`|
|native/prism_motion.py|5|`DODGE_GAIN = .5`|
|native/prism_motion.py|6|`GRIP_SWITCH_RETENTION = .75`|
|native/prism_motion.py|7|`STIFF_ARM_IMPULSE_RANGE = .5`|
|native/prism_motion.py|8|`TRUCK_DRIVE_RANGE = .5`|
|native/prism_motion.py|9|`STRETCH_REACH_RANGE = .18`|
|native/prism_motion.py|10|`LATE_RESPONSE_RANGE = .65`|
|native/prism_motion.py|11|`SPIN_SPEED_LOSS = .2`|
|native/prism_motion.py|12|`HURDLE_JUMP_FRACTION = .36`|
|native/prism_motion.py|40|`from .prism_registry import AVERAGE`|
|native/prism_motion.py|41|`return 1. + LATE_RESPONSE_RANGE * (AVERAGE - player.native_registry['reflex'])`|
|native/reaction_clock.py|4|`SET_TIME_S = .40`|
|native/reaction_clock.py|7|`def set_speed(player):`|
|native/reaction_clock.py|8|`return player.a.braking * SET_TIME_S`|
|native/reaction_clock.py|11|`def keeper_set_speed(player, match, config):`|
|native/reaction_clock.py|12|`if 'universal_set_speed' in getattr(config,'rb333',()):`|
|native/reaction_clock.py|13|`return set_speed(player)`|
|native/reaction_clock.py|14|`return match.assume['keeper_set_mps']`|
|native/port.py|783|`rb3 = self.config.version == 'native-rb/3'`|
|native/port.py|791|`marks = (s.ball.release_time, getattr(s.ball, 'course_time', -1))`|
|native/port.py|794|`if timing is None or timing[0] != flight:`|
|native/port.py|795|`previous = timing[1] if timing else -math.inf`|
|native/port.py|797|`if previous < t <= s.now and t >= 0), default=s.now)`|
|native/port.py|798|`reaction = (0. if self.individuation and not self.prism_core else`|
|native/port.py|799|`m.assume['keeper_reaction_s']*(1.3-.6*p.a.awareness))`|
|native/port.py|801|`reaction = m.assume['keeper_reaction_s']`|
|native/port.py|805|`from .reaction_clock import keeper_set_speed`|
|native/port.py|806|`if p.speed > keeper_set_speed(p,m,self.config):`|
|native/port.py|807|`reaction += m.assume['keeper_unset_s']`|
|native/port.py|808|`p.native_keeper_flight = (flight, started, started+1000*reaction)`|
|native/port.py|811|`if p.posture=='airborne' and s.now<launch['t_land']-.5:continue`|
|native/port.py|814|`if plan and s.now<plan['until']:`|
|native/port.py|823|`observed_ms < p.native_keeper_flight[1] or`|
|native/port.py|824|`s.now+1e-9 < p.native_keeper_flight[2] or`|
|native/port.py|825|`(self.individuation and not self.prism_core and self.reflex_catch_ready_at(p) > s.now)):`|
|native/port.py|830|`elapsed = max(0., (s.now-observed_ms)/1000)`|
|native/port.py|831|`course = tuple((t-elapsed, x, y, z) for t,x,y,z in i.auxiliary.course if t >= elapsed)`|
|native/port.py|834|`intent, body(p, getattr(self.config, 'fatigue_rotation', False)), now_ms=s.now, gravity=m.assume['gravity'],`|
|native/port.py|835|`pushoff_fraction=m.assume['keeper_pushoff_frac'] * (`|
|native/port.py|836|`.75 + .25 * p.native_registry['goalkeeping'] if self.individuation and not self.prism_core else 1.),`|
|native/port.py|837|`extension_fraction=m.assume['keeper_extension_frac'],`|
|native/port.py|838|`launch_min_s=m.assume['keeper_launch_min_s'],`|
|native/port.py|839|`dive_time_s=m.assume['keeper_dive_time_s'],`|
|native/port.py|840|`dive_hand_fraction=m.assume['keeper_dive_hand_frac'],`|
|native/port.py|843|`cmd=plan_keeper_motor(i.auxiliary,body(p),now_ms=s.now,gravity=9.81)`|
|native/port.py|850|`p.c4c_launch=dict(t0=s.now,t_land=cmd.land_ms,off=m.c4c_off(p,cmd.lean,*cmd.direction),lean=cmd.lean,dir=cmd.direction,dive=cmd.lean>=m.assume['keeper_dive_lean'])`|
|b1/emergence_intents.py|212|`inward = 50.-gx`|
|b1/emergence_intents.py|213|`for before, after in zip(path, path[1:]):`|
|b1/emergence_intents.py|216|`if ((x0-gx)*inward >= 0. and (x1-gx)*inward <= 0. and x1 != x0):`|
|b1/emergence_intents.py|221|`return ((t, y, z) if math.hypot(y-view.goal_y, z) <=`|
|b1/emergence_intents.py|253|`def plan_keeper_motor(intent, body, *, now_ms, gravity=9.81,`|
|b1/emergence_intents.py|254|`pushoff_fraction=.55, extension_fraction=.72,`|
|b1/emergence_intents.py|255|`launch_min_s=.12, dive_time_s=.32,`|
|b1/emergence_intents.py|256|`attempt_margin_m=.35, reach_factor=1.1,`|
|b1/emergence_intents.py|257|`dive_hand_fraction=.25, match_lean=False):`|
|b1/emergence_intents.py|263|`intent.target, now_ms+100)`|
|b1/emergence_intents.py|269|`for t, x, y, z in intent.course[1:]:`|
|b1/emergence_intents.py|272|`vertical = abs(z-(body.z+.62*body.height))`|
|b1/emergence_intents.py|273|`room = .5*body.acceleration*t*t`|
|b1/emergence_intents.py|274|`miss = math.hypot(max(0., horizontal-room), vertical)`|
|b1/emergence_intents.py|275|`if miss <= .95*reach:`|
|b1/emergence_intents.py|278|`(_clamp(x, -1., 101.), _clamp(y, -1., 101.)),`|
|b1/emergence_intents.py|279|`now_ms+int(math.ceil(t*1000)))`|
|b1/emergence_intents.py|280|`max_push = math.sqrt(max(0., 2.*body.acceleration*`|
|b1/emergence_intents.py|281|`pushoff_fraction*body.height))`|
|b1/emergence_intents.py|282|`max_vz = math.sqrt(max(0., 2.*gravity*body.jump_height))`|
|b1/emergence_intents.py|284|`for t, x, y, z in intent.course[1:]:`|
|b1/emergence_intents.py|285|`if t < launch_min_s:`|
|b1/emergence_intents.py|287|`lead = max(0., t-dive_time_s)`|
|b1/emergence_intents.py|292|`ux, uy = ((dx/distance, dy/distance) if distance > 1e-9`|
|b1/emergence_intents.py|293|`else (0., 0.))`|
|b1/emergence_intents.py|294|`run = .5*body.acceleration*lead*lead+body.acceleration*lead*tau`|
|b1/emergence_intents.py|295|`extension = extension_fraction*body.height`|
|b1/emergence_intents.py|299|`remaining = max(0., distance-run)`|
|b1/emergence_intents.py|300|`linear_push = remaining/(tau+extension/max(max_push, 1e-9))`|
|b1/emergence_intents.py|301|`push = linear_push if linear_push <= max_push else max(0., remaining-extension)/tau`|
|b1/emergence_intents.py|302|`lean = min(1., push/max(max_push, 1e-9))`|
|b1/emergence_intents.py|303|`hand_z = body.z+(.62-(.62-dive_hand_fraction)*lean)*body.height`|
|b1/emergence_intents.py|305|`remaining = max(0., distance-run-extension)`|
|b1/emergence_intents.py|306|`push = remaining/max(tau, 1e-9)`|
|b1/emergence_intents.py|307|`hand_z = body.z+dive_hand_fraction*body.height`|
|b1/emergence_intents.py|308|`need_vz = max(0., (z-hand_z+.5*gravity*tau*tau)/max(tau, 1e-9))`|
|b1/emergence_intents.py|309|`budget = ((push/max(max_push, 1e-9))**2+`|
|b1/emergence_intents.py|310|`(need_vz/max(max_vz, 1e-9))**2)`|
|b1/emergence_intents.py|311|`residual = max(0., math.sqrt(budget)-1.)*max(reach, .01)`|
|b1/emergence_intents.py|314|`if best is None or candidate < best:`|
|b1/emergence_intents.py|316|`if budget <= 1.:`|
|b1/emergence_intents.py|319|`if best is None or best[0] > attempt_margin_m:`|
|b1/emergence_intents.py|325|`budget = math.hypot(push/max(max_push, 1e-9), vz/max(max_vz, 1e-9))`|
|b1/emergence_intents.py|326|`if budget > 1.:`|
|b1/emergence_intents.py|328|`if lead > .005:`|
|b1/emergence_intents.py|331|`(_clamp(body.x+20.*ux, -1., 101.),`|
|b1/emergence_intents.py|332|`_clamp(body.y+20.*uy, -1., 101.)),`|
|b1/emergence_intents.py|333|`now_ms+int(math.ceil(lead*1000)))`|
|b1/emergence_intents.py|334|`lean = min(1., push/max(max_push, 1e-9))`|
|b1/emergence_intents.py|335|`land = now_ms+(1000.*2.*vz/gravity if vz > 0. else meet*1000.)`|
|core_src/match.py|409|`return p.a.reach*.9`|
|core_src/match.py|2561|`RATED_ATTRIBUTES = ('strength', 'agility', 'endurance', 'balance',`|

## Trajectory, aim and technique

|File|Line|Expression|
|---|---|---|
|native/cognition.py|31|`BALL = 'BALL'`|
|native/cognition.py|32|`BALL_KINDS = ('pass', 'shoot', 'draw_release', 'restart_pass')`|
|native/cognition.py|33|`FAILED = ('interrupted', 'release_failed')`|
|native/cognition.py|376|`view, ref, sig.restart_team not in (None, view.team)), 1.))`|
|native/cognition.py|378|`options.append(('retain', None, None, 0.))`|
|native/cognition.py|380|`near = min((hypot(o.x - view.x, o.y - view.y) for o in opps), default=30.)`|
|native/cognition.py|381|`dg = hypot(goal[0] - view.x, goal[1] - view.y)`|
|native/cognition.py|383|`if unlocked or dg <= view.policy.shot_range and banned != 'shoot':`|
|native/cognition.py|385|`side = -1. if keeper is not None and keeper.y > 50 else 1.`|
|native/cognition.py|386|`value = 5.5 - .2 * dg + (8. if near < 5.8 else 0.) + (`|
|native/cognition.py|387|`5. if 0 < sig.possession_ms < 5000 else 0.)`|
|native/cognition.py|388|`if view.cognition == 'native-rb/3':`|
|native/cognition.py|393|`round(value + (R3.SHOT_MARGIN_W + owned_effect(view, 'playmaking', .8, 'finishing', 'playmaking')) * min(plan['margin'], R3.SHOT_MARGIN_CAP), 6)))`|
|native/cognition.py|395|`options.append(('shoot', None, (goal[0], 50. + side * 1.), round(value, 6)))`|
|native/cognition.py|397|`ahead = [o for o in opps if sg * (o.x - view.x) > 0 and hypot(o.x - view.x, o.y - view.y) < 9]`|
|native/cognition.py|398|`drift = 0.`|
|native/cognition.py|401|`drift = 6. if o.y <= view.y else -6.`|
|native/cognition.py|402|`aim = (_clamp(view.x + sg * 10., 1, 99),`|
|native/cognition.py|403|`_clamp(view.y + drift + (.25 * (50 - view.y) if dg < 40 else 0.), 3, 97))`|
|native/cognition.py|404|`options.append(('carry', None, (round(aim[0], 3), round(aim[1], 3)),`|
|native/cognition.py|405|`round(.8 + .25 * min(near, 8.), 6)))`|
|native/cognition.py|407|`carry_opt = next((o for o in options if o[0] == 'carry'), None)`|
|native/cognition.py|408|`options = [o for o in options if o[0] != 'carry']`|
|native/cognition.py|409|`if view.cognition == 'native-rb/3':`|
|native/cognition.py|411|`carrier_vals = carrier_options(view, fresh, carry_opt[2] if carry_opt else None, sg, belief.max_track_age_ms)`|
|native/cognition.py|413|`carrier_vals = _m1_options(view, fresh, carrier, 'carrier', carry_target=carry_opt[2] if carry_opt else None)`|
|native/cognition.py|422|`if view.cognition == 'native-rb/3':`|
|native/cognition.py|423|`speed_for = None`|
|native/cognition.py|424|`if 'pass_speed' in getattr(view,'paired_fixes',()):`|
|native/cognition.py|426|`speed_for = lambda distance: pass_target(view,t,distance)`|
|native/cognition.py|431|`gain = getattr(rt,'anticipation_gain',PRISM.forecast_factor(registry_rating(view,'anticipation')))`|
|native/cognition.py|433|`view.max_throw_speed,speed_for=speed_for)[0]`|
|native/cognition.py|435|`a = rb3_lead(view.x, view.y, a, (rt.vx * (1 + owned_effect(view, 'playmaking', .5, 'anticipation', 'playmaking')),`|
|native/cognition.py|436|`rt.vy * (1 + owned_effect(view, 'playmaking', .5, 'anticipation', 'playmaking'))), view.max_throw_speed,speed_for=speed_for)[0]`|
|native/cognition.py|438|`tf = min(1.2, hypot(a[0] - view.x, a[1] - view.y) / 27.)`|
|native/cognition.py|439|`a = (_clamp(a[0] + rt.vx * tf, 2, 98), _clamp(a[1] + rt.vy * tf, 2, 98))`|
|native/cognition.py|441|`options.append((k, t, (round(a[0], 3), round(a[1], 3)),`|
|native/cognition.py|442|`round(v + (4. if view.role == 'keeper' and k == 'pass' else 0.), 6)))`|
|native/cognition.py|446|`options.append(('keeper_set', None, (gx + sg * 2., 50.), 1.))`|
|native/cognition.py|448|`d = hypot(bx - gx, by - 50.)`|
|native/cognition.py|449|`depth = _clamp(.15 * d, 1.5, 6.)`|
|native/cognition.py|450|`ux, uy = ((bx - gx) / d, (by - 50.) / d) if d > 1e-6 else (sg, 0.)`|
|native/cognition.py|451|`options.append(('keeper_set', None, (round(gx + ux * depth, 3), round(50. + uy * depth, 3)), 1.))`|
|native/cognition.py|831|`intent=replace(intent,speed=(min(80.,.5*view.max_throw_speed) if view.cognition=='native-rb/3' else min(27.,view.max_throw_speed)),height=1.6,`|
|native/cognition.py|833|`if view.cognition=='native-rb/3' and intent.kind=='shoot' and intent.aim:`|
|native/cognition.py|835|`fresh_ = tuple(t for t in belief.tracks if 0 <= view.delivered_ms - t.captured_ms <= belief.max_track_age_ms)`|
|native/cognition.py|837|`if plan_ is not None and plan_['aim'] == tuple(intent.aim):`|
|native/cognition.py|838|`intent = replace(intent, height=plan_['z'])`|
|native/cognition.py|839|`if view.cognition=='native-rb/3' and intent.kind=='pass' and intent.aim:`|
|native/cognition.py|841|`from .throw_speed import release_speed`|
|native/cognition.py|842|`intent=replace(intent,speed=release_speed(hypot(intent.aim[0]-view.x,intent.aim[1]-view.y),view.max_throw_speed))`|
|native/cognition.py|843|`if intent.kind=='pass' and intent.aim and not in_own_zone(view.team,view.x,view.y,view) and in_own_zone(view.team,*intent.aim,view):`|
|native/cognition.py|846|`mates=[t for t in belief.tracks if t.team==view.team and view.delivered_ms-t.captured_ms<2000]`|
|native/cognition.py|847|`if not mates:return choice('dribble',(max(1.,min(99.,view.x+view.attack_sign*5)),view.y))`|
|native/cognition_v3.py|1|`"""native-v0/3 (FAB-1) athlete decisions added on top of the v0/2 decision set.`|
|native/cognition_v3.py|4|`FAB-1b  contact decisions. A defender chooses to stay with the carrier (wrap)`|
|native/cognition_v3.py|8|`FAB-1c  restart decisions. Who claims a restart, where the taker throws and`|
|native/cognition_v3.py|10|`Every constant below is PRIMITIVE and unsearched: a functional default, not a`|
|native/cognition_v3.py|19|`TACKLE_COMMIT_M = 6.0`|
|native/cognition_v3.py|20|`TACKLE_LEAD_S = .5`|
|native/cognition_v3.py|21|`THREAT_HORIZON_S = .9`|
|native/cognition_v3.py|22|`DODGE_MIN_S = .3`|
|native/cognition_v3.py|23|`DODGE_STEP_M = 6.`|
|native/cognition_v3.py|24|`BRACE_LOAD = .7`|
|native/cognition_v3.py|25|`TRACK_FRESH_MS = 1000`|
|native/cognition_v3.py|26|`CLAIM_BACKOFF_MS_PER_M = 25`|
|native/cognition_v3.py|27|`CLAIM_WIDEN_MS = 600`|
|native/cognition_v3.py|28|`PASS_MIN_M, PASS_MAX_M = 4., 34.`|
|native/cognition_v3.py|29|`SUPPORT_NEAR_M, SUPPORT_FAR_M = 5., 20.`|
|native/cognition_v3.py|31|`TOSS_MIN_WAIT_MS, TOSS_WINDOW_MS, SNAP_WINDOW_MS = 1500, 5500, 10000`|
|native/cognition_v3.py|32|`TOSS_CLEARANCE_M = 3.`|
|native/cognition_v3.py|33|`RELEASE_MS = 250`|
|native/cognition_v3.py|37|`return lo if v < lo else hi if v > hi else v`|
|native/cognition_v3.py|43|`view.delivered_ms, speed=(min(80.,.5*view.max_throw_speed) if view.cognition=='native-rb/3' else min(27., view.max_throw_speed)), height=1.6,`|
|native/cognition_v3.py|44|`contact=contact, record_id=view.restart[0] if view.restart else None,`|
|native/cognition_v3.py|49|`'options': [list(o) for o in (options or [(kind, target, aim, 0.)])],`|
|native/cognition_v3.py|50|`'selection_rule': 'max(value, kind, target)', 'path': why, 'cognition': 'native-v0/3'}`|
|native/cognition_v3.py|54|`def _fresh(view, belief, age=2000):`|
|native/cognition_v3.py|55|`return tuple(t for t in belief.tracks if 0 <= view.delivered_ms - t.captured_ms <= age)`|
|native/cognition_v3.py|62|`if not carrier or carrier[1] == view.team or carrier[0] == 'me':`|
|native/cognition_v3.py|64|`c = next((t for t in _fresh(view, belief) if t.entity == carrier[0]), None)`|
|native/cognition_v3.py|68|`top = view.body.maximum_speed if view.body else 27.`|
|native/cognition_v3.py|69|`lead = min(TACKLE_LEAD_S, gap / max(1., top))`|
|native/cognition_v3.py|71|`meet = tuple(round(_clamp(coord,.6,99.4),3) for coord in C.project_track(c,view,lead))`|
|native/cognition_v3.py|73|`meet = (round(_clamp(c.x + c.vx * lead, .6, 99.4), 3), round(_clamp(c.y + c.vy * lead, .6, 99.4), 3))`|
|native/cognition_v3.py|75|`options = [('press', c.entity, intent.aim, 1., 'wrap'),`|
|native/cognition_v3.py|76|`('tackle', c.entity, meet, round(1. + (TACKLE_COMMIT_M + C.owned_effect(view, 'defending', 1., 'defender_duel', 'defending') - gap), 6), 'takedown')]`|
|native/cognition_v3.py|78|`options[1] = ('tackle', c.entity, meet, round(2. + TACKLE_COMMIT_M, 6), 'takedown')`|
|native/cognition_v3.py|80|`threshold = C.PRISM.TAKEDOWN_LOAD_THRESHOLD - C.owned_effect(`|
|native/cognition_v3.py|81|`view, 'takedown', C.PRISM.TAKEDOWN_LOAD_RANGE)`|
|native/cognition_v3.py|82|`options[1] = ('tackle', c.entity, meet, round(1. + view.own_balance_load - threshold, 6), 'takedown')`|
|native/cognition_v3.py|83|`kind, target, aim, value, contact = max(options, key=lambda o: (o[3], o[0]))`|
|native/cognition_v3.py|85|`believed_gap=round(gap, 3), cognition='native-v0/3')`|
|native/cognition_v3.py|92|`vx, vy = (view.body.vx, view.body.vy) if view.body else (0., 0.)`|
|native/cognition_v3.py|94|`for o in _fresh(view, belief, 700):`|
|native/cognition_v3.py|99|`closing = -((o.vx - vx) * dx + (o.vy - vy) * dy) / d if d > 0 else 0.`|
|native/cognition_v3.py|100|`gap = max(0., d - 1.2)`|
|native/cognition_v3.py|101|`eta = 0. if gap <= 0 else gap / closing if closing > .5 else 99.`|
|native/cognition_v3.py|102|`if eta <= THREAT_HORIZON_S:`|
|native/cognition_v3.py|103|`threats.append((round(eta, 3), o.entity, dx, dy))`|
|native/cognition_v3.py|105|`if view.own_held <= 0 and not threats:`|
|native/cognition_v3.py|108|`if view.own_held > 0:`|
|native/cognition_v3.py|110|`options.append(('carry', None, intent.aim, round(1. - view.own_balance_load + C.owned_effect(view, 'evasion', .5, 'carrier_duel'), 6), 'run_through'))`|
|native/cognition_v3.py|111|`options.append(('carry', None, (round(view.x, 3), round(view.y, 3)), round(1. - BRACE_LOAD, 6), 'brace'))`|
|native/cognition_v3.py|113|`eta, who, dx, dy = threats[0]`|
|native/cognition_v3.py|114|`imminent = [t for t in threats if t[0] < DODGE_MIN_S]`|
|native/cognition_v3.py|115|`options.append(('carry', None, intent.aim, 1., 'run_through'))`|
|native/cognition_v3.py|116|`if eta >= DODGE_MIN_S - C.owned_effect(view, 'evasion', .15, 'carrier_duel') and intent.aim:`|
|native/cognition_v3.py|117|`ax, ay = intent.aim[0] - view.x, intent.aim[1] - view.y`|
|native/cognition_v3.py|118|`n = hypot(ax, ay) or 1.`|
|native/cognition_v3.py|120|`side = 1. if (-uy) * dx + ux * dy < 0 else -1.`|
|native/cognition_v3.py|121|`aim = (round(_clamp(view.x + ux * DODGE_STEP_M - uy * side * DODGE_STEP_M, 1., 99.), 3),`|
|native/cognition_v3.py|122|`round(_clamp(view.y + uy * DODGE_STEP_M + ux * side * DODGE_STEP_M, 3., 97.), 3))`|
|native/cognition_v3.py|123|`options.append(('carry', None, aim, 2., 'dodge'))`|
|native/cognition_v3.py|124|`if len(imminent) >= 2:`|
|native/cognition_v3.py|125|`options.append(('carry', None, (round(view.x, 3), round(view.y, 3)), 1.5, 'brace'))`|
|native/cognition_v3.py|126|`kind, target, aim, value, contact = max(options, key=lambda o: (o[3], o[4]))`|
|native/cognition_v3.py|128|`believed_threats=[list(t[:2]) for t in threats], own_held=view.own_held,`|
|native/cognition_v3.py|129|`own_balance_load=round(view.own_balance_load, 4), cognition='native-v0/3')`|
|native/cognition_v3.py|136|`return (1., 0.) if x <= 0 else (-1., 0.) if x >= 100 else (0., 1.) if y <= 0 else (0., -1.) if y >= 100 else (0., 0.)`|
|native/cognition_v3.py|141|`fresh = _fresh(view, belief, TRACK_FRESH_MS)`|
|native/cognition_v3.py|147|`if not passes.allows(view,d,PASS_MIN_M,PASS_MAX_M):`|
|native/cognition_v3.py|149|`if 'reach_by_ability' not in getattr(view,'paired_fixes',()) and (not .6 <= c.x <= 99.4 or not .6 <= c.y <= 99.4):`|
|native/cognition_v3.py|154|`value = min(clearance, 6.) - .03 * d - .0005 * (now - c.captured_ms)`|
|native/cognition_v3.py|155|`value=passes.adjust(value,view,c.entity,d,min(80.,.5*view.max_throw_speed)) if passes.active(view) else value`|
|native/cognition_v3.py|156|`if 'throw_speed_search' in getattr(view,'paired_fixes',()):`|
|native/cognition_v3.py|160|`value-=abs(value)*(1-plan[2])`|
|native/cognition_v3.py|161|`out.append(('restart_pass', c.entity, (round(c.x, 3), round(c.y, 3)), round(value, 6)))`|
|native/cognition_v3.py|165|`def _distance_speed(view, intent, opponents=()):`|
|native/cognition_v3.py|166|`"""RB-3.19 A1: restart throws use the shared distance-based release speed (native/throw_speed.py)."""`|
|native/cognition_v3.py|167|`from .throw_speed import release_speed`|
|native/cognition_v3.py|169|`if 'throw_speed_search' in getattr(view,'paired_fixes',()) and intent.target:`|
|native/cognition_rb3.py|18|`CLEARANCE_M = 1.6`|
|native/cognition_rb3.py|19|`SIDESTEP_M = 2.2`|
|native/cognition_rb3.py|20|`MOVES = ('position', 'carry', 'pursue', 'press', 'mark', 'support', 'receive', 'search', 'keeper_set', 'restart_position')`|
|native/cognition_rb3.py|56|`MARK_STANDOFF = .7`|
|native/cognition_rb3.py|57|`LEASH_STANDOFF = .9`|
|native/cognition_rb3.py|58|`REENTRY_BLOCK_MS = 3000`|
|native/cognition_rb3.py|59|`LOCOMOTION = ('position', 'mark', 'support', 'scan', 'search', 'pursue')`|
|native/cognition_rb3.py|184|`CARRY_BASE, CARRY_FREE_W, CARRY_FREE_MAX_M, CARRY_PATH_STEP_M = 2.0, 0.6, 15., .5`|
|native/cognition_rb3.py|185|`CARRY_CLOSE_M, CARRY_CLOSE_PENALTY = 3.0, 4.0`|
|native/cognition_rb3.py|186|`CARRY_GOAL_NEAR_M, CARRY_GOAL_FREE_M, CARRY_GOAL_BONUS = 25., 5., 2.0`|
|native/cognition_rb3.py|187|`PASS_BASE, PASS_GAIN_W, GAIN_MIN_M, GAIN_MAX_M = 0.5, 0.35, -15., 25.`|
|native/cognition_rb3.py|188|`PASS_CLEAR_W, PASS_CLEAR_BASE, PASS_SPACE_W, PASS_SPACE_BASE, PASS_DIST_W = 0.4, 3.0, 0.25, 3.0, 0.03`|
|native/cognition_rb3.py|189|`PASS_MIN_M, PASS_MAX_M = 3., 30.`|
|native/cognition_rb3.py|190|`PRESSURE_T_S, CLOSING_MIN_MS = .8, 1.0`|
|native/cognition_rb3.py|191|`ACQ_RADIUS_M, ACQ_EXTRA_M, ACQ_DEFAULT_REACH_M = .45, .2, 1.26431`|
|native/cognition_rb3.py|192|`LANE_MARGIN_M, LANE_SAMPLES = .5, 10`|
|native/cognition_rb3.py|193|`PRESSURED_SPACE_M, PRESSURED_BONUS, BACKWARD_W = 6.0, 3.0, 0.4`|
|native/cognition_rb3.py|194|`COMMIT_MS, COMMIT_GAIN_M, COMMIT_CLEAR_M = 600, 10., 4.0`|
|native/cognition_rb3.py|195|`RECEIVER_CLOCK_LIMIT_S, RECEIVER_CLOCK_PENALTY = 2.0, 6.0`|
|native/cognition_rb3.py|196|`TYPICAL_ACCEL, TYPICAL_TOP, CARRY_CONTACT_BUFFER_M = 8.75, .88 * 31.2928, 1.0`|
|native/cognition_rb3.py|197|`ESCAPE_ANGLES_DEG, ESCAPE_LEN_M = (45., -45., 90., -90.), 15.`|
|native/cognition_rb3.py|464|`BOUNDARY_MARGIN_M, PURSUERS, PURSUIT_STEP_S, PASS_EXIT_MIN_S = 2.0, 2, .1, 1.0`|
|native/cognition_rb3.py|475|`HANDOFF_FASTER_MS = 2.0`|
|native/cognition_rb3.py|476|`HANDBACK_MS = 2000`|
|native/cognition_rb3.py|477|`BLOCKERS, BLOCK_NEAR_M, BLOCK_FAR_M, BLOCK_THREAT_S = 2, 8., 10., 1.5`|
|native/cognition_rb3.py|478|`MOVE_REACT_S, FACING_GOAL_COS = .5, .5`|
|native/cognition_rb3.py|583|`SHOT_DY_M = (-2.4, -1.8, -1.2, -.6, 0., .6, 1.2, 1.8, 2.4)`|
|native/cognition_rb3.py|584|`SHOT_Z_M = (.4, 1.2, 2.0)`|
|native/cognition_rb3.py|585|`SHOT_BALL_R_M, SHOT_EDGE_M, SHOT_MIN_MARGIN_M = .1075, .3, .3`|
|native/cognition_rb3.py|586|`KEEPER_CENTRE_FRAC = .62`|
|native/cognition_rb3.py|587|`KEEPER_HAND_FRAC = .9`|
|native/cognition_rb3.py|588|`SHOT_MARGIN_W, SHOT_MARGIN_CAP = 1.5, 2.0`|
|native/cognition_rb3.py|591|`def shot_speed(view):`|
|native/cognition_rb3.py|592|`if 'throw_speed_search' in getattr(view,'paired_fixes',()):`|
|native/cognition_rb3.py|593|`return view.max_throw_speed`|
|native/cognition_rb3.py|594|`return min(80., .5 * view.max_throw_speed)`|
|native/cognition_rb3.py|606|`"""S-1 and S-2: choose the aim point on the goal plane. Returns dict(aim=(x, y), z, margin) or None (shot not offered).`|
|native/cognition_rb3.py|609|`gx = view.own_goal_x + sg * 100.`|
|native/cognition_rb3.py|610|`if {'reach_by_ability','throw_speed_search'}.intersection(getattr(view,'paired_fixes',())):`|
|native/cognition_rb3.py|613|`speed = shot_speed(view)`|
|native/cognition_rb3.py|615|`t_flight = abs(gx - view.x) / speed`|
|native/cognition_rb3.py|619|`limit = view.goal_radius - SHOT_BALL_R_M - SHOT_EDGE_M`|
|native/cognition_rb3.py|626|`kz = KEEPER_CENTRE_FRAC * (dict(getattr(view, 'body_height', ()) or ()).get(keeper.entity) or (view.body.height if view.body is not None else 2.39))`|
|native/cognition_rb3.py|629|`for dy in SHOT_DY_M:`|
|native/cognition_rb3.py|630|`for z in SHOT_Z_M:`|
|native/cognition_rb3.py|631|`if hypot(dy, z) > limit + 1e-9:`|
|native/cognition_rb3.py|633|`margin = 99. if keeper is None else hypot(50. + dy - ky, z - kz) - klat`|
|native/cognition_rb3.py|634|`key = (round(margin, 6), -abs(dy), -z, dy)`|
|native/cognition_rb3.py|635|`if best is None or key > best[0]:`|
|native/cognition_rb3.py|637|`if best is None or best[3] < SHOT_MIN_MARGIN_M:`|
|native/cognition_rb3.py|640|`aim = (gx, round(50. + dy, 3))`|
|native/cognition_rb3.py|642|`c = type('Aim', (), dict(x=aim[0], y=aim[1]))()`|
|native/cognition_rb3.py|643|`if lane_margin(view, c, fields, speed, t_rel) < 0:`|
|native/cognition_rb3.py|649|`CARRY_APPROACH_M = 30.`|
|native/cognition_rb3.py|650|`CARRY_CLEAR_M = 5.`|
|native/cognition_rb3.py|651|`KEEPER_LANE_M = 2.5`|
|native/cognition_rb3.py|652|`ZONE_LIMIT_MS = 5000`|
|native/cognition_rb3.py|653|`ZONE_MARGIN_MS = 500`|
|native/cognition_rb3.py|654|`CARRY_SPEED_FRAC = .8`|
|native/cognition_rb3.py|655|`GOAL_AIM_INSET_M = 1.`|
|native/cognition_rb3.py|696|`ZONE_LIMIT_MS_RULE = 5000`|
|native/cognition_rb3.py|697|`EXIT_MARGIN_S = 1.5`|
|native/cognition_rb3.py|698|`CLOSE_LEAVE_WINDOW_S = .3`|
|native/cognition_rb3.py|699|`CLOSE_LEAVE_TIE_S = .05`|
|native/cognition_rb3.py|700|`MARK_REASON_NEAR_M = 5.`|
|native/cognition_rb3.py|701|`EXIT_SPEED_FRAC = .88`|
|native/cognition_rb3.py|702|`SUPPORT_DIST_M = 8.`|
|native/cognition_rb3.py|703|`CARRIER_NEAR_BALL_M = 1.8`|
|native/cognition_rb3.py|704|`SHOT_MIN_TIME_MS = 500`|
|native/cognition_rb3.py|705|`ARC_INSET_M = 1.`|
|native/cognition_rb3.py|706|`MARK_TRACK_AGE_MS = 600`|
|native/cognition_rb3.py|1050|`FINISH_CLOSE_DEPTH_M = 10.`|
|native/cognition_rb3.py|1051|`FINISH_DY_M = (-2.8, -2.65, *SHOT_DY_M, 2.65, 2.8)`|
|native/cognition_rb3.py|1052|`FINISH_LONG_RESERVE_M = .34`|
|native/cognition_rb3.py|1053|`FINISH_CLOSE_RESERVE_M = .18`|
|native/cognition_rb3.py|1058|`gx = intent.aim[0]`|
|native/cognition_rb3.py|1059|`speed = intent.speed`|
|native/cognition_rb3.py|1060|`if speed <= 0.:`|
|native/cognition_rb3.py|1066|`horizon = release_time_s(view) + abs(gx - view.x) / speed`|
|native/cognition_rb3.py|1072|`height = dict(getattr(view, 'body_height', ())).get(keeper.entity, 2.39)`|
|native/cognition_rb3.py|1073|`kz = KEEPER_CENTRE_FRAC * height`|
|native/cognition_rb3.py|1074|`reserve = FINISH_CLOSE_RESERVE_M if abs(view.x - gx) < FINISH_CLOSE_DEPTH_M else FINISH_LONG_RESERVE_M`|
|native/cognition_rb3.py|1075|`rim = view.goal_radius - SHOT_BALL_R_M - reserve * (1 - C.registry_rating(view, 'finishing'))`|
|native/cognition_rb3.py|1076|`candidates = sorted(((hypot(50 + dy - ky, z - kz), dy, z)`|
|native/cognition_rb3.py|1077|`for dy in FINISH_DY_M for z in SHOT_Z_M if hypot(dy, z) < rim),`|
|native/cognition_rb3.py|1080|`aim = type('Aim', (), {'x': gx, 'y': 50. + dy})()`|
|native/cognition_rb3.py|1081|`if not field or lane_margin(view, aim, field, speed) >= 0:`|
|native/cognition_rb3.py|1082|`return replace(intent, aim=(aim.x, aim.y), height=z)`|
|native/cognition_rb3.py|1088|`if intent.aim is None or intent.kind not in ('pass', 'shoot'):`|
|native/cognition_rb3.py|1093|`from .throw_speed import release_speed`|
|native/cognition_rb3.py|1094|`distance = hypot(intent.aim[0] - view.x, intent.aim[1] - view.y)`|
|native/cognition_rb3.py|1095|`speed, height = C.PRISM.pass_delivery(distance, view.max_throw_speed,`|
|native/cognition_rb3.py|1096|`release_speed(distance, view.max_throw_speed),`|
|native/cognition_rb3.py|1099|`lane = type('Aim', (), {'x': intent.aim[0], 'y': intent.aim[1]})()`|
|native/cognition_rb3.py|1100|`if opponents and lane_margin(view, lane, opponents, speed) < 0:`|
|native/cognition_rb3.py|1102|`return replace(intent, speed=speed, height=height)`|
|native/contact_layer.py|19|`CONTACT_HORIZON_S = .42`|
|native/contact_layer.py|20|`DODGE_MIN_ETA_S = .15`|
|native/contact_layer.py|21|`DODGE_LATERAL_M = 2.8`|
|native/contact_layer.py|22|`BRACE_LOAD_THRESH = .55`|
|native/contact_layer.py|23|`DEFAULT_MASS_KG = 226.0`|
|native/contact_layer.py|24|`DEFAULT_HEIGHT_M = 2.39`|
|native/contact_layer.py|27|`ENGAGE_RANGE_M = 4.2`|
|native/contact_layer.py|28|`HELP_NEAR_M = 4.5`|
|native/contact_layer.py|29|`SIDELINE_PIN_M = 6.0`|
|native/contact_layer.py|30|`HIT_STICK_MIN_CLOSING_MPS = 4.0`|
|native/contact_layer.py|33|`BLOCK_CONTEST_M = 2.6`|
|native/contact_layer.py|34|`SHED_OFFSET_M = 2.2`|
|native/contact_layer.py|37|`OFFBALL_CONTACT_M = 1.65`|
|native/contact_layer.py|38|`OFFBALL_CONTEST_M = 1.85`|
|native/contact_layer.py|39|`OFFBALL_BALL_CONTEST_M = 5.0`|
|native/contact_layer.py|40|`OFFBALL_OBSTRUCT_ALIGN = .35`|
|native/contact_layer.py|41|`OFFBALL_SEPARATE_M = 2.4`|
|native/attack_options.py|5|`from .play_options import DIRECTIVE_VALUE`|
|native/attack_options.py|6|`from .rulebook.attacks import CARDS, QUICK_WINDOW_MS, DURATION_MS`|
|native/attack_options.py|10|`dx,dy=spot[0]-view.x,spot[1]-view.y`|
|native/attack_options.py|13|`return all(rb.typical_time_to(o,*spot,rb.opp_reach(view,o),view)>eta for o in opponents)`|
|native/attack_options.py|24|`return i in marks and k in seen and marks[i][0]<=seen[k][0]`|
|native/attack_options.py|26|`return i in marks and marks[i][2]>0`|
|native/attack_options.py|28|`return i in marks and marks[i][2]<0`|
|native/attack_options.py|30|`return i in marks and marks[i][1]*marks[i][3]>0`|
|native/attack_options.py|32|`return i in marks and k in seen and abs(marks[i][1])<abs(seen[k][1])`|
|native/attack_options.py|37|`return hypot(x-seen[k][0],y-seen[k][1])<hypot(x-seen[j][0],y-seen[j][1])`|
|native/attack_options.py|45|`add(closes(6),'E')`|
|native/attack_options.py|46|`add(deep(6),'D')`|
|native/attack_options.py|48|`add(closes(7) or inside(7,'F'),'S',exit_)`|
|native/attack_options.py|50|`trade=follows(3,'F','A') and follows(8,'A','F')`|
|native/attack_options.py|51|`add(not trade and trail(3,'A'),'A')`|
|native/attack_options.py|52|`add(not trade and 3 in marks and not trail(3,'A'),'F')`|
|native/attack_options.py|53|`add(trade,0,counter)`|
|native/attack_options.py|55|`add(not kept and closes(8) and not out(8),'give')`|
|native/attack_options.py|56|`add(kept and closes(3),'A',counter)`|
|native/attack_options.py|57|`add(True,5)`|
|native/attack_options.py|59|`add(out(4),'B')`|
|native/attack_options.py|60|`add(inside(5,'C'),'C')`|
|native/attack_options.py|61|`add(True,5,counter)`|
|native/attack_options.py|63|`add(deep(5) and trail(6,'D') and seen.get('D',(0,))[0]>=11,'D')`|
|native/attack_options.py|64|`add(inside(6,'D'),'B',counter)`|
|native/attack_options.py|65|`add(inside(6,'D'),21,exit_)`|
|native/attack_options.py|67|`add(closes(6),'D')`|
|native/attack_options.py|68|`add(deep(6),'E')`|
|native/attack_options.py|69|`add(5 in marks and trail(5,'C'),'C')`|
|native/attack_options.py|71|`add(not kept and trail(4,'B') and closes(8),'give')`|
|native/attack_options.py|72|`add(closes(11),'H',counter)`|
|native/attack_options.py|73|`add(kept and 'J' in seen and seen['J'][2]<0,'J')`|
|native/attack_options.py|74|`add(not kept,5)`|
|native/attack_options.py|76|`add(follows(6,'C','D') and not follows(5,'D','C'),'D')`|
|native/attack_options.py|77|`add(inside(6,'D') and not follows(5,'D','C'),'C')`|
|native/attack_options.py|78|`add(True,5,counter)`|
|native/attack_options.py|80|`add(deep(10) and deep(11) and age>=step,'J')`|
|native/attack_options.py|81|`add(closes(11),'H',counter)`|
|native/attack_options.py|82|`add(True,15,exit_)`|
|native/attack_options.py|84|`add(inside(3,'A'),8)`|
|native/attack_options.py|85|`add(out(4),12)`|
|native/attack_options.py|87|`add(follows(8,'G','F') and seen.get('F',(0,0))[1]<=-18,'F')`|
|native/attack_options.py|88|`add(deep(8),'G')`|
|native/attack_options.py|89|`add(True,5,counter)`|
|native/attack_options.py|91|`add(out(3),5)`|
|native/attack_options.py|92|`add(closes(1),7)`|
|native/attack_options.py|94|`add(not kept and 8 in marks and marks[8][1]>0 and closes(9),'give')`|
|native/attack_options.py|95|`add(kept and closes(3),'E',counter)`|
|native/attack_options.py|96|`add(True,5)`|
|native/attack_options.py|98|`add(trail(6,'D') and any(deep(i) for i in (7,8,11)),'D')`|
|native/attack_options.py|99|`add(closes(6),'E')`|
|native/attack_options.py|100|`add(True,5,counter)`|
|native/attack_options.py|102|`add(inside(10,'H'),'H')`|
|native/attack_options.py|103|`add(10 in marks and not inside(10,'H') and age>=step,'B')`|
|native/attack_options.py|104|`add(age>=step,5,exit_)`|
|native/attack_options.py|106|`add(deep(6),'C')`|
|native/attack_options.py|107|`add(closes(6),'D')`|
|native/attack_options.py|110|`add(not kept and closes(9),'give')`|
|native/attack_options.py|111|`add(kept and not inside(11,'J'),'J')`|
|native/attack_options.py|112|`add(True,5,counter if kept else first)`|
|native/attack_options.py|114|`add(age>=step and follows(6,'C','D') and not follows(5,'D','C'),'D')`|
|native/attack_options.py|115|`add(step<=age<=QUICK_WINDOW_MS and follows(8,'E','F'),'F')`|
|native/attack_options.py|116|`add(age>=step,20,exit_)`|
|native/attack_options.py|118|`add(deep(8),'F')`|
|native/attack_options.py|119|`add(closes(8),14)`|
|native/attack_options.py|121|`add(inside(4,'B'),18)`|
|native/attack_options.py|122|`add(out(6),20)`|
|native/attack_options.py|123|`add(seen.get('G',(0,-1))[1]>=0,'G',counter)`|
|native/attack_options.py|125|`converge=follows(3,'A','R') and follows(9,'A','R')`|
|native/attack_options.py|126|`add(not kept and not converge and 2 in marks and marks[2][3]>0,'give')`|
|native/attack_options.py|127|`add(kept and closes(4),'C',counter)`|
|native/attack_options.py|128|`add(kept and not closes(4),'B')`|
|native/attack_options.py|129|`add(not kept,14)`|
|native/attack_options.py|131|`add(channel and inside(5,'C') and out(6),19)`|
|native/attack_options.py|132|`add(closes(6),'E')`|
|native/attack_options.py|135|`add(trail(4,'B'),'B')`|
|native/attack_options.py|142|`EXITS={'Orbit':'AS','Return':'HS','Divide':'G','Dagger':'B','Sweep':'E',`|
|native/attack_options.py|143|`'Seam':'G','Glance':5,'Wheel':5,'Leak':15,'Screen':14,'Power':'G',`|
|native/attack_options.py|144|`'Boot':'CS','Channel':'B','Relay':'A','Mirror':5,'Scissors':20}`|
|native/attack_options.py|154|`name,role,line,side,age,step,slots,numbers,kept=spec[:9]`|
|native/attack_options.py|155|`card=CARDS[name]`|
|native/attack_options.py|160|`return (sg*(t.x-line),side*(t.y-50),sg*t.vx,side*t.vy)`|
|native/attack_options.py|162|`seen[role]=(sg*(view.x-line),side*(view.y-50),0,0)`|
|native/attack_options.py|163|`marks={i:rel(by_id[p]) for i,p in enumerate(numbers,1) if p in by_id}`|
|native/attack_options.py|166|`return rb.keep_in(view,(line+sg*4,50+side*width))`|
|native/attack_options.py|167|`can_run=name!='Channel' or channel_open(view,gap(19),threats)`|
|native/attack_options.py|168|`scan_age = min(age,view.own_control_ms or 0) if name=='Mirror' else age`|
|native/attack_options.py|179|`risk=min(('A','G'),key=lambda r: hypot(seen[r][0]-seen[role][0],seen[r][1]-seen[role][1])`|
|native/attack_options.py|185|`delay+=step/1000`|
|native/attack_options.py|186|`pressured=ttc<delay`|
|native/attack_options.py|191|`late=age>=DURATION_MS or quick and age>QUICK_WINDOW_MS`|
|native/attack_options.py|192|`exit_job=EXITS.get(name,'S') if role=='R' else ('S' if role=='F' else 0)`|
|native/attack_options.py|193|`if name=='Power' and ('G' not in seen or seen['G'][1]<(seen['R'][1] if v2 else 0)):`|
|native/attack_options.py|194|`exit_job=0`|
|native/attack_options.py|200|`seen[role]=(*seen[role][:2],sg*view.body.vx,side*view.body.vy)`|
|native/attack_options.py|203|`if (options[:1]==[('first','live')] or not designer and role=='F' and not options and not (skips or pressured)):`|
|native/attack_options.py|210|`evidence.update(preferred=None,bonus=0.,state='live',landmarks={k:list(t[:2]) for k,t in seen.items()})`|
|native/attack_options.py|217|`if not designer and not options and not (skips or pressured or late) and age<QUICK_WINDOW_MS:`|
|native/attack_options.py|228|`pair=next((p for p in eligible_reads(view,tracks,gap(5)) if p.runner==runner),None)`|
|native/attack_options.py|231|`intent=proposed(base,'handoff',runner,pair.spot,technique='read_handoff',`|
|native/attack_options.py|232|`wait_ms=round(pair.exchange_s*1000))`|
|native/attack_options.py|235|`if boundary_risk(view,aim) or rb.free_run_m(view,threats,aim)<=0:`|
|native/attack_options.py|247|`if not passes.allows(view,d,rb.PASS_MIN_M,rb.PASS_MAX_M):`|
|native/attack_options.py|249|`speed=pass_target(view,mate.entity,d)`|
|native/attack_options.py|250|`aim=rb.keep_in(view,projected(mate,view,rb.release_time_s(view)+d/speed))`|
|native/attack_options.py|251|`if (arrival_clearance(view,aim,speed,1.6,threats)<0 or`|
|native/attack_options.py|256|`value=DIRECTIVE_VALUE`|
|native/attack_options.py|258|`value=passes.adjust(value,view,mate.entity,d,speed)`|
|native/attack_options.py|259|`opts.append(Option(intent,value,'playmaking','play:CARD:'+str(action)))`|
|native/attack_options.py|267|`pool.append(Option(proposed(base,'retain'),0.,'playmaking','protect'))`|
|native/attack_options.py|276|`if any(o.intent.kind=='carry' and o.intent.aim==aim and not o.intent.technique for o in pool):`|
|native/attack_options.py|278|`value=rb.carry_value(view,threats,aim)[0]`|
|native/attack_options.py|280|`from .turnovers import LOST_POSSESSION_VALUE`|
|native/attack_options.py|281|`value=LOST_POSSESSION_VALUE`|
|native/attack_options.py|284|`bonus=0.`|
|native/attack_options.py|286|`i=opts[0].intent`|
|native/attack_options.py|288|`and (i.kind!='carry' or o.intent.aim==i.aim and not o.intent.technique)),None)`|
|native/attack_options.py|290|`value=rb.carry_value(view,threats,i.aim)[0] if i.kind=='carry' else 0.`|
|native/attack_options.py|291|`match=replace(opts[0],value=value)`|
|native/attack_options.py|295|`bonus=0. if 'ep_currency' in view.paired_fixes else .75/(1+age/QUICK_WINDOW_MS)/(1+('first','counter','exit','scan').index(branch))`|
|native/attack_options.py|296|`preferred=replace(match,value=match.value+bonus,label=opts[0].label)`|
|native/attack_options.py|297|`pool.insert(0,preferred)`|
|native/attack_options.py|305|`state=('look' if selected.label=='play:CARD:scan' else 'protect' if kind=='retain'`|
|native/attack_options.py|312|`pair=next(p for p in eligible_reads(view,tracks,gap(5)) if p.runner==runner)`|
|native/attack_options.py|315|`evidence.update(landmarks={k:list(t[:2]) for k,t in seen.items()},state=state,`|
|native/attack_options.py|323|`opts.append(Option(proposed(base,'retain'),DIRECTIVE_VALUE,'playmaking','play:CARD:protect'))`|
|native/attack_options.py|326|`reward=(release_points(view,hypot(100-view.own_goal_x-view.x,view.y-50))`|
|native/attack_options.py|327|`if opt.intent.kind=='shoot' else view.ladder_data[1])`|
|native/attack_options.py|328|`if view.signals.tackle_count==2 and reward>=view.signals.score_opp-view.signals.score_own and opt.value>0:`|
|native/attack_options.py|330|`opt=replace(opt,value=max(opt.value,float(reward)+DIRECTIVE_VALUE))`|
|native/attack_options.py|334|`if opts[0].intent.kind!='retain':`|
|native/attack_options.py|335|`opts.append(Option(proposed(base,'retain'),0.,'playmaking','protect'))`|
|native/attack_options.py|337|`if selected.label!=opts[0].label:`|
|native/attack_options.py|341|`evidence['landmarks']={k:[seen[k][0],seen[k][1]] for k in seen}`|
|native/prism_core.py|14|`VERSION = 'individuation/2'`|
|native/prism_core.py|15|`FOCUS_BASE_CAPACITY = 20`|
|native/prism_core.py|16|`FOCUS_BASE_RETENTION_MS = 2000`|
|native/prism_core.py|18|`ERROR_WIDTH = .75`|
|native/prism_core.py|19|`SHOT_VALUE_OFFSET = -1.40`|
|native/prism_core.py|20|`EVADE_PRESSURE_VALUE = 2.5`|
|native/prism_core.py|21|`GOAL_CARRY_VALUE = 1.0`|
|native/prism_core.py|22|`AREA_DISTANCE_WEIGHT = .045`|
|native/prism_core.py|23|`AREA_INSIDE_VALUE = .85`|
|native/prism_core.py|24|`BLOCK_DISTANCE_M = 3.`|
|native/prism_core.py|25|`BLOCK_VALUE = .8`|
|native/prism_core.py|26|`SUPPORT_BLOCK_VALUE = 1.3`|
|native/prism_core.py|27|`PASS_WAIT_COST = .22`|
|native/prism_core.py|28|`PASS_ARC_COST = .25`|
|native/prism_core.py|29|`PASS_BOUNCE_COST = .65`|
|native/prism_core.py|30|`PASS_LANE_GAIN = .12`|
|native/prism_core.py|31|`PASS_WAIT_VELOCITY_MPS = 1.6`|
|native/prism_core.py|32|`KEEPER_SET_VALUE, KEEPER_SAVE_VALUE = 1., 1.15`|
|native/prism_core.py|33|`KEEPER_SAVE_TIME_VALUE = .6`|
|native/prism_core.py|34|`KEEPER_SHIFT_COST = .3`|
|native/prism_core.py|35|`ARCHER_WAIT_VALUE = .65`|
|native/prism_core.py|36|`PURSUIT_INTERCEPT_COST = .12`|
|native/prism_core.py|37|`ANTICIPATION_RANGE = .25`|
|native/prism_core.py|38|`STRETCH_BELIEVED_RANGE_MARGIN = .45`|
|native/prism_core.py|39|`STRETCH_VALUE = 13.`|
|native/prism_core.py|40|`GRIP_VALUE = .3`|
|native/prism_core.py|41|`GRIP_SPEED_WEIGHT = .06`|
|native/prism_core.py|42|`LATE_REFLEX_CLOSE_M = 2.5`|
|native/prism_core.py|43|`LATE_REFLEX_MAX_AGE_S = .6`|
|native/prism_core.py|44|`DODGE_RANGE_M = 1.6`|
|native/prism_core.py|45|`WRAP_TACKLE_DISTANCE_M = 2.2`|
|native/prism_core.py|46|`WRAP_TACKLE_VALUE = .35`|
|native/prism_core.py|178|`if base.technique == 'quick_led' and base.speed is not None:`|
|native/prism_core.py|181|`distance = hypot(base.aim[0] - view.x, base.aim[1] - view.y)`|
|native/prism_core.py|183|`nominal = pass_target(view,base.target,distance) if paired.enabled(view,"pass_speed") else release_speed(distance, view.max_throw_speed)`|
|native/prism_core.py|184|`choices = [Option(replace(base, speed=nominal), 1., 'passing', 'direct')]`|
|native/prism_core.py|192|`interval = round(view.core_decision_ms * (1. + .4 * (.7 - menu.ratings.get('reaction', .7))))`|
|native/prism_core.py|194|`nominal_margin = (paired.arrival_clearance(view,base.aim,nominal,base.height,threats)`|
|native/prism_core.py|195|`if use_arrival else RB.lane_margin(view,Aim(*base.aim),opponents,nominal,release))`|
|native/prism_core.py|196|`for label, wait, factor, height, cost in (`|
|native/prism_core.py|197|`('fast', 0, 1.20, 1.6, PASS_ARC_COST),`|
|native/prism_core.py|198|`('loft', 0, .88, 2.4, PASS_ARC_COST),`|
|native/prism_core.py|199|`('bounce', 0, 1.10, .1075, PASS_BOUNCE_COST),`|
|native/prism_core.py|200|`('wait', interval // 2, 1., 1.6, PASS_WAIT_COST)):`|
|native/prism_core.py|201|`if wait and hypot(receiver.vx, receiver.vy) < PASS_WAIT_VELOCITY_MPS:`|
|native/prism_core.py|205|`from .throw_speed import flight_time`|
|native/prism_core.py|206|`aim = projected(receiver,view,release+wait/1000+flight_time(distance,nominal))`|
|native/prism_core.py|208|`aim = tuple(min(98., max(2., a + vel * wait / 1000))`|
|native/prism_core.py|209|`for a, vel in zip(base.aim, (receiver.vx, receiver.vy)))`|
|native/prism_core.py|211|`aim = ((view.x + 2 * aim[0]) / 3, (view.y + 2 * aim[1]) / 3)`|
|native/prism_core.py|214|`speed = nominal if paired.enabled(view,"pass_speed") else min(view.max_throw_speed, nominal * factor)`|
|native/prism_core.py|215|`margin = (paired.arrival_clearance(view,aim,speed,height,threats,wait) if use_arrival`|
|native/prism_core.py|216|`else RB.lane_margin(view,Aim(*aim),opponents,speed,release+wait/1000))`|
|native/prism_core.py|217|`if margin < 0.:`|
|native/prism_core.py|219|`lane_gain = min(4., margin - nominal_margin)`|
|native/prism_core.py|220|`intent = replace(base, aim=aim, speed=speed, height=height, wait_ms=wait,`|
|native/prism_core.py|221|`technique='bounce' if label == 'bounce' else label)`|
|native/prism_core.py|222|`choices.append(Option(intent, 1. + PASS_LANE_GAIN * lane_gain - cost, 'passing', label))`|
|native/prism_registry.py|5|`ALIASES = {`|
|native/prism_registry.py|15|`LEGACY_SOURCES = {`|
|native/prism_registry.py|23|`MANEUVERS = ('juke', 'spin', 'hurdle', 'stiff_arm', 'truck')`|
|native/prism_registry.py|24|`NEW_RATINGS = ('defending', 'zone_coverage', 'disruption', 'passing',`|
|native/prism_registry.py|26|`AGENTS = ('playmaking', 'defending', 'zone_coverage', 'goalkeeping',`|
|native/prism_registry.py|28|`SUBAGENTS = {`|
|native/prism_registry.py|32|`AVERAGE = .70`|
|native/prism_registry.py|95|`RADAR_BASE_M, RADAR_RANGE_M = 6., 8.`|
|native/prism_registry.py|96|`CLARITY_BASE_SD_M, CLARITY_OFFSET, CLARITY_RANGE = .04, 1.4, .6`|
|native/prism_registry.py|97|`RECOGNITION_MAX_ERROR, IN_FLIGHT_Z_M, SHOT_READ_SPEED = .20, .45, 35.`|
|native/prism_registry.py|98|`FOCUS_MIN_TRACKS, FOCUS_EXTRA_TRACKS = 4, 8`|
|native/prism_registry.py|99|`FOCUS_MIN_MS, FOCUS_EXTRA_MS, FOCUS_DRIFT_MPS = 1400, 600, .5`|
|native/prism_registry.py|100|`INSTINCT_CORRECTION, FORECAST_UNCERTAINTY = .6, .25`|
|native/prism_registry.py|101|`REFLEX_BASE_S, REFLEX_RANGE_S = .55, .35`|
|native/prism_registry.py|102|`PASS_SPEED_RANGE, PASS_ARC_RANGE_M = .20, .8`|
|native/prism_registry.py|103|`DISRUPTION_HOLD_WEIGHT, DISRUPTION_CARRIER_WEIGHT = 2., 1.5`|
|native/prism_registry.py|104|`TAKEDOWN_LOAD_THRESHOLD, TAKEDOWN_LOAD_RANGE = .5, .8`|
|native/prism_registry.py|167|`def pass_delivery(distance, ceiling, nominal_speed, passing):`|
|native/prism_registry.py|168|`deviation = passing - AVERAGE`|
|native/prism_registry.py|169|`return min(ceiling, nominal_speed * (1 + PASS_SPEED_RANGE * deviation)), (`|
|native/prism_registry.py|170|`1.6 + PASS_ARC_RANGE_M * deviation * min(1., distance / 25.))`|
|native/play_options.py|13|`DIRECTIVE_VALUE = 3.5`|
|native/play_options.py|14|`MAN_STANDOFF_M = 2.`|
|native/play_options.py|15|`MAN_HELP_M = 5.`|
|native/play_options.py|16|`ZONE_MARK_M = 10.`|
|native/play_options.py|17|`ZONE_HELP_M = 12.5`|
|native/play_options.py|20|`LANE_THREAT_DEPTH_M = 14.0`|
|native/play_options.py|21|`LANE_THREAT_WIDTH_M = 8.0`|
|native/play_options.py|22|`LANE_READ_DEPTH_M = 12.0`|
|native/play_options.py|23|`LANE_READ_OFFSETS_M = (-8.0, -4.0, 0.0, 4.0, 8.0)`|
|native/play_options.py|24|`LANE_WIDTH_WEIGHT = .15`|
|native/play_options.py|25|`LANE_CALLED_BONUS = .35`|
|native/play_options.py|26|`LANE_CORRIDOR_CAP_M = 4.0`|
|native/play_options.py|29|`QUICK_WINDOW_MS = 1500`|
|native/play_options.py|30|`QUICK_MIN_OPEN_M = 2.6`|
|native/play_options.py|31|`QUICK_MAX_DIST_M = 22.0`|
|native/play_options.py|32|`QUICK_MIN_CLEAR_M = 1.35`|
|native/play_options.py|33|`QUICK_TIMING_BONUS = .65`|
|native/play_options.py|52|`from .rulebook.plays import JET_TOSS_AIM_S`|
|native/play_options.py|56|`if not directive or directive[0] != 'JET_EXCHANGE' or view.body is None:`|
|native/play_options.py|58|`runner = next((t for t in tracks if t.entity==directive[1] and t.team==view.team),None)`|
|native/play_options.py|61|`delay = handoff_delay_ms(dict(view.own_skills).get('ball_handling',.7))/1000.`|
|native/play_options.py|64|`runner_height = dict(view.body_height).get(runner.entity,view.body.height)`|
|native/play_options.py|65|`hand_height = view.body.z+.62*view.body.height`|
|native/play_options.py|67|`gap = dist((*release_xy,hand_height),(*contact,.62*runner_height))`|
|native/play_options.py|68|`if view.rb3_handoff_block_enabled and gap <= reach+.1075:`|
|native/play_options.py|69|`intent = proposed(base,'handoff',runner.entity,technique='jet_handoff')`|
|native/play_options.py|71|`if hypot(runner.vx,runner.vy)<1.:`|
|native/play_options.py|73|`chest = .60*runner_height`|
|native/play_options.py|74|`aim = projected(runner,view,delay+JET_TOSS_AIM_S)`|
|native/play_options.py|75|`distance = dist((*release_xy,hand_height),(*aim,chest))`|
|native/play_options.py|76|`speed = distance/JET_TOSS_AIM_S*1.04+.2`|
|native/play_options.py|77|`if distance<.05 or speed>view.max_throw_speed:`|
|native/play_options.py|79|`intent = proposed(base,'pass',runner.entity,aim,speed=speed,height=chest,technique='jet_toss')`|
|native/play_options.py|80|`return Option(intent,DIRECTIVE_VALUE,'playmaking','play:JET_EXCHANGE')`|
|native/play_options.py|151|`"""RB-3.44 quick-game pass option to the most open short route within 1.5 s of snap."""`|
|native/play_options.py|157|`if not directive or directive[0] not in ('QUICK_READ','LEVELS','COUNTER'):`|
|native/play_options.py|160|`if held_ms is not None and held_ms > QUICK_WINDOW_MS:`|
|native/play_options.py|162|`if directive[0]=='LEVELS':`|
|native/play_options.py|163|`line,side,b,c,f = directive[2]`|
|native/play_options.py|165|`elif directive[0]=='COUNTER':`|
|native/play_options.py|166|`order = (directive[2][-1],) if counter_direction(view,tracks)=='strong' else ()`|
|native/play_options.py|168|`order = directive[2]`|
|native/play_options.py|187|`from .throw_speed import release_speed`|
|native/play_options.py|193|`sep = min((hypot(o.x - mate.x, o.y - mate.y) for o in threats), default=10.0)`|
|native/play_options.py|194|`if not paired.enabled(view,'reach_by_ability') and (sep < QUICK_MIN_OPEN_M):`|
|native/play_options.py|198|`if not passes.allows(view,dist,RB.PASS_MIN_M,RB.PASS_MAX_M,quick=True) or dist>QUICK_MAX_DIST_M and not paired.enabled(view,'reach_by_ability'):`|
|native/play_options.py|201|`speed = (pass_target(view, mate.entity, dist) if paired.enabled(view, 'pass_speed')`|
|native/play_options.py|202|`else release_speed(dist, view.max_throw_speed if paired.enabled(view, 'arrival_lane') else 120.))`|
|native/play_options.py|204|`speed = speed if paired.enabled(view,'throw_speed_search') else min(speed, 48.0)`|
|native/play_options.py|205|`lead_s = release_s + dist / max(18.0, speed)`|
|native/play_options.py|210|`aim_x = round(max(6.0, min(94.0, px)), 3)`|
|native/play_options.py|211|`aim_y = round(max(8.0, min(92.0, py)), 3)`|
|native/play_options.py|213|`if not paired.enabled(view,'reach_by_ability') and (min(aim_x, 100. - aim_x, aim_y, 100. - aim_y) < 7.5):`|
|native/play_options.py|216|`aim_sep = min((hypot(o.x + o.vx * lead_s - aim_x, o.y + o.vy * lead_s - aim_y) for o in threats), default=10.0)`|
|native/play_options.py|217|`if not paired.enabled(view,'reach_by_ability') and (aim_sep < QUICK_MIN_OPEN_M):`|
|native/play_options.py|219|`margin = (paired.arrival_clearance(view, led_aim, speed, 1.5, threats)`|
|native/play_options.py|220|`if paired.enabled(view, 'arrival_lane') else RB.lane_margin(view, Aim(*led_aim), threats, speed, release_s))`|
|native/play_options.py|221|`lane_m = RB.lane_margin(view, Aim(*led_aim), threats, speed, release_s)`|
|native/play_options.py|222|`if not paired.enabled(view,'reach_by_ability') and (margin < QUICK_MIN_CLEAR_M or lane_m < 1.1):`|
|native/play_options.py|224|`gain = max(RB.GAIN_MIN_M, min(RB.GAIN_MAX_M, sign * (aim_x - view.x)))`|
|native/play_options.py|225|`val = RB.PASS_BASE + RB.PASS_GAIN_W * gain + RB.PASS_CLEAR_W * (min(margin, 10.) - RB.PASS_CLEAR_BASE)`|
|native/play_options.py|226|`score = val + QUICK_TIMING_BONUS + .10 * min(3.0, aim_sep - QUICK_MIN_OPEN_M)`|
|native/play_options.py|228|`score-=RB.PASS_DIST_W*max(0.,dist-QUICK_MAX_DIST_M)`|
|native/play_options.py|229|`score-=max(0.,QUICK_MIN_CLEAR_M-margin,1.1-lane_m)`|
|native/play_options.py|231|`if not passes.reachable(view,hypot(aim_x-view.x,aim_y-view.y),speed):`|
|native/play_options.py|233|`score=passes.adjust(score,view,mate.entity,dist,speed)`|
|native/play_options.py|236|`launch = proposed(base,'pass',mate.entity,led_aim,technique='quick_led')`|
|native/play_options.py|237|`priced = price(view,tracks,[Option(launch,0.,'playmaking',f'play:QUICK:{mate.entity}')],{})`|
|native/play_options.py|238|`if priced[0].intent.kind != 'pass':`|
|native/play_options.py|240|`score=priced[0].value`|
|native/play_options.py|241|`key = (round(score, 6), round(sep, 6), mate.entity)`|
|native/play_options.py|242|`if directive[0]=='LEVELS':`|
|native/play_options.py|244|`if best_key is None or key > best_key:`|
|native/play_options.py|246|`best = Option(proposed(base, 'pass', mate.entity, led_aim, speed=round(speed, 3), height=1.5, technique='quick_led'),`|
|native/play_options.py|247|`round(score, 6), 'playmaking', f'play:QUICK:{mate.entity}')`|
|native/ladder.py|6|`SWITCHES = frozenset(('frame_freshness','arrival_lane','movement_clock','mouth_boundary','braking',`|
|native/ladder.py|30|`fraction=max(0.,min(1.,(skill-.4)/.6))`|
|native/ladder.py|31|`span = 2.5*.5*mass*134.1**2-400`|
|native/ladder.py|34|`return (400 + span*.5**3.6*(fraction/.5)**1.5)*max(0.,1-miss*miss)`|
|native/ladder.py|35|`return (400+span*fraction**3.6)*max(0.,1-miss*miss)`|
|native/ladder.py|39|`teammates,mass=view.ladder_data[4:6]`|
|native/ladder.py|40|`skill=dict(teammates).get(receiver,.7)`|
|native/ladder.py|42|`safe=sqrt(2*catch_capacity(skill,.4,mass,flags)*(1/9)**(1/catch_exponent(flags))/mass)`|
|native/ladder.py|43|`if 'throw_speed_search' in flags:`|
|native/ladder.py|44|`return min(safe,view.max_throw_speed)`|
|native/ladder.py|45|`return min(safe,80.,.5*view.max_throw_speed,max(35.,2*31.2928,distance/.25))`|
|native/throw_search.py|3|`The motor uses the low root bracketed by -1.2 and pi/4. Cache a sufficient`|
|native/throw_search.py|5|`the fringe and short steep trajectories. Risk ranking uses horizontal ETA.`|
|native/throw_search.py|14|`@lru_cache(1024)`|
|native/throw_search.py|15|`def bracket(integer_speed,material):`|
|native/throw_search.py|16|`v=integer_speed/sqrt(2.)`|
|native/throw_search.py|20|`far=0.`|
|native/throw_search.py|21|`for _,x,_,z in bm.path((0.,0.,1.6,v,0.,v),material,.1075,20.,.05,hi=150.):`|
|native/throw_search.py|22|`if z>=2.6:`|
|native/throw_search.py|29|`def feasible(view,d,speed,height=1.6):`|
|native/throw_search.py|30|`if d<.05 or speed<=0 or speed>view.max_throw_speed:`|
|native/throw_search.py|32|`start=.62*view.body.height if view.body else 1.6`|
|native/throw_search.py|37|`if 3<=d<=bracket(int(speed),material) and -2<=height-start<=1:`|
|native/throw_search.py|39|`return bm.launch_for((0,0,start),(d,0,height),speed,material) is not None`|
|native/throw_search.py|42|`def miss_width(v,d,speed):`|
|native/throw_search.py|44|`error=v.ladder_data[7] if len(v.ladder_data)>7 else throw_error_base_deg(dict(v.own_skills).get('throw_accuracy',.7))`|
|native/throw_search.py|45|`return d*tan(radians(sqrt(3.)*error*speed/67.))`|
|native/throw_search.py|49|`return 1-width/(2*radius) if width<=radius else radius/(2*width)`|
|native/throw_search.py|52|`def pass_speeds(v,target,d):`|
|native/throw_search.py|54|`if not enabled(v,'throw_speed_search'):`|
|native/throw_search.py|56|`return (old,) if feasible(v,d,old) else (v.max_throw_speed,)`|
|native/throw_search.py|57|`teammates,mass=v.ladder_data[4:6]`|
|native/throw_search.py|58|`cap=catch_capacity(dict(teammates).get(target,.7),.4,mass,v.paired_fixes)`|
|native/throw_search.py|59|`safe=sqrt(2*cap*(1/9)**(1/catch_exponent(v.paired_fixes))/mass)`|
|native/throw_search.py|60|`top=v.max_throw_speed`|
|native/throw_search.py|61|`return tuple(sorted({min(top,max(10.,d/.4)),min(top,safe),top}))`|
|native/throw_search.py|66|`d=hypot(aim[0]-x,aim[1]-y)`|
|native/throw_search.py|67|`teammates,mass=v.ladder_data[4:6]`|
|native/throw_search.py|68|`cap=catch_capacity(dict(teammates).get(target,.7),.4,mass,v.paired_fixes)`|
|native/throw_search.py|69|`reach=dict(v.ladder_data[6] if len(v.ladder_data)>6 else v.body_reach).get(target,v.body.reach if v.body else 1.)`|
|native/throw_search.py|72|`for speed in pass_speeds(v,target,d):`|
|native/throw_search.py|73|`if not feasible(v,d,speed):`|
|native/throw_search.py|74|`tries.append((speed,'nonconvergent'))`|
|native/throw_search.py|76|`margin=arrival_clearance(v,aim,speed,1.6,opponents)`|
|native/throw_search.py|77|`quality=coverage(reach,miss_width(v,d,speed))`|
|native/throw_search.py|78|`secure=1/(1+(.5*mass*speed**2/cap)**catch_exponent(v.paired_fixes))`|
|native/throw_search.py|80|`prob=secure*quality/(1+max(0.,-margin)/reach)`|
|native/throw_search.py|81|`value=prob/(1+d/speed)`|
|native/throw_search.py|82|`tries.append((speed,round(value,6),round(margin,5),round(prob,6)))`|
|native/throw_search.py|83|`if best is None or value>best[0]:`|
|native/throw_search.py|84|`best=(value,speed,prob,margin)`|
|native/throw_search.py|92|`gx=100-view.own_goal_x`|
|native/throw_search.py|95|`speeds=(view.max_throw_speed*.5,view.max_throw_speed) if enabled(view,'throw_speed_search') else (rb.shot_speed(view),)`|
|native/throw_search.py|97|`limit=view.goal_radius-rb.SHOT_BALL_R_M`|
|native/throw_search.py|98|`for speed in speeds:`|
|native/throw_search.py|99|`if speed<=0:`|
|native/throw_search.py|101|`time=rb.release_time_s(view)+abs(gx-view.x)/speed`|
|native/throw_search.py|103|`ky=projected(keeper,view,time)[1]`|
|native/throw_search.py|104|`kz=rb.KEEPER_CENTRE_FRAC*dict(view.body_height).get(keeper.entity,view.body.height)`|
|native/throw_search.py|106|`for dy in rb.FINISH_DY_M:`|
|native/throw_search.py|107|`aim=(gx,50.+dy)`|
|native/throw_search.py|108|`d=hypot(gx-view.x,aim[1]-view.y)`|
|native/throw_search.py|109|`lane=rb.lane_margin(view,Aim(*aim),field,speed) if field else 10.`|
|native/throw_search.py|110|`error=miss_width(view,d,speed)`|
|native/throw_search.py|111|`for z in rb.SHOT_Z_M:`|
|native/throw_search.py|113|`if radius<=0 or not feasible(view,d,speed,z):`|
|native/throw_search.py|115|`km=hypot(aim[1]-ky,z-kz)-reach if keeper else rb.SHOT_MARGIN_CAP`|
|native/throw_search.py|117|`margin=min(km,lane,rb.SHOT_MARGIN_CAP)`|
|native/throw_search.py|119|`score=margin-rb.SHOT_MARGIN_CAP*(1-quality)-time`|
|native/throw_search.py|121|`branches=model.shot(aim,z,speed,lane,km,radius,error,time)`|
|native/throw_search.py|123|`if best is None or score>best['margin']:`|
|native/throw_search.py|124|`best=dict(aim=aim,z=z,margin=score,speed=speed,keeper=km,lane=lane)`|
|native/throw_search.py|139|`if i.kind=='pass' and i.aim and (not c.in_own_zone(view.team,view.x,view.y,view)`|
|native/throw_search.py|140|`and c.in_own_zone(view.team,*i.aim,view)):`|
|native/throw_search.py|144|`if i.kind=='pass' and i.aim and option.label!='play:JET_EXCHANGE':`|
|native/throw_search.py|145|`best,tries=delivery(view,i.target,i.aim,threats)`|
|native/throw_search.py|146|`search.append((i.target,i.aim,tries))`|
|native/throw_search.py|153|`best,tries=delivery(view,i.target,i.aim,threats)`|
|native/throw_search.py|154|`search.append((i.target,i.aim,tries))`|
|native/throw_search.py|157|`_,speed,p,_=best`|
|native/throw_search.py|158|`option=replace(option,intent=replace(i,speed=speed,height=1.6),`|
|native/throw_search.py|159|`value=option.value-abs(option.value)*(1-p))`|
|native/throw_search.py|165|`option=replace(option,intent=replace(i,aim=plan['aim'],height=plan['z'],speed=plan['speed']))`|
|native/throw_search.py|166|`if any(len(f)>3 and f[3]==(i.target,i.aim,option.intent.speed) for f in feedback):`|
|native/throw_search.py|167|`option=replace(option,value=option.value-.75)`|
|native/throw_search.py|169|`if key not in pool or option.value>pool[key].value:`|
|native/throw_speed.py|1|`"""Release speed chosen by distance (RB-3.9, native-rb/3 only). Pure.`|
|native/throw_speed.py|3|`speed = clamp(distance / FLIGHT_TIME_S, MIN_SPEED_MPS, cap), cap = the athlete's existing RB/3`|
|native/throw_speed.py|4|`ceiling min(80, 0.5 x max throw speed). FLIGHT_TIME_S = 0.4 s leaves the receiver time to set his`|
|native/throw_speed.py|5|`hands (the engine's hands-set model, core_src/match.py:2176): in an isolated test every pass from`|
|native/throw_speed.py|6|`3 m to 30 m at this speed was caught, while 58 m/s passes of 6 m or less were not.`|
|native/throw_speed.py|7|`PRIMITIVE constants, unsearched.`|
|native/throw_speed.py|11|`FLIGHT_TIME_S = 0.4`|
|native/throw_speed.py|12|`MIN_SPEED_MPS = 10.`|
|native/throw_speed.py|15|`def cap_for(max_throw_speed, flags=()):`|
|native/throw_speed.py|16|`if 'throw_speed_search' in flags:`|
|native/throw_speed.py|17|`return max_throw_speed`|
|native/throw_speed.py|18|`return min(80., .5 * max_throw_speed)`|
|native/throw_speed.py|21|`def release_speed(distance, max_throw_speed, flags=()):`|
|native/throw_speed.py|22|`return round(min(cap_for(max_throw_speed, flags), max(MIN_SPEED_MPS, distance / FLIGHT_TIME_S)), 3)`|
|native/throw_speed.py|25|`def flight_time(distance, speed):`|
|native/throw_speed.py|26|`"""Horizontal flight time at the chosen speed (drag and arc ignored: under 3% at these ranges)."""`|
|native/throw_speed.py|27|`return distance / max(speed, 1e-6)`|
|native/throw_speed.py|31|`return hypot(b[0] - a[0], b[1] - a[1])`|
|native/rulebook/ball_material.py|14|`SUB_S = .005`|
|native/rulebook/ball_material.py|15|`ROLL_VZ_MPS = 2.`|
|native/rulebook/ball_material.py|16|`G = 9.81`|
|native/rulebook/ball_material.py|85|`def launch_for(origin, target, speed, P, g=G):`|
|native/rulebook/ball_material.py|86|`"""Launch velocity of exactly `speed` whose flatter arc passes through `target` (no bounce), with this material's drag.`|
|native/rulebook/ball_material.py|87|`Returns (velocity, flight_time) or None when out of range."""`|
|native/rulebook/ball_material.py|88|`k = P[0]`|
|native/rulebook/ball_material.py|89|`dx, dy = target[0] - origin[0], target[1] - origin[1]`|
|native/rulebook/ball_material.py|90|`d = math.hypot(dx, dy); dz = target[2] - origin[2]`|
|native/rulebook/ball_material.py|91|`if d < .05 or speed <= 0:`|
|native/rulebook/ball_material.py|96|`vh, vz = speed * math.cos(theta), speed * math.sin(theta)`|
|native/rulebook/ball_material.py|97|`s, z, t = 0., 0., 0.`|
|native/rulebook/ball_material.py|98|`while t < 20.:`|
|native/rulebook/ball_material.py|101|`s1 = s + vh * SUB_S + .5 * ah * SUB_S * SUB_S`|
|native/rulebook/ball_material.py|102|`if s1 >= d:`|
|native/rulebook/ball_material.py|103|`f = (d - s) / max(s1 - s, 1e-12)`|
|native/rulebook/ball_material.py|104|`return z + (vz * SUB_S + .5 * az * SUB_S * SUB_S) * f - dz, t + SUB_S * f`|
|native/rulebook/ball_material.py|105|`z += vz * SUB_S + .5 * az * SUB_S * SUB_S; s = s1`|
|native/rulebook/ball_material.py|106|`vh += ah * SUB_S; vz += az * SUB_S; t += SUB_S`|
|native/rulebook/ball_material.py|107|`if vh <= 1e-3:`|
|native/rulebook/ball_material.py|110|`lo, hi = -1.2, math.pi / 4`|
|native/rulebook/ball_material.py|112|`if ehi is None or ehi < 0 or elo is None or elo > 0:`|
|native/rulebook/ball_material.py|114|`for _ in range(40):`|
|native/rulebook/ball_material.py|115|`mid = (lo + hi) / 2; em, _ = miss(mid)`|
|native/rulebook/ball_material.py|116|`if em is None or em < 0: lo = mid`|
|native/rulebook/ball_material.py|118|`theta = (lo + hi) / 2; _, t = miss(theta)`|
|native/rulebook/ball_material.py|119|`vh = speed * math.cos(theta)`|
|native/rulebook/ball_material.py|120|`return (vh * ux, vh * uy, speed * math.sin(theta)), t`|
|native/port.py|570|`if p.role!='archer' or s.phase!=self.types.Phase.LIVE or blanket_hold(e):`|
|native/port.py|572|`if e.rb.remaining(p.team)[0] <= 0:`|
|native/port.py|574|`if intent.aim is None or intent.target is None:`|
|native/port.py|588|`e.emit('archer_reaim','RB-3.38',player=p.id,target=intent.target,`|
|native/port.py|593|`if intent.aim is None:return {'status':'rejected','reason':'missing_aim'}`|
|native/port.py|594|`target_height=.1075 if kind in ('bounce','dribble') else intent.height`|
|native/port.py|595|`origin=(s.ball.x,s.ball.y,s.ball.z) if kind!='draw_release' else (p.x,p.y,p.z+.72*p.a.height)`|
|native/port.py|596|`target=(*intent.aim,target_height)`|
|native/port.py|597|`limit=p.native_max_throw_speed if self.attr else 40.`|
|native/port.py|598|`if kind!='draw_release' and intent.speed>limit+1e-9:return {'status':'rejected','reason':'throw_speed'}`|
|native/port.py|599|`ans=self.geom.launch_for(origin,target,min(intent.speed,limit),9.81,.015) if kind!='draw_release' else None`|
|native/port.py|601|`delay = 600 if kind == 'draw_release' else 250`|
|native/port.py|606|`if intent.technique == 'jet_toss':`|
|native/port.py|702|`origin=(s.restart.x,s.restart.y,p.hand_height)`|
|native/port.py|705|`release_speed = min(i.speed, p.native_max_throw_speed) if rotation else i.speed`|
|native/port.py|706|`if i.kind=='pass' and 'pass_speed' in getattr(self.config,'rb333',()):`|
|native/port.py|710|`release_speed = min(p.native_max_throw_speed,release_speed*(1+m.rng['ball'].uniform(-1,1)*.08*(1-touch)/.3))`|
|native/port.py|711|`ans=self.geom.launch_for(origin,(*i.aim,.1075 if i.kind in ('bounce','dribble') else i.height),release_speed,9.81,.015)`|
|native/port.py|713|`old=pend['velocity'];new=ans[0]`|
|native/port.py|715|`angle=math.degrees(math.acos(max(-1,min(1,dot/max(sizes,1e-9)))))`|
|native/port.py|716|`if angle>60:self.resolve(pid,'rejected_geometry');continue`|
|native/port.py|717|`self.release_log.append(dict(command_id=pend['cmd'].command_id,intent_id=i.intent_id,angle=angle,speed=release_speed,height=i.height,target=i.target))`|
|native/port.py|718|`if self.prism_core and i.technique and i.technique != 'jet_toss':`|
|native/port.py|719|`e.emit('prism_delivery','RB-3.25',player=pid,technique=i.technique,wait=i.wait_ms)`|
|native/port.py|723|`from .rulebook.fatigue_rotation import technique`|
|native/port.py|724|`touch = technique(touch, p.fatigue)`|
|native/port.py|725|`new = IND.delivery_velocity(new, touch, m.rng['ball'].uniform(-1., 1.))`|
|native/port.py|736|`sd=p.native_throw_error_base_deg*release_speed/67.`|
|native/port.py|737|`yaw=math.radians(m.rng['ball'].uniform(-math.sqrt(3)*sd,math.sqrt(3)*sd))`|
|native/port.py|738|`else:yaw=m.rng['ball'].gauss(0,math.radians((1-.7)*3))`|
|native/port.py|740|`if i.technique == 'jet_toss':`|
|native/port.py|742|`from .rulebook.plays import JET_TOSS_LIMIT_S`|
|native/port.py|749|`target.z+.60*target.a.height)) <= target.radius+.25`|
|native/port.py|750|`for t,x,y,z in path((*origin,*new),material,s.ball.radius,JET_TOSS_LIMIT_S,.005)`|
|native/port.py|751|`if .0 < t <= JET_TOSS_LIMIT_S+1e-9)`|
|native/port.py|752|`if (not target.eligible(s.now) or target.speed<1. or`|
|native/port.py|753|`ans[1]>JET_TOSS_LIMIT_S or not still_in_stride):`|
|native/port.py|756|`e.emit('prism_delivery','RB-3.25',player=pid,technique=i.technique,wait=i.wait_ms)`|
|native/rulebook/port.py|429|`if getattr(self.config,'archer_cycle',False) and (pend['period']!=s.period or s.phase!=self.types.Phase.LIVE or blanket_hold(m.e)):`|
|native/rulebook/port.py|431|`if blitz.DRAW_LIMIT in self.blitz_archery and s.now-pend['cmd'].start_ms>=pend['max_hold_ms']:`|
|native/rulebook/port.py|432|`m.e.emit('archer_let_down','BLITZ-1',player=pid,reason='draw_limit')`|
|native/rulebook/port.py|434|`if s.now<pend['due']:continue`|
|native/rulebook/port.py|438|`i=pend['release_intent'];age=(s.now-i.decided_ms)/1000;vx,vy=i.aim_vel or (0,0)`|
|native/rulebook/port.py|439|`if blitz.LEAD in self.blitz_archery:`|
|native/rulebook/port.py|441|`age += hypot(i.aim[0]+vx*age-p.x,i.aim[1]+vy*age-p.y)/self.config.arrow_speed`|
|native/rulebook/port.py|442|`target=(i.aim[0]+vx*age,i.aim[1]+vy*age,1.6)`|
|native/rulebook/port.py|443|`ans=self.geom.ballistic((p.x,p.y,p.z+.72*p.a.height),target,self.config.arrow_speed,9.81)`|
|native/rulebook/port.py|445|`velocity = ans[0]`|
|native/rulebook/port.py|447|`from native.individuation import yaw_velocity`|
|native/rulebook/port.py|448|`velocity = yaw_velocity(velocity, m.rng['arrow'].uniform(-1., 1.) * (1 - blitz.bow_accuracy(p.a)))`|
|native/rulebook/port.py|449|`ok=m.e.shoot_arrow(pid,i.target,velocity);self.resolve(pid,'arrow_released' if ok else 'rejected_by_engine')`|

## Contact

|File|Line|Expression|
|---|---|---|
|native/contact_layer.py|1|`"""RB-3.45 contact-decision layer (switch `contact_layer`, default OFF).`|
|native/contact_layer.py|4|`decision ratings govern decision QUALITY (error width 0.75 * (1 - r)), never`|
|native/contact_layer.py|8|`B1. Carrier contact response: DODGE, RUN_THROUGH, BRACE (owner: 'evasion')`|
|native/contact_layer.py|9|`B2. Defender carrier contact: CONTAIN, DRIVE, HIT_STICK (owner: 'takedown')`|
|native/contact_layer.py|10|`B3. Defender vs blocker: SHED (rip/swim/spin), FIGHT_THROUGH, DISENGAGE (owner: 'defending')`|
|native/contact_layer.py|11|`B4. Off-ball hand-to-hand: PUSH, STAB, HIP_JOCKEY, AVOID (owner: playmaking / defending / pursuit)`|
|native/contact_layer.py|19|`CONTACT_HORIZON_S = .42`|
|native/contact_layer.py|20|`DODGE_MIN_ETA_S = .15`|
|native/contact_layer.py|21|`DODGE_LATERAL_M = 2.8`|
|native/contact_layer.py|22|`BRACE_LOAD_THRESH = .55`|
|native/contact_layer.py|23|`DEFAULT_MASS_KG = 226.0`|
|native/contact_layer.py|24|`DEFAULT_HEIGHT_M = 2.39`|
|native/contact_layer.py|27|`ENGAGE_RANGE_M = 4.2`|
|native/contact_layer.py|28|`HELP_NEAR_M = 4.5`|
|native/contact_layer.py|29|`SIDELINE_PIN_M = 6.0`|
|native/contact_layer.py|30|`HIT_STICK_MIN_CLOSING_MPS = 4.0`|
|native/contact_layer.py|33|`BLOCK_CONTEST_M = 2.6`|
|native/contact_layer.py|34|`SHED_OFFSET_M = 2.2`|
|native/contact_layer.py|37|`OFFBALL_CONTACT_M = 1.65`|
|native/contact_layer.py|38|`OFFBALL_CONTEST_M = 1.85`|
|native/contact_layer.py|39|`OFFBALL_BALL_CONTEST_M = 5.0`|
|native/contact_layer.py|40|`OFFBALL_OBSTRUCT_ALIGN = .35`|
|native/contact_layer.py|41|`OFFBALL_SEPARATE_M = 2.4`|
|native/contact_layer.py|49|`def _clamp(v, lo=1., hi=99.):`|
|native/contact_layer.py|50|`return lo if v < lo else hi if v > hi else v`|
|native/contact_layer.py|55|`return (dx / d, dy / d) if d > 1e-9 else (0., 0.)`|
|native/contact_layer.py|59|`h = dict(getattr(view, 'body_height', ()) or ()).get(track.entity, DEFAULT_HEIGHT_M)`|
|native/contact_layer.py|60|`return DEFAULT_MASS_KG * (h / DEFAULT_HEIGHT_M) ** 3`|
|native/contact_layer.py|63|`def _skill(view, name, default=.70):`|
|native/contact_layer.py|69|`"""Return [Option] for DODGE / RUN_THROUGH / BRACE when carrier is threatened.`|
|native/contact_layer.py|80|`own_speed = hypot(vx, vy)`|
|native/contact_layer.py|81|`own_mass = view.own_mass_kg or DEFAULT_MASS_KG`|
|native/contact_layer.py|94|`closing = -((o.vx - vx) * dx + (o.vy - vy) * dy) / d if d > 1e-6 else 0.`|
|native/contact_layer.py|95|`gap = max(0., d - 1.2)`|
|native/contact_layer.py|96|`eta = 0. if gap <= 0. else gap / closing if closing > .5 else 99.`|
|native/contact_layer.py|97|`if eta <= CONTACT_HORIZON_S or d <= 2.1:`|
|native/contact_layer.py|98|`threats.append((round(eta, 3), d, closing, o))`|
|native/contact_layer.py|99|`threats.sort(key=lambda r: (r[0], r[1], r[3].entity))`|
|native/contact_layer.py|103|`anchor = base_carry_value if base_carry_value is not None else 2.0`|
|native/contact_layer.py|104|`load = getattr(view, 'own_balance_load', 0.)`|
|native/contact_layer.py|109|`raw_fight = .70 + .6 * strength + .4 * balance - 1.4 * load`|
|native/contact_layer.py|110|`raw_brace = .35 + 1.15 * max(0., load - .20) + .35 * (1. - handling)`|
|native/contact_layer.py|111|`shift = (anchor + .05) - max(raw_fight, raw_brace)`|
|native/contact_layer.py|112|`fwd = (_clamp(view.x + view.attack_sign * 4., 4., 96.), _clamp(view.y, 6., 94.))`|
|native/contact_layer.py|113|`options.append(Option(replace(proposed(base, 'carry', aim=fwd), contact='run_through', technique='run_through'),`|
|native/contact_layer.py|114|`round(raw_fight + shift, 6), 'evasion', 'contact:run_through'))`|
|native/contact_layer.py|115|`options.append(Option(replace(proposed(base, 'carry', aim=(round(view.x, 3), round(view.y, 3))),`|
|native/contact_layer.py|116|`contact='brace', technique='brace'),`|
|native/contact_layer.py|117|`round(raw_brace + shift, 6), 'evasion', 'contact:brace'))`|
|native/contact_layer.py|120|`eta, dist, closing, primary = threats[0]`|
|native/contact_layer.py|121|`imminent_n = sum(1 for t in threats if t[0] <= .28 or t[1] <= 2.0)`|
|native/contact_layer.py|125|`ax, ay = (base.aim[0] - view.x, base.aim[1] - view.y) if base.aim else (float(view.attack_sign), 0.)`|
|native/contact_layer.py|126|`if ax * view.attack_sign < .35 * hypot(ax, ay):`|
|native/contact_layer.py|127|`ax, ay = float(view.attack_sign), 0.`|
|native/contact_layer.py|129|`if ux == 0. and uy == 0.:`|
|native/contact_layer.py|130|`ux, uy = float(view.attack_sign), 0.`|
|native/contact_layer.py|132|`side = 1. if (-uy) * dx + ux * dy < 0. else -1.`|
|native/contact_layer.py|135|`cand_y = view.y + uy * 3.8 + ux * side * DODGE_LATERAL_M`|
|native/contact_layer.py|136|`if cand_y < 7.0 or cand_y > 93.0:`|
|native/contact_layer.py|138|`dodge_aim = (round(_clamp(view.x + ux * 3.8 - uy * side * DODGE_LATERAL_M, 4., 96.), 3),`|
|native/contact_layer.py|139|`round(_clamp(view.y + uy * 3.8 + ux * side * DODGE_LATERAL_M, 6., 94.), 3))`|
|native/contact_layer.py|140|`dodge_space = 1.0 if eta >= DODGE_MIN_ETA_S else .2`|
|native/contact_layer.py|141|`raw_dodge = .75 * dodge_space * (.5 + .7 * agility) - .35 * max(0, imminent_n - 1)`|
|native/contact_layer.py|144|`power_ratio = (own_mass * (.5 + .5 * strength) * (1. + .04 * own_speed)) / max(`|
|native/contact_layer.py|145|`1., threat_mass * .85 * (1. + .03 * max(0., closing)))`|
|native/contact_layer.py|146|`run_aim = (round(_clamp(view.x + ux * 6.0, 4., 96.), 3), round(_clamp(view.y + uy * 6.0, 6., 94.), 3))`|
|native/contact_layer.py|147|`raw_run = .85 * (power_ratio - .85) + .35 * balance - .8 * load`|
|native/contact_layer.py|150|`raw_brace = .20 + .55 * max(0, imminent_n - 1) + .80 * max(0., load - .2) + .45 * max(0., 1.0 - power_ratio)`|
|native/contact_layer.py|154|`options.append(Option(replace(proposed(base, 'carry', aim=dodge_aim), contact='dodge', technique='juke'),`|
|native/contact_layer.py|155|`round(raw_dodge + shift, 6), 'evasion', 'contact:dodge'))`|
|native/contact_layer.py|156|`options.append(Option(replace(proposed(base, 'carry', aim=run_aim), contact='run_through', technique='run_through'),`|
|native/contact_layer.py|157|`round(raw_run + shift, 6), 'evasion', 'contact:run_through'))`|
|native/contact_layer.py|158|`options.append(Option(replace(proposed(base, 'carry', aim=(round(view.x, 3), round(view.y, 3))),`|
|native/contact_layer.py|159|`contact='brace', technique='brace'),`|
|native/contact_layer.py|160|`round(raw_brace + shift, 6), 'evasion', 'contact:brace'))`|
|native/contact_layer.py|176|`from .throw_speed import release_speed`|
|native/contact_layer.py|184|`anchor = base_carry_value if base_carry_value is not None else 2.0`|
|native/contact_layer.py|188|`archer_x, archer_y = (105.0 if sign > 0 else -5.0), 50.0`|
|native/contact_layer.py|191|`if ax == 0. and ay == 0.:`|
|native/contact_layer.py|192|`ax, ay = -float(sign), 0.`|
|native/contact_layer.py|196|`if lat_v > 1.0:`|
|native/contact_layer.py|197|`side = -1.`|
|native/contact_layer.py|198|`elif lat_v < -1.0:`|
|native/contact_layer.py|199|`side = 1.`|
|native/contact_layer.py|201|`side = 1. if (50.0 - view.y) * py >= 0. else -1.`|
|native/contact_layer.py|203|`cut_lat = 3.5 + 1.5 * agility`|
|native/contact_layer.py|204|`if view.y + py * side * cut_lat < 9.0 or view.y + py * side * cut_lat > 91.0:`|
|native/contact_layer.py|206|`cut_aim = (round(_clamp(view.x + sign * 2.5 + px * side * cut_lat, 5., 95.), 3),`|
|native/contact_layer.py|207|`round(_clamp(view.y + py * side * cut_lat, 8., 92.), 3))`|
|native/contact_layer.py|220|`hit_prob = max(.30, min(.90, 1.0 - (archer_dist - 15.0) / 80.0))`|
|native/contact_layer.py|221|`lateral_discount = max(.55, 1.0 - max(0., abs(lat_v) - 3.0) * .10)`|
|native/contact_layer.py|222|`freeze_gain = .78 * hit_prob * lateral_discount`|
|native/contact_layer.py|225|`tackle_cost = 0.0`|
|native/contact_layer.py|230|`if d > 7.0:`|
|native/contact_layer.py|232|`closing = -((o.vx - vx) * dx + (o.vy - vy) * dy) / max(1e-6, d)`|
|native/contact_layer.py|233|`eta = max(0., d - 1.2) / closing if closing > .5 else 99.`|
|native/contact_layer.py|234|`if d <= 2.6:`|
|native/contact_layer.py|235|`tackle_cost += .55`|
|native/contact_layer.py|236|`elif closing > 1.0 and (eta <= .65 or (d <= 4.2 and closing > 1.5)):`|
|native/contact_layer.py|237|`tackle_cost += .42`|
|native/contact_layer.py|238|`elif closing > 1.0 and eta <= 1.05:`|
|native/contact_layer.py|239|`tackle_cost += .20`|
|native/contact_layer.py|241|`tackle_cost += .65`|
|native/contact_layer.py|244|`progress_cost = .20`|
|native/contact_layer.py|248|`escort_sep = 0.0`|
|native/contact_layer.py|251|`if d <= 2.6:`|
|native/contact_layer.py|252|`m_sep = min((hypot(o.x - mate.x, o.y - mate.y) for o in active_opps), default=10.0)`|
|native/contact_layer.py|253|`if m_sep >= 2.2:`|
|native/contact_layer.py|258|`cut_val = anchor + freeze_gain - tackle_cost - progress_cost - (.12 if escort is not None else 0.)`|
|native/contact_layer.py|260|`Option(replace(proposed(base, 'carry', aim=cut_aim), contact='dodge', technique='juke'),`|
|native/contact_layer.py|261|`round(cut_val, 6), 'evasion', 'contact:archer_cut'),`|
|native/contact_layer.py|267|`handoff_cost = .24 + .10 * (d / 2.6) + max(0., 3.5 - m_sep) * .12`|
|native/contact_layer.py|269|`options.append(Option(proposed(base, 'handoff', mate.entity, (round(mate.x, 3), round(mate.y, 3))),`|
|native/contact_layer.py|270|`round(ho_val, 6), 'playmaking', f'contact:archer_handoff:{mate.entity}'))`|
|native/contact_layer.py|277|`best_p_val = -1e9`|
|native/contact_layer.py|280|`if not paired.enabled(view,'reach_by_ability') and (not (RB.PASS_MIN_M <= d <= 20.0)):`|
|native/contact_layer.py|282|`sep = min((hypot(o.x - mate.x, o.y - mate.y) for o in opps), default=10.0)`|
|native/contact_layer.py|283|`if not paired.enabled(view,'reach_by_ability') and (sep < 2.8):`|
|native/contact_layer.py|285|`pv = RB.pass_value(view, mate, opps, pressured, belief.max_track_age_ms if belief else 2000)`|
|native/contact_layer.py|289|`speed = (pass_target(view, mate.entity, d) if paired.enabled(view, 'pass_speed')`|
|native/contact_layer.py|290|`else release_speed(d, view.max_throw_speed if paired.enabled(view, 'arrival_lane') else 120.))`|
|native/contact_layer.py|291|`speed = min(speed, max(24.0, min(38.0, d * 2.4)))`|
|native/contact_layer.py|292|`lead_s = release_s + d / max(12.0, speed)`|
|native/contact_layer.py|293|`led_aim = (round(max(5.0, min(95.0, mate.x + mate.vx * lead_s)), 3),`|
|native/contact_layer.py|294|`round(max(8.0, min(92.0, mate.y + mate.vy * lead_s)), 3))`|
|native/contact_layer.py|295|`if not paired.enabled(view,'reach_by_ability') and (min(led_aim[0], 100. - led_aim[0], led_aim[1], 100. - led_aim[1]) < 7.0):`|
|native/contact_layer.py|297|`margin = (paired.arrival_clearance(view, led_aim, speed, 1.5, threats)`|
|native/contact_layer.py|298|`if paired.enabled(view, 'arrival_lane') else RB.lane_margin(view, mate, opps, speed))`|
|native/contact_layer.py|299|`if not paired.enabled(view,'reach_by_ability') and (margin < 1.2):`|
|native/contact_layer.py|303|`if p_val > best_p_val:`|
|native/contact_layer.py|305|`best_pass = Option(proposed(base, 'pass', mate.entity, led_aim, speed=round(speed, 3),`|
|native/contact_layer.py|306|`height=1.5, technique='quick_led'),`|
|native/contact_layer.py|307|`round(p_val, 6), 'playmaking', f'contact:archer_pass:{mate.entity}')`|
|native/contact_layer.py|315|`"""Return [Option] for CONTAIN / DRIVE / HIT_STICK against believed carrier.`|
|native/contact_layer.py|324|`if dist > ENGAGE_RANGE_M and view.own_hold_target != target.entity:`|
|native/contact_layer.py|327|`own_mass = view.own_mass_kg or DEFAULT_MASS_KG`|
|native/contact_layer.py|332|`load = getattr(view, 'own_balance_load', 0.)`|
|native/contact_layer.py|339|`1 for t in tracks if t.team == view.team and t.role == 'field'`|
|native/contact_layer.py|340|`and t.entity != view.athlete and hypot(t.x - target.x, t.y - target.y) <= HELP_NEAR_M`|
|native/contact_layer.py|342|`near_sideline = min(target.y, 100. - target.y) <= SIDELINE_PIN_M`|
|native/contact_layer.py|343|`size_adv = (own_mass * (.5 + .5 * strength)) / max(1., carrier_mass * .85)`|
|native/contact_layer.py|344|`aim = (round(target.x, 3), round(target.y, 3))`|
|native/contact_layer.py|347|`contain_val = (base_value + .20`|
|native/contact_layer.py|348|`+ .25 * min(2, mates_near)`|
|native/contact_layer.py|349|`+ (.30 if near_sideline else 0.)`|
|native/contact_layer.py|350|`+ .55 * max(0., 1.0 - size_adv)`|
|native/contact_layer.py|351|`+ .35 * load)`|
|native/contact_layer.py|353|`contact='wrap', technique='contain'),`|
|native/contact_layer.py|354|`round(contain_val, 6), 'takedown', 'contact:contain')`|
|native/contact_layer.py|357|`drive_val = (base_value + .32`|
|native/contact_layer.py|358|`+ .60 * (size_adv - .85)`|
|native/contact_layer.py|359|`+ .35 * tackling`|
|native/contact_layer.py|360|`+ (.25 if mates_near == 0 else 0.)`|
|native/contact_layer.py|361|`- .50 * load)`|
|native/contact_layer.py|363|`contact='takedown', technique='drive'),`|
|native/contact_layer.py|364|`round(drive_val, 6), 'takedown', 'contact:drive')`|
|native/contact_layer.py|367|`hit_speed_factor = max(-.5, (closing - HIT_STICK_MIN_CLOSING_MPS) / 4.5)`|
|native/contact_layer.py|368|`hit_val = (base_value + .28`|
|native/contact_layer.py|369|`+ .85 * hit_speed_factor`|
|native/contact_layer.py|370|`+ .50 * (size_adv - .90)`|
|native/contact_layer.py|371|`+ .25 * balance`|
|native/contact_layer.py|372|`- (.80 if view.own_hold_target == target.entity else 0.))`|
|native/contact_layer.py|374|`contact='hit_stick', technique='hit_stick'),`|
|native/contact_layer.py|375|`round(hit_val, 6), 'takedown', 'contact:hit_stick')`|
|native/contact_layer.py|382|`"""Return [Option] for SHED (rip/swim/spin), FIGHT_THROUGH, DISENGAGE vs an intervening blocker.`|
|native/contact_layer.py|393|`if cdist < 1.5:`|
|native/contact_layer.py|405|`if d > BLOCK_CONTEST_M:`|
|native/contact_layer.py|407|`align = ((t.x - view.x) * cux + (t.y - view.y) * cuy) / max(1e-6, d)`|
|native/contact_layer.py|408|`if align >= .35:`|
|native/contact_layer.py|412|`blockers.sort(key=lambda r: (r[0], r[1].entity))`|
|native/contact_layer.py|413|`blk = blockers[0][1]`|
|native/contact_layer.py|414|`double_teamed = len(blockers) >= 2`|
|native/contact_layer.py|416|`own_mass = view.own_mass_kg or DEFAULT_MASS_KG`|
|native/contact_layer.py|421|`own_speed = hypot(view.body.vx, view.body.vy)`|
|native/contact_layer.py|422|`power_adv = (own_mass * (.5 + .5 * strength) * (.5 + .5 * blocking)) / max(1., blk_mass * .75)`|
|native/contact_layer.py|427|`side = 1. if (cx - blk.x) * rx + (cy - blk.y) * ry >= 0. else -1.`|
|native/contact_layer.py|428|`shed_aim = (round(_clamp(blk.x + rx * side * SHED_OFFSET_M + bux * 1.2), 3),`|
|native/contact_layer.py|429|`round(_clamp(blk.y + ry * side * SHED_OFFSET_M + buy * 1.2, 2., 98.), 3))`|
|native/contact_layer.py|431|`dt_pen = .45 if double_teamed else 0.`|
|native/contact_layer.py|432|`rip_val = base_value + .36 + .60 * (power_adv - .85) + .40 * (blocking - .50) - dt_pen`|
|native/contact_layer.py|433|`swim_val = base_value + .38 + .85 * (agility - .50) - dt_pen`|
|native/contact_layer.py|434|`spin_val = base_value + .36 + .65 * (agility - .50) + .22 * min(1., own_speed / 6.0) - dt_pen`|
|native/contact_layer.py|435|`fight_val = base_value + .44 + .90 * (power_adv - .90) - (.75 if double_teamed else 0.)`|
|native/contact_layer.py|436|`disengage_aim = (round(_clamp(view.x + rx * side * 3.8 - bux * 1.0), 3),`|
|native/contact_layer.py|437|`round(_clamp(view.y + ry * side * 3.8 - buy * 1.0, 2., 98.), 3))`|
|native/contact_layer.py|438|`disengage_val = base_value + .15 + (.65 if double_teamed else 0.) + .45 * max(0., 1.0 - max(power_adv, agility + .2))`|
|native/contact_layer.py|442|`contact='shed', technique='rip'),`|
|native/contact_layer.py|443|`round(rip_val, 6), 'defending', 'contact:shed:rip'),`|
|native/contact_layer.py|445|`contact='shed', technique='swim'),`|
|native/contact_layer.py|446|`round(swim_val, 6), 'defending', 'contact:shed:swim'),`|
|native/contact_layer.py|448|`contact='shed', technique='spin'),`|
|native/contact_layer.py|449|`round(spin_val, 6), 'defending', 'contact:shed:spin'),`|
|native/contact_layer.py|450|`Option(replace(proposed(base, 'press', carrier_track.entity, (round(cx, 3), round(cy, 3))),`|
|native/contact_layer.py|451|`contact='bull_rush', technique='bull_rush'),`|
|native/contact_layer.py|452|`round(fight_val, 6), 'defending', 'contact:fight_through'),`|
|native/contact_layer.py|454|`contact='disengage', technique='disengage'),`|
|native/contact_layer.py|455|`round(disengage_val, 6), 'defending', 'contact:disengage'),`|
|native/contact_layer.py|460|`def offball_hand_options(view, belief, tracks, base, *, owner, base_value=1.0, contest=False,`|
|native/contact_layer.py|462|`"""Return [Option] for PUSH / STAB / HIP_JOCKEY / AVOID between two opposing off-ball players.`|
|native/contact_layer.py|477|`if course is not None and hypot(course.x - view.x, course.y - view.y) > OFFBALL_BALL_CONTEST_M:`|
|native/contact_layer.py|481|`reach_m = OFFBALL_CONTEST_M if contest else OFFBALL_CONTACT_M`|
|native/contact_layer.py|485|`if nearest is None or hypot(nearest.x - view.x, nearest.y - view.y) > reach_m:`|
|native/contact_layer.py|489|`goal_aim = base.aim if base.aim is not None else (view.x + view.attack_sign * 4., view.y)`|
|native/contact_layer.py|491|`ax, ay = _unit(goal_aim[0] - view.x, goal_aim[1] - view.y)`|
|native/contact_layer.py|492|`if ax * ux + ay * uy < OFFBALL_OBSTRUCT_ALIGN:`|
|native/contact_layer.py|495|`own_mass = view.own_mass_kg or DEFAULT_MASS_KG`|
|native/contact_layer.py|501|`size_adv = (own_mass * (.5 + .5 * strength)) / max(1., opp_mass * .85)`|
|native/contact_layer.py|504|`away_aim = (round(_clamp(view.x + rx * OFFBALL_SEPARATE_M), 3),`|
|native/contact_layer.py|505|`round(_clamp(view.y + ry * OFFBALL_SEPARATE_M, 2., 98.), 3))`|
|native/contact_layer.py|507|`push_val = base_value - .05 + .50 * (size_adv - .92) + .20 * (blocking - .50)`|
|native/contact_layer.py|508|`stab_val = base_value - .06 + .45 * (agility - .60) + .18 * (blocking - .50)`|
|native/contact_layer.py|509|`avoid_val = base_value + .02 + .45 * max(0., 1.0 - size_adv) + .25 * (agility - .55)`|
|native/contact_layer.py|513|`contact='offball_push', technique='push'),`|
|native/contact_layer.py|514|`round(push_val, 6), owner, 'contact:offball_push'),`|
|native/contact_layer.py|516|`contact='offball_stab', technique='stab'),`|
|native/contact_layer.py|517|`round(stab_val, 6), owner, 'contact:offball_stab'),`|
|native/contact_layer.py|519|`round(avoid_val, 6), owner, 'contact:avoid'),`|
|native/contact_layer.py|523|`jockey_val = base_value + .12 + .40 * (balance - .50) + .30 * (size_adv - .88)`|
|native/contact_layer.py|525|`contact='hip_jockey', technique='hip_jockey'),`|
|native/contact_layer.py|526|`round(jockey_val, 6), owner, 'contact:hip_jockey'))`|
|native/rulebook/handoff_block.py|1|`"""RB/3.17 motor execution, RB/3.44 sustained blocking & RB/3.45 contact physics.`|
|native/rulebook/handoff_block.py|3|`Installed only for the enabled RB/3 profile. All RB/3.44 and RB/3.45 physics`|
|native/rulebook/handoff_block.py|4|`changes are gated behind `sustained_block` and `contact_layer` (both default OFF);`|
|native/rulebook/handoff_block.py|5|`when OFF, behaviour and hashes are byte-identical to RB/3.17.`|
|native/rulebook/handoff_block.py|13|`HANDOFF_MS = 150`|
|native/rulebook/handoff_block.py|15|`return round(HANDOFF_MS * (1.35 - .5 * ball_handling))`|
|native/rulebook/handoff_block.py|18|`CONTACT_EPS_M = 1e-6`|
|native/rulebook/handoff_block.py|19|`APPROACH_OVERLAP_M = .08`|
|native/rulebook/handoff_block.py|24|`PUSH_FORCE_N_PER_KG = 35.0`|
|native/rulebook/handoff_block.py|25|`SUSTAINED_REACH_SLACK_M = .45`|
|native/rulebook/handoff_block.py|26|`SUSTAINED_HOLD_SLACK_M = .75`|
|native/rulebook/handoff_block.py|27|`SUSTAINED_MIN_LEVERAGE = .20`|
|native/rulebook/handoff_block.py|28|`SUSTAINED_FULL_LEVERAGE = .72`|
|native/rulebook/handoff_block.py|29|`SUSTAINED_MAX_MS = 2500`|
|native/rulebook/handoff_block.py|30|`STALEMATE_LOW_RATIO = .42`|
|native/rulebook/handoff_block.py|31|`STALEMATE_HIGH_RATIO = .56`|
|native/rulebook/handoff_block.py|32|`STALEMATE_DAMP_PER_S = 14.0`|
|native/rulebook/handoff_block.py|33|`DOUBLE_TEAM_CAP = 1.85`|
|native/rulebook/handoff_block.py|34|`DRIVE_BACK_EVENT_M = .50`|
|native/rulebook/handoff_block.py|35|`MIRROR_WINDOW_S = .24`|
|native/rulebook/handoff_block.py|36|`SHED_CLEARANCE_FRAC = .55`|
|native/rulebook/handoff_block.py|37|`SHED_BURST_MPS = 3.0`|
|native/rulebook/handoff_block.py|38|`SHED_TECHNIQUE_BOOST = {'rip': 1.38, 'swim': 1.52, 'spin': 1.45}`|
|native/rulebook/handoff_block.py|39|`BALANCE_SHOVE_ACCEL = 8.5`|
|native/rulebook/handoff_block.py|40|`BALANCE_SHOVE_RATE = .55`|
|native/rulebook/handoff_block.py|43|`OFFBALL_PUSH_RANGE_M = 2.0`|
|native/rulebook/handoff_block.py|44|`OFFBALL_COOLDOWN_MS = 850`|
|native/rulebook/handoff_block.py|45|`OFFBALL_PUSH_IMPULSE_S = .09`|
|native/rulebook/handoff_block.py|46|`OFFBALL_STAB_IMPULSE_S = .05`|
|native/rulebook/handoff_block.py|47|`HIT_STICK_RANGE_M = 2.0`|
|native/rulebook/handoff_block.py|48|`HIT_STICK_LOAD_SCALE = .11`|
|native/rulebook/handoff_block.py|63|`return (dx / length, dy / length) if length else (0., 0.)`|
|native/rulebook/handoff_block.py|69|`return a.strength * a.blocking * (a.mass / 220.) ** .5 * (.5 + .5 * player.fatigue)`|
|native/rulebook/handoff_block.py|76|`return leverage * power / total if total else 0.`|
|native/rulebook/handoff_block.py|80|`"""Universal off-ball pushing force (N) from canon 35 N/kg standard.`|
|native/rulebook/handoff_block.py|86|`return (PUSH_FORCE_N_PER_KG * a.mass`|
|native/rulebook/handoff_block.py|87|`* (.45 + .55 * a.strength)`|
|native/rulebook/handoff_block.py|88|`* (.50 + .50 * a.blocking)`|
|native/rulebook/handoff_block.py|89|`* (.60 + .40 * player.fatigue)`|
|native/rulebook/handoff_block.py|90|`* (.75 + .25 * a.balance))`|
|native/rulebook/handoff_block.py|93|`def mirror_speed_mps(blocker):`|
|native/rulebook/handoff_block.py|94|`"""Maximum lateral speed (m/s) a blocker can mirror without losing the edge."""`|
|native/rulebook/handoff_block.py|96|`return (a.turning * MIRROR_WINDOW_S`|
|native/rulebook/handoff_block.py|97|`* (.55 + .45 * a.agility)`|
|native/rulebook/handoff_block.py|98|`* (.60 + .40 * a.blocking)`|
|native/rulebook/handoff_block.py|99|`* (.65 + .35 * blocker.fatigue))`|
|native/rulebook/handoff_block.py|102|`def defender_shed_speed_mps(target):`|
|native/rulebook/handoff_block.py|103|`"""Defender's lateral shedding burst capacity from Agility, speed and fatigue."""`|
|native/rulebook/handoff_block.py|105|`return (a.turning * MIRROR_WINDOW_S`|
|native/rulebook/handoff_block.py|106|`* (.45 + .70 * a.agility)`|
|native/rulebook/handoff_block.py|107|`* (.65 + .35 * target.fatigue))`|
|native/rulebook/handoff_block.py|148|`if s.phase not in (p.types.Phase.LIVE, p.types.Phase.PENALTY) or s.ball.carrier != giver.id:`|
|native/rulebook/handoff_block.py|160|`if s.phase != self.port.types.Phase.LIVE:`|
|native/rulebook/handoff_block.py|181|`if 'read_handoff' in p.paired_fixes and intent.technique == 'read_handoff':`|
|native/rulebook/handoff_block.py|182|`delay = min(delay, max(0, intent.wait_ms))`|
|native/rulebook/handoff_block.py|187|`if intent.aim is None or not all(0 <= coordinate <= 100 for coordinate in intent.aim):`|
|native/rulebook/handoff_block.py|201|`speed, past = stride(target.vx, target.vy, actor.vx, actor.vy)`|
|native/rulebook/handoff_block.py|202|`read = self.read_witness if intent.technique == 'read_handoff' else None`|
|native/rulebook/handoff_block.py|203|`witness = dict(receiver_speed_share=speed/target.a.maximum_speed,`|
|native/rulebook/handoff_block.py|204|`receiver_top_speed=target.a.maximum_speed,`|
|native/rulebook/handoff_block.py|209|`scripted=intent.technique == 'jet_handoff' or bool(read and read.get('kind')=='planned'))`|
|native/rulebook/handoff_block.py|213|`self.engine.emit('handoff_start', 'RB-3.17', giver=actor.id, receiver=target.id,`|
|native/rulebook/handoff_block.py|215|`if intent.technique == 'read_handoff' and hasattr(p, 'run_by_log'):`|
|native/rulebook/handoff_block.py|229|`first = (giver.x, giver.y, giver.hand_height)`|
|native/rulebook/handoff_block.py|230|`second = (receiver.x, receiver.y, receiver.hand_height)`|
|native/rulebook/handoff_block.py|234|`if gap > reach + ball.radius:`|
|native/rulebook/handoff_block.py|239|`speed = dist((giver.vx, giver.vy, giver.vz), (receiver.vx, receiver.vy, receiver.vz))`|
|native/rulebook/handoff_block.py|240|`energy = .5 * self.match.assume['ball_mass_kg'] * speed ** 2`|
|native/rulebook/handoff_block.py|241|`miss = max(0., gap - reach) / ball.radius`|
|native/rulebook/handoff_block.py|245|`secure = 1 / (1 + (energy / capacity) ** exponent) if capacity > 1e-9 else 0.`|
|native/rulebook/handoff_block.py|247|`relative_hand_mps=speed, secure_probability=secure, point=point)`|
|native/rulebook/handoff_block.py|249|`default_kind = 'planned' if command.intent.technique == 'jet_handoff' else 'opportunity'`|
|native/rulebook/handoff_block.py|251|`if self.match.rng['ball'].random() < secure:`|
|native/rulebook/handoff_block.py|252|`if command.intent.technique == 'read_handoff' and hasattr(p, 'run_by_log'):`|
|native/rulebook/handoff_block.py|263|`if command.intent.technique == 'read_handoff' and hasattr(p, 'run_by_log'):`|
|native/rulebook/handoff_block.py|273|`if data.get('kind')=='planned' and command.intent.technique=='read_handoff':`|
|native/rulebook/handoff_block.py|274|`data['catch_speed_mps'] = receiver.speed`|
|native/rulebook/handoff_block.py|275|`e.emit('handoff_complete', 'RB-3.17', **data)`|
|native/rulebook/handoff_block.py|277|`if 'read_handoff' in p.paired_fixes and command.intent.technique == 'read_handoff':`|
|native/rulebook/handoff_block.py|285|`ball.mode = p.types.BallMode.LOOSE`|
|native/rulebook/handoff_block.py|287|`ball.vx = (giver.vx + receiver.vx) / 2`|
|native/rulebook/handoff_block.py|288|`ball.vy = (giver.vy + receiver.vy) / 2`|
|native/rulebook/handoff_block.py|289|`ball.vz = 0.`|
|native/rulebook/handoff_block.py|293|`ball.version += 1`|
|native/rulebook/handoff_block.py|296|`e.emit('handoff_fumble', 'RB-3.17', **data)`|
|native/rulebook/handoff_block.py|303|`px, py = unit(point[0] - target.x, point[1] - target.y)`|
|native/rulebook/handoff_block.py|304|`raw_align = max(0., nx * px + ny * py)`|
|native/rulebook/handoff_block.py|305|`radius = (blocker.radius + target.radius) * self.match.assume['body_radius_scale']`|
|native/rulebook/handoff_block.py|309|`if self.shed_cooldown.get(key, -1) > self.state.now:`|
|native/rulebook/handoff_block.py|310|`return nx, ny, 0.`|
|native/rulebook/handoff_block.py|312|`slack = SUSTAINED_HOLD_SLACK_M if already else SUSTAINED_REACH_SLACK_M`|
|native/rulebook/handoff_block.py|313|`between = (blocker.x - point[0]) * px + (blocker.y - point[1]) * py <= radius + slack`|
|native/rulebook/handoff_block.py|314|`if gap > radius + slack or not between or raw_align < SUSTAINED_MIN_LEVERAGE:`|
|native/rulebook/handoff_block.py|315|`return nx, ny, 0.`|
|native/rulebook/handoff_block.py|317|`leverage = min(1., raw_align / SUSTAINED_FULL_LEVERAGE)`|
|native/rulebook/handoff_block.py|320|`between = (blocker.x - point[0]) * px + (blocker.y - point[1]) * py <= CONTACT_EPS_M`|
|native/rulebook/handoff_block.py|322|`if gap > radius + CONTACT_EPS_M or not between or separating > CONTACT_EPS_M:`|
|native/rulebook/handoff_block.py|323|`leverage = 0.`|
|native/rulebook/handoff_block.py|332|`limit = SUSTAINED_MAX_MS if key in self.engaged else self.port.config.decision_ms`|
|native/rulebook/handoff_block.py|333|`if (s.period != period or s.now - intent.decided_ms >= limit or`|
|native/rulebook/handoff_block.py|341|`if sign * (car.x - actor.x) > 4.0 or hypot(car.x - actor.x, car.y - actor.y) > 9.0:`|
|native/rulebook/handoff_block.py|344|`if (s.period != period or s.now - intent.decided_ms >= self.port.config.decision_ms or`|
|native/rulebook/handoff_block.py|350|`"""RB-3.45 legal off-ball hand-to-hand (push/stab/hip_jockey) and no-grip hit-stick."""`|
|native/rulebook/handoff_block.py|354|`if s.phase != self.port.types.Phase.LIVE or blanket_hold(e):`|
|native/rulebook/handoff_block.py|371|`if self.offball_cooldown.get(key, -1) > s.now:`|
|native/rulebook/handoff_block.py|375|`if nx == 0. and ny == 0.:`|
|native/rulebook/handoff_block.py|378|`if s.ball.carrier != target.id or gap > HIT_STICK_RANGE_M:`|
|native/rulebook/handoff_block.py|380|`if not e.contact_legal(actor, target, 'tackle', reach=False)[0]:`|
|native/rulebook/handoff_block.py|382|`closing = max(0., (actor.vx - target.vx) * nx + (actor.vy - target.vy) * ny)`|
|native/rulebook/handoff_block.py|383|`if closing < 1.8:`|
|native/rulebook/handoff_block.py|386|`mass_ratio = (actor.a.mass * (.5 + .5 * actor.a.strength)) / max(1., target.a.mass * (.5 + .5 * target.a.balance))`|
|native/rulebook/handoff_block.py|387|`dv = min(6.5, closing * .45 * mass_ratio)`|
|native/rulebook/handoff_block.py|390|`actor.vx -= dv * .35 * nx`|
|native/rulebook/handoff_block.py|391|`actor.vy -= dv * .35 * ny`|
|native/rulebook/handoff_block.py|393|`load = closing * HIT_STICK_LOAD_SCALE * mass_ratio`|
|native/rulebook/handoff_block.py|395|`self.offball_cooldown[key] = s.now + OFFBALL_COOLDOWN_MS`|
|native/rulebook/handoff_block.py|396|`e.emit('hit_stick_contact', 'RB-3.45', actor=actor.id, target=target.id,`|
|native/rulebook/handoff_block.py|397|`closing_mps=round(closing, 3), dv_mps=round(dv, 3))`|
|native/rulebook/handoff_block.py|400|`if s.ball.carrier in (actor.id, target.id) or gap > OFFBALL_PUSH_RANGE_M:`|
|native/rulebook/handoff_block.py|404|`if not e.contact_legal(actor, target, 'block', reach=False)[0]:`|
|native/rulebook/handoff_block.py|408|`dur = OFFBALL_PUSH_IMPULSE_S if contact == 'offball_push' else OFFBALL_STAB_IMPULSE_S`|
|native/rulebook/handoff_block.py|410|`dur = OFFBALL_PUSH_IMPULSE_S * .75`|
|native/rulebook/handoff_block.py|411|`net = max(0., f_act - .55 * f_tgt)`|
|native/rulebook/handoff_block.py|412|`dv = min(4.0, (net * dur) / max(1., target.a.mass))`|
|native/rulebook/handoff_block.py|415|`actor.vx -= dv * .25 * nx`|
|native/rulebook/handoff_block.py|416|`actor.vy -= dv * .25 * ny`|
|native/rulebook/handoff_block.py|417|`if dv > 1.8 and hasattr(m, 'c3_add'):`|
|native/rulebook/handoff_block.py|418|`m.c3_add(target, ('offball_' + contact, actor.id), (dv - 1.5) * .28, True, s.now)`|
|native/rulebook/handoff_block.py|419|`self.offball_cooldown[key] = s.now + OFFBALL_COOLDOWN_MS`|
|native/rulebook/handoff_block.py|420|`e.emit('offball_contact', 'RB-3.45', actor=actor.id, target=target.id,`|
|native/rulebook/handoff_block.py|421|`kind=contact, dv_mps=round(dv, 3))`|
|native/rulebook/handoff_block.py|432|`if getattr(s.players[actor_id], 'native_intent', None) is request[0]:`|
|native/rulebook/handoff_block.py|439|`nx, ny = unit(intent.aim[0] - target.x, intent.aim[1] - target.y)`|
|native/rulebook/handoff_block.py|440|`radius = (actor.radius + target.radius) * self.match.assume['body_radius_scale']`|
|native/rulebook/handoff_block.py|442|`offset = max(0., radius - 3 * APPROACH_OVERLAP_M)`|
|native/rulebook/handoff_block.py|444|`offset = max(0., radius - 2 * APPROACH_OVERLAP_M)`|
|native/rulebook/handoff_block.py|455|`x = edge - sign * max(.5, sign * (edge - x))`|
|native/rulebook/handoff_block.py|456|`p.move[actor.id] = (max(.6, min(99.4, x)), max(.6, min(99.4, y)))`|
|native/rulebook/handoff_block.py|457|`nx, ny, leverage = self.relationship(actor, target, intent.aim)`|
|native/rulebook/handoff_block.py|458|`if leverage > 0:`|
|native/rulebook/handoff_block.py|464|`shed_m=0., drive_m=0., drove_back=False,`|
|native/rulebook/handoff_block.py|467|`e.emit('block_engaged', 'RB-3.17', blocker=actor.id, target=target.id,`|
|native/rulebook/handoff_block.py|478|`extra = dict(outcome=state['outcome'], drive_back_m=round(state['drive_m'], 3))`|
|native/rulebook/handoff_block.py|479|`self.engine.emit('block_shed', 'RB-3.17', blocker=blocker, target=target,`|
|native/rulebook/handoff_block.py|484|`"""RB-3.44 pushing contest (no gripping/pulling): stalemate, drive-back, or agile shed."""`|
|native/rulebook/handoff_block.py|488|`if request[0].target != target.id:`|
|native/rulebook/handoff_block.py|494|`nx, ny, leverage = self.relationship(actor, target, intent.aim)`|
|native/rulebook/handoff_block.py|495|`if leverage <= 0.:`|
|native/rulebook/handoff_block.py|501|`f_blk_raw = 0.`|
|native/rulebook/handoff_block.py|502|`nx_sum = ny_sum = 0.`|
|native/rulebook/handoff_block.py|503|`lead_actor, lead_intent, lead_nx, lead_ny, lead_lev = contenders[0]`|
|native/rulebook/handoff_block.py|504|`best_f = -1.`|
|native/rulebook/handoff_block.py|510|`if f_i > best_f:`|
|native/rulebook/handoff_block.py|515|`if nx == 0. and ny == 0.:`|
|native/rulebook/handoff_block.py|519|`f_blk = min(f_blk_raw, max_single * DOUBLE_TEAM_CAP)`|
|native/rulebook/handoff_block.py|521|`tx, ty = unit(target.target[0] - target.x, target.target[1] - target.y)`|
|native/rulebook/handoff_block.py|525|`def_tech = getattr(def_intent, 'technique', None) if def_intent else None`|
|native/rulebook/handoff_block.py|527|`if inward_intent <= -0.25 or def_contact == 'disengage':`|
|native/rulebook/handoff_block.py|531|`bull_boost = 1.12 if def_contact == 'bull_rush' else 1.0`|
|native/rulebook/handoff_block.py|532|`f_def = push_force_n(target) * bull_boost * max(.50, max(0., inward_intent))`|
|native/rulebook/handoff_block.py|534|`ratio = f_blk / total_f if total_f > 1e-9 else .5`|
|native/rulebook/handoff_block.py|543|`shed_mult = SHED_TECHNIQUE_BOOST.get(def_tech, 1.0) if def_contact == 'shed' else 1.0`|
|native/rulebook/handoff_block.py|544|`shed_cap = defender_shed_speed_mps(target) * shed_mult`|
|native/rulebook/handoff_block.py|545|`mirror_cap = mirror_speed_mps(lead_actor) * (1.25 if len(contenders) > 1 else 1.)`|
|native/rulebook/handoff_block.py|548|`tan_intent = max(tan_intent, .85)`|
|native/rulebook/handoff_block.py|550|`excess_lat = max(0., lateral_drive - mirror_cap)`|
|native/rulebook/handoff_block.py|551|`clearance_m = (lead_actor.radius + target.radius) * SHED_CLEARANCE_FRAC`|
|native/rulebook/handoff_block.py|555|`shed_m=0., drive_m=0., drove_back=False,`|
|native/rulebook/handoff_block.py|558|`if excess_lat > 0.:`|
|native/rulebook/handoff_block.py|560|`if eng['shed_m'] >= clearance_m:`|
|native/rulebook/handoff_block.py|562|`self.shed_cooldown[key] = s.now + 350`|
|native/rulebook/handoff_block.py|563|`sign_tan = 1. if (rel_tan if abs(rel_tan) > .2 else (tx * rx + ty * ry)) >= 0. else -1.`|
|native/rulebook/handoff_block.py|564|`target.vx += rx * sign_tan * SHED_BURST_MPS`|
|native/rulebook/handoff_block.py|565|`target.vy += ry * sign_tan * SHED_BURST_MPS`|
|native/rulebook/handoff_block.py|569|`self.engine.emit('block_shed', 'RB-3.17', blocker=lead_actor.id, target=target.id,`|
|native/rulebook/handoff_block.py|570|`duration_ms=max(1, int(round(dt * 1000))), outcome='shed',`|
|native/rulebook/handoff_block.py|571|`drive_back_m=round(eng['drive_m'], 3))`|
|native/rulebook/handoff_block.py|575|`if ratio > STALEMATE_HIGH_RATIO:`|
|native/rulebook/handoff_block.py|577|`a_drive = min(lead_actor.a.acceleration * 1.15, net_f / max(1., target.a.mass))`|
|native/rulebook/handoff_block.py|578|`damp = exp(-STALEMATE_DAMP_PER_S * dt)`|
|native/rulebook/handoff_block.py|579|`new_v_in = (v_in * damp if v_in > 0. else v_in) - a_drive * dt`|
|native/rulebook/handoff_block.py|580|`max_back = min(lead_actor.a.maximum_speed * .45, 7.5)`|
|native/rulebook/handoff_block.py|586|`eng['drive_m'] += max(0., -new_v_in) * dt`|
|native/rulebook/handoff_block.py|588|`if not eng['drove_back'] and eng['drive_m'] >= DRIVE_BACK_EVENT_M:`|
|native/rulebook/handoff_block.py|590|`self.engine.emit('block_drive_back', 'RB-3.44', blocker=lead_actor.id,`|
|native/rulebook/handoff_block.py|591|`target=target.id, drive_back_m=round(eng['drive_m'], 3))`|
|native/rulebook/handoff_block.py|592|`if a_drive > BALANCE_SHOVE_ACCEL and hasattr(self.match, 'c3_add'):`|
|native/rulebook/handoff_block.py|593|`load = (a_drive - BALANCE_SHOVE_ACCEL) * BALANCE_SHOVE_RATE * dt`|
|native/rulebook/handoff_block.py|595|`elif ratio >= STALEMATE_LOW_RATIO:`|
|native/rulebook/handoff_block.py|596|`if v_in > 0.:`|
|native/rulebook/handoff_block.py|597|`damp = exp(-STALEMATE_DAMP_PER_S * dt)`|
|native/rulebook/handoff_block.py|598|`dv_n = v_in * (damp - 1.)`|
|native/rulebook/handoff_block.py|604|`absorbed = (v_in if v_in > 0. else 0.) * (1. - exp(-STALEMATE_DAMP_PER_S * ratio * dt))`|
|native/rulebook/handoff_block.py|607|`push_a = min(target.a.acceleration, (f_def - f_blk) / max(1., lead_actor.a.mass))`|
|native/rulebook/handoff_block.py|613|`if abs(rel_tan) > 1e-6 and mirror_cap > 0.:`|
|native/rulebook/handoff_block.py|614|`bleed = min(abs(rel_tan), mirror_cap * dt * 3.5)`|
|native/rulebook/handoff_block.py|615|`sign = 1. if rel_tan > 0. else -1.`|
|native/rulebook/handoff_block.py|627|`dvx, dvy = target.vx - before[0], target.vy - before[1]`|
|native/rulebook/handoff_block.py|628|`strongest = 0.`|
|native/rulebook/handoff_block.py|629|`correction = (0., 0.)`|
|native/rulebook/handoff_block.py|631|`if request[0].target != target.id:`|
|native/rulebook/handoff_block.py|637|`nx, ny, leverage = self.relationship(actor, target, intent.aim)`|
|native/rulebook/handoff_block.py|638|`if (target.target[0] - target.x) * nx + (target.target[1] - target.y) * ny <= 0:`|
|native/rulebook/handoff_block.py|641|`if absorbed > strongest:`|
|native/rulebook/handoff_block.py|644|`target.vx -= correction[0]`|
|native/rulebook/handoff_block.py|645|`target.vy -= correction[1]`|
|native/rulebook/carrier_moves.py|1|`"""RB/3.18 physical carrier commands, with the existing C3 rules as authority."""`|
|native/rulebook/carrier_moves.py|9|`STRETCH_MS = 200`|
|native/rulebook/carrier_moves.py|10|`REACH_FRACTION = .9`|
|native/rulebook/carrier_moves.py|11|`LEAD_MARGIN_M = 1.`|
|native/rulebook/carrier_moves.py|16|`return a.strength * skill * math.sqrt(a.mass / 220.) * (.5 + .5 * player.fatigue)`|
|native/rulebook/carrier_moves.py|21|`drive = max(0., closing_carrier) * carrier.a.mass * carrier.a.strength`|
|native/rulebook/carrier_moves.py|22|`defence = max(0., closing_tackler) * tackler.a.mass * tackler.a.strength`|
|native/rulebook/carrier_moves.py|23|`defence += grip * assumptions['grip_force_N'] * (.5 + tackler.a.strength) * assumptions['contact_time_s']`|
|native/rulebook/carrier_moves.py|48|`return (s.phase == self.port.types.Phase.LIVE and s.ball.carrier == carrier.id`|
|native/rulebook/carrier_moves.py|60|`return dx * fx + dy * fy >= 0 and self.engine.contact_legal(carrier, target, 'block', reach=False)[0]`|
|native/rulebook/carrier_moves.py|70|`if (abs(s.attack_goal(carrier.team) - carrier.x) > carrier.a.reach + LEAD_MARGIN_M`|
|native/rulebook/carrier_moves.py|71|`or abs(carrier.y - 50.) >= p.config.goal_radius):`|
|native/rulebook/carrier_moves.py|82|`e.emit('stretch_start', 'RB-3.18', carrier=carrier.id, team=carrier.team, intent_id=intent.intent_id)`|
|native/rulebook/carrier_moves.py|84|`e.emit('truck', 'RB-3.18', carrier=carrier.id, target=target.id, intent_id=intent.intent_id)`|
|native/rulebook/carrier_moves.py|86|`e.emit('stiff_arm', 'RB-3.18', carrier=carrier.id, target=target.id, intent_id=intent.intent_id)`|
|native/rulebook/carrier_moves.py|90|`p.move[carrier.id] = intent.aim or (s.attack_goal(carrier.team), carrier.y)`|
|native/rulebook/carrier_moves.py|99|`and now - intent.decided_ms <= self.port.config.decision_ms`|
|native/rulebook/carrier_moves.py|106|`if request and request[0].kind == 'stretch':`|
|native/rulebook/carrier_moves.py|107|`self.engine.emit('stretch_end', 'RB-3.18', carrier=carrier_id, reason=reason)`|
|native/rulebook/carrier_moves.py|117|`return 0.`|
|native/rulebook/carrier_moves.py|118|`duration = round(STRETCH_MS * (1.35 - .5 * carrier.a.ball_handling))`|
|native/rulebook/carrier_moves.py|119|`fraction = min(1., max(0., (now - intent.decided_ms) / duration))`|
|native/rulebook/carrier_moves.py|120|`normal_offset = .35 + .35 * carrier.a.reach`|
|native/rulebook/carrier_moves.py|121|`maximum = REACH_FRACTION * carrier.a.reach`|
|native/rulebook/carrier_moves.py|124|`maximum = stretch_maximum(carrier, REACH_FRACTION)`|
|native/rulebook/carrier_moves.py|125|`return max(0., maximum - normal_offset) * fraction`|
|native/rulebook/carrier_moves.py|128|`maximum = max(0., REACH_FRACTION * carrier.a.reach - (.35 + .35 * carrier.a.reach))`|
|native/rulebook/carrier_moves.py|129|`fraction = self.extension(carrier, now) / maximum if maximum else 0.`|
|native/rulebook/carrier_moves.py|130|`multiplier = self.match.assume['strip_in_motion_factor']`|
|native/rulebook/carrier_moves.py|132|`multiplier = 1. + (multiplier - 1.) * (1 - carrier.a.ball_handling)`|
|native/rulebook/carrier_moves.py|133|`return 1. + (multiplier - 1.) * fraction`|
|native/rulebook/carrier_moves.py|143|`if intent and intent.aim:`|
|native/rulebook/carrier_moves.py|145|`ux, uy = unit(intent.aim[0] - carrier.x, (intent.aim[1] - carrier.y) * carrier.a.ball_handling)`|
|native/rulebook/carrier_moves.py|146|`ball.x += ux * extra if ux * attack > 0 else attack * extra`|
|native/rulebook/carrier_moves.py|147|`ball.y += uy * extra if ux * attack > 0 else 0.`|
|native/rulebook/carrier_moves.py|161|`return math.hypot(target.x - carrier.x, target.y - carrier.y) <= carrier.a.reach + target.radius`|
|native/rulebook/carrier_moves.py|183|`impulse *= p / (p + q) if p + q else 0.`|
|native/rulebook/carrier_moves.py|185|`from native.prism_motion import STIFF_ARM_IMPULSE_RANGE`|
|native/rulebook/carrier_moves.py|189|`impulse *= 1. + STIFF_ARM_IMPULSE_RANGE * (skill - .7)`|
|native/rulebook/carrier_moves.py|190|`if impulse <= 0:`|
|native/rulebook/carrier_moves.py|193|`if nx == ny == 0.:`|
|native/rulebook/carrier_moves.py|195|`for new, sign in ((actor, -1), (target, 1)):`|
|native/rulebook/carrier_moves.py|200|`before = hold['g'] if hold else 0.`|
|native/rulebook/carrier_moves.py|201|`after = max(0., before - impulse / (a['grip_force_N'] * (.5 + target.a.strength) * a['contact_time_s']))`|
|native/rulebook/carrier_moves.py|202|`if hold and after > 0:`|
|native/rulebook/carrier_moves.py|208|`self.engine.emit('stiff_arm_effect', 'RB-3.18', carrier=actor.id, target=target.id,`|
|native/rulebook/carrier_moves.py|210|`reacquire_ms=1000 * target.a.decision_speed if not after else 0.)`|
|native/rulebook/carrier_moves.py|223|`grip = m.c3_holds.get(key, {}).get('g', 0.)`|
|native/rulebook/carrier_moves.py|227|`from native.prism_motion import TRUCK_DRIVE_RANGE`|
|native/rulebook/carrier_moves.py|231|`drive *= 1. + TRUCK_DRIVE_RANGE * (skill - .7)`|
|native/rulebook/carrier_moves.py|232|`won = drive > defence and forward > 0.`|
|native/rulebook/carrier_moves.py|236|`m.c3_note(tick, 'truck_broken' if won else 'truck_stopped', rule='RB-3.18',`|
|native/prism_motion.py|1|`"""Physical execution of PRISM carrier maneuvers."""`|
|native/prism_motion.py|5|`DODGE_GAIN = .5`|
|native/prism_motion.py|6|`GRIP_SWITCH_RETENTION = .75`|
|native/prism_motion.py|7|`STIFF_ARM_IMPULSE_RANGE = .5`|
|native/prism_motion.py|8|`TRUCK_DRIVE_RANGE = .5`|
|native/prism_motion.py|9|`STRETCH_REACH_RANGE = .18`|
|native/prism_motion.py|10|`LATE_RESPONSE_RANGE = .65`|
|native/prism_motion.py|11|`SPIN_SPEED_LOSS = .2`|
|native/prism_motion.py|12|`HURDLE_JUMP_FRACTION = .36`|
|native/prism_motion.py|16|`if intent.aim is None:`|
|native/prism_motion.py|18|`technique = intent.technique`|
|native/prism_motion.py|20|`skill = player.native_registry[technique]`|
|native/prism_motion.py|21|`dx, dy = intent.aim[0]-player.x, intent.aim[1]-player.y`|
|native/prism_motion.py|22|`if technique == 'hurdle':`|
|native/prism_motion.py|23|`player.vz = sqrt(2 * gravity * player.a.jump_height * HURDLE_JUMP_FRACTION * skill)`|
|native/prism_motion.py|26|`elif technique == 'spin':`|
|native/prism_motion.py|27|`loss = 1 - SPIN_SPEED_LOSS * (1 - skill)`|
|native/prism_motion.py|30|`dx *= .75 + .25 * skill`|
|native/prism_motion.py|32|`dy *= 1. + DODGE_GAIN * (skill - .7)`|
|native/prism_motion.py|36|`return (min(99.,max(1.,aim[0])),min(99.,max(1.,aim[1])))`|
|native/prism_motion.py|40|`from .prism_registry import AVERAGE`|
|native/prism_motion.py|41|`return 1. + LATE_RESPONSE_RANGE * (AVERAGE - player.native_registry['reflex'])`|
|native/prism_motion.py|45|`return player.a.reach * (hand_fraction - STRETCH_REACH_RANGE * (1 - player.a.ball_handling))`|
|core_src/match.py|1065|`"""Restraint on an action in preparation, 0..1: grip weighted by hold region and action. An upper hold bears on hand`|
|core_src/match.py|1067|`A=self.assume;rho=0.`|
|core_src/match.py|1069|`if h['target']==p.id and h['g']>0:`|
|core_src/match.py|1073|`rho=max(rho,min(1.,h['g']/A['arm_pin_grip'])if self.c3c and h['region']=='upper'and kind!='kick'else w*h['g'])`|
|core_src/match.py|1074|`return min(1.,rho)`|
|core_src/match.py|1192|`"""One athlete's own propulsion for a substep: velocity change only, with the ordinary acceleration, braking and turning limits.`|
|core_src/match.py|1193|`No speed ceiling near opponents. A defender with an established hold brakes; one still gaining it matches the carrier.`|
|core_src/match.py|1196|`s=self.s;A=self.assume;dx,dy=p.target[0]-p.x,p.target[1]-p.y;d=math.hypot(dx,dy)`|
|core_src/match.py|1197|`maxspeed,tol,near=self.c3_cache[p.id];brk=p.a.braking;vx,vy=p.vx,p.vy;sp=math.hypot(vx,vy)`|
|core_src/match.py|1198|`speed=min(maxspeed,math.sqrt(2*brk*d))if d>=.08 else 0.`|
|core_src/match.py|1199|`if d>0:desx,desy=dx/d*speed,dy/d*speed`|
|core_src/match.py|1200|`else:desx=desy=0.`|
|core_src/match.py|1201|`prop=1.;hold=None`|
|core_src/match.py|1206|`elif is_carrier and h['target']==p.id and h['region']=='lower':prop=min(prop,1-A['lower_hold_leg_factor']*h['g'])`|
|core_src/match.py|1210|`cs=math.hypot(carrier.vx,carrier.vy);f=min(1.,maxspeed/cs)if cs>0 else 0.;desx,desy=carrier.vx*f,carrier.vy*f`|
|core_src/match.py|1211|`elif hold['g']>=A['tackle_grip_threshold']and not(self.c3_fix_drive is not None and self.c3_fix_drive<0):`|
|core_src/match.py|1214|`hold['drive']=clamp(hold.get('drive',0.)+(10. if hold['excess']<.05 else-25.)*dt,0.,1.)if self.c3_fix_drive is None else max(0.,self.c3_fix_drive)`|
|core_src/match.py|1215|`f=max(0.,sp-hold['drive']*brk*dt)/sp if sp>0 else 0.;desx,desy=vx*f,vy*f`|
|core_src/match.py|1216|`elif self.c3_fix_drive is not None and self.c3_fix_drive<0:desx,desy=vx,vy`|
|core_src/match.py|1218|`cs=math.hypot(carrier.vx,carrier.vy);f=min(1.,maxspeed/cs)if cs>0 else 0.;desx,desy=carrier.vx*f,carrier.vy*f`|
|core_src/match.py|1220|`dec=p.a.decision_speed;worst=0.;behind=A['c3_follow_distance']`|
|core_src/match.py|1221|`for sweep in range(3):`|
|core_src/match.py|1227|`if dist<=0:continue`|
|core_src/match.py|1229|`if behind and qdx*q.facing[0]+qdy*q.facing[1]>self.e.blind_cos*dist:`|
|core_src/match.py|1235|`away=max(0.,q.vx*ex+q.vy*ey);bd=brk*dt;allow=math.sqrt(bd*bd+2*brk*max(0.,dist-rsum-.5+away*away/(2*q.a.braking)))-bd;cut=desx*ex+desy*ey-allow`|
|core_src/match.py|1236|`if sweep==0:`|
|core_src/match.py|1238|`if over>worst:worst=over;wx,wy=ex,ey`|
|core_src/match.py|1240|`closing=(desx-q.vx)*ex+(desy-q.vy)*ey;vmax=tol/own;cut=0.`|
|core_src/match.py|1241|`if closing>vmax and dist-rsum<(closing*closing-vmax*vmax)/(2*brk)+closing*dec+.5:`|
|core_src/match.py|1243|`if cut>1e-9:desx-=ex*cut;desy-=ey*cut;again=True`|
|core_src/match.py|1245|`if worst>0:`|
|core_src/match.py|1248|`if self.native_edge_update(p,dt,live,desx,desy,p.a.acceleration*(.55+.45*p.fatigue)*prop):return`|
|core_src/match.py|1250|`if sp>1:`|
|core_src/match.py|1251|`accel=(p.a.acceleration*(.55+.45*p.fatigue)*prop)if desx*desx+desy*desy>sp*sp else brk`|
|core_src/match.py|1253|`side=dvx*nx+dvy*ny;side=turn if side>turn else-turn if side<-turn else side`|
|core_src/match.py|1254|`lo=-brk*dt;hi=accel*dt;along=hi if along>hi else lo if along<lo else along`|
|core_src/match.py|1258|`if dv>0:`|
|core_src/match.py|1259|`accel=(p.a.acceleration*(.55+.45*p.fatigue)*prop)if desx*desx+desy*desy>sp*sp else brk`|
|core_src/match.py|1260|`scale=min(1,accel*dt/dv);p.vx=vx+dvx*scale;p.vy=vy+dvy*scale`|
|core_src/match.py|1487|`the drift after which the first athlete's balance load reached 1 (1 if nobody's did). When f < 1 the changes this kick made to`|
|core_src/match.py|1489|`s=self.s;A=self.assume;down=self.c3_down;t=t0+dt;start_ms=now0+t0*1000;end_ms=now0+t*1000`|
|core_src/match.py|1492|`if windup is not None and windup[1]=='kick':windup=None`|
|core_src/match.py|1493|`effort=self.c3_escape_effort(car,windup)if self.c3c and car is not None and car.id not in down else 0.`|
|core_src/match.py|1494|`share=self.c4a_shares(car,cpairs,inreach,start_ms,down)if effort>0 else{}`|
|core_src/match.py|1517|`if start_ms<off+1000*d_.a.decision_speed-1e-6:continue`|
|core_src/match.py|1520|`hd=self.c3_holds[key]={'actor':d_.id,'target':car.id,'g':0.,'region':region,'start':start_ms,'reach_ms':0.,'peak':0.,'impulse':0.,'excess':0.,'force':0.,'slip':0.}`|
|core_src/match.py|1521|`self.stats['c3_holds_started']+=1`|
|core_src/match.py|1522|`self.c3_note(t0,'engagement','6.1–6.4',actor=d_.id,target=car.id,kind='tackle')`|
|core_src/match.py|1523|`self.c3_note(t0,'c3_hold_start',actor=d_.id,target=car.id,region=region,release_preparation_observed=seen is True,start_ms=round(start_ms,3),**({'pass_open_observed':seen=='pass_open'}if self.c3c else{}),**({'in_defended_zone_observed':seen=='in_defended_zone'}if self.assume['c3_region_policy']==2 else{}),**({'ms_since_his_last_hold_was_thrown_off':round(start_ms-off,3)}if off is not None else{}))`|
|core_src/match.py|1526|`slip=norm(max(0.,sep),tan)`|
|core_src/match.py|1530|`align=.5+.5*max(0.,d_.facing[0]*ex+d_.facing[1]*ey)`|
|core_src/match.py|1531|`gain=A['grip_gain_per_s']*(.5+d_.a.tackling)*(.6+.4*d_.fatigue)*align`|
|core_src/match.py|1532|`loss=A['grip_resist_per_s']*(.5+car.a.contact_resistance)+A['grip_slip_per_s']*slip/A['grip_slip_ref_mps']+A['grip_overload_per_s']*hd['excess']`|
|core_src/match.py|1533|`if self.c3c and effort>0:`|
|core_src/match.py|1543|`legs=1-A['lower_hold_leg_factor']*hd['g']if hd['region']=='lower'else 1.`|
|core_src/match.py|1544|`sh=share.get(d_.id,1.)if share else 1.;hd['share']=sh;hd['share_ms']=hd.get('share_ms',0.)+sh*dt*1000`|
|core_src/match.py|1545|`pry=sh*effort*A['escape_force_N']*(.5+car.a.strength)*(.6+.4*car.fatigue)*(.5+car.a.balance)*max(0.,1-B0[car.id])*legs`|
|core_src/match.py|1546|`work=A['grip_overload_per_s']*pry/(A['grip_force_N']*(.5+d_.a.strength))`|
|core_src/match.py|1547|`loss+=work;hd['break_rate']=work;hd['escape_ms']=hd.get('escape_ms',0.)+dt*1000;hd['pry_N']=pry;hd['pry_t0']=t0`|
|core_src/match.py|1556|`tear=A['grip_overload_per_s']*max(0.,pry/(A['grip_force_N']*(.5+d_.a.strength))-1.);hd['tear_rate']=tear`|
|core_src/match.py|1557|`else:hd['break_rate']=0.;tear=0.`|
|core_src/match.py|1560|`if tear>0:`|
|core_src/match.py|1562|`if a_<0:tz=0. if g0<=0 else math.log(1.-g0*k/a_)/k`|
|core_src/match.py|1563|`if tz is not None and tz<=dt:`|
|core_src/match.py|1566|`hd['g']=0.;hd['reach_ms']+=tz*1000;self.stats['c3_hold_ms']+=tz*1000;hd['escape_ms']-=(dt-tz)*1000;prior.pop()`|
|core_src/match.py|1567|`if'share_ms'in hd:hd['share_ms']-=hd['share']*(dt-tz)*1000`|
|core_src/match.py|1569|`hd['g']=max(0.,geq+(g0-geq)*math.exp(-k*dt))`|
|core_src/match.py|1570|`else:geq=gain/k if k>0 else 0.;hd['g']=geq+(hd['g']-geq)*math.exp(-k*dt)`|
|core_src/match.py|1571|`if self.c3c and hd['break_rate']>0 and prior[-1][0]>=A['tackle_grip_threshold']>hd['g']:broken.append((hd,d_))`|
|core_src/match.py|1572|`hd['peak']=max(hd['peak'],hd['g']);hd['reach_ms']+=dt*1000;hd['slip']=slip`|
|core_src/match.py|1573|`self.stats['c3_hold_ms']+=dt*1000`|
|core_src/match.py|1577|`if hd['mode']=='contain'and hd['g']>=A['tackle_grip_threshold']:`|
|core_src/match.py|1579|`if not hd.get('contain_ms'):self.stats['c3_containments']+=1;self.c3_note(t0,'c3_containment',rule='C3b-2',actor=d_.id,target=car.id,grip=round(hd['g'],4),zone_remaining_ms=self.c3_zone_left(car))`|
|core_src/match.py|1580|`hd['contain_ms']=hd.get('contain_ms',0.)+dt*1000`|
|core_src/match.py|1583|`rate=.12*d_.a.tackling*(1-car.a.ball_handling*.6);lam=-math.log(max(1e-12,1-.1*rate))/.1;smod=None`|
|core_src/match.py|1587|`pin=min(1.,hd['g']/A['arm_pin_grip']);smod={'modifier':round(1+(A['strip_in_motion_factor']-1)*pin,4),'pin':round(pin,4),'holder':d_.id,'action':windup[1],'stalled_ms':round(self.c3_stall.get(car.id,0.),1)};lam*=smod['modifier']`|
|core_src/match.py|1588|`hd['pin_ms']=hd.get('pin_ms',0.)+dt*1000;hd['pin_peak']=max(hd.get('pin_peak',0.),pin);hd['smod_peak']=max(hd.get('smod_peak',1.),smod['modifier']);hd['pin_now']=dt*1000`|
|core_src/match.py|1589|`else:hd['pin_now']=0.`|
|core_src/match.py|1590|`lam*=self.rb318_strip_multiplier(car,end_ms)*(.35 if getattr(getattr(car,'native_intent',None),'contact',None)=='brace' else 1.)`|
|core_src/match.py|1592|`if strip_by is None and not self.c3_no_strip and self.rng['contact'].random()<1-math.exp(-lam*dt):strip_by=d_;strip_w=smod`|
|core_src/match.py|1595|`n=len(active);mc=car.a.mass;P=[[0.,0.]for _ in active];caps=[hd['g']*A['grip_force_N']*(.5+d_.a.strength)*dt for hd,d_ in active]`|
|core_src/match.py|1596|`for _ in range(4):`|
|core_src/match.py|1600|`tx,ty=P[i][0]+px,P[i][1]+py;mag=norm(tx,ty)`|
|core_src/match.py|1601|`if mag>caps[i]:`|
|core_src/match.py|1602|`c=caps[i]/mag if mag>0 else 0.;tx,ty=tx*c,ty*c`|
|core_src/match.py|1603|`imp.append((tx-P[i][0],ty-P[i][1]));P[i]=[tx,ty]`|
|core_src/match.py|1606|`H=car.a.height;w=A['base_half_width_frac']*H`|
|core_src/match.py|1608|`mag=norm(*P[i]);F=mag/dt;hd['force']=F;hd['last_impulse']=mag;hd['last_P']=(P[i][0],P[i][1])`|
|core_src/match.py|1612|`hd['excess']=want/(A['grip_overload_time_s']*A['grip_force_N']*(.5+d_.a.strength))`|
|core_src/match.py|1613|`lever=(A['hold_height_upper_frac']if hd['region']=='upper'else A['hold_height_lower_frac'])*H`|
|core_src/match.py|1617|`Md=F*A['hold_height_upper_frac']*d_.a.height/(d_.a.mass*A['gravity']*A['base_half_width_frac']*d_.a.height)`|
|core_src/match.py|1623|`thr=A['tackle_grip_threshold'];held=[(hd,d_)for hd,d_ in active if hd['g']>=thr];des=self.c3_descent.get(car.id)`|
|core_src/match.py|1626|`des=self.c3_descent[car.id]={'since':start_ms,'support':0.};self.stats['c3_descents_attempted']+=1`|
|core_src/match.py|1627|`self.c3_note(t0,'c3_descent_start',rule='C3b-3',player=car.id,zone_remaining_ms=self.c3_zone_left(car),holders=[{'player':d_.id,'grip':round(hd['g'],4),'mode':hd.get('mode')}for hd,d_ in held])`|
|core_src/match.py|1631|`sup=min(1.,sum(hd['g']*A['grip_force_N']*(.5+d_.a.strength)for hd,d_ in active if hd.get('mode')=='contain')/(car.a.mass*A['gravity']))`|
|core_src/match.py|1632|`des['support']=sup;self.c3_add(car,('descent',car.id),(1-sup)/A['descent_time_s']*dt,True,start_ms)`|
|core_src/match.py|1634|`f=1.;first=[]`|
|core_src/match.py|1637|`if B>=1:`|
|core_src/match.py|1638|`b0=B0[p.id];fp=clamp((1-b0)/(B-b0),0.,1.)if b0<1 and B>b0 else 0.`|
|core_src/match.py|1639|`if fp<f-1e-12:f=fp;first=[p]`|
|core_src/match.py|1640|`elif fp<=f+1e-12:first.append(p)`|
|core_src/match.py|1647|`self.stats['c3_grips_broken']+=1;self.c3_note(t,'c3_grip_broken',rule='C3c-4',actor=d_.id,target=car.id,region=hd['region'],peak_grip=round(hd['peak'],4),grip=round(hd['g'],4),hold_ms=round(end_ms-hd['start'],1),`|
|core_src/match.py|1648|`escape_ms=round(hd.get('escape_ms',0.),1),break_rate_per_s=round(hd.get('break_rate',0.),3),prying_force_N=round(hd.get('pry_N',0.),1),carrier_balance_load=round(B0[car.id],4),holder_mode=hd.get('mode'));hd['broken']=hd.get('broken',0)+1`|
|core_src/match.py|1650|`if strip_w is not None:self.stats['c3_strips_in_wind_up']+=1;self.c3_note(t,'c3_strip_in_wind_up',rule='C3c-1',actor=strip_by.id,target=car.id,**{k:v for k,v in strip_w.items()if k!='holder'})`|
|core_src/match.py|1651|`self.c3_events.append(Event('strip',strip_by.id,car.id,{'control_witness':s.ball.version,'c3':True},at=self.c3_at(t)));self.c3_lost='strip';self.stats['c3_strips_scheduled']+=1`|
|core_src/match.py|1653|`if k2[1]==car.id:self.c3_end_hold(k2,'strip',end_ms,t)`|
|core_src/match.py|1654|`return 1.,('strip',t)`|
|core_src/match.py|1655|`return 1.,None`|
|core_src/match.py|1656|`if strip_by is not None:self.stats['c3_strips_overtaken_by_grounding']+=1`|
|core_src/match.py|1658|`if f<1:`|
|core_src/match.py|1663|`vx0,vy0=pre[p.id][3],pre[p.id][4];p.vx=vx0+f*(p.vx-vx0);p.vy=vy0+f*(p.vy-vy0)`|
|core_src/match.py|1665|`hd['g']=g_was+f*(hd['g']-g_was);hd['peak']=max(peak_was,hd['g']);hd['reach_ms']-=(1-f)*dt*1000;self.stats['c3_hold_ms']-=(1-f)*dt*1000`|
|core_src/match.py|1666|`if(hd.get('pry_t0')==t0 if self.assume['escape_allocation']else hd.get('break_rate')):`|
|core_src/match.py|1667|`hd['escape_ms']-=(1-f)*dt*1000`|
|core_src/match.py|1668|`if'share_ms'in hd:hd['share_ms']-=hd['share']*(1-f)*dt*1000`|
|core_src/match.py|1669|`if hd.get('pin_now'):hd['pin_ms']-=(1-f)*dt*1000`|
|core_src/match.py|1673|`v=was.get(k,0.)+f*(end.get(k,0.)-was.get(k,0.))`|
|core_src/match.py|1674|`if v>0:mix[k]=v`|
|core_src/match.py|1679|`if tz<=f*dt:self.c3_throw_off(z,car,B0[car.id],t0,start_ms)`|
|core_src/match.py|1680|`else:hd['g']=max(0.,geq+(g0-geq)*math.exp(-k*f*dt));hd['reach_ms']+=(f*dt-tz)*1000;self.stats['c3_hold_ms']+=(f*dt-tz)*1000;hd['escape_ms']+=(f*dt-tz)*1000`|
|core_src/match.py|1681|`if'share_ms'in hd and tz>f*dt:hd['share_ms']+=hd['share']*(f*dt-tz)*1000`|
|core_src/match.py|1683|`hd['impulse']+=f*hd['last_impulse'];px,py=f*hd['last_P'][0],f*hd['last_P'][1]`|
|core_src/match.py|1684|`self.c3_push(car,px/car.a.mass,py/car.a.mass,d_.id,now0+te*1000);self.c3_push(d_,-px/d_.a.mass,-py/d_.a.mass,car.id,now0+te*1000)`|
|core_src/match.py|1685|`for p in first:self.c3_ground(p,car,self.c3_bal(p),te,now0+te*1000,back)`|
|core_src/match.py|1775|`s=self.s;w=self.assume['descent_window_s']`|
|core_src/match.py|1776|`if w<=0 or not self.e.c2_tackles or s.tackle_count!=0:return False`|
|core_src/match.py|1778|`return left is not None and left<=1000*w`|
|core_src/match.py|1786|`"""C3b: an imposed-velocity record can never be larger than the velocity the athlete actually still has in its direction.`|
|core_src/match.py|1787|`Whatever took that velocity away (his own braking, a later collision, sliding on the ground, a restart placement that stood`|
|core_src/match.py|1792|`ex=ox+sum(e[1]for e in fresh);ey=oy+sum(e[2]for e in fresh);mag=math.hypot(ex,ey)`|
|core_src/match.py|1793|`if mag<1e-12:p.c3_ext=None;return`|
|core_src/match.py|1794|`cap=max(0.,(p.vx*ex+p.vy*ey)/mag)`|
|core_src/match.py|1795|`if cap>=mag:return`|
|core_src/match.py|1796|`if cap<=1e-9:p.c3_ext=None;return`|
|core_src/match.py|1852|`def c3_contact_kick(self,pairs,group,car,t,now0,TOL,eps,scale):`|
|core_src/match.py|1854|`impulse for a braced athlete, and a balance shock from each athlete's own velocity change. Legal responsibility is a separate`|
|core_src/match.py|1857|`s=self.s;A=self.assume;down=self.c3_down;now_ms=now0+t*1000;event=None;hit=[]`|
|core_src/match.py|1861|`if gap>A['rearm_gap_m']:self.c3_armed[key]=True`|
|core_src/match.py|1862|`if gap>TOL:continue`|
|core_src/match.py|1865|`if ex==ey==0:ex=1.`|
|core_src/match.py|1867|`if vn<=0:continue`|
|core_src/match.py|1871|`J=(1+(eps if armed and not truck else 0.))*vn/(1/ma+1/mb)`|
|core_src/match.py|1873|`a.vx+=dva[0];a.vy+=dva[1];b.vx+=dvb[0];b.vy+=dvb[1]`|
|core_src/match.py|1875|`self.c3_armed[key]=False;self.stats['c3_collisions']+=1;hit+=[a.id,b.id]`|
|core_src/match.py|1877|`ground=[0.,0.]`|
|core_src/match.py|1878|`for i,(p,q,dv,sgn)in enumerate(((a,b,dva,1),(b,a,dvb,-1))):`|
|core_src/match.py|1879|`facing=(p.facing[0]*ex+p.facing[1]*ey)*sgn`|
|core_src/match.py|1880|`if norm(p.vx-dv[0],p.vy-dv[1])<A['brace_speed_mps']and facing>0:`|
|core_src/match.py|1882|`if need>0:`|
|core_src/match.py|1883|`c=take/need;p.vx-=dv[0]*c;p.vy-=dv[1]*c;ground[i]=take`|
|core_src/match.py|1884|`if i==0:dva=(dva[0]*(1-c),dva[1]*(1-c))`|
|core_src/match.py|1885|`else:dvb=(dvb[0]*(1-c),dvb[1]*(1-c))`|
|core_src/match.py|1886|`sa=norm(*dva)/(A['shock_speed_mps']*(.5+a.a.balance));sb=norm(*dvb)/(A['shock_speed_mps']*(.5+b.a.balance))`|
|core_src/match.py|1901|`ox+=e[1];oy+=e[2]`|
|core_src/match.py|1902|`if e[3]not in by:by.append(e[3])`|
|core_src/match.py|1903|`w=min(max(0.,u),max(0.,ox*sx+oy*sy));own=max(0.,u)-w;init=own>1e-9;share=min(1.,own/vn);material=felt*share>=floor`|
|core_src/match.py|1905|`rec={'player':p.id,'on':q.id,'kind':kind,'own_approach_mps':round(u,3),'share_of_closing':round(u/vn,3),'driven_approach_mps':round(w,3),'voluntary_approach_mps':round(own,3),`|
|core_src/match.py|1906|`'own_part_of_shock':round(felt*share,4),'initiated':init,'material':material,'classification':why}`|
|core_src/match.py|1907|`if self.c3c:rec['bearing_from_facing_deg']=round(math.degrees(math.acos(clamp(-(sx*q.facing[0]+sy*q.facing[1])/max(1e-9,math.hypot(*q.facing)),-1.,1.))),2)`|
|core_src/match.py|1910|`if excused:rec['not_sanctioned']='no_time_to_avoid';self.stats['c3_unavoidable_contacts']+=1`|
|core_src/match.py|1912|`rec['foul']=why;self.stats['c3_contact_fouls']+=1;event=('foul',t)`|
|core_src/match.py|1913|`self.c3_events.append(Event('foul',p.id,q.id,{'reason':why,'major':why in('contact_speed','dangerous_surface','ineligible_contact'),'danger':why in('contact_speed','dangerous_surface','ineligible_contact')},at=self.c3_at(t)))`|
|core_src/match.py|1914|`elif not legal and w>0 and felt*min(1.,max(0.,u)/vn)>=floor:`|
|core_src/match.py|1916|`rec['not_sanctioned']='carried_by_another_contact';rec['driven_by']=sorted(set(by)&#124;set(src));self.stats['c3_unavoidable_contacts']+=1`|
|core_src/match.py|1918|`self.c3_blocks.append((p.id,q.id,int(now_ms)));self.c3_note(t,'engagement','6.1–6.4',actor=p.id,target=q.id,kind='block')`|
|core_src/match.py|1920|`witness.append(rec);imposed.append((p,dv,1-share,q.id))`|
|core_src/match.py|1922|`for p,dv,part,by in imposed:self.c3_push(p,dv[0]*part,dv[1]*part,by,now_ms)`|
|core_src/match.py|1923|`self.c3_add(a,('shock',b.id),0. if truck and a is car else sa,lawful[b.id],now_ms);self.c3_add(b,('shock',a.id),0. if truck and b is car else sb,lawful[a.id],now_ms)`|
|core_src/match.py|1924|`self.c3_note(t,'c3_collision',a=a.id,b=b.id,t_ms=round(now_ms,3),closing_mps=round(vn,3),impulse_Ns=round(J,1),dv_a=round(norm(*dva),3),dv_b=round(norm(*dvb),3),`|
|core_src/match.py|1925|`shock_a=round(sa,4),shock_b=round(sb,4),ground_impulse_a=round(ground[0],1),ground_impulse_b=round(ground[1],1),carrier=cid,responsibility=witness)`|
|core_src/match.py|1930|`if dist<R-TOL:`|
|core_src/match.py|1932|`if ex==ey==0:ex=1.`|
|core_src/match.py|1934|`a.x-=ex*over*wa;a.y-=ey*over*wa;b.x+=ex*over*(1-wa);b.y+=ey*over*(1-wa)`|
|core_src/match.py|1938|`fall=[p for p in group if p.id in hit and p.id not in down and self.c3_bal(p)>=1]`|
|core_src/match.py|1941|`self.c3_ground(p,car,self.c3_bal(p),t,now_ms,0.);event=('grounding',t)`|
|core_src/match.py|1945|`A=self.assume;leg=1.`|
|core_src/match.py|1946|`if p.id in self.c3_descent:return 0.`|
|core_src/match.py|1948|`if h['target']==p.id and h['region']=='lower':leg=min(leg,1-A['lower_hold_leg_factor']*h['g'])`|
|core_src/match.py|1949|`return A['balance_recovery_per_s']*(.5+p.a.balance)*leg`|
|core_src/match.py|2561|`RATED_ATTRIBUTES = ('strength', 'agility', 'endurance', 'balance',`|
|native/rules.py|230|`if not witnessed and not self.contact_legal(a,t,'tackle')[0]:return False`|
|native/rules.py|234|`self.emit('tackle_count','native',actor=actor,target=target,count_to=count+1)`|
|native/rules.py|235|`if count==0:`|
|native/rules.py|237|`if abs(gx-x)<10:x=gx-sg*10`|
|native/rules.py|238|`s.tackle_count=1`|
|native/rules.py|240|`s.tackle_count=1;r.rs.update(snapper=target,tackler=actor)`|
|native/rules.py|241|`elif count+1<tackle_limit:`|
|native/rules.py|242|`s.tackle_count=count+1`|
|native/rules.py|244|`s.tackle_count=count+1;r.rs.update(snapper=target,tackler=actor)`|
|native/rules.py|246|`self.award(a.team,x,y,'second_tackle' if tackle_limit==2 else 'nth_tackle',`|
