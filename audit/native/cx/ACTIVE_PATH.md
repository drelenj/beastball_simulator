# Code-object census

cProfile.getstats uses the interpreter profile hook and live code objects. F1/F2 are FINAL5_K10, E1/E2 are FINAL4_K10_ATLAS_EB7. The number is co_firstlineno. Counts include recursive calls. Equal triples are summed, including generated constructors with identical names. All third-party, VM and builtin entries remain in data/profile0–3.json. Classifications group each body once by its main job. Read core_src lines only against patched_core_FINAL5.

Switch key per row records the configurations in which it ran. Both means at least one of each. A sample-only hit cannot establish switch necessity. Entry points and helpers inherit caller guards. The last column adds directly referenced switches found in the body.

F = blitz_freeze_budget, blitz_release_budget, blitz_impact_cost, blitz_team_immunity, blitz_draw_limit, blitz_arrow_lead, blitz_shadow_price, blitz_archery_agents, blitz_period_refund, blitz_stretch_crossing, blitz_recovery_aim, sustained_block, lane_plays, lane_reading, quick_game, contact_layer, read_handoff, read_staging_stride

E = blitz_freeze_budget, blitz_release_budget, blitz_impact_cost, blitz_team_immunity, blitz_draw_limit, blitz_arrow_lead, blitz_shadow_price, blitz_archery_agents, blitz_period_refund, blitz_stretch_crossing, blitz_recovery_aim, sustained_block, lane_plays, lane_reading, quick_game, contact_layer, read_handoff, play_calls, playbook2, playbook3, playbook4, playbook22, zone_pursuit, playbook22_attacks, atlas_adaptive, atlas_eb, atlas_eb3, atlas_eb4, atlas_eb5, atlas_eb6, playbook22_attacks_v2, read_staging_stride, open_menu, reach_by_ability, throw_speed_search, stride_as_value

E effective flags, including inherited settings = abort_wrap, active_reflex_observers, archer_cycle, arrival_lane, atlas_adaptive, atlas_eb, atlas_eb3, atlas_eb4, atlas_eb5, atlas_eb6, blitz_archery_agents, blitz_arrow_lead, blitz_draw_limit, blitz_freeze_budget, blitz_impact_cost, blitz_period_refund, blitz_recovery_aim, blitz_release_budget, blitz_shadow_price, blitz_stretch_crossing, blitz_team_immunity, boundary_cross_y, braking, cadence, carrier_boundary, carry_value, contact_layer, defender_baseline, edge_aim, edge_brake, edge_control, edge_turn, endline_held_ball, fatigue_rotation, field_interrupt, frame_freshness, keeper_deadline, keeper_interrupt, keeper_menu, keeper_settle, lane_plays, lane_reading, mouth_boundary, movement_clock, neutral_snap_hold, open_menu, pass_signal, pass_speed, planning_speed, play_calls, playbook2, playbook22, playbook22_attacks, playbook22_attacks_v2, playbook3, playbook4, projected_beliefs, quick_game, rb319_ball_in_play_enabled, rb320_exact_bounce, rb321_ball_material_enabled, rb332_boundary_guard, rb332_carry_finish, rb332_fresh_takedown, rb332_pass_clearance, rb3_carrier_moves_enabled, rb3_handoff_block_enabled, reach_by_ability, read_handoff, read_staging_stride, sideline_held_ball, stretch_range, stride_as_value, sustained_block, takedown_gate, throw_speed_search, universal_set_speed, universal_unset, zone_pursuit

F effective flags, including inherited settings = abort_wrap, active_reflex_observers, archer_cycle, arrival_lane, blitz_archery_agents, blitz_arrow_lead, blitz_draw_limit, blitz_freeze_budget, blitz_impact_cost, blitz_period_refund, blitz_recovery_aim, blitz_release_budget, blitz_shadow_price, blitz_stretch_crossing, blitz_team_immunity, boundary_cross_y, braking, cadence, carrier_boundary, carry_value, contact_layer, defender_baseline, edge_aim, edge_brake, edge_control, edge_turn, endline_held_ball, fatigue_rotation, field_interrupt, frame_freshness, keeper_deadline, keeper_interrupt, keeper_menu, keeper_settle, lane_plays, lane_reading, mouth_boundary, movement_clock, neutral_snap_hold, pass_signal, pass_speed, planning_speed, projected_beliefs, quick_game, rb319_ball_in_play_enabled, rb320_exact_bounce, rb321_ball_material_enabled, rb332_boundary_guard, rb332_carry_finish, rb332_fresh_takedown, rb332_pass_clearance, rb3_carrier_moves_enabled, rb3_handoff_block_enabled, read_handoff, read_staging_stride, sideline_held_ball, stretch_range, sustained_block, takedown_gate, universal_set_speed, universal_unset

|Subsystem|Unique triples|F1 calls|F2|E1|E2|
|---|---|---|---|---|---|
|Ball flight and material|22|2447465|2497378|3318580|3538989|
|Catch and transfer|22|800218|793146|1709577|1730106|
|Coaching and ATLAS|136|2|2|2686395|2969601|
|Cognition / archer_cycle|2|20167|20015|21673|22645|
|Cognition / blitz_archery|9|253824|254767|265538|269889|
|Cognition / cognition|39|47746248|48736485|54708776|55839429|
|Cognition / cognition_rb3|79|8502273|8132258|12046383|12558862|
|Cognition / cognition_v3|22|388250|376370|959601|1126497|
|Cognition / contact_layer|17|1442653|1503511|1413479|1436744|
|Cognition / core|1|13048|13261|9828|9970|
|Cognition / emergence_intents|5|403096|404868|470947|462344|
|Cognition / individuation|5|983167|991453|1089232|1121289|
|Cognition / paired_policy|12|2380178|2375203|3064249|3242511|
|Cognition / pass_range|2|94445|93522|64140|68662|
|Cognition / play_options|31|54262|54022|180161|186948|
|Cognition / positioning|2|3333759|3390436|3557199|3518154|
|Cognition / prism_core|50|6329430|6432646|6569996|6624413|
|Cognition / prism_registry|8|11512802|11756583|12512071|12957760|
|Cognition / read_handoff|57|1108420|1098247|1250986|1324278|
|Cognition / throw_search|13|0|0|1769318|1877474|
|Cognition / throw_speed|4|18364|18268|236187|251883|
|Cognition / turnovers|11|30064680|30526562|112463039|119491807|
|Contact and blocking|72|14716508|16187160|16330244|15790334|
|Fatigue and rotation|40|13679841|13596038|14743530|15195571|
|Generated / unattributed|9|23533797|23858310|26233792|27285593|
|Locomotion and body|78|26055050|27228867|29756762|29409936|
|Observation construction|29|996270|993484|1017610|1061837|
|Orchestration and records|264|109591502|110400339|130911774|134232766|
|Perception and memory|40|2942770|2934528|3028248|3131755|
|Restarts|57|831582|867349|1057201|1277271|
|Rules and referee|188|36127555|36122354|36797165|36872239|
|Substrate and installers|11|11|11|11|11|

## Never-called comparison

Compare function names within the same file as the lead. F1 intersects the reported negatives below. The other column is new coverage outside F1. Test-only bodies and unobserved historical policy paths have no transfer presumption. Substrate code keeps its original filename. Replacement lambdas count under their installing file even when an old method has the same purpose.

|File|Lead absent|Seen F1|New F2/E|
|---|---|---|---|
|core_src/match.py|63|—|—|
|core_src/engine.py|97|—|end_flight|
|core_src/geometry.py|11|—|—|
|native/port.py|5|—|—|
|native/prism_motion.py|0|—|—|
|native/contact_layer.py|0|—|—|
|native/individuation.py|2|—|—|
|native/rulebook/port.py|2|—|—|

The 180 name-level negatives agree for F1. The only additional hit is patched engine.end_flight at line 1424, once in F2. That is resolution of an outstanding clock-finishing flight. It is event dependent and needs no switch difference. Pocket overrides remain attributed to their actual installing modules.

## Ball flight and material

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`core_src/engine.py:1424 end_flight`|0|1|0|0|F||
|`core_src/geometry.py:40 ballistic`|43|38|33|43|Both||
|`core_src/geometry.py:55 launch_for`|1390|1352|3089|4201|Both||
|`core_src/match.py:1356 c3_free`|655138|632729|700352|747610|Both|braking|
|`core_src/match.py:1389 c3_fly`|1475|1615|319|392|Both||
|`core_src/match.py:2079 advance_ball`|28206|28003|29554|29649|Both||
|`core_src/match.py:2308 fly_on`|86|63|181|172|Both||
|`native/port.py:263 platform_motor`|62354|61779|68782|72433|Both||
|`native/port.py:676 ball_motor`|62230|61666|68642|72312|Both|field_interrupt, keeper_interrupt, pass_signal, pass_speed|
|`native/rulebook/ball_material.py:19 params`|2|2|2|2|Both||
|`native/rulebook/ball_material.py:23 fly`|1471592|1547388|1826002|1950852|Both||
|`native/rulebook/ball_material.py:72 path`|7275|7595|9260|9985|Both||
|`native/rulebook/ball_material.py:85 launch_for`|1390|1352|11563|12385|Both||
|`native/rulebook/ball_material.py:95 miss`|59770|58136|491756|528332|Both||
|`native/rulebook/ball_material.py:124 _between`|4|4|4|4|Both||
|`native/rulebook/ball_material.py:129 match_patches`|1|1|1|1|Both||
|`native/rulebook/ball_material.py:147 geometry_patches`|1|1|1|1|Both||
|`native/rulebook/ball_material.py:167 enabled`|2|2|2|2|Both|rb321_ball_material_enabled|
|`native/rulebook/ball_material.py:177 rb321_fly`|9147|8938|15946|15185|Both||
|`native/rulebook/formation.py:410 advance_ball`|28206|28003|29554|29649|Both||
|`native/rulebook/port.py:425 archer_motor`|57490|57124|61330|63279|Both|archer_cycle|
|`native/rulebook/stats_ledger.py:189 close_flight`|1663|1586|2207|2500|Both||

## Catch and transfer

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`core_src/engine.py:186 acquire`|585|564|817|913|Both||
|`core_src/engine.py:281 touch`|78|57|180|170|Both||
|`core_src/engine.py:322 c4c2_touch`|78|57|180|170|Both||
|`core_src/engine.py:343 release`|395|371|656|716|Both||
|`core_src/match.py:382 c4c_due`|26375|26291|27009|27123|Both||
|`core_src/match.py:408 c4c_reach`|129|96|107|92|Both||
|`core_src/match.py:410 c4c_off`|18|6|18|15|Both||
|`core_src/match.py:2154 catch_contacts`|9147|8938|15946|15185|Both|pass_signal|
|`core_src/match.py:2180 window`|417617|408600|729891|694494|Both||
|`native/ladder.py:18 release_points`|304|213|456|493|Both||
|`native/ladder.py:25 catch_exponent`|41057|42945|347103|371489|Both||
|`native/ladder.py:29 catch_capacity`|43178|45039|299927|320148|Both||
|`native/ladder.py:58 release_listeners`|349|324|640|694|Both|field_interrupt, keeper_interrupt|
|`native/port.py:158 attr_release`|395|371|656|716|Both||
|`native/port.py:222 late_catch_gain`|1119|1035|1931|1873|Both||
|`native/port.py:651 own_release_ms`|254695|253493|276704|288724|Both||
|`native/reaction_clock.py:59 hands_delay`|3587|3694|5276|4767|Both||
|`native/rulebook/handoff_block.py:144 handoff_reason`|36|40|286|350|Both||
|`native/rulebook/handoff_block.py:221 execute_handoff`|18|20|141|175|Both|read_handoff|
|`native/rules.py:167 acquire`|585|564|817|913|Both||
|`native/rules.py:189 touch`|78|57|180|170|Both||
|`native/rules.py:195 release`|395|371|656|716|Both||

## Coaching and ATLAS

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/rulebook/adaptive.py:1 <module>`|0|0|1|1|E||
|`native/rulebook/adaptive.py:37 load`|0|0|1|1|E||
|`native/rulebook/adaptive.py:71 Posterior`|0|0|1|1|E||
|`native/rulebook/adaptive.py:82 weighted_mean`|0|0|379754|422436|E||
|`native/rulebook/adaptive.py:87 draw`|0|0|379568|422228|E||
|`native/rulebook/adaptive.py:92 update`|0|0|186|208|E||
|`native/rulebook/adaptive.py:97 rated_choice`|0|0|186|208|E||
|`native/rulebook/adaptive.py:102 name`|0|0|31526|35230|E||
|`native/rulebook/adaptive.py:106 AdaptiveCoach`|0|0|1|1|E||
|`native/rulebook/adaptive.py:107 __init__`|0|0|2|2|E||
|`native/rulebook/adaptive.py:115 concentration`|0|0|186|208|E||
|`native/rulebook/adaptive.py:126 choose`|0|0|186|208|E||
|`native/rulebook/adaptive.py:130 <genexpr>`|0|0|28761|32158|E||
|`native/rulebook/adaptive.py:134 cell`|0|0|759136|844456|E||
|`native/rulebook/adaptive.py:143 <genexpr>`|0|0|395238|439739|E||
|`native/rulebook/adaptive.py:144 <genexpr>`|0|0|395238|439739|E||
|`native/rulebook/adaptive.py:154 observe`|0|0|186|208|E||
|`native/rulebook/atlas.py:1 <module>`|0|0|1|1|E||
|`native/rulebook/atlas.py:12 PublicState`|0|0|1|1|E||
|`native/rulebook/atlas.py:29 Coach`|0|0|1|1|E||
|`native/rulebook/atlas.py:41 RandomCoach`|0|0|1|1|E||
|`native/rulebook/atlas.py:46 stream`|0|0|2|2|E||
|`native/rulebook/atlas.py:50 bucket`|0|0|435|485|E||
|`native/rulebook/atlas.py:55 <genexpr>`|0|0|168|160|E||
|`native/rulebook/atlas.py:60 public_state`|0|0|186|208|E||
|`native/rulebook/atlas.py:64 <genexpr>`|0|0|558|624|E||
|`native/rulebook/atlas.py:65 <genexpr>`|0|0|5022|5616|E||
|`native/rulebook/atlas.py:65 <lambda>`|0|0|4836|5408|E||
|`native/rulebook/atlas.py:68 <genexpr>`|0|0|186|208|E||
|`native/rulebook/atlas.py:69 <genexpr>`|0|0|192|224|E||
|`native/rulebook/atlas.py:70 <genexpr>`|0|0|5022|5616|E||
|`native/rulebook/atlas.py:73 next_restart`|0|0|92|103|E||
|`native/rulebook/atlas.py:84 end_reason`|0|0|61|78|E||
|`native/rulebook/atlas.py:98 Atlas`|0|0|1|1|E||
|`native/rulebook/atlas.py:99 __init__`|0|0|1|1|E|atlas_adaptive, atlas_eb, atlas_eb3, atlas_eb4, atlas_eb5, atlas_eb6|
|`native/rulebook/atlas.py:124 settle`|0|0|93|104|E||
|`native/rulebook/atlas.py:139 end_period`|0|0|22245|23389|E||
|`native/rulebook/atlas.py:144 start`|0|0|93|104|E|playbook2, playbook22, playbook3, playbook4|
|`native/rulebook/atlas.py:154 <genexpr>`|0|0|279|312|E||
|`native/rulebook/atlas.py:170 <genexpr>`|0|0|930|1040|E||
|`native/rulebook/atlas.py:229 record_read`|0|0|3180|9185|E||
|`native/rulebook/atlas.py:244 advance`|0|0|12072|12763|E||
|`native/rulebook/attacks.py:1 <module>`|0|0|1|1|E||
|`native/rulebook/attacks.py:11 Card`|0|0|1|1|E||
|`native/rulebook/attacks.py:52 Script`|0|0|1|1|E||
|`native/rulebook/book22.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/book22.py:8 Sheet`|1|1|1|1|Both||
|`native/rulebook/book22.py:15 spots`|0|0|93|104|E||
|`native/rulebook/book22.py:17 <genexpr>`|0|0|930|1040|E||
|`native/rulebook/book22.py:36 name`|0|0|93|104|E||
|`native/rulebook/book22.py:40 physical`|0|0|93|104|E||
|`native/rulebook/book22.py:56 legal`|0|0|93|104|E|playbook22, playbook22_attacks|
|`native/rulebook/book22.py:64 <genexpr>`|0|0|321|352|E||
|`native/rulebook/book22.py:66 <genexpr>`|0|0|279|312|E||
|`native/rulebook/book22.py:69 <genexpr>`|0|0|4185|4680|E||
|`native/rulebook/book22.py:73 check`|0|0|93|104|E||
|`native/rulebook/book22.py:76 <genexpr>`|0|0|930|1040|E||
|`native/rulebook/book22.py:78 <genexpr>`|0|0|930|1040|E||
|`native/rulebook/book22.py:79 <lambda>`|0|0|837|936|E||
|`native/rulebook/book22.py:87 positions`|0|0|18|12|E||
|`native/rulebook/book22.py:89 depth`|0|0|198|132|E||
|`native/rulebook/book22.py:96 front_job`|0|0|3504|3723|E||
|`native/rulebook/book22.py:138 archer_options`|0|0|465|349|E||
|`native/rulebook/book22.py:145 classify`|0|0|2141|2349|E||
|`native/rulebook/book22.py:149 beyond`|0|0|17|22|E||
|`native/rulebook/book22.py:165 <genexpr>`|0|0|48|171|E||
|`native/rulebook/manual.py:1 <module>`|0|0|1|1|E||
|`native/rulebook/manual.py:6 bind`|0|0|93|104|E||
|`native/rulebook/manual.py:12 <genexpr>`|0|0|500|480|E||
|`native/rulebook/manual.py:26 take`|0|0|3294|2628|E||
|`native/rulebook/manual.py:28 <genexpr>`|0|0|9882|7884|E||
|`native/rulebook/manual.py:49 deliver`|0|0|6972|6482|E||
|`native/rulebook/manual.py:56 assignment`|0|0|41125|34937|E||
|`native/rulebook/manual.py:65 point`|0|0|5399|4334|E||
|`native/rulebook/manual.py:68 seen`|0|0|3930|5558|E||
|`native/rulebook/manual.py:71 depth`|0|0|3893|6363|E||
|`native/rulebook/manual.py:77 <genexpr>`|0|0|922|1332|E||
|`native/rulebook/manual.py:101 <genexpr>`|0|0|26670|25656|E||
|`native/rulebook/manual.py:103 match`|0|0|7486|8259|E||
|`native/rulebook/manual.py:105 guard`|0|0|3337|2575|E||
|`native/rulebook/manual.py:107 cover`|0|0|1183|951|E||
|`native/rulebook/manual.py:164 blocks`|0|0|34|24|E||
|`native/rulebook/manual.py:167 <genexpr>`|0|0|38|28|E||
|`native/rulebook/playbook.py:1 <module>`|0|0|1|1|E||
|`native/rulebook/playbook.py:27 Entry`|0|0|1|1|E||
|`native/rulebook/playbook.py:63 legal_calls`|0|0|186|208|E|playbook22, playbook3, playbook4|
|`native/rulebook/playbook.py:70 <genexpr>`|0|0|7641|8526|E||
|`native/rulebook/playbook.py:77 <genexpr>`|0|0|445|496|E||
|`native/rulebook/playbook.py:81 <genexpr>`|0|0|797|888|E||
|`native/rulebook/playbook.py:84 <genexpr>`|0|0|321|352|E||
|`native/rulebook/playbook.py:85 <genexpr>`|0|0|797|888|E||
|`native/rulebook/playbook.py:88 <genexpr>`|0|0|415|460|E||
|`native/rulebook/playbook.py:94 <genexpr>`|0|0|6|6|E||
|`native/rulebook/plays.py:1 <module>`|0|0|1|1|E||
|`native/rulebook/plays.py:40 is_lane_play`|0|0|93|104|E||
|`native/rulebook/plays.py:44 is_quick_play`|0|0|93|104|E||
|`native/rulebook/plays.py:48 lane_center_y`|0|0|32|17|E||
|`native/rulebook/plays.py:56 assign_lane_jobs`|0|0|32|17|E||
|`native/rulebook/plays.py:65 <genexpr>`|0|0|320|170|E||
|`native/rulebook/plays.py:68 <lambda>`|0|0|288|153|E||
|`native/rulebook/plays.py:90 assign_quick_routes`|0|0|11|13|E||
|`native/rulebook/plays.py:96 <genexpr>`|0|0|110|130|E||
|`native/rulebook/plays.py:100 <lambda>`|0|0|99|117|E||
|`native/rulebook/plays.py:105 <lambda>`|0|0|99|117|E||
|`native/rulebook/plays.py:121 role_slots`|0|0|76|92|E||
|`native/rulebook/plays.py:125 <genexpr>`|0|0|760|920|E||
|`native/rulebook/plays.py:126 <lambda>`|0|0|684|828|E||
|`native/rulebook/plays.py:130 concept_routes`|0|0|16|21|E||
|`native/rulebook/plays.py:141 assignment`|0|0|0|1|E||
|`native/rulebook/plays.py:144 <genexpr>`|0|0|0|100|E||
|`native/rulebook/plays.py:146 solve`|0|0|0|512|E||
|`native/rulebook/plays.py:163 outside_zone`|0|0|44|61|E||
|`native/rulebook/plays.py:184 defense_positions`|0|0|93|104|E||
|`native/rulebook/plays.py:186 <lambda>`|0|0|1023|1144|E||
|`native/rulebook/plays.py:187 <lambda>`|0|0|1023|1144|E||
|`native/rulebook/plays.py:203 base_zone_anchors`|0|0|0|1|E||
|`native/rulebook/plays.py:206 <genexpr>`|0|0|0|10|E||
|`native/rulebook/plays.py:210 Play`|0|0|1|1|E||
|`native/rulebook/plays.py:245 jet_ready`|0|0|894|1857|E||
|`native/rulebook/plays.py:268 jet_timing_step`|0|0|776|1707|E||
|`native/rulebook/plays.py:273 cross_aim`|0|0|69|145|E||
|`native/rulebook/plays.py:282 presnap`|0|0|3473|7697|E||
|`native/rulebook/plays.py:298 track_motion`|0|0|776|1707|E||
|`native/rulebook/plays.py:303 on_snap`|0|0|92|104|E||
|`native/rulebook/plays.py:319 exchange_event`|0|0|16|18|E||
|`native/rulebook/plays.py:327 update_jet`|0|0|819|1242|E||
|`native/rulebook/plays.py:336 <genexpr>`|0|0|27|69|E||
|`native/rulebook/plays.py:413 update_jet_distance`|0|0|204|130|E||
|`native/rulebook/plays.py:417 end_jet`|0|0|8|9|E||
|`native/rulebook/plays.py:424 update`|0|0|12164|12867|E||
|`native/rulebook/plays.py:427 <genexpr>`|0|0|1031|1251|E||
|`native/rulebook/plays.py:458 <genexpr>`|0|0|14890|16442|E||
|`native/rulebook/plays.py:474 <genexpr>`|0|0|2924|3020|E||
|`native/rulebook/plays.py:485 <genexpr>`|0|0|278|35|E||
|`native/rulebook/plays.py:488 end`|0|0|2443|2525|E||
|`native/rulebook/plays.py:493 directive`|0|0|74156|74122|E||

## Cognition / archer_cycle

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/archer_cycle.py:1 <module>`|1|1|1|1|Both||
|`native/archer_cycle.py:4 cycle_ms`|20166|20014|21672|22644|Both||

## Cognition / blitz_archery

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/blitz_archery.py:31 remaining`|36427|36326|38030|38941|Both||
|`native/blitz_archery.py:32 <genexpr>`|72854|72652|76060|77882|Both||
|`native/blitz_archery.py:35 shadow_price`|16572|16601|16613|16600|Both||
|`native/blitz_archery.py:40 bow_accuracy`|19898|19763|21450|22384|Both||
|`native/blitz_archery.py:45 release_pass_receiver`|41|38|33|42|Both||
|`native/blitz_archery.py:49 draw_limit_ms`|311|289|255|303|Both||
|`native/blitz_archery.py:53 choose_groups`|16572|16601|16613|16600|Both||
|`native/blitz_archery.py:78 choose`|16572|16601|16613|16600|Both|archer_cycle|
|`native/blitz_archery.py:101 action`|74577|75896|79871|80537|Both||

## Cognition / cognition

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/cognition.py:16 registry_rating`|9017812|9203140|10428896|10810754|Both||
|`native/cognition.py:17 <genexpr>`|18033634|18404300|20827554|21589358|Both||
|`native/cognition.py:20 owned_effect`|142063|150518|171806|174114|Both||
|`native/cognition.py:190 _clamp`|185507|189092|645207|669308|Both||
|`native/cognition.py:194 position_from_belief`|175461|178444|187221|185166|Both||
|`native/cognition.py:196 <genexpr>`|3496938|3563875|3734448|3698731|Both||
|`native/cognition.py:197 <genexpr>`|350469|356427|374043|369904|Both||
|`native/cognition.py:201 <genexpr>`|1654871|1683105|1755309|1735969|Both||
|`native/cognition.py:202 <genexpr>`|1842520|1881231|1979538|1963190|Both||
|`native/cognition.py:205 _lane_clearance`|305|317|1268|1494|Both||
|`native/cognition.py:240 rb3_lead`|1990|1980|30238|32150|Both||
|`native/cognition.py:253 _m1_options`|13048|13261|9828|9970|Both||
|`native/cognition.py:255 <genexpr>`|238712|244360|179506|182183|Both||
|`native/cognition.py:264 in_own_zone`|1165997|1209885|1273788|1305394|Both||
|`native/cognition.py:270 keeper_protected`|13181|13347|9834|9977|Both||
|`native/cognition.py:276 archer_target_legal`|143906|147185|156362|155610|Both||
|`native/cognition.py:293 _base_decide`|198983|199364|201887|202881|Both|blitz_archery_agents, pass_speed, projected_beliefs, reach_by_ability|
|`native/cognition.py:298 <genexpr>`|3575541|3661699|3876402|3894531|Both||
|`native/cognition.py:300 <genexpr>`|355272|358215|378775|378827|Both||
|`native/cognition.py:308 <genexpr>`|6449|6387|4626|4879|Both||
|`native/cognition.py:321 <genexpr>`|2884979|2942226|3308726|3292474|Both||
|`native/cognition.py:322 <lambda>`|2734942|2789549|3136309|3121235|Both||
|`native/cognition.py:350 <lambda>`|143906|147185|156362|155610|Both||
|`native/cognition.py:380 <genexpr>`|58789|58104|37311|39716|Both||
|`native/cognition.py:384 <genexpr>`|2217|1563|7008|7268|Both||
|`native/cognition.py:400 <lambda>`|6616|7592|1957|1975|Both||
|`native/cognition.py:407 <genexpr>`|12068|12010|8365|8812|Both||
|`native/cognition.py:421 <genexpr>`|3980|3960|60476|64300|Both||
|`native/cognition.py:426 <lambda>`|11940|11880|181428|192900|Both||
|`native/cognition.py:474 <genexpr>`|1782|1920|4560|4209|Both||
|`native/cognition.py:493 <genexpr>`|135690|139047|241377|234711|Both||
|`native/cognition.py:498 <genexpr>`|233734|246756|429544|414343|Both||
|`native/cognition.py:514 <genexpr>`|90760|91384|73020|73328|Both||
|`native/cognition.py:516 <genexpr>`|203387|204461|168781|169771|Both||
|`native/cognition.py:552 <lambda>`|305473|310198|341571|345758|Both||
|`native/cognition.py:556 <genexpr>`|12098|12518|10706|11022|Both||
|`native/cognition.py:665 decide`|254344|253169|276057|288015|Both|takedown_gate|
|`native/cognition.py:739 decide_v2`|20170|20067|21890|22818|Both||
|`native/cognition.py:742 choice`|16714|16764|16792|16774|Both||

## Cognition / cognition_rb3

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/cognition_rb3.py:23 frozen_tracks`|41930|40198|62182|74101|Both||
|`native/cognition_rb3.py:28 detour`|842|646|800|796|Both||
|`native/cognition_rb3.py:62 _clamp`|168012|155138|125884|123308|Both||
|`native/cognition_rb3.py:66 _fresh`|120638|118792|93903|93993|Both||
|`native/cognition_rb3.py:70 _ball`|33330|33622|22095|21578|Both||
|`native/cognition_rb3.py:71 <genexpr>`|66610|67184|44169|43136|Both||
|`native/cognition_rb3.py:79 _satisfies`|66971|67541|44400|43350|Both||
|`native/cognition_rb3.py:80 <genexpr>`|513518|513596|342921|337678|Both||
|`native/cognition_rb3.py:84 _toward`|67879|61322|58535|57053|Both||
|`native/cognition_rb3.py:91 _targets`|8804|8062|8071|7802|Both||
|`native/cognition_rb3.py:94 <genexpr>`|643559|586224|594681|573302|Both||
|`native/cognition_rb3.py:103 <lambda>`|67706|61244|58373|56862|Both||
|`native/cognition_rb3.py:106 defender_baseline`|85895|84441|90599|102253|Both|defender_baseline|
|`native/cognition_rb3.py:136 <genexpr>`|84044|77570|77255|74691|Both||
|`native/cognition_rb3.py:200 acquisition_reach`|219864|223224|829229|822183|Both||
|`native/cognition_rb3.py:206 opp_reach`|596865|603590|1957564|2092315|Both||
|`native/cognition_rb3.py:213 time_to_contact`|34697|33157|28208|30329|Both||
|`native/cognition_rb3.py:224 release_time_s`|37155|38159|406077|431328|Both||
|`native/cognition_rb3.py:234 release_blocked`|2586|2288|2984|3129|Both|projected_beliefs|
|`native/cognition_rb3.py:239 <genexpr>`|23947|21156|25991|27190|Both||
|`native/cognition_rb3.py:244 is_pressured`|6094|6038|4338|4601|Both||
|`native/cognition_rb3.py:245 <genexpr>`|40791|39195|32546|34930|Both||
|`native/cognition_rb3.py:248 typical_time_to`|2227019|2049355|2398351|2451980|Both|planning_speed|
|`native/cognition_rb3.py:269 free_run_m`|49437|50502|28091|29337|Both||
|`native/cognition_rb3.py:280 <genexpr>`|481415|489181|250507|264092|Both||
|`native/cognition_rb3.py:294 carry_value`|49437|50502|28091|29337|Both||
|`native/cognition_rb3.py:296 <genexpr>`|481525|489261|250793|264216|Both||
|`native/cognition_rb3.py:304 lane_margin`|2399|1792|219049|230798|Both|projected_beliefs|
|`native/cognition_rb3.py:312 <genexpr>`|20906|15141|1842339|1969736|Both||
|`native/cognition_rb3.py:330 zone_clock_penalty`|3024|2963|30238|32150|Both||
|`native/cognition_rb3.py:342 pass_value`|44903|44367|30238|32150|Both|arrival_lane, pass_speed, reach_by_ability|
|`native/cognition_rb3.py:385 carrier_options`|6079|6029|4190|4418|Both|rb3_handoff_block_enabled, reach_by_ability, read_handoff|
|`native/cognition_rb3.py:389 <genexpr>`|50982|50396|34428|36568|Both||
|`native/cognition_rb3.py:389 <lambda>`|44903|44367|30238|32150|Both||
|`native/cognition_rb3.py:406 <lambda>`|18705|19701|4227|4434|Both||
|`native/cognition_rb3.py:416 <lambda>`|28407|30407|48|24|Both||
|`native/cognition_rb3.py:419 <lambda>`|15895|17150|65|50|Both||
|`native/cognition_rb3.py:481 rb319_has`|219126|215646|269094|296022|Both||
|`native/cognition_rb3.py:485 keep_in`|54281|55211|29883|31378|Both|edge_aim, mouth_boundary|
|`native/cognition_rb3.py:490 <genexpr>`|162843|165633|89649|94134|Both||
|`native/cognition_rb3.py:504 pass_exit_s`|8666|8568|30238|32150|Both||
|`native/cognition_rb3.py:523 missed_ball_pursuit`|119880|117274|151438|163282|Both|projected_beliefs|
|`native/cognition_rb3.py:591 shot_speed`|1754|1229|0|0|F|throw_speed_search|
|`native/cognition_rb3.py:597 keeper_lateral_reach`|1505|1101|12128|12280|Both||
|`native/cognition_rb3.py:605 shot_plan`|1630|1138|8682|9164|Both|projected_beliefs, reach_by_ability, throw_speed_search|
|`native/cognition_rb3.py:616 <genexpr>`|3025|2149|0|0|F||
|`native/cognition_rb3.py:616 <lambda>`|27389|18137|0|0|F||
|`native/cognition_rb3.py:658 _seg_dist`|243|220|374|373|Both||
|`native/cognition_rb3.py:664 carrier_to_goal`|47300|45776|65293|77400|Both||
|`native/cognition_rb3.py:677 <genexpr>`|3455|2666|3019|2918|Both||
|`native/cognition_rb3.py:679 <genexpr>`|2032|1534|2225|2107|Both||
|`native/cognition_rb3.py:709 time_to_cover`|260533|239035|259461|261791|Both|braking, planning_speed|
|`native/cognition_rb3.py:729 _unit`|37391|33886|29790|30771|Both||
|`native/cognition_rb3.py:734 _arc_point`|3305|2396|4214|4469|Both||
|`native/cognition_rb3.py:742 _leave_distance`|176|98|187|149|Both||
|`native/cognition_rb3.py:756 _believed_carrier_xy`|3583|2782|5182|5469|Both||
|`native/cognition_rb3.py:757 <genexpr>`|7082|5483|10155|10724|Both||
|`native/cognition_rb3.py:761 <lambda>`|26214|20363|38585|41078|Both||
|`native/cognition_rb3.py:765 _involved`|3782|2952|5418|5684|Both||
|`native/cognition_rb3.py:781 _leave`|1954|1429|1974|2105|Both||
|`native/cognition_rb3.py:787 zone_behavior`|220885|219658|241710|253621|Both||
|`native/cognition_rb3.py:798 _attacker_zone`|89800|90031|89137|89099|Both||
|`native/cognition_rb3.py:841 _defender_zone`|89065|89381|90391|90414|Both|defender_baseline|
|`native/cognition_rb3.py:850 <genexpr>`|44822|31108|31430|35838|Both||
|`native/cognition_rb3.py:855 <genexpr>`|164735|103301|104087|119239|Both||
|`native/cognition_rb3.py:856 <lambda>`|23810|16020|11381|13437|Both||
|`native/cognition_rb3.py:882 ttc_at`|66383|75338|34526|36939|Both||
|`native/cognition_rb3.py:892 choose_block`|81420|81102|96155|108048|Both|rb3_handoff_block_enabled|
|`native/cognition_rb3.py:904 <genexpr>`|73460|75111|62166|62906|Both||
|`native/cognition_rb3.py:920 <genexpr>`|30814|34523|17396|18039|Both||
|`native/cognition_rb3.py:921 <lambda>`|11467|13912|6235|6407|Both||
|`native/cognition_rb3.py:928 <lambda>`|4114|4903|1958|1651|Both||
|`native/cognition_rb3.py:930 <lambda>`|15700|19975|8720|8506|Both||
|`native/cognition_rb3.py:931 <lambda>`|19814|24878|10678|10157|Both||
|`native/cognition_rb3.py:942 choose_carrier_move`|41930|40198|62182|74101|Both|rb3_carrier_moves_enabled|
|`native/cognition_rb3.py:995 adjust`|41930|40198|62182|74101|Both||
|`native/cognition_rb3.py:1021 keeper_decide`|16714|16764|16792|16774|Both||
|`native/cognition_rb3.py:1037 <genexpr>`|7666|3855|7295|6538|Both||
|`native/cognition_rb3.py:1043 flight_horizon`|3822|3795|13275|12251|Both||

## Cognition / cognition_v3

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/cognition_v3.py:36 _clamp`|27120|26822|87660|102066|Both||
|`native/cognition_v3.py:40 _intent`|38647|37041|57378|68360|Both||
|`native/cognition_v3.py:54 _fresh`|6391|6291|19877|23226|Both||
|`native/cognition_v3.py:55 <genexpr>`|115757|113004|361718|423679|Both||
|`native/cognition_v3.py:134 _spot_side`|546|554|2060|2214|Both||
|`native/cognition_v3.py:139 _throw_options`|137|139|333|405|Both|reach_by_ability, throw_speed_search|
|`native/cognition_v3.py:145 <genexpr>`|792|893|1951|2345|Both||
|`native/cognition_v3.py:145 <lambda>`|655|754|1618|1940|Both||
|`native/cognition_v3.py:165 _distance_speed`|115|113|321|369|Both|throw_speed_search|
|`native/cognition_v3.py:177 _taker`|465|463|1497|1731|Both|reach_by_ability|
|`native/cognition_v3.py:200 <genexpr>`|877|916|2049|2429|Both||
|`native/cognition_v3.py:205 onside`|0|0|11|13|E||
|`native/cognition_v3.py:209 <genexpr>`|0|0|13|15|E||
|`native/cognition_v3.py:229 <lambda>`|122|123|1227|1366|Both||
|`native/cognition_v3.py:235 _claim`|1370|1339|4551|5263|Both||
|`native/cognition_v3.py:244 <genexpr>`|604|557|1604|1721|Both||
|`native/cognition_v3.py:249 _stand`|13482|13331|43772|50965|Both||
|`native/cognition_v3.py:273 <genexpr>`|46752|45162|148158|173295|Both||
|`native/cognition_v3.py:276 <genexpr>`|29257|28492|92461|107365|Both||
|`native/cognition_v3.py:293 _formation`|24584|23137|11782|15269|Both||
|`native/cognition_v3.py:316 restart_decide`|38647|37041|57378|68360|Both||
|`native/cognition_v3.py:331 decide`|41930|40198|62182|74101|Both||

## Cognition / contact_layer

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/contact_layer.py:1 <module>`|1|1|1|1|Both||
|`native/contact_layer.py:44 enabled`|219326|220119|203922|204942|Both|contact_layer|
|`native/contact_layer.py:49 _clamp`|17300|19226|17160|17082|Both||
|`native/contact_layer.py:53 _unit`|11919|13457|12051|11812|Both||
|`native/contact_layer.py:58 _est_mass`|8177|8920|8231|8240|Both||
|`native/contact_layer.py:63 _skill`|51696|54386|46945|48023|Both||
|`native/contact_layer.py:68 carrier_contact_options`|6079|6029|4191|4418|Both||
|`native/contact_layer.py:99 <lambda>`|2791|3133|715|665|Both||
|`native/contact_layer.py:121 <genexpr>`|913|933|722|670|Both||
|`native/contact_layer.py:165 archer_draw_response_options`|6079|6029|4191|4418|Both|arrival_lane, pass_speed, reach_by_ability|
|`native/contact_layer.py:181 <genexpr>`|6172|6145|4296|4566|Both||
|`native/contact_layer.py:314 defender_carrier_contact_options`|7880|7782|3613|3938|Both||
|`native/contact_layer.py:338 <genexpr>`|5002|5380|1358|1098|Both||
|`native/contact_layer.py:381 defender_block_shed_options`|11544|11528|6348|6546|Both||
|`native/contact_layer.py:412 <lambda>`|831|968|532|439|Both||
|`native/contact_layer.py:460 offball_hand_options`|164490|165538|172754|172326|Both||
|`native/contact_layer.py:484 <lambda>`|922453|973937|926449|947560|Both||

## Cognition / core

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`b1/core.py:86 decide`|13048|13261|9828|9970|Both||

## Cognition / emergence_intents

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`b1/emergence_intents.py:25 fresh`|337396|338938|404520|395765|Both||
|`b1/emergence_intents.py:174 _clamp`|204|134|274|220|Both||
|`b1/emergence_intents.py:210 _goal_crossing`|7275|7595|8242|8003|Both||
|`b1/emergence_intents.py:253 plan_keeper_motor`|51969|52024|53427|53635|Both||
|`b1/emergence_intents.py:433 decide_release_preparation`|6252|6177|4484|4721|Both||

## Cognition / individuation

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/individuation.py:14 effect`|142167|150622|171815|174123|Both||
|`native/individuation.py:19 visual_half_angle`|710965|709366|762755|793665|Both||
|`native/individuation.py:27 movement_aim`|129643|131103|153989|152764|Both||
|`native/individuation.py:39 delivery_velocity`|349|324|640|694|Both||
|`native/individuation.py:50 yaw_velocity`|43|38|33|43|Both||

## Cognition / paired_policy

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/paired_policy.py:11 enabled`|983886|1003005|1960274|2093462|Both||
|`native/paired_policy.py:15 opponents`|34938|33542|26704|27482|Both||
|`native/paired_policy.py:16 <genexpr>`|353252|337541|255337|264877|Both||
|`native/paired_policy.py:20 arrival_clearance`|29972|31931|136699|147227|Both|projected_beliefs|
|`native/paired_policy.py:75 fresh_ball_holder`|51161|51341|38671|38964|Both|frame_freshness, projected_beliefs|
|`native/paired_policy.py:84 <genexpr>`|721514|714505|513797|528856|Both||
|`native/paired_policy.py:85 <genexpr>`|187846|190252|116159|124012|Both||
|`native/paired_policy.py:97 stretch_available`|695|438|459|500|Both|blitz_stretch_crossing, rb3_carrier_moves_enabled, stretch_range|
|`native/paired_policy.py:119 near_goal_routes`|6079|6029|4191|4418|Both|carry_value|
|`native/paired_policy.py:131 <genexpr>`|8550|5160|6870|7455|Both||
|`native/paired_policy.py:158 shot_points`|304|213|456|493|Both||
|`native/paired_policy.py:170 continuation_points`|1981|1246|4632|4765|Both||

## Cognition / pass_range

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/pass_range.py:7 active`|48887|48401|31895|34108|Both||
|`native/pass_range.py:34 allows`|45558|45121|32245|34554|Both|reach_by_ability|

## Cognition / play_options

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/play_options.py:1 <module>`|1|1|1|1|Both||
|`native/play_options.py:36 switch_enabled`|12158|12058|12103|13172|Both||
|`native/play_options.py:40 goal_side`|0|0|12684|12992|E||
|`native/play_options.py:48 jet_exchange_option`|0|0|332|310|E|rb3_handoff_block_enabled|
|`native/play_options.py:83 _corridor_clearance`|29945|29905|21009|22055|Both||
|`native/play_options.py:102 lane_reading_option`|6079|6029|4191|4418|Both|carry_value, lane_reading|
|`native/play_options.py:150 quick_pass_option`|6079|6029|4191|4418|Both|arrival_lane, pass_speed, projected_beliefs, quick_game, reach_by_ability, throw_speed_search|
|`native/play_options.py:175 <genexpr>`|0|0|529|633|E||
|`native/play_options.py:177 <lambda>`|0|0|389|464|E||
|`native/play_options.py:193 <genexpr>`|0|0|3385|3954|E||
|`native/play_options.py:216 <genexpr>`|0|0|3385|3954|E||
|`native/play_options.py:251 pass_nearby`|0|0|18434|18216|E||
|`native/play_options.py:278 _lane_directive`|0|0|1482|917|E||
|`native/play_options.py:295 <lambda>`|0|0|156|54|E||
|`native/play_options.py:308 <lambda>`|0|0|370|138|E||
|`native/play_options.py:325 <lambda>`|0|0|786|377|E||
|`native/play_options.py:336 directive_option`|0|0|23560|24222|E|lane_plays, quick_game, sustained_block|
|`native/play_options.py:357 <genexpr>`|0|0|31552|33892|E||
|`native/play_options.py:364 <genexpr>`|0|0|29|0|E||
|`native/play_options.py:380 <genexpr>`|0|0|1423|1717|E||
|`native/play_options.py:393 <lambda>`|0|0|5088|6199|E||
|`native/play_options.py:415 <genexpr>`|0|0|2666|2588|E||
|`native/play_options.py:421 <genexpr>`|0|0|25142|26145|E||
|`native/play_options.py:430 <lambda>`|0|0|1601|1088|E||
|`native/play_options.py:432 <genexpr>`|0|0|597|402|E||
|`native/play_options.py:444 levels_order`|0|0|33|43|E||
|`native/play_options.py:450 <genexpr>`|0|0|258|302|E||
|`native/play_options.py:451 <lambda>`|0|0|229|264|E||
|`native/play_options.py:477 zone_entry`|0|0|1070|1080|E||
|`native/play_options.py:490 zone_job`|0|0|3337|2735|E||
|`native/play_options.py:514 <genexpr>`|0|0|149|198|E||

## Cognition / positioning

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/emergence/positioning.py:14 _nearest`|3158298|3211992|3369978|3332988|Both||
|`native/emergence/positioning.py:38 choose_position`|175461|178444|187221|185166|Both||

## Cognition / prism_core

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/prism_core.py:1 <module>`|1|1|1|1|Both||
|`native/prism_core.py:49 Option`|1|1|1|1|Both||
|`native/prism_core.py:57 Menu`|1|1|1|1|Both||
|`native/prism_core.py:60 __init__`|212414|212971|214038|214245|Both||
|`native/prism_core.py:69 choose`|240033|240504|240093|240469|Both||
|`native/prism_core.py:106 displayed`|309758|309019|311129|323175|Both||
|`native/prism_core.py:111 proposed`|340318|342496|368209|372149|Both||
|`native/prism_core.py:115 finish`|125|94|1|3|Both|projected_beliefs, rb3_carrier_moves_enabled|
|`native/prism_core.py:138 <genexpr>`|234|181|0|0|F||
|`native/prism_core.py:171 Aim`|1|1|1|1|Both||
|`native/prism_core.py:177 passing`|227|233|0|0|F|pass_speed, projected_beliefs|
|`native/prism_core.py:180 <genexpr>`|454|466|0|0|F||
|`native/prism_core.py:226 evade`|509|597|110|135|Both|rb3_carrier_moves_enabled|
|`native/prism_core.py:227 decide`|509|597|110|135|Both||
|`native/prism_core.py:260 <genexpr>`|24|30|9|6|Both||
|`native/prism_core.py:274 _record_contact_decision`|177413|178003|179659|179643|Both||
|`native/prism_core.py:279 <lambda>`|22303|24333|19307|18774|Both||
|`native/prism_core.py:311 carrier`|6079|6029|4191|4418|Both|braking, carrier_boundary, carry_value, open_menu, pass_speed, playbook2, rb3_carrier_moves_enabled, reach_by_ability, read_handoff, throw_speed_search|
|`native/prism_core.py:320 <genexpr>`|54833|54217|34438|36765|Both||
|`native/prism_core.py:322 <lambda>`|48754|48188|30247|32347|Both||
|`native/prism_core.py:361 <genexpr>`|12068|12010|8244|8744|Both||
|`native/prism_core.py:375 <genexpr>`|10|0|112|93|Both||
|`native/prism_core.py:378 <genexpr>`|55|59|669|670|Both||
|`native/prism_core.py:378 <lambda>`|55|63|801|764|Both||
|`native/prism_core.py:390 <genexpr>`|170|196|4462|4606|Both||
|`native/prism_core.py:454 <genexpr>`|23358|22360|15474|16343|Both||
|`native/prism_core.py:469 <genexpr>`|6|6|7|11|Both||
|`native/prism_core.py:487 <genexpr>`|0|0|18|46|E||
|`native/prism_core.py:515 <genexpr>`|0|0|18|46|E||
|`native/prism_core.py:533 <genexpr>`|10|8|4|19|Both||
|`native/prism_core.py:538 <genexpr>`|215|103|229|229|Both||
|`native/prism_core.py:561 defender`|45261|45461|36199|36246|Both|defender_baseline, rb3_handoff_block_enabled|
|`native/prism_core.py:563 <lambda>`|402624|408404|335594|337375|Both||
|`native/prism_core.py:592 <genexpr>`|34798|34741|19173|19842|Both||
|`native/prism_core.py:617 <genexpr>`|46948|47402|36470|36484|Both||
|`native/prism_core.py:629 <genexpr>`|168902|170341|137917|138813|Both||
|`native/prism_core.py:634 <genexpr>`|164909|165874|135888|137086|Both||
|`native/prism_core.py:635 <genexpr>`|155650|155591|130742|132715|Both||
|`native/prism_core.py:644 keeper_options`|16714|16762|16792|16774|Both|keeper_menu, keeper_settle, projected_beliefs|
|`native/prism_core.py:693 future_course`|7823|8005|12158|12110|Both||
|`native/prism_core.py:701 decide`|254344|253169|276057|288015|Both|defender_baseline, projected_beliefs, takedown_gate|
|`native/prism_core.py:717 <genexpr>`|11800|11760|4944|5436|Both||
|`native/prism_core.py:728 directive_record`|0|0|23892|24532|E||
|`native/prism_core.py:730 <genexpr>`|0|0|77294|77966|E||
|`native/prism_core.py:731 <genexpr>`|0|0|47787|49069|E||
|`native/prism_core.py:737 _decide`|254344|253169|276057|288015|Both|archer_cycle, blitz_archery_agents, braking, projected_beliefs, read_handoff|
|`native/prism_core.py:782 <genexpr>`|3146581|3235250|3412169|3410292|Both||
|`native/prism_core.py:836 <genexpr>`|11466|11385|22512|22926|Both||
|`native/prism_core.py:866 <genexpr>`|73536|75187|61832|62745|Both||
|`native/prism_core.py:887 <genexpr>`|83792|87378|74936|74133|Both||

## Cognition / prism_registry

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/prism_registry.py:35 effective_ratings`|88|88|88|88|Both||
|`native/prism_registry.py:40 <genexpr>`|160|160|160|160|Both||
|`native/prism_registry.py:45 roster_ratings`|88|88|88|88|Both||
|`native/prism_registry.py:84 commit_owner`|819945|873890|507171|509480|Both||
|`native/prism_registry.py:107 radar_radius`|710965|709366|762755|793665|Both||
|`native/prism_registry.py:111 clarity_sd`|710965|709366|762755|793665|Both||
|`native/prism_registry.py:141 forecast_factor`|9017812|9203140|10428896|10810754|Both||
|`native/prism_registry.py:146 reflex_seconds`|252779|260485|50158|49860|Both||

## Cognition / read_handoff

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/read_handoff.py:1 <module>`|1|1|1|1|Both||
|`native/read_handoff.py:15 Read`|1|1|1|1|Both||
|`native/read_handoff.py:26 evidence`|55|63|819|810|Both||
|`native/read_handoff.py:32 RunPlan`|1|1|1|1|Both||
|`native/read_handoff.py:40 RunCommit`|1|1|1|1|Both||
|`native/read_handoff.py:47 MeshCommit`|1|1|1|1|Both||
|`native/read_handoff.py:55 schedule_mesh`|76|86|75|62|Both||
|`native/read_handoff.py:64 current_call`|103544|102278|66421|71017|Both||
|`native/read_handoff.py:65 <genexpr>`|103829|102570|66761|71431|Both||
|`native/read_handoff.py:70 run_deadline`|1700|1852|2007|2229|Both||
|`native/read_handoff.py:77 exchange_seconds`|40024|40264|58865|61834|Both||
|`native/read_handoff.py:83 top_speed`|46430|45965|33214|35552|Both||
|`native/read_handoff.py:89 own_track`|12344|12273|8436|8945|Both||
|`native/read_handoff.py:94 stride`|47904|47540|34938|37812|Both||
|`native/read_handoff.py:100 closest_time`|6514|6591|31607|34031|Both||
|`native/read_handoff.py:101 <genexpr>`|20742|21071|96203|103747|Both||
|`native/read_handoff.py:104 <genexpr>`|19978|20175|95503|103003|Both||
|`native/read_handoff.py:107 body_sizes`|28194|27027|78041|82276|Both||
|`native/read_handoff.py:112 carry_view`|546|624|2018|1990|Both|braking|
|`native/read_handoff.py:123 ahead`|2089|2345|2616|2705|Both||
|`native/read_handoff.py:124 <genexpr>`|6267|7035|7848|8115|Both||
|`native/read_handoff.py:127 toward`|544|618|2002|1976|Both||
|`native/read_handoff.py:132 closest_on_run`|2715|3057|9855|9710|Both||
|`native/read_handoff.py:139 carry_time`|13601|16860|39667|44602|Both||
|`native/read_handoff.py:143 carry_value`|787|896|2855|2848|Both|carry_value|
|`native/read_handoff.py:147 read`|273|312|1009|995|Both||
|`native/read_handoff.py:153 <genexpr>`|2716|3060|9863|9717|Both||
|`native/read_handoff.py:154 arrival`|2443|2748|8854|8722|Both||
|`native/read_handoff.py:157 <genexpr>`|12215|13740|44270|43610|Both||
|`native/read_handoff.py:171 <genexpr>`|2230|2441|7426|7605|Both||
|`native/read_handoff.py:190 Meet`|1|1|1|1|Both||
|`native/read_handoff.py:197 forecast_meet`|5314|5293|30225|32377|Both||
|`native/read_handoff.py:211 stride_failure`|104460|103258|67435|72369|Both||
|`native/read_handoff.py:223 exchange_failure`|5224|5222|30144|32172|Both||
|`native/read_handoff.py:234 diagnosis`|290|307|365|451|Both||
|`native/read_handoff.py:241 carrier_caught`|1750|1974|1560|1669|Both||
|`native/read_handoff.py:266 CalledForecast`|1|1|1|1|Both||
|`native/read_handoff.py:274 called_motion`|521|533|662|796|Both||
|`native/read_handoff.py:284 <genexpr>`|1482|1500|1887|2232|Both||
|`native/read_handoff.py:306 forecast_call`|505|516|655|784|Both||
|`native/read_handoff.py:317 call_offer_failure`|505|516|655|784|Both||
|`native/read_handoff.py:328 exchange_options`|12147|12045|8256|8757|Both|rb3_handoff_block_enabled, read_handoff, stride_as_value|
|`native/read_handoff.py:335 <lambda>`|207190|204695|132848|142167|Both||
|`native/read_handoff.py:364 eligible_reads`|6079|6029|4130|4384|Both||
|`native/read_handoff.py:368 mesh_options`|6068|6016|4126|4373|Both||
|`native/read_handoff.py:372 continue_mesh`|14|17|7|12|Both||
|`native/read_handoff.py:389 approach`|34347|36840|55445|60849|Both|braking|
|`native/read_handoff.py:405 route`|16605|15375|14211|14195|Both||
|`native/read_handoff.py:423 support`|34008|34245|28035|28880|Both|rb3_handoff_block_enabled|
|`native/read_handoff.py:435 <lambda>`|157400|145259|127031|128052|Both||
|`native/read_handoff.py:455 run_release_status`|644|670|777|897|Both||
|`native/read_handoff.py:464 continue_run`|394|425|451|513|Both||
|`native/read_handoff.py:475 <genexpr>`|924|954|1134|1293|Both||
|`native/read_handoff.py:477 <genexpr>`|589|574|716|822|Both||
|`native/read_handoff.py:495 screen`|34008|34245|28035|28880|Both||
|`native/read_handoff.py:500 <genexpr>`|117|147|643|789|Both||
|`native/read_handoff.py:504 <lambda>`|68|94|373|430|Both||

## Cognition / throw_search

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/throw_search.py:1 <module>`|0|0|1|1|E||
|`native/throw_search.py:14 bracket`|0|0|124|125|E||
|`native/throw_search.py:29 feasible`|0|0|614713|651427|E||
|`native/throw_search.py:42 miss_width`|0|0|334874|355770|E||
|`native/throw_search.py:48 coverage`|0|0|612575|648928|E||
|`native/throw_search.py:52 pass_speeds`|0|0|28847|31203|E|throw_speed_search|
|`native/throw_search.py:64 delivery`|0|0|28847|31203|E||
|`native/throw_search.py:88 shots`|0|0|8682|9164|E|throw_speed_search|
|`native/throw_search.py:93 <genexpr>`|0|0|14746|15304|E||
|`native/throw_search.py:94 <genexpr>`|0|0|71001|75912|E||
|`native/throw_search.py:131 prepare`|0|0|4191|4418|E||
|`native/throw_search.py:148 <genexpr>`|0|0|6|4|E||
|`native/throw_search.py:166 <genexpr>`|0|0|50711|54015|E||

## Cognition / throw_speed

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/throw_speed.py:1 <module>`|1|1|1|1|Both||
|`native/throw_speed.py:15 cap_for`|2775|2749|27379|29491|Both|throw_speed_search|
|`native/throw_speed.py:21 release_speed`|2775|2749|27379|29491|Both||
|`native/throw_speed.py:25 flight_time`|12813|12769|181428|192900|Both||

## Cognition / turnovers

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/turnovers.py:1 <module>`|1|1|1|1|Both||
|`native/turnovers.py:11 PlanningTrack`|1|1|1|1|Both||
|`native/turnovers.py:18 projected`|5165647|5235245|25437038|27094542|Both||
|`native/turnovers.py:27 <genexpr>`|15496941|15705735|76311114|81283626|Both||
|`native/turnovers.py:31 planning_belief`|254344|253169|276057|288015|Both||
|`native/turnovers.py:34 <genexpr>`|4500195|4592614|5177397|5369155|Both||
|`native/turnovers.py:37 <genexpr>`|4500195|4592614|5177397|5369155|Both||
|`native/turnovers.py:40 boundary_risk`|27819|27225|17017|17857|Both|boundary_cross_y, braking, endline_held_ball|
|`native/turnovers.py:73 gate_contact`|5900|5880|2472|2718|Both||
|`native/turnovers.py:77 <genexpr>`|107272|107609|44183|48385|Both||
|`native/turnovers.py:97 projected_course`|6365|6469|20362|18352|Both||

## Contact and blocking

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`core_src/engine.py:401 contact_legal`|245541|289912|157608|145880|Both||
|`core_src/engine.py:976 strip`|21|21|2|6|Both||
|`core_src/match.py:1053 c3_bal`|3094479|3452292|3932311|3804488|Both||
|`core_src/match.py:1057 c3_add`|110802|112944|25747|22679|Both||
|`core_src/match.py:1064 c3_rho`|254344|253169|276057|288015|Both||
|`core_src/match.py:1091 c3_end_hold`|477|492|166|158|Both||
|`core_src/match.py:1101 c3_reconcile`|88987|88559|94158|96135|Both||
|`core_src/match.py:1118 c3_sync`|52749|52581|54017|54245|Both||
|`core_src/match.py:1485 c3_holds_kick`|207179|216582|246816|241473|Both||
|`core_src/match.py:1725 c4a_shares`|4965|6134|2397|2679|Both||
|`core_src/match.py:1771 c3_descend`|35036|35897|4926|5242|Both||
|`core_src/match.py:1785 c3_settle`|49394|62143|60918|50612|Both||
|`core_src/match.py:1798 c3_push`|106370|104520|21500|20330|Both||
|`core_src/match.py:1852 c3_contact_kick`|227700|237795|272049|266587|Both||
|`core_src/match.py:1943 c3_rate`|768829|864231|827458|723459|Both||
|`core_src/match.py:2013 player_contacts`|26375|26291|27009|27123|Both||
|`core_src/types.py:149 Engagement`|1|1|1|1|Both||
|`native/ball_contact_clock.py:1 <module>`|1|1|1|1|Both||
|`native/ball_contact_clock.py:7 already_contacted`|3531|3375|4799|4801|Both||
|`native/ball_contact_clock.py:12 mark_contacts`|649|604|869|925|Both||
|`native/ball_contact_clock.py:20 body_candidates`|9147|8938|15946|15185|Both||
|`native/port.py:199 contact`|559602|614666|228845|219078|Both||
|`native/port.py:214 selected_grip`|51964|50912|8823|8451|Both||
|`native/port.py:467 own_contact`|254344|253169|276057|288015|Both||
|`native/rulebook/carrier_moves.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/carrier_moves.py:14 push_power`|76|98|6|14|Both||
|`native/rulebook/carrier_moves.py:19 truck_advantage`|3|1|2|2|Both||
|`native/rulebook/carrier_moves.py:28 CarrierMoves`|1|1|1|1|Both||
|`native/rulebook/carrier_moves.py:29 __init__`|1|1|1|1|Both||
|`native/rulebook/carrier_moves.py:46 ready`|570|738|161|209|Both||
|`native/rulebook/carrier_moves.py:53 opponent`|202|237|28|39|Both||
|`native/rulebook/carrier_moves.py:62 submit`|165|194|24|34|Both||
|`native/rulebook/carrier_moves.py:93 current`|71936|70829|23923|24567|Both||
|`native/rulebook/carrier_moves.py:104 end`|112|134|24|36|Both||
|`native/rulebook/carrier_moves.py:109 finish`|1|1|1|1|Both||
|`native/rulebook/carrier_moves.py:114 extension`|71530|70417|23743|24396|Both||
|`native/rulebook/carrier_moves.py:127 strip_multiplier`|51489|50414|8658|8295|Both||
|`native/rulebook/carrier_moves.py:135 follow_stretched`|20039|20000|15081|16093|Both||
|`native/rulebook/carrier_moves.py:152 advance_stretched`|28206|28003|29554|29649|Both||
|`native/rulebook/carrier_moves.py:159 arm_reaches`|77|99|6|14|Both||
|`native/rulebook/carrier_moves.py:163 update`|62230|61666|68642|72312|Both||
|`native/rulebook/carrier_moves.py:177 stiff_arm`|38|49|3|7|Both||
|`native/rulebook/carrier_moves.py:212 truck`|1696|1846|2092|1870|Both||
|`native/rulebook/handoff_block.py:14 handoff_delay_ms`|40042|40284|59010|62009|Both||
|`native/rulebook/handoff_block.py:51 sustained_enabled`|2093199|2330270|2561112|2471100|Both|sustained_block|
|`native/rulebook/handoff_block.py:56 contact_layer_enabled`|31114|30832|34320|36155|Both|contact_layer|
|`native/rulebook/handoff_block.py:61 unit`|251775|360228|229419|185887|Both||
|`native/rulebook/handoff_block.py:79 push_force_n`|49671|78612|45936|30533|Both||
|`native/rulebook/handoff_block.py:93 mirror_speed_mps`|13199|21210|11304|7521|Both||
|`native/rulebook/handoff_block.py:102 defender_shed_speed_mps`|13199|21210|11304|7521|Both||
|`native/rulebook/handoff_block.py:111 __init__`|1|1|1|1|Both|read_handoff|
|`native/rulebook/handoff_block.py:131 owns_pair`|1563|1815|2327|2353|Both||
|`native/rulebook/handoff_block.py:137 finish`|1|1|1|1|Both||
|`native/rulebook/handoff_block.py:141 actor_ready`|72|80|572|700|Both||
|`native/rulebook/handoff_block.py:156 block_reason`|107520|150845|100031|83733|Both||
|`native/rulebook/handoff_block.py:173 submit`|3463|4622|3760|3495|Both|read_handoff|
|`native/rulebook/handoff_block.py:187 <genexpr>`|10335|13806|10845|9960|Both||
|`native/rulebook/handoff_block.py:238 <genexpr>`|56|68|512|632|Both||
|`native/rulebook/handoff_block.py:300 relationship`|103410|145405|94193|78190|Both||
|`native/rulebook/handoff_block.py:326 current`|107507|150562|99053|82722|Both||
|`native/rulebook/handoff_block.py:349 resolve_contact_layer`|31114|30832|34320|36155|Both||
|`native/rulebook/handoff_block.py:356 <lambda>`|1160588|1156628|1188352|1193456|Both||
|`native/rulebook/handoff_block.py:423 update_blocks`|62230|61666|68642|72312|Both||
|`native/rulebook/handoff_block.py:473 close_engagements`|62230|61666|68642|72312|Both||
|`native/rulebook/handoff_block.py:483 _drive_sustained`|1818490|1970823|2296898|2235524|Both||
|`native/rulebook/handoff_block.py:518 <genexpr>`|33051|53799|29478|18215|Both||
|`native/rulebook/handoff_block.py:619 drive_with_blocks`|2015144|2170924|2511986|2490689|Both||
|`native/rulebook/tackle_stats.py:6 __init__`|1|1|1|1|Both||
|`native/rulebook/tackle_stats.py:23 totals`|391|437|140|129|Both||
|`native/rulebook/tackle_stats.py:43 <genexpr>`|417|407|27|23|Both||
|`native/rules.py:216 contact_legal`|245722|290025|157616|145885|Both||
|`native/rules.py:227 tackle`|143|143|11|11|Both||

## Fatigue and rotation

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/rulebook/fatigue_rotation.py:25 possession_start`|2782|2624|3264|3613|Both||
|`native/rulebook/fatigue_rotation.py:40 parameters`|28|28|28|28|Both||
|`native/rulebook/fatigue_rotation.py:54 reserve_after`|1133126|1114137|1336583|1416892|Both||
|`native/rulebook/fatigue_rotation.py:67 technique`|964257|950856|1071989|1087445|Both||
|`native/rulebook/fatigue_rotation.py:71 select_substitute`|80|77|110|92|Both||
|`native/rulebook/fatigue_rotation.py:75 rank`|230|211|332|252|Both||
|`native/rulebook/fatigue_rotation.py:86 __init__`|1|1|1|1|Both||
|`native/rulebook/fatigue_rotation.py:93 <genexpr>`|528|528|528|528|Both||
|`native/rulebook/fatigue_rotation.py:112 execution_rating`|482|522|535|589|Both||
|`native/rulebook/fatigue_rotation.py:116 apply_output`|160571|158335|178469|181027|Both||
|`native/rulebook/fatigue_rotation.py:127 advance`|31130|30852|34340|36175|Both|braking|
|`native/rulebook/fatigue_rotation.py:164 choose`|58|55|88|70|Both||
|`native/rulebook/fatigue_rotation.py:165 <genexpr>`|141|123|254|172|Both||
|`native/rulebook/fatigue_rotation.py:221 swap`|117|107|134|115|Both||
|`native/rulebook/fatigue_rotation.py:225 log_swap`|118|107|134|115|Both||
|`native/rulebook/fatigue_rotation.py:245 record`|1|1|1|1|Both||
|`native/rulebook/planned_rotation.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/planned_rotation.py:12 split_waves`|2|2|2|2|Both||
|`native/rulebook/planned_rotation.py:25 resting_wave`|296|281|274|322|Both||
|`native/rulebook/planned_rotation.py:37 PlannedRotation`|1|1|1|1|Both||
|`native/rulebook/planned_rotation.py:38 __init__`|1|1|1|1|Both||
|`native/rulebook/planned_rotation.py:49 <genexpr>`|32|32|32|32|Both||
|`native/rulebook/planned_rotation.py:58 plan_record`|1|1|1|1|Both||
|`native/rulebook/planned_rotation.py:61 needs_rest`|7683|7306|7124|8372|Both||
|`native/rulebook/planned_rotation.py:64 bench`|98|94|120|105|Both||
|`native/rulebook/planned_rotation.py:66 <genexpr>`|277|255|366|289|Both||
|`native/rulebook/planned_rotation.py:70 rotate`|62236|61674|68650|72320|Both||
|`native/rulebook/planned_rotation.py:111 <genexpr>`|138|133|152|140|Both||
|`native/rulebook/planned_rotation.py:118 log_swap`|118|107|134|115|Both||
|`native/rulebook/substitutions.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/substitutions.py:5 init`|1|1|1|1|Both||
|`native/rulebook/substitutions.py:8 can_enter`|254689|253479|276724|288666|Both||
|`native/rulebook/substitutions.py:11 substitute`|120|109|136|117|Both||
|`native/rulebook/substitutions.py:25 <genexpr>`|5400|4905|6120|5265|Both||
|`native/rulebook/substitutions.py:49 fill`|62228|61664|68640|72310|Both||
|`native/rulebook/substitutions.py:59 <lambda>`|10|0|0|0|F||
|`native/rulebook/substitutions.py:93 end_period`|4|4|4|4|Both||
|`native/rulebook/substitutions.py:98 invariants`|60734|60483|64576|66411|Both||
|`native/rulebook/substitutions.py:105 <genexpr>`|5466060|5443470|5811840|5976990|Both||
|`native/rulebook/substitutions.py:106 <genexpr>`|5466060|5443470|5811840|5976990|Both||

## Generated / unattributed

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`<string>:1 <lambda>`|8215|8444|33192|35678|Both||
|`<string>:1 <module>`|24|24|30|30|Both||
|`<string>:1 __create_fn__`|19|19|25|25|Both||
|`<string>:2 __init__`|20764669|21054977|23545489|24383239|Both||
|`<string>:14 __eq__`|1945331|2003522|1471774|1492999|Both||
|`<string>:17 __eq__`|676907|652142|996079|1184193|Both||
|`<string>:24 __eq__`|138601|139151|145026|145128|Both||
|`<string>:38 __hash__`|0|0|42146|44270|E||
|`<string>:40 __eq__`|31|31|31|31|Both||

## Locomotion and body

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`core_src/match.py:183 c4b_gait`|26375|26291|27009|27123|Both||
|`core_src/match.py:203 c4b_land_tau`|103|113|29|29|Both||
|`core_src/match.py:208 c4b_lateral`|228390|231536|261835|258853|Both||
|`core_src/match.py:210 c4b_plant`|228390|231536|261835|258853|Both||
|`core_src/match.py:212 c4b_lift`|217658|220220|251138|247278|Both||
|`core_src/match.py:215 c4b_down`|10931|11438|11242|12179|Both||
|`core_src/match.py:220 c4b_step`|631521|630984|648216|650952|Both||
|`core_src/match.py:276 c4c_body`|9147|8938|15946|15185|Both||
|`core_src/match.py:478 c4c_land_due`|62229|61665|68641|72311|Both||
|`core_src/match.py:483 c4c_land`|18|6|18|15|Both||
|`core_src/match.py:727 move_players`|32860|32482|36685|38510|Both|braking|
|`core_src/match.py:1046 c3_at`|5190|5661|4737|4297|Both||
|`core_src/match.py:1149 c3_step`|26375|26291|27009|27123|Both||
|`core_src/match.py:1191 c3_desired`|2015144|2170924|2511986|2490689|Both|braking|
|`core_src/match.py:1261 c3_move`|32860|32482|36685|38510|Both|braking|
|`core_src/match.py:1377 c3_cross`|1009764|1186089|1231097|1120869|Both||
|`core_src/match.py:1393 c3_run`|20674|21382|25255|25146|Both|braking|
|`core_src/match.py:1756 c3_zone_left`|136|133|24|20|Both||
|`core_src/match.py:1804 c3_driven`|98186|112111|44968|36254|Both|braking|
|`core_src/match.py:1827 c3_no_time`|2|1|4|2|Both|braking|
|`core_src/match.py:1950 c3_span`|102978|100828|17316|16590|Both||
|`core_src/match.py:1953 c3_recover`|1250069|1326738|1433665|1380647|Both||
|`core_src/match.py:1961 c3_ground`|165|177|27|34|Both||
|`core_src/types.py:81 speed`|1461528|1450990|1586829|1632807|Both||
|`native/edge_control.py:1 <module>`|1|1|1|1|Both||
|`native/edge_control.py:14 mouth_path`|758468|755719|779131|777897|Both||
|`native/edge_control.py:26 lines`|160090|156871|226468|201912|Both||
|`native/edge_control.py:35 ground_recovery`|654460|651616|691614|692985|Both||
|`native/edge_control.py:41 clamp_aim`|726394|724325|733739|737377|Both||
|`native/edge_control.py:46 margin`|2901109|2893236|2932400|2946506|Both||
|`native/edge_control.py:75 propulsion`|8561|8839|10403|8995|Both||
|`native/edge_control.py:92 update`|1903042|2063251|2336857|2274315|Both|braking|
|`native/edge_control.py:112 <genexpr>`|56503|52132|71134|59073|Both||
|`native/edge_control.py:148 eligible`|2575155|2732365|3040713|2980314|Both||
|`native/edge_control.py:149 <genexpr>`|2575155|2732365|3040713|2980314|Both||
|`native/edge_control.py:151 attack_goal`|2575155|2732365|3040713|2980314|Both||
|`native/edge_control.py:154 propulsion_step`|2015144|2170924|2511986|2490689|Both||
|`native/edge_control.py:159 target`|784103|776681|878718|922119|Both|braking|
|`native/geometry.py:14 body_out`|19388|19368|14236|15135|Both||
|`native/port.py:44 body`|306158|305071|329316|341498|Both|braking|
|`native/port.py:635 last_core_motion`|254344|253169|276057|288015|Both||
|`native/port.py:642 core_maneuver`|227|251|60|65|Both||
|`native/port.py:781 keeper_motor`|26375|26291|27009|27123|Both|fatigue_rotation, keeper_interrupt|
|`native/prism_motion.py:15 maneuver`|216|239|59|64|Both||
|`native/prism_motion.py:39 reflex_gain`|2570|2361|3863|3963|Both||
|`native/prism_motion.py:44 stretch_maximum`|3|109|3|15|Both||
|`native/roster.py:51 speed_mps`|44|44|44|44|Both||
|`native/roster.py:59 braking`|44|44|44|44|Both||
|`native/roster.py:71 max_throw_speed`|44|44|44|44|Both||
|`native/rulebook/run_by.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/run_by.py:9 sample`|1211|1311|1386|1665|Both||
|`native/rulebook/run_by.py:15 closest`|1200|1298|1382|1654|Both||
|`native/rulebook/run_by.py:19 <genexpr>`|4800|5192|5528|6616|Both||
|`native/rulebook/run_by.py:21 <genexpr>`|4800|5192|5528|6616|Both||
|`native/rulebook/run_by.py:22 <genexpr>`|6000|6490|6910|8270|Both||
|`native/rulebook/run_by.py:28 RunByLog`|1|1|1|1|Both||
|`native/rulebook/run_by.py:29 __init__`|1|1|1|1|Both||
|`native/rulebook/run_by.py:40 start_mesh`|16|17|7|12|Both||
|`native/rulebook/run_by.py:57 mesh_read_sample`|11|13|4|11|Both||
|`native/rulebook/run_by.py:91 end_mesh`|16|17|7|12|Both||
|`native/rulebook/run_by.py:94 <genexpr>`|10|8|4|19|Both||
|`native/rulebook/run_by.py:102 start_give`|18|20|145|175|Both||
|`native/rulebook/run_by.py:105 <genexpr>`|36|40|290|350|Both||
|`native/rulebook/run_by.py:111 movement_admitted`|254344|253169|276057|288015|Both||
|`native/rulebook/run_by.py:125 exchange_sample`|50|57|417|508|Both||
|`native/rulebook/run_by.py:130 <genexpr>`|150|171|1251|1524|Both||
|`native/rulebook/run_by.py:136 <genexpr>`|64|74|544|666|Both||
|`native/rulebook/run_by.py:138 <genexpr>`|62|71|538|659|Both||
|`native/rulebook/run_by.py:140 <genexpr>`|94|108|810|992|Both||
|`native/rulebook/run_by.py:141 <lambda>`|62|71|538|659|Both||
|`native/rulebook/run_by.py:153 finish_give`|18|20|145|175|Both||
|`native/rulebook/run_by.py:159 start`|191|224|175|186|Both||
|`native/rulebook/run_by.py:170 mesh_decision`|6252|6177|4493|4730|Both||
|`native/rulebook/run_by.py:197 decision`|55|59|660|647|Both||
|`native/rulebook/run_by.py:208 record`|191|224|175|186|Both||
|`native/rulebook/run_by.py:213 close`|315|372|296|312|Both||
|`native/rulebook/run_by.py:218 renew`|1634|1771|1947|2176|Both||
|`native/rulebook/run_by.py:250 result`|1|1|1|1|Both||

## Observation construction

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`audit/native/rh48/evidence.py:1 <module>`|1|1|1|1|Both||
|`audit/native/rh48/evidence.py:11 collect`|1|1|1|1|Both||
|`native/edge_control.py:64 view_aim`|54281|55211|29883|31378|Both|blitz_recovery_aim, braking|
|`native/oracle/snapshot.py:49 create`|1|1|1|1|Both||
|`native/port.py:377 view`|254438|253263|276151|288109|Both|fatigue_rotation|
|`native/port.py:443 core_tracks`|254130|252974|275611|287539|Both|projected_beliefs|
|`native/restart_metric.py:33 observe`|31114|30832|34320|36155|Both|braking, planning_speed|
|`native/rulebook/port.py:260 view`|254438|253263|276151|288109|Both|archer_cycle, defender_baseline, pass_speed, rb319_ball_in_play_enabled, rb321_ball_material_enabled, rb3_carrier_moves_enabled, rb3_handoff_block_enabled, reach_by_ability, read_handoff, throw_speed_search, zone_pursuit|
|`native/rulebook/report_fields.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/report_fields.py:18 init`|1|1|1|1|Both||
|`native/rulebook/report_fields.py:23 close_carry`|228|148|188|221|Both||
|`native/rulebook/report_fields.py:30 emit`|21698|23251|48274|49253|Both||
|`native/rulebook/report_fields.py:52 carry`|20042|20003|15098|16106|Both||
|`native/rulebook/report_fields.py:60 foul`|3|0|0|1|Both||
|`native/rulebook/report_fields.py:77 add_score`|62|50|68|81|Both||
|`native/rulebook/report_fields.py:83 publish`|451|412|548|558|Both||
|`native/rulebook/report_fields.py:89 impact`|27|22|19|26|Both||
|`native/rulebook/report_fields.py:90 <genexpr>`|54|44|38|52|Both||
|`native/rulebook/report_fields.py:91 <genexpr>`|27|22|19|26|Both||
|`native/rulebook/report_fields.py:93 <genexpr>`|51|42|37|48|Both||
|`native/rulebook/run_by.py:52 fresh_tracks`|324|349|372|461|Both||
|`native/rulebook/run_by.py:75 runner_view`|585|649|626|699|Both||
|`native/rulebook/run_by.py:222 observe`|908|985|1120|1327|Both||
|`native/rulebook/stats_ledger.py:84 observe_release`|395|371|656|716|Both||
|`native/rulebook/stats_ledger.py:93 observe_carry`|20042|20003|15098|16106|Both||
|`native/rulebook/stats_ledger.py:99 observe_award`|295|280|273|321|Both||
|`native/rulebook/stats_ledger.py:111 observe_score`|62|50|68|81|Both||
|`native/rulebook/tackle_stats.py:10 observe`|51489|50414|8658|8295|Both||
|`native/run.py:43 observed_step`|31121|30841|34329|36164|Both||

## Orchestration and records

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`audit/native/blitz1/trial.py:33 config`|1|1|1|1|Both|active_reflex_observers, boundary_cross_y, carry_value, edge_control, endline_held_ball, universal_set_speed, universal_unset|
|`audit/native/blitz1/trial.py:37 <genexpr>`|5|5|5|5|Both||
|`audit/native/blitz1/trial.py:40 <genexpr>`|3|3|3|3|Both||
|`audit/native/cx/reference.py:109 <lambda>`|1|1|1|1|Both||
|`audit/native/soak/run.py:118 match_inputs`|1|1|1|1|Both||
|`audit/native/soak/run.py:133 play`|1|1|1|1|Both|play_calls, read_handoff|
|`b1/core.py:95 <genexpr>`|238712|244360|179506|182183|Both||
|`b1/core.py:98 <genexpr>`|13048|13261|9828|9970|Both||
|`b1/core.py:103 <genexpr>`|26096|26522|19656|19940|Both||
|`b1/core.py:109 <lambda>`|120133|122145|89683|91551|Both||
|`b1/core.py:142 <lambda>`|104554|106416|77308|78239|Both||
|`b1/core.py:158 <lambda>`|38731|39381|29172|29494|Both||
|`core_src/match.py:1 <module>`|1|1|1|1|Both||
|`core_src/match.py:39 Match`|1|1|1|1|Both||
|`core_src/match.py:40 __init__`|1|1|1|1|Both|braking, carry_value, pass_signal|
|`core_src/match.py:103 active_field`|68593|67890|79918|81118|Both||
|`core_src/match.py:165 c4a_roster`|1|1|1|1|Both||
|`core_src/match.py:235 <lambda>`|108|105|31|30|Both||
|`core_src/match.py:252 <genexpr>`|1890060|1888075|1940917|1948547|Both||
|`core_src/match.py:269 <lambda>`|424078|428775|490458|481743|Both||
|`core_src/match.py:283 <genexpr>`|36588|35752|63784|60740|Both||
|`core_src/match.py:295 <genexpr>`|256|88|216|192|Both||
|`core_src/match.py:300 at`|241988|235132|500395|514005|Both||
|`core_src/match.py:303 <genexpr>`|967952|940528|2001580|2056020|Both||
|`core_src/match.py:304 <genexpr>`|967952|940528|2001580|2056020|Both||
|`core_src/match.py:309 <genexpr>`|196|164|448|356|Both||
|`core_src/match.py:311 <genexpr>`|196|164|448|356|Both||
|`core_src/match.py:322 <genexpr>`|360|212|516|396|Both||
|`core_src/match.py:323 <genexpr>`|360|212|516|396|Both||
|`core_src/match.py:1042 c3_init`|1|1|1|1|Both||
|`core_src/match.py:1049 c3_note`|4906|5367|4810|4344|Both||
|`core_src/match.py:1131 c3_save`|26375|26291|27009|27123|Both||
|`core_src/match.py:1138 c3_restore`|1745|1649|2364|2354|Both||
|`core_src/match.py:1351 <genexpr>`|5623072|5319706|6570248|6409514|Both||
|`core_src/match.py:1402 <lambda>`|13506|15115|4111|3588|Both||
|`core_src/match.py:1657 <lambda>`|132|148|20|26|Both||
|`core_src/match.py:1792 <genexpr>`|485350|561414|187488|131730|Both||
|`core_src/match.py:1797 <genexpr>`|79441|108665|22597|13905|Both||
|`core_src/match.py:1939 <lambda>`|33|29|7|8|Both||
|`core_src/match.py:1972 <genexpr>`|412|400|29|29|Both||
|`core_src/match.py:1972 <lambda>`|260|247|16|15|Both||
|`core_src/match.py:1985 <genexpr>`|439|409|30|32|Both||
|`core_src/match.py:1987 <lambda>`|227|216|14|13|Both||
|`core_src/match.py:1988 <genexpr>`|8|11|3|4|Both||
|`core_src/match.py:1989 <lambda>`|4|6|1|3|Both||
|`core_src/match.py:2103 <genexpr>`|306|248|398|456|Both||
|`core_src/match.py:2179 <genexpr>`|36588|35752|63784|60740|Both||
|`core_src/match.py:2182 <genexpr>`|2925646|2862548|5112064|4864332|Both||
|`core_src/match.py:2184 <genexpr>`|1455580|1410503|2504582|2407713|Both||
|`core_src/match.py:2201 <genexpr>`|1679776|1643792|2930872|2789472|Both||
|`core_src/match.py:2258 <genexpr>`|0|8|8|112|Both||
|`core_src/match.py:2263 <genexpr>`|7743|7655|10193|10097|Both||
|`core_src/match.py:2265 <genexpr>`|8488|8380|11528|11252|Both||
|`core_src/match.py:2271 <genexpr>`|392|268|388|496|Both||
|`core_src/match.py:2276 <lambda>`|2225|2160|3041|2936|Both||
|`core_src/match.py:2277 <lambda>`|2106|2009|2815|2778|Both||
|`core_src/match.py:2296 <genexpr>`|340|256|604|504|Both||
|`core_src/match.py:2298 <genexpr>`|340|256|604|504|Both||
|`core_src/match.py:2380 process_events`|26375|26291|27009|27123|Both||
|`core_src/match.py:2396 <genexpr>`|322236|333984|319488|309312|Both||
|`core_src/match.py:2413 <genexpr>`|10175|10580|9532|9282|Both||
|`core_src/match.py:2509 record`|26375|26291|27009|27123|Both||
|`core_src/match.py:2573 pocket_init`|1|1|1|1|Both|braking|
|`core_src/match.py:2846 pocket_record`|26375|26291|27009|27123|Both||
|`core_src/policies.py:1 <module>`|1|1|1|1|Both||
|`core_src/policies.py:7 Tactics`|1|1|1|1|Both||
|`core_src/policies.py:38 mix_tactics`|2|2|2|2|Both||
|`core_src/policies.py:49 make_roster`|2|2|2|2|Both|braking|
|`core_src/policies.py:79 Policy`|1|1|1|1|Both||
|`core_src/policies.py:80 __init__`|2|2|2|2|Both||
|`core_src/types.py:1 <module>`|1|1|1|1|Both||
|`core_src/types.py:5 Phase`|1|1|1|1|Both||
|`core_src/types.py:7 BallMode`|1|1|1|1|Both||
|`core_src/types.py:10 Attributes`|1|1|1|1|Both||
|`core_src/types.py:43 Player`|1|1|1|1|Both||
|`core_src/types.py:66 <lambda>`|44|44|44|44|Both||
|`core_src/types.py:67 <lambda>`|44|44|44|44|Both||
|`core_src/types.py:70 <lambda>`|44|44|44|44|Both||
|`core_src/types.py:71 <lambda>`|44|44|44|44|Both||
|`core_src/types.py:72 <lambda>`|44|44|44|44|Both||
|`core_src/types.py:79 radius`|5226736|5475745|6079187|5949645|Both||
|`core_src/types.py:83 hand_height`|1166708|1154190|1696726|1856697|Both||
|`core_src/types.py:85 eligible`|5161679|5271609|5423191|5489327|Both||
|`core_src/types.py:86 frozen`|19601884|19683696|20951740|21762310|Both||
|`core_src/types.py:88 Ball`|1|1|1|1|Both||
|`core_src/types.py:108 Arrow`|1|1|1|1|Both||
|`core_src/types.py:126 Quiver`|1|1|1|1|Both||
|`core_src/types.py:157 Event`|1|1|1|1|Both||
|`core_src/types.py:165 MatchState`|1|1|1|1|Both||
|`core_src/types.py:173 <lambda>`|1|1|1|1|Both||
|`core_src/types.py:176 <lambda>`|1|1|1|1|Both||
|`core_src/types.py:187 <lambda>`|1|1|1|1|Both||
|`core_src/types.py:200 <lambda>`|1|1|1|1|Both||
|`core_src/types.py:201 <lambda>`|1|1|1|1|Both||
|`core_src/types.py:203 <lambda>`|1|1|1|1|Both||
|`core_src/types.py:218 other`|930286|916483|985589|1025799|Both||
|`core_src/types.py:219 attack_sign`|597308|602029|628305|658648|Both||
|`core_src/types.py:220 attack_goal`|126182|133994|73094|74119|Both||
|`core_src/types.py:221 own_zone`|680194|631457|672384|684553|Both||
|`native/config.py:70 record`|28|28|28|28|Both||
|`native/config.py:73 digest`|3|3|3|3|Both||
|`native/config.py:175 is_v3`|1|1|1|1|Both||
|`native/config.py:178 is_attr`|1|1|1|1|Both||
|`native/emergence/params.py:57 as_dict`|4|4|4|4|Both||
|`native/ladder.py:1 <module>`|1|1|1|1|Both||
|`native/ladder.py:22 <genexpr>`|572|404|858|934|Both||
|`native/ladder.py:38 pass_target`|41042|42927|239223|254771|Both|throw_speed_search|
|`native/nbl_roster.py:30 load_nbl_workbook`|1|1|1|1|Both||
|`native/nbl_roster.py:48 <genexpr>`|2|2|2|2|Both||
|`native/nbl_roster.py:67 <lambda>`|54|54|54|54|Both||
|`native/nbl_roster.py:70 <lambda>`|396|396|396|396|Both||
|`native/nbl_roster.py:110 <genexpr>`|40|40|40|40|Both||
|`native/nbl_roster.py:120 <genexpr>`|46|46|46|46|Both||
|`native/port.py:24 digest`|508578|506226|552002|575917|Both||
|`native/port.py:54 __init__`|1|1|1|1|Both|braking, edge_aim, edge_brake, edge_turn, endline_held_ball, fatigue_rotation, universal_unset|
|`native/port.py:71 <genexpr>`|3|3|3|3|Both||
|`native/port.py:75 <genexpr>`|2248|2248|2248|2248|Both||
|`native/port.py:78 active_record`|44|44|44|44|Both||
|`native/port.py:90 attr_validate`|132|132|132|132|Both|braking|
|`native/port.py:96 uniform`|2|2|2|2|Both||
|`native/port.py:156 within`|789|794|2185|3184|Both||
|`native/port.py:157 <genexpr>`|3156|3176|8740|12736|Both||
|`native/port.py:178 <lambda>`|26375|26291|27009|27123|Both||
|`native/port.py:219 <lambda>`|475|498|165|156|Both||
|`native/port.py:225 <genexpr>`|2238|2070|3862|3746|Both||
|`native/port.py:229 <lambda>`|298242|345866|90568|75870|Both||
|`native/port.py:230 <lambda>`|51489|50414|8658|8295|Both||
|`native/port.py:231 <lambda>`|157907|167474|120796|126462|Both||
|`native/port.py:242 verify_effective`|2|2|2|2|Both||
|`native/port.py:249 <genexpr>`|24|24|24|24|Both||
|`native/port.py:269 active_ids`|58497|58095|63566|66584|Both||
|`native/port.py:270 <genexpr>`|1574148|1566689|1714616|1795641|Both||
|`native/port.py:272 decision_interval_ms`|314299|361669|182562|173504|Both||
|`native/port.py:280 prism_decision_interval_ms`|566044|621174|231471|221968|Both||
|`native/port.py:343 <genexpr>`|770339|769387|815772|859712|Both||
|`native/port.py:381 <genexpr>`|508782|506432|552208|576124|Both||
|`native/port.py:430 <genexpr>`|3560816|3544366|3864798|4032210|Both||
|`native/port.py:455 <lambda>`|2146214|2250781|2657727|2702058|Both||
|`native/port.py:463 <lambda>`|4243503|4337137|4896605|5075867|Both||
|`native/port.py:471 <genexpr>`|256680|255682|276379|288273|Both||
|`native/port.py:473 <genexpr>`|256498|255579|276354|288274|Both||
|`native/port.py:475 submit`|254344|253169|276057|288015|Both||
|`native/port.py:481 _submit_intent`|254344|253169|276057|288015|Both|archer_cycle, blitz_draw_limit, neutral_snap_hold, pass_signal|
|`native/port.py:655 resolve`|737|689|1110|1269|Both|archer_cycle, reach_by_ability, read_handoff|
|`native/port.py:714 <genexpr>`|8916|8964|26040|38016|Both||
|`native/port.py:796 <genexpr>`|3086|2848|4430|4826|Both||
|`native/port.py:831 <genexpr>`|4256|1526|3827|3276|Both||
|`native/port.py:863 step`|31115|30833|34321|36156|Both|mouth_boundary, neutral_snap_hold|
|`native/roster.py:47 clamp`|160198|157995|177947|180471|Both||
|`native/roster.py:55 acceleration`|44|44|44|44|Both||
|`native/roster.py:63 turning`|44|44|44|44|Both||
|`native/roster.py:67 throw_x`|160198|157995|177947|180471|Both||
|`native/roster.py:76 throw_error_base_deg`|160154|157951|177903|180427|Both||
|`native/roster.py:80 sensor_noise_scale`|44|44|44|44|Both||
|`native/roster.py:97 record`|88|88|88|88|Both||
|`native/roster.py:114 record`|2|2|2|2|Both||
|`native/roster.py:118 _header_map`|2|2|2|2|Both||
|`native/roster.py:134 _number`|1944|1944|1944|1944|Both||
|`native/roster.py:139 load_rows`|2|2|2|2|Both||
|`native/roster.py:196 <genexpr>`|138|138|138|138|Both||
|`native/roster.py:204 <genexpr>`|748|748|748|748|Both||
|`native/roster.py:205 <genexpr>`|748|748|748|748|Both||
|`native/roster.py:238 engine_order`|2|2|2|2|Both||
|`native/roster.py:248 mapped_values`|44|44|44|44|Both||
|`native/rulebook/ball_ground.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/ball_ground.py:74 enabled`|1|1|1|1|Both|rb320_exact_bounce|
|`native/rulebook/config.py:108 record`|28|28|28|28|Both|archer_cycle, fatigue_rotation, neutral_snap_hold, rb319_ball_in_play_enabled, rb320_exact_bounce, rb321_ball_material_enabled, rb332_boundary_guard, rb332_carry_finish, rb332_fresh_takedown, rb332_pass_clearance, rb3_carrier_moves_enabled, rb3_handoff_block_enabled|
|`native/rulebook/config.py:160 __post_init__`|1|1|1|1|Both|archer_cycle, atlas_adaptive, atlas_eb, atlas_eb3, atlas_eb4, atlas_eb5, atlas_eb6, cadence, carry_value, edge_control, fatigue_rotation, play_calls, playbook2, playbook22, playbook22_attacks, playbook22_attacks_v2, playbook3, playbook4|
|`native/rulebook/config.py:210 <genexpr>`|4|4|4|4|Both||
|`native/rulebook/config.py:214 <genexpr>`|20|20|20|20|Both||
|`native/rulebook/config.py:235 <genexpr>`|120|120|120|120|Both||
|`native/rulebook/config.py:246 <genexpr>`|3|3|3|3|Both||
|`native/rulebook/port.py:53 __init__`|1|1|1|1|Both|braking, fatigue_rotation, pass_speed, play_calls, rb3_carrier_moves_enabled, rb3_handoff_block_enabled, read_handoff|
|`native/rulebook/port.py:65 <genexpr>`|5|5|5|5|Both||
|`native/rulebook/port.py:103 <genexpr>`|12|12|12|12|Both||
|`native/rulebook/port.py:106 <genexpr>`|4|4|4|4|Both||
|`native/rulebook/port.py:109 <genexpr>`|4|4|4|4|Both||
|`native/rulebook/port.py:127 intermission_pending`|347716|345703|379055|396518|Both||
|`native/rulebook/port.py:130 advance_intermission`|9|11|11|11|Both||
|`native/rulebook/port.py:148 step`|31121|30841|34329|36164|Both||
|`native/rulebook/port.py:205 fill_cover`|62228|61664|68640|72310|Both||
|`native/rulebook/port.py:208 assert_invariants`|31114|30832|34320|36155|Both||
|`native/rulebook/port.py:210 <genexpr>`|2893602|2867376|3191760|3362415|Both||
|`native/rulebook/port.py:251 <genexpr>`|10116394|10296484|11466406|11897800|Both||
|`native/rulebook/port.py:252 <genexpr>`|10116394|10296484|11466406|11897800|Both||
|`native/rulebook/port.py:263 <genexpr>`|508688|506338|552114|576030|Both||
|`native/rulebook/port.py:274 <genexpr>`|3554481|3544366|3864798|4032210|Both||
|`native/rulebook/port.py:277 <genexpr>`|0|0|3864798|4032210|E||
|`native/rulebook/port.py:297 <genexpr>`|1980855|2018696|2253847|2334217|Both||
|`native/rulebook/port.py:301 <genexpr>`|3264|3567|3685|3986|Both||
|`native/rulebook/port.py:325 <genexpr>`|0|0|211190|381780|E||
|`native/rulebook/port.py:333 <genexpr>`|0|0|11760|9072|E||
|`native/rulebook/port.py:361 <genexpr>`|0|0|18|46|E||
|`native/rulebook/port.py:363 <genexpr>`|0|0|124|339|E||
|`native/rulebook/port.py:379 <genexpr>`|763032|759507|828171|864045|Both||
|`native/rulebook/port.py:392 <genexpr>`|277970|276150|299838|312774|Both||
|`native/rulebook/port.py:404 <genexpr>`|3411426|3462210|3896755|4063506|Both||
|`native/rulebook/port.py:405 <genexpr>`|3411426|3462210|3896755|4063506|Both||
|`native/rulebook/port.py:406 <genexpr>`|3411426|3462210|3896755|4063506|Both||
|`native/rulebook/port.py:416 _submit_intent`|254344|253169|276057|288015|Both||
|`native/rulebook/rb31_soak.py:30 measure`|1|1|1|1|Both||
|`native/rulebook/rb31_soak.py:46 <genexpr>`|116|75|101|119|Both||
|`native/rulebook/rb31_soak.py:48 <lambda>`|1588|1467|2169|2399|Both||
|`native/rulebook/rb31_soak.py:62 <genexpr>`|45|40|35|45|Both||
|`native/rulebook/rb31_soak.py:65 <genexpr>`|21826|23337|48381|49378|Both||
|`native/rulebook/rb31_soak.py:66 <genexpr>`|297|282|275|323|Both||
|`native/rulebook/rb31_soak.py:68 <genexpr>`|8|2|2|4|Both||
|`native/rulebook/stats_ledger.py:26 __init__`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:44 record`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:52 <genexpr>`|1161|1305|2064|1474|Both||
|`native/rulebook/stats_ledger.py:60 __init__`|1|1|1|1|Both||
|`native/rulebook/stats_ledger.py:69 <genexpr>`|45|45|45|45|Both||
|`native/rulebook/stats_ledger.py:70 <genexpr>`|27|27|27|27|Both||
|`native/rulebook/stats_ledger.py:89 <genexpr>`|248|182|340|368|Both||
|`native/rulebook/stats_ledger.py:114 <genexpr>`|124|100|136|162|Both||
|`native/rulebook/stats_ledger.py:125 sample`|31121|30841|34329|36164|Both||
|`native/rulebook/stats_ledger.py:151 <genexpr>`|7629|7371|7236|8343|Both||
|`native/rulebook/stats_ledger.py:153 before`|31121|30841|34329|36164|Both||
|`native/rulebook/stats_ledger.py:159 <genexpr>`|127880|122958|197667|244080|Both||
|`native/rulebook/stats_ledger.py:161 add`|6398|6581|7694|7983|Both||
|`native/rulebook/stats_ledger.py:165 group`|1130|1075|1466|1662|Both||
|`native/rulebook/stats_ledger.py:169 team`|3994|3816|5657|6100|Both||
|`native/rulebook/stats_ledger.py:173 credit`|301|269|398|429|Both||
|`native/rulebook/stats_ledger.py:176 events`|1|1|1|1|Both||
|`native/rulebook/stats_ledger.py:185 <lambda>`|141|128|212|254|Both||
|`native/rulebook/stats_ledger.py:357 turnover`|239|219|330|348|Both||
|`native/rulebook/stats_ledger.py:366 possessions`|1|1|1|1|Both||
|`native/rulebook/stats_ledger.py:372 loss`|196|182|236|188|Both||
|`native/rulebook/stats_ledger.py:380 <genexpr>`|63|51|69|82|Both||
|`native/rulebook/stats_ledger.py:381 <genexpr>`|5|5|5|5|Both||
|`native/rulebook/stats_ledger.py:382 <genexpr>`|646|606|913|1015|Both||
|`native/rulebook/stats_ledger.py:383 <genexpr>`|586|565|818|914|Both||
|`native/rulebook/stats_ledger.py:385 <lambda>`|1539|1447|2141|2366|Both||
|`native/rulebook/stats_ledger.py:386 <genexpr>`|116|75|101|119|Both||
|`native/rulebook/stats_ledger.py:387 <lambda>`|1654|1521|2241|2484|Both||
|`native/rulebook/stats_ledger.py:426 build`|1|1|1|1|Both||
|`native/rulebook/stats_ledger.py:461 <genexpr>`|8|8|8|8|Both||
|`native/rulebook/stats_ledger.py:462 <genexpr>`|488|450|682|710|Both||
|`native/rulebook/stats_ledger.py:463 <genexpr>`|10|9|9|9|Both||
|`native/rulebook/stats_ledger.py:469 <genexpr>`|488|450|682|710|Both||
|`native/rulebook/stats_ledger.py:472 <genexpr>`|245|226|342|356|Both||
|`native/rulebook/stats_ledger.py:477 <genexpr>`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:478 <genexpr>`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:479 <genexpr>`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:480 <genexpr>`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:481 <genexpr>`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:482 <genexpr>`|46|46|46|46|Both||
|`native/rulebook/stats_ledger.py:483 <genexpr>`|46|46|46|46|Both||
|`native/run.py:13 reaction_deadline`|247888|246644|273424|285113|Both||
|`native/run.py:26 __init__`|1|1|1|1|Both||
|`native/run.py:35 enable_stats`|1|1|1|1|Both||
|`native/run.py:50 final`|67018|66267|76005|81402|Both||
|`native/run.py:54 advance`|31130|30852|34340|36175|Both|abort_wrap, active_reflex_observers, reach_by_ability, read_handoff|
|`native/run.py:147 <genexpr>`|36|40|290|350|Both||
|`native/run.py:312 play`|1|1|1|1|Both||
|`native/run.py:318 result`|1|1|1|1|Both|play_calls|
|`native/run.py:333 <genexpr>`|297|282|275|323|Both||
|`native/run.py:338 <genexpr>`|297|282|275|323|Both||
|`native/run.py:343 <genexpr>`|738|690|1111|1270|Both||
|`native/run.py:344 <genexpr>`|2783|2625|3265|3614|Both||
|`native/run.py:349 <genexpr>`|10011|10419|7023|7389|Both||
|`native/run.py:350 <genexpr>`|4|1|1|2|Both||
|`native/run.py:351 <genexpr>`|21826|23337|48381|49378|Both||
|`native/run.py:353 <genexpr>`|2783|2625|3265|3614|Both||

## Perception and memory

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`b1/communication.py:67 __post_init__`|1|1|1|1|Both||
|`b1/communication.py:76 __init__`|1|1|1|1|Both||
|`b1/communication.py:127 intake`|254344|253169|276057|288015|Both||
|`b1/communication.py:158 plan_hooks`|198983|199364|201887|202881|Both||
|`b1/communication.py:166 receive_messages`|254344|253169|276057|288015|Both||
|`b1/communication.py:168 <genexpr>`|254344|253169|276057|288015|Both||
|`core_src/engine.py:380 frame_contact`|11|6|3|3|Both||
|`native/perception.py:8 visibility`|27745|27586|29941|31188|Both||
|`native/port.py:296 capture`|27745|27586|29941|31188|Both|contact_layer|
|`native/reaction_clock.py:1 <module>`|1|1|1|1|Both||
|`native/reaction_clock.py:7 set_speed`|22347|20777|29488|31848|Both|braking|
|`native/reaction_clock.py:11 keeper_set_speed`|1554|1430|2218|2416|Both|universal_set_speed|
|`native/reaction_clock.py:17 ReactionClock`|1|1|1|1|Both||
|`native/reaction_clock.py:20 __init__`|1|1|1|1|Both|universal_unset|
|`native/reaction_clock.py:35 <lambda>`|3909|3842|2775|2916|Both||
|`native/reaction_clock.py:39 emit`|21686|23239|48262|49241|Both||
|`native/reaction_clock.py:49 start_course`|737|676|1073|1159|Both||
|`native/reaction_clock.py:73 begin_command`|358969|358986|403208|413249|Both||
|`native/reaction_clock.py:90 perceive`|254344|253169|276057|288015|Both||
|`native/reaction_clock.py:93 admitted_move`|128648|130096|151120|149316|Both||
|`native/reaction_clock.py:106 contact_ready`|223981|223562|40163|38684|Both||
|`native/reaction_clock.py:110 next_deadline`|26375|26291|27009|27123|Both||
|`native/reaction_clock.py:111 <genexpr>`|28570|28426|28134|28300|Both||
|`native/reaction_clock.py:113 execute_moves`|31115|30833|34321|36156|Both||
|`native/rulebook/port.py:213 capture`|27745|27586|29941|31188|Both||
|`native/rulebook/port.py:236 capture_core_metadata`|27745|27586|29941|31188|Both|active_reflex_observers|
|`native/rulebook/read_ball.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/read_ball.py:12 ReadBallSignals`|1|1|1|1|Both||
|`native/rulebook/read_ball.py:13 __init__`|1|1|1|1|Both||
|`native/rulebook/read_ball.py:20 advance`|31515|31266|34780|36677|Both||
|`native/rulebook/read_ball.py:30 cue`|394|425|451|513|Both||
|`native/rulebook/run_calls.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/run_calls.py:6 RunSignal`|1|1|1|1|Both||
|`native/rulebook/run_calls.py:21 RunCalls`|1|1|1|1|Both||
|`native/rulebook/run_calls.py:22 __init__`|1|1|1|1|Both||
|`native/rulebook/run_calls.py:29 send`|638|702|675|762|Both||
|`native/rulebook/run_calls.py:35 advance`|265610|264285|288969|301838|Both||
|`native/rulebook/run_calls.py:54 heard`|234489|233444|254640|265674|Both||
|`native/rulebook/run_calls.py:56 <genexpr>`|234870|233845|255067|266174|Both||
|`native/rulebook/run_calls.py:63 state`|1|1|1|1|Both||

## Restarts

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`core_src/engine.py:300 c4c2_snap`|3245|3360|3247|3133|Both||
|`core_src/types.py:134 Restart`|1|1|1|1|Both||
|`native/port.py:160 attr_restart`|394|423|1529|2468|Both||
|`native/restart_metric.py:20 travel_ms`|1891|1731|2894|3432|Both||
|`native/restart_metric.py:29 __init__`|1|1|1|1|Both||
|`native/restart_metric.py:63 <genexpr>`|6718|5496|17302|20797|Both||
|`native/restart_metric.py:69 summary`|1|1|1|1|Both||
|`native/restart_metric.py:73 count`|32|32|32|32|Both||
|`native/restart_metric.py:74 <genexpr>`|1210|1156|1076|1278|Both||
|`native/restart_metric.py:77 <lambda>`|592|562|548|644|Both||
|`native/restart_metric.py:78 <lambda>`|592|562|548|644|Both||
|`native/restart_metric.py:79 <lambda>`|586|562|496|602|Both||
|`native/restart_metric.py:80 <lambda>`|586|562|496|602|Both||
|`native/restart_metric.py:82 <lambda>`|592|562|548|644|Both||
|`native/restart_metric.py:83 <lambda>`|592|562|548|644|Both||
|`native/restart_metric.py:84 <lambda>`|592|562|548|644|Both||
|`native/restart_metric.py:85 <lambda>`|592|562|548|644|Both||
|`native/restart_metric.py:89 <genexpr>`|10|4|56|46|Both||
|`native/restart_metric.py:90 <genexpr>`|4|4|4|4|Both||
|`native/rulebook/formation.py:38 acquisition_radius`|5534|5232|2232|2496|Both||
|`native/rulebook/formation.py:47 blanket_hold`|524612|568444|562541|559403|Both||
|`native/rulebook/formation.py:52 neutral_intruder`|4837|4566|3225|5051|Both||
|`native/rulebook/formation.py:76 lane_intruder`|231|218|92|104|Both||
|`native/rulebook/formation.py:79 <genexpr>`|231|218|92|104|Both||
|`native/rulebook/formation.py:79 <lambda>`|10164|9592|4048|4576|Both||
|`native/rulebook/formation.py:91 eligible_field`|14806|13724|16070|18028|Both||
|`native/rulebook/formation.py:94 place`|5534|5232|2232|2496|Both||
|`native/rulebook/formation.py:100 form`|31115|30833|34321|36156|Both|lane_plays, neutral_snap_hold, open_menu, playbook2, playbook22, playbook22_attacks, playbook22_attacks_v2, playbook4, quick_game, read_staging_stride|
|`native/rulebook/formation.py:112 <lambda>`|1041|924|901|1023|Both||
|`native/rulebook/formation.py:117 <lambda>`|10164|9592|4092|4576|Both||
|`native/rulebook/formation.py:128 <lambda>`|2302|2180|930|1040|Both||
|`native/rulebook/formation.py:139 required_spot`|5534|5232|680|878|Both||
|`native/rulebook/formation.py:166 <lambda>`|0|0|4092|4576|E||
|`native/rulebook/formation.py:167 <lambda>`|0|0|4092|4576|E||
|`native/rulebook/formation.py:222 <genexpr>`|0|0|0|10|E||
|`native/rulebook/formation.py:229 <genexpr>`|0|0|0|10|E||
|`native/rulebook/formation.py:313 <lambda>`|10164|9592|4092|4576|Both||
|`native/rulebook/formation.py:351 presnap`|4971|4760|8289|10971|Both|neutral_snap_hold|
|`native/rulebook/formation.py:364 presnap_span`|4740|4542|7312|9033|Both||
|`native/rulebook/formation.py:374 snap_events`|1602|1513|513|573|Both||
|`native/rulebook/formation.py:385 <genexpr>`|1943|1827|551|615|Both||
|`native/rulebook/formation.py:397 resolve_snap_event`|119|118|81|89|Both||
|`native/rulebook/formation.py:418 batch`|3364|3478|3328|3222|Both||
|`native/rulebook/formation.py:431 resolve_timers`|65414|64955|71928|75487|Both||
|`native/rulebook/formation.py:439 restart_release`|394|423|1529|2468|Both|neutral_snap_hold, pass_signal|
|`native/rulebook/formation.py:455 <lambda>`|0|0|179694|373257|E||
|`native/rulebook/formation.py:486 hold_step`|33731|33319|35151|37080|Both||
|`native/rulebook/formation.py:492 <genexpr>`|4036|3829|1255|1401|Both||
|`native/rulebook/period_start.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/period_start.py:21 coin`|1|1|1|1|Both||
|`native/rulebook/period_start.py:25 offence_for`|4|4|4|4|Both||
|`native/rulebook/period_start.py:43 init`|1|1|1|1|Both||
|`native/rulebook/period_start.py:55 period_start`|4|4|4|4|Both||
|`native/rulebook/period_start.py:81 timers`|65414|64955|71928|75487|Both||
|`native/rulebook/period_start.py:93 restart_release`|394|423|644|634|Both||
|`native/rules.py:88 close_restart`|603|573|560|655|Both||
|`native/rules.py:351 restart_release`|346|339|272|348|Both|neutral_snap_hold|

## Rules and referee

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`b1/possession.py:1 <module>`|1|1|1|1|Both||
|`b1/possession.py:22 UnresolvedOutcome`|1|1|1|1|Both||
|`b1/possession.py:26 RulesConfig`|1|1|1|1|Both||
|`b1/possession.py:35 PublicRulesState`|1|1|1|1|Both||
|`b1/possession.py:54 PossessionTracker`|1|1|1|1|Both||
|`b1/possession.py:55 __init__`|5|5|5|5|Both||
|`b1/possession.py:58 <genexpr>`|15|15|15|15|Both||
|`b1/possession.py:77 other`|9|7|4|3|Both||
|`b1/possession.py:80 in_zone`|184897|186585|177845|179071|Both||
|`b1/possession.py:84 _log`|2782|2624|3264|3613|Both||
|`b1/possession.py:90 _reset_clocks`|1336|1241|1509|1674|Both||
|`b1/possession.py:99 _uncontested_ms`|41093|40230|45732|48547|Both||
|`b1/possession.py:102 _defender_touch`|157|132|273|261|Both||
|`b1/possession.py:111 _teammate_first_touch`|492|472|596|664|Both||
|`b1/possession.py:125 step`|126013|125007|138458|145361|Both||
|`b1/possession.py:294 public`|27751|27588|29945|31191|Both||
|`b1/possession.py:299 <genexpr>`|83253|82764|89835|93573|Both||
|`b1/possession.py:300 <genexpr>`|83253|82764|89835|93573|Both||
|`b1/possession.py:302 keeper_protected`|237|181|64|101|Both||
|`core_src/engine.py:1 <module>`|1|1|1|1|Both||
|`core_src/engine.py:10 RulesError`|1|1|1|1|Both||
|`core_src/engine.py:11 MatchFinal`|1|1|1|1|Both||
|`core_src/engine.py:16 Engine`|1|1|1|1|Both||
|`core_src/engine.py:17 __init__`|1|1|1|1|Both||
|`core_src/engine.py:44 zone`|1457457|1452760|1487706|1494137|Both||
|`core_src/engine.py:46 territory`|940|852|1632|1722|Both||
|`core_src/engine.py:61 emit`|21853|23363|48407|49410|Both||
|`core_src/engine.py:68 eligible`|1829558|1936366|1676812|1649535|Both||
|`core_src/engine.py:75 live`|33547|33123|37700|39615|Both||
|`core_src/engine.py:166 reconstruction_check`|594|566|822|914|Both||
|`core_src/engine.py:219 c1_reason`|1298|1208|1738|1850|Both||
|`core_src/engine.py:251 c1_commit`|649|604|869|925|Both||
|`core_src/engine.py:276 follow_carrier`|20039|20000|15081|16093|Both||
|`core_src/engine.py:301 <lambda>`|22715|23520|22729|21931|Both||
|`core_src/engine.py:348 <genexpr>`|1580|1484|2624|2864|Both||
|`core_src/engine.py:761 c4b_origin`|470|426|816|861|Both||
|`core_src/engine.py:770 <lambda>`|537|477|1010|1031|Both||
|`core_src/engine.py:781 c4b_set_origin`|422|392|719|773|Both||
|`core_src/engine.py:988 go_down`|179|182|43|48|Both||
|`core_src/engine.py:998 grounded`|22|34|16|23|Both||
|`core_src/engine.py:1007 freeze`|24|20|18|22|Both||
|`core_src/engine.py:1051 arrow_impact`|27|22|19|26|Both||
|`core_src/engine.py:1052 <genexpr>`|54|44|38|52|Both||
|`core_src/engine.py:1121 boundary`|65|63|181|218|Both||
|`core_src/engine.py:1265 terminal_resolve`|3245|3360|3247|3133|Both||
|`core_src/engine.py:1336 validate_lineup`|1|1|1|1|Both||
|`core_src/engine.py:1341 <genexpr>`|26|26|26|26|Both||
|`core_src/engine.py:1342 <genexpr>`|26|26|26|26|Both||
|`core_src/engine.py:1343 <genexpr>`|26|26|26|26|Both||
|`core_src/engine.py:1476 exchange_ends`|3|3|3|3|Both||
|`core_src/engine.py:1481 <genexpr>`|2|4|0|2|Both||
|`core_src/engine.py:1489 complete`|1|1|1|1|Both||
|`core_src/engine.py:1532 dispatch`|5619|5924|5447|5126|Both||
|`core_src/engine.py:1575 batch`|3245|3360|3247|3133|Both||
|`core_src/engine.py:1581 batch_events`|3245|3360|3247|3133|Both||
|`core_src/engine.py:1585 <genexpr>`|8746|9177|8459|7976|Both||
|`core_src/engine.py:1615 key`|5501|5817|5212|4843|Both||
|`core_src/engine.py:1824 _final_guard`|99|99|99|99|Both||
|`core_src/engine.py:1825 guarded`|42262|42754|38861|39543|Both||
|`core_src/engine.py:1835 <genexpr>`|100|100|100|100|Both||
|`core_src/geometry.py:1 <module>`|1|1|1|1|Both||
|`core_src/geometry.py:4 clamp`|6874288|7080075|8038547|8014388|Both||
|`core_src/geometry.py:5 norm`|6942340|7396797|7497943|7253364|Both||
|`core_src/geometry.py:6 unit`|548486|561605|636643|633946|Both||
|`core_src/geometry.py:20 zone`|1457457|1452760|1487706|1494137|Both||
|`core_src/geometry.py:26 segment_distance`|2997|2784|2328|3072|Both||
|`core_src/geometry.py:31 segment3_distance`|4|7|29|43|Both||
|`core_src/geometry.py:32 <genexpr>`|32|56|232|344|Both||
|`core_src/geometry.py:33 <genexpr>`|16|28|116|172|Both||
|`core_src/geometry.py:34 <genexpr>`|16|28|116|172|Both||
|`core_src/geometry.py:36 legal_goal`|324|276|504|550|Both||
|`native/geometry.py:4 goal_section`|82113|83304|54641|57418|Both||
|`native/geometry.py:22 held_endline_in_play`|425|334|608|643|Both||
|`native/geometry.py:27 held_sideline_in_play`|33|31|120|187|Both||
|`native/rulebook/archery.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/archery.py:6 install`|1|1|1|1|Both|archer_cycle|
|`native/rulebook/archery.py:12 sync`|126022|125014|138462|145364|Both||
|`native/rulebook/archery.py:50 end_period`|4|4|4|4|Both||
|`native/rulebook/archery.py:62 release_checks`|43|38|33|43|Both||
|`native/rulebook/archery.py:79 shoot`|43|38|33|43|Both|archer_cycle|
|`native/rulebook/archery.py:105 <genexpr>`|164|152|132|168|Both||
|`native/rulebook/archery.py:108 <genexpr>`|164|152|132|168|Both||
|`native/rulebook/archery.py:115 freeze`|24|21|18|24|Both||
|`native/rulebook/archery.py:116 <genexpr>`|48|42|36|48|Both||
|`native/rulebook/archery.py:159 <lambda>`|500080|543242|433674|433904|Both||
|`native/rulebook/archery.py:183 arrows`|28120|27940|29373|29477|Both||
|`native/rulebook/archery.py:204 <genexpr>`|212|172|156|216|Both||
|`native/rulebook/authorities.py:11 <lambda>`|1|1|1|1|Both||
|`native/rulebook/authorities.py:12 <lambda>`|1|1|1|1|Both||
|`native/rulebook/authorities.py:20 <lambda>`|1|1|1|1|Both||
|`native/rulebook/authorities.py:23 ruling`|576|525|797|856|Both||
|`native/rulebook/authorities.py:27 budget`|3|3|3|3|Both||
|`native/rulebook/authorities.py:31 quota_limits`|761305|756927|829869|867808|Both||
|`native/rulebook/authorities.py:40 remaining`|509261|506899|552945|577080|Both||
|`native/rulebook/authorities.py:45 enter_period`|3|3|3|3|Both||
|`native/rulebook/authorities.py:56 score`|62|50|68|81|Both||
|`native/rulebook/authorities.py:58 timeout`|9484|9096|14638|18076|Both||
|`native/rulebook/authorities.py:66 <genexpr>`|4718|4254|2631|5832|Both||
|`native/rulebook/authorities.py:71 turnover`|242|223|339|353|Both||
|`native/rulebook/authorities.py:86 arrow`|43|38|33|43|Both||
|`native/rulebook/authorities.py:92 discipline`|3|0|0|1|Both||
|`native/rulebook/authorities.py:109 can_enter`|254689|253479|276724|288666|Both||
|`native/rulebook/authorities.py:125 points`|62|50|68|81|Both||
|`native/rulebook/authorities.py:129 <genexpr>`|116|94|118|140|Both||
|`native/rulebook/discipline.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/discipline.py:4 install`|1|1|1|1|Both||
|`native/rulebook/discipline.py:7 discipline`|3|0|0|1|Both||
|`native/rulebook/discipline.py:19 foul`|3|0|0|1|Both||
|`native/rulebook/discipline.py:71 thaw_buffer`|245941|290309|157645|145929|Both||
|`native/rulebook/discipline.py:74 contact`|245736|290073|157617|145889|Both||
|`native/rulebook/discipline.py:92 contacts`|26375|26291|27009|27123|Both||
|`native/rulebook/discipline.py:111 elapse`|34314|34141|37626|39350|Both||
|`native/rulebook/discipline.py:118 deadline`|31115|30833|34321|36156|Both||
|`native/rulebook/discipline.py:127 release`|395|371|656|716|Both||
|`native/rulebook/discipline.py:132 restart`|394|423|644|634|Both||
|`native/rulebook/discipline.py:138 award`|296|281|274|322|Both||
|`native/rulebook/engine.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/engine.py:9 init`|1|1|1|1|Both||
|`native/rulebook/engine.py:13 publish`|451|412|548|558|Both||
|`native/rulebook/engine.py:27 pause`|9|11|11|11|Both||
|`native/rulebook/engine.py:30 finish_pause`|15|19|19|19|Both||
|`native/rulebook/engine.py:41 end_period`|4|4|4|4|Both||
|`native/rulebook/engine.py:52 elapse`|34314|34141|37626|39350|Both||
|`native/rulebook/engine.py:61 timers`|65414|64955|71928|75487|Both||
|`native/rulebook/engine.py:65 deadline`|31115|30833|34321|36156|Both||
|`native/rulebook/engine.py:68 timeout`|9484|9096|14638|18076|Both||
|`native/rulebook/engine.py:75 add_score`|62|50|68|81|Both||
|`native/rulebook/engine.py:110 terminal`|23|23|23|23|Both||
|`native/rulebook/engine.py:111 guarded`|98490|97661|109815|116327|Both||
|`native/rulebook/review.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/review.py:5 Evidence`|1|1|1|1|Both||
|`native/rulebook/review.py:16 install`|1|1|1|1|Both||
|`native/rulebook/review.py:19 init`|1|1|1|1|Both||
|`native/rulebook/review.py:22 snapshot`|125|113|249|298|Both||
|`native/rulebook/review.py:25 save`|125|113|249|298|Both||
|`native/rulebook/review.py:43 goal`|60|50|68|80|Both||
|`native/rulebook/review.py:60 boundary`|65|63|181|218|Both||
|`native/rulebook/review.py:77 foul`|3|0|0|1|Both||
|`native/rulebook/scoring.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/scoring.py:5 install`|1|1|1|1|Both||
|`native/rulebook/scoring.py:9 init`|1|1|1|1|Both||
|`native/rulebook/scoring.py:12 band`|703|652|971|1084|Both||
|`native/rulebook/scoring.py:14 release`|395|371|656|716|Both||
|`native/rulebook/scoring.py:30 carry_attempt`|20042|20003|15098|16106|Both||
|`native/rulebook/scoring.py:40 follow`|20039|20000|15081|16093|Both||
|`native/rulebook/scoring.py:46 acquire`|585|564|817|913|Both||
|`native/rulebook/scoring.py:56 award`|296|281|274|322|Both||
|`native/rulebook/scoring.py:64 goal`|60|50|68|80|Both||
|`native/rulebook/scoring.py:102 restart_release`|394|423|644|634|Both||
|`native/rulebook/zone_residence.py:1 <module>`|1|1|1|1|Both||
|`native/rulebook/zone_residence.py:18 state`|338696|338459|348084|348989|Both||
|`native/rulebook/zone_residence.py:25 covered_zone`|133620|109486|120332|123019|Both||
|`native/rulebook/zone_residence.py:31 zone_centre`|3|1|3|1|Both||
|`native/rulebook/zone_residence.py:35 opponents_near`|308921|301492|310740|313492|Both||
|`native/rulebook/zone_residence.py:36 <genexpr>`|11023170|10442031|10230254|10368822|Both||
|`native/rulebook/zone_residence.py:40 account`|26387|26294|27025|27140|Both||
|`native/rulebook/zone_residence.py:62 diagnosis`|3|1|3|1|Both||
|`native/rulebook/zone_residence.py:68 <lambda>`|72|24|72|24|Both||
|`native/rulebook/zone_residence.py:70 <lambda>`|75|25|72|24|Both||
|`native/rulebook/zone_residence.py:90 <genexpr>`|72|24|72|24|Both||
|`native/rulebook/zone_residence.py:91 <genexpr>`|5|3|7|1|Both||
|`native/rulebook/zone_residence.py:95 marked_defender`|28700|19645|25112|27985|Both||
|`native/rulebook/zone_residence.py:96 <genexpr>`|761240|489805|502691|574760|Both||
|`native/rulebook/zone_residence.py:101 seed_after_hold`|231|218|92|104|Both||
|`native/rulebook/zone_residence.py:110 residence`|26387|26294|27025|27140|Both||
|`native/rulebook/zone_residence.py:141 install`|1|1|1|1|Both||
|`native/rulebook/zone_residence.py:147 end_period`|4|4|4|4|Both||
|`native/rules.py:1 <module>`|1|1|1|1|Both||
|`native/rules.py:19 init`|1|1|1|1|Both||
|`native/rules.py:41 <lambda>`|33|31|120|187|Both||
|`native/rules.py:46 <lambda>`|425|334|608|643|Both||
|`native/rules.py:49 sync`|126022|125014|138462|145364|Both||
|`native/rules.py:95 award`|296|281|274|322|Both||
|`native/rules.py:118 <lambda>`|260|252|724|872|Both||
|`native/rules.py:141 new_owner`|585|564|817|913|Both||
|`native/rules.py:294 add_score`|62|50|68|81|Both||
|`native/rules.py:322 offside`|0|0|1|0|E||
|`native/rules.py:332 ready`|4256|4104|6677|8246|Both|neutral_snap_hold|
|`native/rules.py:356 <genexpr>`|4601|4241|8100|10704|Both||
|`native/rules.py:387 clock_expiry`|55539|55491|56818|56842|Both||
|`native/rules.py:397 resolve_timers`|65414|64955|71928|75487|Both||
|`native/rules.py:428 next_deadline`|31115|30833|34321|36156|Both||
|`native/rules.py:445 elapse`|34299|34122|37607|39331|Both||
|`native/rules.py:463 freeze`|24|20|18|22|Both||
|`native/rules.py:490 batch_events`|3245|3360|3247|3133|Both||
|`native/rules.py:513 <lambda>`|2136|2112|3010|2971|Both||
|`native/rules.py:518 final_gate`|22|22|22|22|Both||
|`native/rules.py:519 guarded`|165267|164421|179391|186535|Both||

## Substrate and installers

|Code|F1|F2|E1|E2|Key|Local guards|
|---|---|---|---|---|---|---|
|`native/edge_control.py:140 install`|1|1|1|1|Both|blitz_recovery_aim, braking, edge_aim, edge_brake, edge_turn|
|`native/rulebook/ball_ground.py:78 install`|1|1|1|1|Both||
|`native/rulebook/ball_material.py:171 install`|1|1|1|1|Both||
|`native/rulebook/engine.py:5 install`|1|1|1|1|Both||
|`native/rulebook/formation.py:86 install`|1|1|1|1|Both|lane_plays, neutral_snap_hold, open_menu, pass_signal, playbook2, playbook22, playbook22_attacks, playbook22_attacks_v2, playbook4, quick_game, read_staging_stride|
|`native/rulebook/period_start.py:38 install`|1|1|1|1|Both||
|`native/rulebook/report_fields.py:13 install`|1|1|1|1|Both||
|`native/rulebook/stats_ledger.py:81 install`|1|1|1|1|Both||
|`native/rulebook/substitutions.py:2 install`|1|1|1|1|Both||
|`native/rules.py:10 install`|1|1|1|1|Both|endline_held_ball, neutral_snap_hold, sideline_held_ball|
|`native/substrate.py:12 build_core`|1|1|1|1|Both|braking, contact_layer, edge_aim, edge_brake, edge_turn, endline_held_ball, fatigue_rotation, keeper_deadline, mouth_boundary, movement_clock, rb3_carrier_moves_enabled, sideline_held_ball, sustained_block, universal_set_speed, universal_unset|
