# Rating consumers and fixed settings

Cross-check of every supplied site against the compiled-function census. F1 means the enclosing function ran, other means only another sample, — means no call. Setup can precede profiling. Name only indicates a legacy location without a matching lexical body. Neither dispatch nor a name match establishes that a particular conditional read fired. See DETAILS for branch overrides.

|Rating|Lead|Enclosing site|Trace|
|---|---|---|---|
|(fixed .3)  via .decision_speed|ran|native/rulebook/carrier_moves.py stiff_arm:210|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py c3_desired:1220|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py c3_driven:1812|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py c3_holds_kick:1517|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py c3_move:1289|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py c3_no_time:1842|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py c3_run:1424|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py c4a_shares:1743|F1|
|(fixed .3)  via .decision_speed|ran|core_src/match.py move_players:749|F1|
|(fixed .3)  via .decision_speed|ran|core_src/policies.py make_roster:55|F1|
|(fixed .3)  via .decision_speed|ran|core_src/policies.py make_roster:59|F1|
|(fixed .3)  via .decision_speed|not_run|b1/matchport.py sensor:147|—|
|(fixed .3)  via .decision_speed|not_run|b1/runtime.py __init__:278|—|
|(fixed .3)  via .decision_speed|not_run|core_src/match.py c3_region:1080|—|
|(fixed .3)  via .decision_speed|not_run|core_src/match.py c3_throw_off:1701|—|
|(fixed .3)  via .decision_speed|not_run|core_src/match.py carrier_decision:930|—|
|(fixed .3)  via .decision_speed|not_run|core_src/policies.py targets:104|—|
|(fixed .3)  via .decision_speed|not_run|core_src/engine.py recovery_committed:498|—|
|(fixed .3)  via .decision_speed|not_run|core_src/engine.py recovery_react:487|—|
|(fixed .3)  via .decision_speed|not_run|core_src/engine.py recovery_watch:534|—|
|(fixed .3)  via .decision_speed|not_run|core_src/engine.py resolve_timers:1716|—|
|(fixed .3)  via .decision_speed|not_run|core_src/engine.py zone_compliance_time:814|—|
|acceleration|ran|native/config.py <module>:53|setup|
|acceleration|ran|native/read_handoff.py approach:395|F1|
|acceleration|ran|native/read_handoff.py approach:397|F1|
|acceleration|ran|native/read_handoff.py approach:401|F1|
|acceleration|ran|native/read_handoff.py carry_view:118|F1|
|acceleration|ran|native/cognition_rb3.py time_to_cover:716|F1|
|acceleration|ran|native/paired_policy.py near_goal_routes:136|F1|
|acceleration|ran|native/restart_metric.py observe:54|F1|
|acceleration|ran|native/port.py attr_validate:92|F1|
|acceleration|ran|native/port.py body:46|F1|
|acceleration|ran|native/rulebook/formation.py form:300|F1|
|acceleration|ran|native/rulebook/port.py __init__:90|F1|
|acceleration|ran|native/rulebook/handoff_block.py _drive_sustained:577|F1|
|acceleration|ran|native/rulebook/handoff_block.py _drive_sustained:607|F1|
|acceleration|ran|b1/emergence_intents.py plan_keeper_motor:273|F1|
|acceleration|ran|b1/emergence_intents.py plan_keeper_motor:280|F1|
|acceleration|ran|b1/emergence_intents.py plan_keeper_motor:294|F1|
|acceleration|ran|core_src/match.py __init__:60|F1|
|acceleration|ran|core_src/match.py c3_desired:1248|F1|
|acceleration|ran|core_src/match.py c3_desired:1251|F1|
|acceleration|ran|core_src/match.py c3_desired:1259|F1|
|acceleration|ran|core_src/match.py c3_move:1300|F1|
|acceleration|ran|core_src/match.py c3_move:1332|F1|
|acceleration|ran|core_src/match.py move_players:774|F1|
|acceleration|ran|core_src/match.py pocket_init:2602|F1|
|acceleration|ran|core_src/policies.py make_roster:55|F1|
|acceleration|ran|core_src/policies.py make_roster:56|F1|
|acceleration|ran|core_src/policies.py make_roster:57|F1|
|acceleration|ran|core_src/policies.py make_roster:58|F1|
|acceleration|ran|core_src/policies.py make_roster:63|F1|
|acceleration|not_run|native/prism_lab.py probe:172|—|
|acceleration|not_run|native/prism_lab.py probe:191|—|
|acceleration|not_run|native/prism_lab.py sweep:233|—|
|acceleration|not_run|native/ep_currency.py run:309|—|
|acceleration|not_run|native/rulebook/scoring_audit.py speeds:140|—|
|acceleration|not_run|native/rulebook/plays.py jet_ready:257|other|
|acceleration|not_run|native/evidence/rb312/zone_exit_scenario.py <module>:61|setup|
|acceleration|not_run|native/evidence/rb312/zone_exit_scenario.py run:50|—|
|acceleration|not_run|b1/emergence_runtime.py _archer_controls:252|—|
|acceleration|not_run|b1/emergence_runtime.py body_of:22|—|
|acceleration|not_run|core_src/match.py c4c2_engage_s:537|—|
|acceleration|not_run|core_src/match.py c4c2_engage_s:543|—|
|acceleration|not_run|core_src/match.py c4c_plan:417|—|
|acceleration|not_run|core_src/match.py pocket_cont:2723|—|
|acceleration|not_run|core_src/match.py pocket_receiver_position:2660|—|
|acceleration|not_run|core_src/match.py pocket_travel:2637|—|
|acceleration|not_run|core_src/match.py update_archers:802|—|
|acceleration|not_run|core_src/geometry.py intercept_xy:82|—|
|acceleration|not_run|core_src/policies.py targets:104|—|
|acceleration|not_run|core_src/engine.py exit_run:573|—|
|acceleration|not_run|core_src/engine.py recovery_watch:534|—|
|acceleration|not_run|core_src/engine.py resolve_timers:1716|—|
|acceleration|not_run|core_src/engine.py zone_compliance_time:815|—|
|acceleration|not_run|core_src/engine.py zone_compliance_time:820|—|
|acceleration|not_run|core_src/types.py validate:39|—|
|agility|ran|native/port.py _submit_intent:562|F1|
|agility|ran|native/port.py attr_validate:93|F1|
|agility|ran|native/port.py uniform:127|F1|
|agility|ran|native/port.py view:430|F1|
|agility|ran|native/contact_layer.py archer_draw_response_options:185|F1|
|agility|ran|native/contact_layer.py carrier_contact_options:83|F1|
|agility|ran|native/contact_layer.py defender_block_shed_options:419|F1|
|agility|ran|native/contact_layer.py offball_hand_options:499|F1|
|agility|ran|native/rulebook/fatigue_rotation.py <module>:36|setup|
|agility|ran|native/rulebook/handoff_block.py defender_shed_speed_mps:106|F1|
|agility|ran|native/rulebook/handoff_block.py mirror_speed_mps:97|F1|
|agility|ran|core_src/match.py <module>:2561|F1|
|agility|ran|core_src/match.py __init__:61|F1|
|agility|ran|core_src/policies.py make_roster:53|F1|
|agility|ran|core_src/policies.py make_roster:56|F1|
|agility|ran|core_src/engine.py <lambda>:1375|—|
|agility|ran|core_src/engine.py <lambda>:1376|—|
|agility|ran|core_src/engine.py <lambda>:1385|—|
|agility|not_run|native/prism_lab.py probe:169|—|
|agility|not_run|native/attr_sensitivity.py <module>:14|setup|
|agility|not_run|native/attr_sensitivity.py _metric:36|—|
|agility|not_run|native/ep_currency.py contact_odds:279|—|
|agility|not_run|core_src/types.py validate:40|—|
|agility  via .braking|ran|native/reaction_clock.py set_speed:8|F1|
|agility  via .braking|ran|native/read_handoff.py approach:394|F1|
|agility  via .braking|ran|native/read_handoff.py approach:402|F1|
|agility  via .braking|ran|native/read_handoff.py carry_view:119|F1|
|agility  via .braking|ran|native/turnovers.py boundary_risk:48|F1|
|agility  via .braking|ran|native/cognition_rb3.py time_to_cover:723|F1|
|agility  via .braking|ran|native/restart_metric.py observe:54|F1|
|agility  via .braking|ran|native/port.py attr_validate:92|F1|
|agility  via .braking|ran|native/port.py body:50|F1|
|agility  via .braking|ran|native/edge_control.py target:164|F1|
|agility  via .braking|ran|native/edge_control.py update:95|F1|
|agility  via .braking|ran|native/edge_control.py view_aim:69|F1|
|agility  via .braking|ran|native/rulebook/port.py __init__:90|F1|
|agility  via .braking|ran|native/rulebook/fatigue_rotation.py advance:152|F1|
|agility  via .braking|ran|core_src/match.py c3_desired:1197|F1|
|agility  via .braking|ran|core_src/match.py c3_desired:1235|F1|
|agility  via .braking|ran|core_src/match.py c3_driven:1812|F1|
|agility  via .braking|ran|core_src/match.py c3_free:1369|F1|
|agility  via .braking|ran|core_src/match.py c3_move:1300|F1|
|agility  via .braking|ran|core_src/match.py c3_no_time:1842|F1|
|agility  via .braking|ran|core_src/match.py c3_run:1454|F1|
|agility  via .braking|ran|core_src/match.py move_players:738|F1|
|agility  via .braking|ran|core_src/match.py move_players:755|F1|
|agility  via .braking|ran|core_src/match.py move_players:762|F1|
|agility  via .braking|ran|core_src/match.py move_players:765|F1|
|agility  via .braking|ran|core_src/match.py move_players:767|F1|
|agility  via .braking|ran|core_src/match.py move_players:774|F1|
|agility  via .braking|ran|core_src/match.py move_players:778|F1|
|agility  via .braking|ran|core_src/match.py pocket_init:2603|F1|
|agility  via .braking|ran|core_src/policies.py make_roster:55|F1|
|agility  via .braking|ran|core_src/policies.py make_roster:56|F1|
|agility  via .braking|not_run|native/prism_lab.py probe:171|—|
|agility  via .braking|not_run|native/attr_sensitivity.py _metric:36|—|
|agility  via .braking|not_run|native/paired_policy.py boundary_aim:188|—|
|agility  via .braking|not_run|native/ladder.py clamp:51|—|
|agility  via .braking|not_run|b1/emergence_runtime.py _archer_controls:248|—|
|agility  via .braking|not_run|b1/emergence_runtime.py _archer_controls:252|—|
|agility  via .braking|not_run|b1/emergence_runtime.py body_of:22|—|
|agility  via .braking|not_run|core_src/match.py c4c2_engage_s:542|—|
|agility  via .braking|not_run|core_src/match.py c4c_keepers:364|—|
|agility  via .braking|not_run|core_src/match.py c4c_keepers:365|—|
|agility  via .braking|not_run|core_src/match.py pocket_receiver_position:2657|—|
|agility  via .braking|not_run|core_src/match.py pocket_receiver_position:2660|—|
|agility  via .braking|not_run|core_src/match.py update_archers:801|—|
|agility  via .braking|not_run|core_src/match.py update_archers:802|—|
|agility  via .braking|not_run|core_src/geometry.py intercept_xy:114|—|
|agility  via .braking|not_run|core_src/policies.py targets:104|—|
|agility  via .braking|not_run|core_src/policies.py targets:157|—|
|agility  via .braking|not_run|core_src/engine.py exit_run:573|—|
|agility  via .braking|not_run|core_src/engine.py recovery_committed:498|—|
|agility  via .braking|not_run|core_src/engine.py zone_compliance_time:815|—|
|agility  via .braking|not_run|core_src/types.py validate:39|—|
|agility  via .turning|ran|native/edge_control.py update:95|F1|
|agility  via .turning|ran|native/rulebook/handoff_block.py defender_shed_speed_mps:105|F1|
|agility  via .turning|ran|native/rulebook/handoff_block.py mirror_speed_mps:96|F1|
|agility  via .turning|ran|core_src/match.py c3_desired:1252|F1|
|agility  via .turning|ran|core_src/match.py move_players:777|F1|
|agility  via .turning|ran|core_src/match.py pocket_init:2604|F1|
|agility  via .turning|ran|core_src/policies.py make_roster:55|F1|
|agility  via .turning|ran|core_src/policies.py make_roster:56|F1|
|agility  via .turning|ran|core_src/policies.py make_roster:57|F1|
|agility  via .turning|not_run|native/attr_sensitivity.py _metric:36|—|
|agility  via .turning|not_run|core_src/engine.py exit_run:573|—|
|anticipation|ran|native/prism_core.py _decide:771|F1|
|anticipation|ran|native/prism_core.py _decide:827|F1|
|anticipation|ran|native/prism_core.py _decide:832|F1|
|anticipation|ran|native/turnovers.py planning_belief:33|F1|
|anticipation|ran|native/turnovers.py projected:25|F1|
|anticipation|ran|native/cognition.py _base_decide:431|F1|
|anticipation|ran|native/cognition.py _base_decide:435|F1|
|anticipation|ran|native/cognition.py _base_decide:436|F1|
|anticipation|ran|native/cognition.py _base_decide:471|F1|
|anticipation|ran|native/cognition.py _base_decide:486|F1|
|anticipation|ran|native/cognition.py decide_v2:813|F1|
|anticipation|ran|native/cognition_rb3.py missed_ball_pursuit:539|F1|
|anticipation|not_run|native/prism_lab.py probe:116|—|
|anticipation|not_run|native/prism_lab.py probe:118|—|
|anticipation|not_run|native/prism_lab.py probe:119|—|
|anticipation|not_run|native/ep_currency.py uncertainty:141|—|
|archery|ran|native/blitz_archery.py choose:106|F1|
|archery|ran|native/blitz_archery.py choose:130|F1|
|archery|ran|native/blitz_archery.py choose:144|F1|
|archery|ran|native/blitz_archery.py choose_groups:75|F1|
|archery|ran|core_src/policies.py <module>:30|F1|
|archery|not_run|native/drill2_values.py read_corrections:82|—|
|archery|not_run|native/drill2_values.py score:62|—|
|archery|not_run|native/prism_registry.py select_agent:67|—|
|archery_accuracy|ran|native/blitz_archery.py bow_accuracy:42|F1|
|archery_accuracy|ran|native/port.py _submit_intent:604|F1|
|archery_accuracy|ran|native/port.py attr_validate:93|F1|
|archery_accuracy|ran|native/port.py uniform:127|F1|
|archery_accuracy|ran|native/port.py view:430|F1|
|archery_accuracy|ran|native/rulebook/port.py view:392|F1|
|archery_accuracy|ran|native/rulebook/fatigue_rotation.py <module>:37|setup|
|archery_accuracy|ran|core_src/match.py <module>:2564|F1|
|archery_accuracy|ran|core_src/match.py __init__:67|F1|
|archery_accuracy|ran|core_src/policies.py make_roster:65|F1|
|archery_accuracy|ran|core_src/policies.py make_roster:69|F1|
|archery_accuracy|ran|core_src/engine.py <lambda>:1298|—|
|archery_accuracy|not_run|native/prism_lab.py probe:209|—|
|archery_accuracy|not_run|native/attr_sensitivity.py <module>:18|setup|
|archery_accuracy|not_run|native/attr_sensitivity.py _metric:49|—|
|archery_accuracy|not_run|b1/matchport.py _archer_motor:456|—|
|archery_accuracy|not_run|b1/matchport.py _archer_motor:481|—|
|archery_accuracy|not_run|core_src/match.py arrow_decisions:1022|—|
|archery_accuracy|not_run|core_src/match.py arrow_decisions:1028|—|
|archery_accuracy|not_run|core_src/match.py arrow_decisions:987|—|
|archery_accuracy|not_run|core_src/types.py validate:40|—|
|awareness|ran|native/port.py attr_validate:93|F1|
|awareness|ran|native/port.py capture:316|F1|
|awareness|ran|native/port.py keeper_motor:799|F1|
|awareness|ran|native/port.py uniform:116|F1|
|awareness|ran|native/port.py uniform:123|F1|
|awareness|ran|native/port.py uniform:127|F1|
|awareness|ran|native/port.py view:430|F1|
|awareness|ran|core_src/match.py <module>:2563|F1|
|awareness|ran|core_src/match.py __init__:61|F1|
|awareness|ran|core_src/match.py advance_ball:2138|F1|
|awareness|ran|core_src/match.py c3_move:1289|F1|
|awareness|ran|core_src/match.py catch_contacts:2230|F1|
|awareness|ran|core_src/match.py move_players:749|F1|
|awareness|ran|core_src/policies.py make_roster:53|F1|
|awareness|ran|core_src/policies.py make_roster:59|F1|
|awareness|ran|core_src/policies.py make_roster:64|F1|
|awareness|not_run|native/prism_lab.py probe:97|—|
|awareness|not_run|native/attr_sensitivity.py <module>:17|setup|
|awareness|not_run|native/attr_sensitivity.py _metric:45|—|
|awareness|not_run|native/rulebook/scoring_audit.py keeper_case:50|—|
|awareness|not_run|b1/matchport.py sensor:147|—|
|awareness|not_run|b1/runtime.py __init__:277|—|
|awareness|not_run|b1/g1.py condition_ratings:36|—|
|awareness|not_run|core_src/match.py c4c_keepers:364|—|
|awareness|not_run|core_src/types.py validate:40|—|
|balance|ran|native/port.py attr_validate:93|F1|
|balance|ran|native/port.py uniform:127|F1|
|balance|ran|native/port.py view:430|F1|
|balance|ran|native/contact_layer.py carrier_contact_options:84|F1|
|balance|ran|native/contact_layer.py defender_carrier_contact_options:331|F1|
|balance|ran|native/contact_layer.py offball_hand_options:500|F1|
|balance|ran|native/rulebook/handoff_block.py push_force_n:90|F1|
|balance|ran|native/rulebook/handoff_block.py resolve_contact_layer:386|F1|
|balance|ran|core_src/match.py <module>:2561|F1|
|balance|ran|core_src/match.py __init__:61|F1|
|balance|ran|core_src/match.py c3_contact_kick:1886|F1|
|balance|ran|core_src/match.py c3_holds_kick:1545|F1|
|balance|ran|core_src/match.py c3_move:1299|F1|
|balance|ran|core_src/match.py c3_rate:1949|F1|
|balance|ran|core_src/match.py c4a_roster:182|F1|
|balance|ran|core_src/match.py c4c_land:489|F1|
|balance|ran|core_src/match.py player_contacts:2047|F1|
|balance|ran|core_src/policies.py make_roster:53|F1|
|balance|ran|core_src/policies.py make_roster:57|F1|
|balance|ran|core_src/engine.py go_down:995|F1|
|balance|not_run|native/prism_lab.py probe:172|—|
|balance|not_run|native/prism_lab.py probe:182|—|
|balance|not_run|native/prism_lab.py probe:183|—|
|balance|not_run|native/attr_sensitivity.py <module>:14|setup|
|balance|not_run|native/attr_sensitivity.py _metric:38|—|
|balance|not_run|native/ep_currency.py contact_odds:276|—|
|balance|not_run|core_src/match.py c4b_roster:726|—|
|balance|not_run|core_src/types.py validate:40|—|
|ball_handling|ran|native/read_handoff.py exchange_seconds:80|F1|
|ball_handling|ran|native/prism_motion.py stretch_maximum:45|F1|
|ball_handling|ran|native/paired_policy.py stretch_available:111|F1|
|ball_handling|ran|native/port.py _submit_intent:608|F1|
|ball_handling|ran|native/port.py attr_validate:93|F1|
|ball_handling|ran|native/port.py own_release_ms:653|F1|
|ball_handling|ran|native/port.py uniform:127|F1|
|ball_handling|ran|native/port.py view:430|F1|
|ball_handling|ran|native/contact_layer.py carrier_contact_options:85|F1|
|ball_handling|ran|native/rulebook/carrier_moves.py extension:118|F1|
|ball_handling|ran|native/rulebook/carrier_moves.py follow_stretched:145|F1|
|ball_handling|ran|native/rulebook/carrier_moves.py stiff_arm:179|F1|
|ball_handling|ran|native/rulebook/carrier_moves.py strip_multiplier:132|F1|
|ball_handling|ran|native/rulebook/fatigue_rotation.py <module>:37|setup|
|ball_handling|ran|native/rulebook/handoff_block.py submit:180|F1|
|ball_handling|ran|core_src/match.py <module>:2562|F1|
|ball_handling|ran|core_src/match.py __init__:61|F1|
|ball_handling|ran|core_src/match.py advance_ball:2139|F1|
|ball_handling|ran|core_src/match.py c3_holds_kick:1583|F1|
|ball_handling|ran|core_src/match.py player_contacts:2058|F1|
|ball_handling|ran|core_src/policies.py make_roster:53|F1|
|ball_handling|ran|core_src/policies.py make_roster:59|F1|
|ball_handling|ran|core_src/engine.py <lambda>:1375|—|
|ball_handling|ran|core_src/engine.py <lambda>:1376|—|
|ball_handling|ran|core_src/engine.py <lambda>:1385|—|
|ball_handling|not_run|native/prism_lab.py probe:223|—|
|ball_handling|not_run|native/attr_sensitivity.py <module>:16|setup|
|ball_handling|not_run|native/attr_sensitivity.py _metric:43|—|
|ball_handling|not_run|native/ep_currency.py contact_odds:287|—|
|ball_handling|not_run|native/ep_currency.py contact_odds:291|—|
|ball_handling|not_run|native/play_options.py jet_exchange_option:61|other|
|ball_handling|not_run|b1/matchport.py _ball_motor:384|—|
|ball_handling|not_run|b1/runtime.py submit:268|—|
|ball_handling|not_run|core_src/match.py c4c2_windup_s:524|—|
|ball_handling|not_run|core_src/match.py make_pass:851|—|
|ball_handling|not_run|core_src/match.py make_shot:896|—|
|ball_handling|not_run|core_src/match.py pocket_pass_option:2746|—|
|ball_handling|not_run|core_src/types.py validate:40|—|
|blocking|ran|native/port.py attr_validate:93|F1|
|blocking|ran|native/port.py uniform:127|F1|
|blocking|ran|native/port.py view:430|F1|
|blocking|ran|native/contact_layer.py defender_block_shed_options:420|F1|
|blocking|ran|native/contact_layer.py offball_hand_options:498|F1|
|blocking|ran|native/rulebook/carrier_moves.py stiff_arm:180|F1|
|blocking|ran|native/rulebook/fatigue_rotation.py <module>:37|setup|
|blocking|ran|native/rulebook/handoff_block.py mirror_speed_mps:98|F1|
|blocking|ran|native/rulebook/handoff_block.py push_force_n:88|F1|
|blocking|ran|core_src/match.py <module>:2562|F1|
|blocking|ran|core_src/match.py __init__:61|F1|
|blocking|ran|core_src/match.py player_contacts:2068|F1|
|blocking|ran|core_src/match.py player_contacts:2069|F1|
|blocking|ran|core_src/policies.py make_roster:53|F1|
|blocking|ran|core_src/policies.py make_roster:57|F1|
|blocking|ran|core_src/policies.py make_roster:58|F1|
|blocking|not_run|native/prism_lab.py probe:203|—|
|blocking|not_run|native/prism_lab.py probe:206|—|
|blocking|not_run|native/attr_sensitivity.py <module>:15|setup|
|blocking|not_run|native/attr_sensitivity.py _metric:41|—|
|blocking|not_run|native/rulebook/handoff_block.py block_power:69|—|
|blocking|not_run|core_src/types.py validate:40|—|
|bow_accuracy|ran|native/rulebook/port.py archer_motor:448|F1|
|bow_accuracy|ran|native/rulebook/port.py view:392|F1|
|bow_accuracy|ran|native/rulebook/port.py view:398|F1|
|carrier_duel|not_run|native/cognition_v3.py carrier_contact:110|—|
|carrier_duel|not_run|native/cognition_v3.py carrier_contact:116|—|
|catching|ran|native/port.py attr_validate:93|F1|
|catching|ran|native/port.py uniform:127|F1|
|catching|ran|native/port.py view:430|F1|
|catching|ran|native/rulebook/port.py __init__:82|F1|
|catching|ran|native/rulebook/fatigue_rotation.py <module>:37|setup|
|catching|ran|native/rulebook/handoff_block.py execute_handoff:242|F1|
|catching|ran|core_src/match.py <module>:2563|F1|
|catching|ran|core_src/match.py __init__:61|F1|
|catching|ran|core_src/match.py __init__:62|F1|
|catching|ran|core_src/match.py advance_ball:2137|F1|
|catching|ran|core_src/match.py catch_contacts:2266|F1|
|catching|ran|core_src/policies.py make_roster:53|F1|
|catching|ran|core_src/policies.py make_roster:58|F1|
|catching|ran|core_src/policies.py make_roster:59|F1|
|catching|ran|core_src/policies.py make_roster:64|F1|
|catching|ran|core_src/policies.py make_roster:68|F1|
|catching|not_run|native/prism_lab.py probe:172|—|
|catching|not_run|native/prism_lab.py probe:175|—|
|catching|not_run|native/attr_sensitivity.py <module>:16|setup|
|catching|not_run|native/attr_sensitivity.py _metric:44|—|
|catching|not_run|native/ep_currency.py __init__:106|—|
|catching|not_run|native/ep_currency.py secured:167|—|
|catching|not_run|core_src/policies.py utility:204|—|
|catching|not_run|core_src/policies.py utility:215|—|
|catching|not_run|core_src/types.py validate:40|—|
|clarity|ran|native/port.py capture:315|F1|
|clarity|ran|native/port.py capture:338|F1|
|clarity|not_run|native/prism_lab.py probe:101|—|
|clarity|not_run|native/ep_currency.py __init__:98|—|
|contact_resistance|ran|native/port.py attr_validate:93|F1|
|contact_resistance|ran|native/port.py uniform:116|F1|
|contact_resistance|ran|native/port.py uniform:118|F1|
|contact_resistance|ran|native/port.py uniform:127|F1|
|contact_resistance|ran|native/port.py view:430|F1|
|contact_resistance|ran|core_src/match.py <module>:2562|F1|
|contact_resistance|ran|core_src/match.py __init__:61|F1|
|contact_resistance|ran|core_src/match.py c3_holds_kick:1532|F1|
|contact_resistance|ran|core_src/match.py player_contacts:2047|F1|
|contact_resistance|ran|core_src/policies.py make_roster:53|F1|
|contact_resistance|ran|core_src/policies.py make_roster:56|F1|
|contact_resistance|ran|core_src/policies.py make_roster:57|F1|
|contact_resistance|not_run|native/attr_sensitivity.py <module>:16|setup|
|contact_resistance|not_run|native/attr_sensitivity.py _metric:42|—|
|contact_resistance|not_run|core_src/types.py validate:40|—|
|defender_duel|not_run|native/cognition_v3.py defender_contact:76|—|
|defending|ran|native/prism_core.py defender:590|F1|
|defending|ran|native/prism_core.py defender:604|F1|
|defending|ran|native/prism_core.py defender:610|F1|
|defending|ran|native/prism_core.py defender:613|F1|
|defending|ran|native/prism_core.py defender:616|F1|
|defending|ran|native/prism_core.py defender:627|F1|
|defending|ran|native/prism_core.py defender:631|F1|
|defending|ran|native/cognition.py _base_decide:520|F1|
|defending|ran|native/cognition.py _base_decide:527|F1|
|defending|ran|native/cognition.py _base_decide:530|F1|
|defending|ran|native/cognition_rb3.py defender_baseline:114|F1|
|defending|ran|native/contact_layer.py defender_block_shed_options:443|F1|
|defending|ran|native/contact_layer.py defender_block_shed_options:446|F1|
|defending|ran|native/contact_layer.py defender_block_shed_options:449|F1|
|defending|ran|native/contact_layer.py defender_block_shed_options:452|F1|
|defending|ran|native/contact_layer.py defender_block_shed_options:455|F1|
|defending|ran|native/cognition_v3.py decide:339|F1|
|defending|ran|native/rulebook/authorities.py ruling:24|F1|
|defending|ran|core_src/match.py advance_ball:2103|F1|
|defending|ran|core_src/engine.py dispatch:1563|F1|
|defending|not_run|native/prism_lab.py probe:134|—|
|defending|not_run|native/prism_lab.py probe:139|—|
|defending|not_run|native/prism_registry.py select_agent:81|—|
|defending|not_run|native/play_options.py directive_option:369|other|
|defending|not_run|native/play_options.py directive_option:412|other|
|defending|not_run|native/play_options.py directive_option:417|other|
|defending|not_run|native/play_options.py directive_option:428|other|
|defending|not_run|native/cognition_v3.py defender_contact:76|—|
|defending|not_run|native/rulebook/review.py review:109|—|
|defending|not_run|native/rulebook/review.py review:111|—|
|disruption|ran|native/prism_core.py _decide:764|F1|
|disruption|ran|native/prism_core.py _decide:766|F1|
|disruption|ran|native/prism_core.py _decide:777|F1|
|disruption|ran|native/prism_core.py _decide:778|F1|
|disruption|ran|native/prism_core.py _decide:779|F1|
|disruption|ran|native/prism_core.py _decide:815|F1|
|disruption|ran|native/prism_core.py _decide:821|F1|
|disruption|ran|native/blitz_archery.py choose:116|F1|
|disruption|ran|native/blitz_archery.py choose:143|F1|
|disruption|ran|native/blitz_archery.py choose:152|F1|
|disruption|ran|native/blitz_archery.py choose:155|F1|
|disruption|ran|native/blitz_archery.py choose_groups:63|F1|
|disruption|ran|native/blitz_archery.py choose_groups:70|F1|
|disruption|ran|native/cognition.py _base_decide:359|F1|
|disruption|ran|native/cognition.py _base_decide:361|F1|
|disruption|ran|native/cognition.py _base_decide:362|F1|
|disruption|ran|native/cognition.py _base_decide:363|F1|
|disruption|ran|native/rulebook/port.py view:389|F1|
|disruption|not_run|native/prism_lab.py probe:159|—|
|disruption|not_run|native/drill2_values.py <module>:13|setup|
|disruption|not_run|native/drill2_values.py cell:42|—|
|disruption|not_run|native/prism_registry.py select_agent:67|—|
|durability|ran|native/port.py __init__:75|F1|
|durability|ran|native/port.py active_record:81|F1|
|evasion|ran|native/prism_core.py evade:238|F1|
|evasion|ran|native/prism_registry.py commit_owner:92|F1|
|evasion|ran|native/run.py advance:247|F1|
|evasion|ran|native/port.py prism_decision_interval_ms:281|F1|
|evasion|ran|native/port.py uniform:118|F1|
|evasion|ran|native/contact_layer.py archer_draw_response_options:261|F1|
|evasion|ran|native/contact_layer.py carrier_contact_options:114|F1|
|evasion|ran|native/contact_layer.py carrier_contact_options:117|F1|
|evasion|ran|native/contact_layer.py carrier_contact_options:155|F1|
|evasion|ran|native/contact_layer.py carrier_contact_options:157|F1|
|evasion|ran|native/contact_layer.py carrier_contact_options:160|F1|
|evasion|not_run|native/prism_lab.py probe:134|—|
|evasion|not_run|native/prism_lab.py probe:135|—|
|evasion|not_run|native/prism_lab.py probe:136|—|
|evasion|not_run|native/prism_lab.py probe:142|—|
|evasion|not_run|native/prism_lab.py probe:152|—|
|evasion|not_run|native/cognition_v3.py carrier_contact:110|—|
|evasion|not_run|native/cognition_v3.py carrier_contact:116|—|
|finishing|ran|native/prism_core.py __init__:60|F1|
|finishing|ran|native/prism_core.py _decide:757|F1|
|finishing|ran|native/prism_core.py finish:123|F1|
|finishing|ran|native/prism_core.py finish:125|F1|
|finishing|ran|native/prism_core.py finish:132|F1|
|finishing|ran|native/prism_core.py finish:137|F1|
|finishing|ran|native/prism_core.py finish:153|F1|
|finishing|ran|native/prism_core.py finish:167|F1|
|finishing|ran|native/prism_core.py finish:168|F1|
|finishing|ran|native/cognition.py _base_decide:393|F1|
|finishing|ran|native/prism_registry.py commit_owner:86|F1|
|finishing|not_run|native/prism_lab.py probe:126|—|
|finishing|not_run|native/learned_values.py <module>:12|setup|
|finishing|not_run|native/learned_values.py feature_keys:39|—|
|finishing|not_run|native/learned_values.py score:87|—|
|finishing|not_run|native/cognition_rb3.py finishing_aim:1075|—|
|focus|ran|native/paired_policy.py arrival_clearance:46|F1|
|focus|ran|native/port.py core_tracks:446|F1|
|focus|ran|native/port.py view:397|F1|
|focus|not_run|native/prism_lab.py probe:104|—|
|goalkeeping|ran|native/prism_core.py _decide:779|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:649|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:650|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:654|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:655|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:664|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:668|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:670|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:672|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:686|F1|
|goalkeeping|ran|native/prism_core.py keeper_options:689|F1|
|goalkeeping|ran|native/cognition.py decide_v2:819|F1|
|goalkeeping|ran|native/port.py keeper_motor:836|F1|
|goalkeeping|not_run|native/prism_lab.py probe:153|—|
|goalkeeping|not_run|native/prism_registry.py select_agent:65|—|
|hurdle|ran|native/prism_core.py evade:250|F1|
|hurdle|ran|native/prism_core.py evade:252|F1|
|hurdle|ran|native/prism_motion.py maneuver:22|F1|
|hurdle|ran|native/port.py _submit_intent:554|F1|
|in_air_ball_pursuit|ran|native/prism_core.py _decide:823|F1|
|in_air_ball_pursuit|ran|native/prism_core.py _decide:831|F1|
|in_air_ball_pursuit|ran|native/cognition.py _base_decide:488|F1|
|in_air_ball_pursuit|ran|native/cognition.py _base_decide:501|F1|
|in_air_ball_pursuit|ran|native/cognition.py _base_decide:503|F1|
|in_air_ball_pursuit|ran|native/cognition_rb3.py missed_ball_pursuit:530|F1|
|in_air_ball_pursuit|not_run|native/prism_lab.py probe:116|—|
|in_air_ball_pursuit|not_run|native/prism_registry.py select_agent:75|—|
|injury|ran|native/port.py __init__:75|F1|
|injury|ran|native/port.py active_record:81|F1|
|injury|ran|native/rulebook/substitutions.py fill:53|F1|
|injury|not_run|native/rulebook/substitutions.py injury:81|—|
|injury|not_run|native/rulebook/substitutions.py injury:84|—|
|injury|not_run|native/rulebook/substitutions.py injury:89|—|
|injury|not_run|native/rulebook/reproduce_blocker.py reproduce:24|—|
|injury|not_run|native/rulebook/authorities.py injury:107|—|
|injury|not_run|native/rulebook/validate_matches.py match:24|—|
|injury|not_run|core_src/engine.py injury:1350|—|
|injury|not_run|core_src/engine.py injury:1351|—|
|instinct|ran|native/turnovers.py planning_belief:32|F1|
|instinct|ran|native/turnovers.py projected:24|F1|
|instinct|ran|native/cognition.py _base_decide:548|F1|
|instinct|ran|native/paired_policy.py arrival_clearance:46|F1|
|instinct|ran|native/port.py capture:332|F1|
|instinct|ran|native/port.py core_tracks:461|F1|
|instinct|ran|native/port.py view:405|F1|
|instinct|not_run|native/prism_lab.py probe:112|—|
|instinct|not_run|native/ep_currency.py uncertainty:136|—|
|judgment|ran|native/cognition.py _base_decide:530|F1|
|judgment|not_run|b1/matchport.py deliver:249|—|
|judgment|not_run|b1/cognition.py decide:383|—|
|judgment|not_run|b1/g1.py condition_ratings:34|—|
|judgment|not_run|b1/g1.py run_episode:133|—|
|juke|ran|native/prism_core.py evade:250|F1|
|juke|ran|native/prism_core.py evade:252|F1|
|juke|ran|native/port.py _submit_intent:554|F1|
|juke|ran|native/contact_layer.py archer_draw_response_options:260|F1|
|juke|ran|native/contact_layer.py carrier_contact_options:154|F1|
|juke|not_run|native/ep_currency.py contact_odds:277|—|
|jump|not_run|native/prism_lab.py probe:221|—|
|jump|not_run|native/attr_sensitivity.py <module>:18|setup|
|jump|not_run|native/attr_sensitivity.py _metric:48|—|
|jump  via .jump_height|ran|native/prism_motion.py maneuver:23|F1|
|jump  via .jump_height|ran|native/port.py body:50|F1|
|jump  via .jump_height|ran|b1/emergence_intents.py plan_keeper_motor:282|F1|
|jump  via .jump_height|ran|core_src/match.py __init__:62|F1|
|jump  via .jump_height|ran|core_src/match.py pocket_init:2605|F1|
|jump  via .jump_height|ran|core_src/policies.py make_roster:68|F1|
|jump  via .jump_height|not_run|native/attr_sensitivity.py _metric:48|—|
|jump  via .jump_height|not_run|b1/emergence_runtime.py body_of:23|—|
|jump  via .jump_height|not_run|core_src/match.py c4c_plan:417|—|
|jump  via .jump_height|not_run|core_src/match.py update_keepers_jump:2357|—|
|keeper_skill|ran|native/port.py attr_validate:93|F1|
|keeper_skill|ran|native/port.py uniform:127|F1|
|keeper_skill|ran|native/port.py view:430|F1|
|keeper_skill|ran|core_src/match.py <module>:2564|F1|
|keeper_skill|ran|core_src/match.py __init__:62|F1|
|keeper_skill|ran|core_src/match.py advance_ball:2137|F1|
|keeper_skill|ran|core_src/policies.py make_roster:65|F1|
|keeper_skill|ran|core_src/policies.py make_roster:68|F1|
|keeper_skill|ran|core_src/engine.py <lambda>:1298|—|
|keeper_skill|ran|core_src/engine.py <lambda>:1366|—|
|keeper_skill|ran|core_src/engine.py <lambda>:1389|—|
|keeper_skill|not_run|native/attr_sensitivity.py <module>:18|setup|
|keeper_skill|not_run|native/attr_sensitivity.py _metric:49|—|
|keeper_skill|not_run|core_src/types.py validate:40|—|
|live_ball_pursuit|ran|native/prism_core.py _decide:823|F1|
|live_ball_pursuit|ran|native/cognition.py _base_decide:503|F1|
|live_ball_pursuit|ran|native/cognition_rb3.py missed_ball_pursuit:530|F1|
|live_ball_pursuit|not_run|native/prism_lab.py probe:116|—|
|live_ball_pursuit|not_run|native/prism_lab.py probe:117|—|
|live_ball_pursuit|not_run|native/prism_registry.py select_agent:78|—|
|marking|ran|native/cognition.py _base_decide:520|F1|
|passing|ran|native/prism_core.py passing:184|F1|
|passing|ran|native/prism_core.py passing:186|F1|
|passing|ran|native/prism_core.py passing:191|F1|
|passing|ran|native/prism_core.py passing:222|F1|
|passing|ran|native/prism_core.py passing:223|F1|
|passing|ran|native/port.py attr_validate:93|F1|
|passing|ran|native/port.py uniform:127|F1|
|passing|ran|native/port.py view:430|F1|
|passing|ran|native/rulebook/fatigue_rotation.py <module>:37|setup|
|passing|ran|native/rulebook/fatigue_rotation.py apply_output:125|F1|
|passing|ran|b1/possession.py __init__:72|F1|
|passing|ran|b1/possession.py _defender_touch:104|F1|
|passing|ran|b1/possession.py _defender_touch:105|F1|
|passing|ran|b1/possession.py _teammate_first_touch:113|F1|
|passing|ran|b1/possession.py _teammate_first_touch:116|F1|
|passing|ran|b1/possession.py step:144|F1|
|passing|ran|b1/possession.py step:151|F1|
|passing|ran|b1/possession.py step:158|F1|
|passing|ran|b1/possession.py step:165|F1|
|passing|ran|b1/possession.py step:174|F1|
|passing|ran|b1/possession.py step:186|F1|
|passing|ran|b1/possession.py step:218|F1|
|passing|ran|b1/possession.py step:219|F1|
|passing|ran|b1/possession.py step:248|F1|
|passing|ran|b1/possession.py step:276|F1|
|passing|ran|b1/possession.py step:277|F1|
|passing|ran|core_src/match.py <module>:2563|F1|
|passing|ran|core_src/match.py __init__:61|F1|
|passing|ran|core_src/policies.py make_roster:53|F1|
|passing|ran|core_src/policies.py make_roster:59|F1|
|passing|ran|core_src/policies.py make_roster:64|F1|
|passing|not_run|native/prism_lab.py probe:126|—|
|passing|not_run|native/prism_lab.py probe:130|—|
|passing|not_run|native/learned_values.py feature_keys:36|—|
|passing|not_run|native/cognition_rb3.py committed_delivery:1097|—|
|passing|not_run|core_src/match.py make_pass:864|—|
|passing|not_run|core_src/match.py make_pass:878|—|
|passing|not_run|core_src/match.py step:2475|—|
|passing|not_run|core_src/match.py step:2478|—|
|passing|not_run|core_src/match.py step:2482|—|
|passing|not_run|core_src/types.py validate:40|—|
|playmaking|ran|native/prism_core.py _decide:779|F1|
|playmaking|ran|native/prism_core.py _decide:796|F1|
|playmaking|ran|native/prism_core.py _decide:808|F1|
|playmaking|ran|native/prism_core.py _decide:812|F1|
|playmaking|ran|native/prism_core.py _decide:859|F1|
|playmaking|ran|native/prism_core.py _decide:888|F1|
|playmaking|ran|native/prism_core.py carrier:372|F1|
|playmaking|ran|native/prism_core.py carrier:382|F1|
|playmaking|ran|native/prism_core.py carrier:385|F1|
|playmaking|ran|native/prism_core.py carrier:419|F1|
|playmaking|ran|native/prism_core.py carrier:424|F1|
|playmaking|ran|native/prism_core.py carrier:426|F1|
|playmaking|ran|native/prism_core.py carrier:429|F1|
|playmaking|ran|native/prism_core.py carrier:431|F1|
|playmaking|ran|native/prism_core.py carrier:435|F1|
|playmaking|ran|native/prism_core.py carrier:438|F1|
|playmaking|ran|native/prism_core.py carrier:444|F1|
|playmaking|ran|native/prism_core.py carrier:449|F1|
|playmaking|ran|native/prism_core.py carrier:472|F1|
|playmaking|ran|native/prism_core.py carrier:473|F1|
|playmaking|ran|native/prism_core.py carrier:490|F1|
|playmaking|ran|native/cognition.py _base_decide:393|F1|
|playmaking|ran|native/cognition.py _base_decide:435|F1|
|playmaking|ran|native/cognition.py _base_decide:436|F1|
|playmaking|ran|native/cognition.py _base_decide:509|F1|
|playmaking|ran|native/cognition_rb3.py _attacker_zone:810|F1|
|playmaking|ran|native/cognition_rb3.py choose_block:895|F1|
|playmaking|ran|native/cognition_rb3.py choose_block:914|F1|
|playmaking|ran|native/cognition_rb3.py pass_value:369|F1|
|playmaking|ran|native/contact_layer.py archer_draw_response_options:270|F1|
|playmaking|ran|native/contact_layer.py archer_draw_response_options:307|F1|
|playmaking|ran|native/play_options.py lane_reading_option:146|F1|
|playmaking|ran|native/play_options.py quick_pass_option:237|F1|
|playmaking|ran|native/play_options.py quick_pass_option:247|F1|
|playmaking|not_run|native/prism_lab.py probe:126|—|
|playmaking|not_run|native/prism_lab.py probe:127|—|
|playmaking|not_run|native/attack_options.py select:259|—|
|playmaking|not_run|native/attack_options.py select:267|—|
|playmaking|not_run|native/attack_options.py select:282|—|
|playmaking|not_run|native/attack_options.py select:323|—|
|playmaking|not_run|native/attack_options.py select:335|—|
|playmaking|not_run|native/prism_core.py planned_read:300|—|
|playmaking|not_run|native/prism_core.py planned_read:302|—|
|playmaking|not_run|native/prism_registry.py select_agent:69|—|
|playmaking|not_run|native/prism_registry.py select_agent:80|—|
|playmaking|not_run|native/ep_currency.py price:426|—|
|playmaking|not_run|native/play_options.py _lane_directive:298|other|
|playmaking|not_run|native/play_options.py _lane_directive:301|other|
|playmaking|not_run|native/play_options.py _lane_directive:311|other|
|playmaking|not_run|native/play_options.py _lane_directive:314|other|
|playmaking|not_run|native/play_options.py _lane_directive:329|other|
|playmaking|not_run|native/play_options.py _lane_directive:333|other|
|playmaking|not_run|native/play_options.py counter_option:474|—|
|playmaking|not_run|native/play_options.py directive_option:352|other|
|playmaking|not_run|native/play_options.py directive_option:369|other|
|playmaking|not_run|native/play_options.py directive_option:375|other|
|playmaking|not_run|native/play_options.py directive_option:402|other|
|playmaking|not_run|native/play_options.py jet_exchange_option:80|other|
|reaction|ran|native/prism_core.py passing:192|F1|
|reaction|ran|native/paired_policy.py fresh_ball_holder:77|F1|
|reaction|ran|native/run.py advance:248|F1|
|reaction|ran|native/port.py decision_interval_ms:277|F1|
|reaction|ran|native/port.py decision_interval_ms:278|F1|
|reaction|not_run|native/prism_lab.py probe:106|—|
|reaction|not_run|native/ep_currency.py __init__:100|—|
|reaction|not_run|b1/g1.py condition_ratings:34|—|
|reflex|ran|native/prism_core.py evade:254|F1|
|reflex|ran|native/read_handoff.py schedule_mesh:58|F1|
|reflex|ran|native/prism_motion.py reflex_gain:41|F1|
|reflex|ran|native/cognition_rb3.py choose_carrier_move:986|F1|
|reflex|ran|native/port.py prism_decision_interval_ms:282|F1|
|reflex|not_run|native/prism_lab.py probe:109|—|
|reflex|not_run|native/port.py reflex_catch_ready_at:294|—|
|speed|ran|native/reaction_clock.py begin_command:82|F1|
|speed|ran|native/prism_core.py passing:178|F1|
|speed|ran|native/run.py advance:234|F1|
|speed|ran|native/port.py _submit_intent:489|F1|
|speed|ran|native/port.py _submit_intent:598|F1|
|speed|ran|native/port.py _submit_intent:599|F1|
|speed|ran|native/port.py ball_motor:705|F1|
|speed|ran|native/port.py ball_motor:752|F1|
|speed|ran|native/port.py keeper_motor:806|F1|
|speed|ran|native/port.py resolve:673|F1|
|speed|ran|native/rulebook/handoff_block.py execute_handoff:274|F1|
|speed|ran|core_src/match.py <module>:13|F1|
|speed|ran|core_src/match.py c3_free:1361|F1|
|speed|ran|core_src/match.py c3_move:1282|F1|
|speed|ran|core_src/match.py c3_move:1300|F1|
|speed|ran|core_src/match.py c3_move:1352|F1|
|speed|ran|core_src/match.py c3_run:1452|F1|
|speed|ran|core_src/match.py move_players:736|F1|
|speed|ran|core_src/match.py move_players:762|F1|
|speed|ran|core_src/match.py move_players:765|F1|
|speed|ran|core_src/match.py move_players:767|F1|
|speed|ran|core_src/match.py move_players:773|F1|
|speed|ran|core_src/match.py move_players:775|F1|
|speed|ran|core_src/match.py move_players:776|F1|
|speed|ran|core_src/match.py move_players:779|F1|
|speed|ran|core_src/match.py move_players:789|F1|
|speed|ran|core_src/match.py player_contacts:2030|F1|
|speed|ran|core_src/match.py player_contacts:2031|F1|
|speed|ran|core_src/match.py player_contacts:2041|F1|
|speed|ran|core_src/policies.py <module>:26|F1|
|speed|ran|core_src/policies.py make_roster:56|F1|
|speed|not_run|native/prism_lab.py probe:133|—|
|speed|not_run|native/prism_lab.py probe:172|—|
|speed|not_run|native/prism_lab.py probe:190|—|
|speed|not_run|native/prism_lab.py probe:196|—|
|speed|not_run|native/prism_lab.py probe:201|—|
|speed|not_run|native/prism_lab.py signature:74|—|
|speed|not_run|native/attr_sensitivity.py <module>:14|setup|
|speed|not_run|native/attr_sensitivity.py _metric:35|—|
|speed|not_run|native/learned_values.py feature_keys:36|—|
|speed|not_run|native/learned_values.py feature_keys:43|—|
|speed|not_run|native/throw_search.py prepare:165|other|
|speed|not_run|native/throw_search.py prepare:166|other|
|speed|not_run|native/cognition_rb3.py finishing_aim:1059|—|
|speed|not_run|native/ep_currency.py alternatives:355|—|
|speed|not_run|native/ep_currency.py alternatives:359|—|
|speed|not_run|native/ep_currency.py price:417|—|
|speed|not_run|native/rulebook/scoring_audit.py speeds:139|—|
|speed|not_run|native/rulebook/plays.py exchange_event:324|other|
|speed|not_run|native/rulebook/plays.py on_snap:316|other|
|speed|not_run|native/rulebook/plays.py update_jet:339|other|
|speed|not_run|native/evidence/rb312/diag/offense_diagnosis.py summarise:364|—|
|speed|not_run|native/evidence/rb320/diag/offense_diagnosis.py summarise:364|—|
|speed|not_run|native/evidence/rb313/diag/offense_diagnosis.py summarise:364|—|
|speed|not_run|native/evidence/rb321/diag/offense_diagnosis.py summarise:364|—|
|speed|not_run|native/evidence/rb319/diag/offense_diagnosis.py summarise:364|—|
|speed|not_run|native/evidence/rb314/diag/offense_diagnosis.py summarise:364|—|
|speed|not_run|native/evidence/rb315/diag/offense_diagnosis.py summarise:364|—|
|speed|not_run|b1/emergence_runtime.py _archer_controls:252|—|
|speed|not_run|core_src/match.py c4c2_carry_chance:616|—|
|speed|not_run|core_src/match.py c4c2_confront:588|—|
|speed|not_run|core_src/match.py c4c2_cont:624|—|
|speed|not_run|core_src/match.py c4c2_conv:560|—|
|speed|not_run|core_src/match.py c4c2_eval:606|—|
|speed|not_run|core_src/match.py c4c2_eval:608|—|
|speed|not_run|core_src/match.py pocket_cont:2725|—|
|speed|not_run|core_src/match.py pocket_travel:2636|—|
|speed|not_run|core_src/match.py step:2462|—|
|speed|not_run|core_src/match.py target_value:981|—|
|speed|not_run|core_src/match.py update_archers:802|—|
|speed|not_run|core_src/policies.py targets:104|—|
|speed|not_run|core_src/policies.py targets:171|—|
|speed|not_run|core_src/engine.py zone_compliance_time:815|—|
|speed  via .maximum_speed|ran|native/read_handoff.py approach:392|F1|
|speed  via .maximum_speed|ran|native/read_handoff.py approach:395|F1|
|speed  via .maximum_speed|ran|native/read_handoff.py approach:400|F1|
|speed  via .maximum_speed|ran|native/read_handoff.py carry_view:117|F1|
|speed  via .maximum_speed|ran|native/read_handoff.py support:431|F1|
|speed  via .maximum_speed|ran|native/read_handoff.py support:444|F1|
|speed  via .maximum_speed|ran|native/cognition_rb3.py carrier_to_goal:681|F1|
|speed  via .maximum_speed|ran|native/cognition_rb3.py time_to_cover:715|F1|
|speed  via .maximum_speed|ran|native/paired_policy.py near_goal_routes:137|F1|
|speed  via .maximum_speed|ran|native/restart_metric.py observe:53|F1|
|speed  via .maximum_speed|ran|native/port.py attr_validate:91|F1|
|speed  via .maximum_speed|ran|native/port.py body:46|F1|
|speed  via .maximum_speed|ran|native/rulebook/formation.py form:299|F1|
|speed  via .maximum_speed|ran|native/rulebook/run_by.py exchange_sample:149|F1|
|speed  via .maximum_speed|ran|native/rulebook/run_by.py exchange_sample:151|F1|
|speed  via .maximum_speed|ran|native/rulebook/run_by.py mesh_read_sample:71|F1|
|speed  via .maximum_speed|ran|native/rulebook/run_by.py start:163|F1|
|speed  via .maximum_speed|ran|native/rulebook/port.py __init__:89|F1|
|speed  via .maximum_speed|ran|native/rulebook/fatigue_rotation.py advance:149|F1|
|speed  via .maximum_speed|ran|native/rulebook/handoff_block.py _drive_sustained:580|F1|
|speed  via .maximum_speed|ran|native/rulebook/handoff_block.py submit:203|F1|
|speed  via .maximum_speed|ran|native/rulebook/handoff_block.py submit:204|F1|
|speed  via .maximum_speed|ran|core_src/match.py c3_move:1298|F1|
|speed  via .maximum_speed|ran|core_src/match.py c3_no_time:1845|F1|
|speed  via .maximum_speed|ran|core_src/match.py move_players:753|F1|
|speed  via .maximum_speed|ran|core_src/match.py pocket_init:2601|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:55|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:56|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:57|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:58|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:59|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:60|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:62|F1|
|speed  via .maximum_speed|ran|core_src/policies.py make_roster:63|F1|
|speed  via .maximum_speed|not_run|native/prism_lab.py probe:190|—|
|speed  via .maximum_speed|not_run|native/attr_sensitivity.py _metric:35|—|
|speed  via .maximum_speed|not_run|native/ep_currency.py run:309|—|
|speed  via .maximum_speed|not_run|native/cognition_v3.py defender_contact:68|—|
|speed  via .maximum_speed|not_run|native/rulebook/scoring_audit.py speeds:140|—|
|speed  via .maximum_speed|not_run|native/rulebook/plays.py jet_ready:257|other|
|speed  via .maximum_speed|not_run|native/rulebook/plays.py update_jet:348|other|
|speed  via .maximum_speed|not_run|native/rulebook/plays.py update_jet:349|other|
|speed  via .maximum_speed|not_run|native/evidence/rb312/zone_exit_scenario.py <module>:61|setup|
|speed  via .maximum_speed|not_run|b1/emergence_runtime.py _archer_controls:247|—|
|speed  via .maximum_speed|not_run|b1/emergence_runtime.py body_of:23|—|
|speed  via .maximum_speed|not_run|core_src/match.py c4c2_cont:624|—|
|speed  via .maximum_speed|not_run|core_src/match.py c4c2_engage_s:537|—|
|speed  via .maximum_speed|not_run|core_src/match.py c4c2_engage_s:543|—|
|speed  via .maximum_speed|not_run|core_src/match.py pocket_cont:2724|—|
|speed  via .maximum_speed|not_run|core_src/match.py pocket_receiver_position:2656|—|
|speed  via .maximum_speed|not_run|core_src/match.py pocket_travel:2635|—|
|speed  via .maximum_speed|not_run|core_src/match.py update_archers:801|—|
|speed  via .maximum_speed|not_run|core_src/geometry.py intercept_xy:82|—|
|speed  via .maximum_speed|not_run|core_src/policies.py targets:157|—|
|speed  via .maximum_speed|not_run|core_src/engine.py exit_run:573|—|
|speed  via .maximum_speed|not_run|core_src/engine.py zone_compliance_time:815|—|
|speed  via .maximum_speed|not_run|core_src/engine.py zone_compliance_time:820|—|
|speed  via .maximum_speed|not_run|core_src/types.py validate:38|—|
|spin|ran|native/prism_core.py evade:250|F1|
|spin|ran|native/prism_core.py evade:252|F1|
|spin|ran|native/prism_motion.py maneuver:26|F1|
|spin|ran|native/port.py _submit_intent:554|F1|
|spin|ran|native/contact_layer.py defender_block_shed_options:448|F1|
|spin|ran|native/rulebook/handoff_block.py <module>:38|setup|
|spin|not_run|native/ep_currency.py contact_odds:277|—|
|stamina|not_run|native/prism_lab.py probe:172|—|
|stamina|not_run|native/prism_lab.py probe:192|—|
|stamina|not_run|native/prism_lab.py probe:201|—|
|stamina|not_run|native/prism_lab.py probe:202|—|
|stamina|not_run|native/attr_sensitivity.py <module>:15|setup|
|stamina|not_run|native/attr_sensitivity.py _metric:39|—|
|stamina  via .endurance|ran|native/rulebook/planned_rotation.py log_swap:119|F1|
|stamina  via .endurance|ran|native/rulebook/fatigue_rotation.py advance:156|F1|
|stamina  via .endurance|ran|native/rulebook/fatigue_rotation.py advance:160|F1|
|stamina  via .endurance|ran|core_src/policies.py make_roster:60|F1|
|stamina  via .endurance|not_run|native/prism_lab.py probe:192|—|
|stamina  via .endurance|not_run|core_src/match.py step:2442|—|
|stamina  via .endurance|not_run|core_src/engine.py zone_compliance_time:817|—|
|stiff_arm|ran|native/prism_core.py carrier:556|F1|
|stiff_arm|ran|native/prism_core.py evade:265|F1|
|stiff_arm|ran|native/prism_core.py evade:266|F1|
|stiff_arm|ran|native/cognition_rb3.py choose_carrier_move:987|F1|
|stiff_arm|ran|native/port.py _submit_intent:503|F1|
|stiff_arm|ran|native/rulebook/carrier_moves.py stiff_arm:187|F1|
|stiff_arm|ran|native/rulebook/carrier_moves.py stiff_arm:188|F1|
|stiff_arm|ran|native/rulebook/carrier_moves.py stiff_arm:206|F1|
|stiff_arm|ran|native/rulebook/carrier_moves.py submit:75|F1|
|stiff_arm|ran|native/rulebook/carrier_moves.py submit:86|F1|
|stiff_arm|ran|native/rulebook/carrier_moves.py update:171|F1|
|stiff_arm|ran|native/rulebook/carrier_moves.py update:174|F1|
|stiff_arm|not_run|native/ep_currency.py alternatives:369|—|
|stiff_arm|not_run|native/ep_currency.py contact_odds:280|—|
|stiff_arm|not_run|native/ep_currency.py contact_odds:281|—|
|stiff_arm|not_run|native/rulebook/rb318_report.py rows:36|—|
|stiff_arm|not_run|native/evidence/rb320/diag/stages.py one:35|—|
|stiff_arm|not_run|native/evidence/rb321/diag/stages.py one:35|—|
|stiff_arm|not_run|native/evidence/rb319/diag/stages.py one:35|—|
|stiff_arm|not_run|native/evidence/rb318/measure318.py <module>:4|setup|
|strength|ran|native/cognition_rb3.py choose_carrier_move:979|F1|
|strength|ran|native/port.py _submit_intent:604|F1|
|strength|ran|native/port.py _submit_intent:622|F1|
|strength|ran|native/port.py attr_validate:93|F1|
|strength|ran|native/port.py uniform:127|F1|
|strength|ran|native/port.py view:430|F1|
|strength|ran|native/contact_layer.py carrier_contact_options:82|F1|
|strength|ran|native/contact_layer.py defender_block_shed_options:418|F1|
|strength|ran|native/contact_layer.py defender_carrier_contact_options:329|F1|
|strength|ran|native/contact_layer.py offball_hand_options:497|F1|
|strength|ran|native/rulebook/carrier_moves.py push_power:16|F1|
|strength|ran|native/rulebook/carrier_moves.py stiff_arm:201|F1|
|strength|ran|native/rulebook/carrier_moves.py truck_advantage:21|F1|
|strength|ran|native/rulebook/carrier_moves.py truck_advantage:22|F1|
|strength|ran|native/rulebook/carrier_moves.py truck_advantage:23|F1|
|strength|ran|native/rulebook/port.py view:398|F1|
|strength|ran|native/rulebook/fatigue_rotation.py <module>:36|setup|
|strength|ran|native/rulebook/handoff_block.py push_force_n:87|F1|
|strength|ran|native/rulebook/handoff_block.py resolve_contact_layer:386|F1|
|strength|ran|core_src/match.py <lambda>:1749|—|
|strength|ran|core_src/match.py <module>:2561|F1|
|strength|ran|core_src/match.py __init__:61|F1|
|strength|ran|core_src/match.py c3_holds_kick:1545|F1|
|strength|ran|core_src/match.py c3_holds_kick:1546|F1|
|strength|ran|core_src/match.py c3_holds_kick:1556|F1|
|strength|ran|core_src/match.py c3_holds_kick:1595|F1|
|strength|ran|core_src/match.py c3_holds_kick:1612|F1|
|strength|ran|core_src/match.py c3_holds_kick:1631|F1|
|strength|ran|core_src/match.py c4a_roster:182|F1|
|strength|ran|core_src/match.py player_contacts:2047|F1|
|strength|ran|core_src/match.py player_contacts:2068|F1|
|strength|ran|core_src/match.py player_contacts:2069|F1|
|strength|ran|core_src/policies.py make_roster:53|F1|
|strength|ran|core_src/policies.py make_roster:56|F1|
|strength|ran|core_src/policies.py make_roster:57|F1|
|strength|ran|core_src/policies.py make_roster:59|F1|
|strength|ran|core_src/policies.py make_roster:60|F1|
|strength|ran|core_src/policies.py make_roster:62|F1|
|strength|not_run|native/prism_lab.py probe:203|—|
|strength|not_run|native/prism_lab.py probe:206|—|
|strength|not_run|native/attr_sensitivity.py <module>:14|setup|
|strength|not_run|native/attr_sensitivity.py _metric:37|—|
|strength|not_run|native/attr_sensitivity.py _metric:41|—|
|strength|not_run|native/ep_currency.py contact_odds:274|—|
|strength|not_run|native/rulebook/handoff_block.py block_power:69|—|
|strength|not_run|core_src/match.py c3_throw_off:1697|—|
|strength|not_run|core_src/match.py c4b_roster:726|—|
|strength|not_run|core_src/types.py validate:40|—|
|suppression|ran|native/blitz_archery.py choose:116|F1|
|suppression|ran|native/blitz_archery.py choose:145|F1|
|suppression|ran|native/blitz_archery.py choose:155|F1|
|suppression|ran|native/blitz_archery.py choose_groups:63|F1|
|suppression|not_run|native/drill2_values.py <module>:13|setup|
|tackling|ran|native/port.py attr_validate:93|F1|
|tackling|ran|native/port.py uniform:127|F1|
|tackling|ran|native/port.py view:430|F1|
|tackling|ran|native/contact_layer.py defender_carrier_contact_options:330|F1|
|tackling|ran|native/rulebook/fatigue_rotation.py <module>:37|setup|
|tackling|ran|core_src/match.py <module>:2562|F1|
|tackling|ran|core_src/match.py __init__:61|F1|
|tackling|ran|core_src/match.py c3_holds_kick:1531|F1|
|tackling|ran|core_src/match.py c3_holds_kick:1583|F1|
|tackling|ran|core_src/match.py c4a_roster:182|F1|
|tackling|ran|core_src/match.py player_contacts:2047|F1|
|tackling|ran|core_src/match.py player_contacts:2058|F1|
|tackling|ran|core_src/policies.py make_roster:53|F1|
|tackling|not_run|native/prism_lab.py probe:213|—|
|tackling|not_run|native/attr_sensitivity.py <module>:15|setup|
|tackling|not_run|native/attr_sensitivity.py _metric:40|—|
|tackling|not_run|native/attr_sensitivity.py _metric:42|—|
|tackling|not_run|core_src/match.py c4b_roster:726|—|
|tackling|not_run|core_src/types.py validate:40|—|
|takedown|ran|native/reaction_clock.py admitted_move:94|F1|
|takedown|ran|native/reaction_clock.py admitted_move:96|F1|
|takedown|ran|native/reaction_clock.py contact_ready:108|F1|
|takedown|ran|native/prism_core.py decide:707|F1|
|takedown|ran|native/prism_core.py decide:710|F1|
|takedown|ran|native/prism_core.py defender:612|F1|
|takedown|ran|native/prism_core.py defender:620|F1|
|takedown|ran|native/prism_core.py defender:622|F1|
|takedown|ran|native/prism_core.py defender:626|F1|
|takedown|ran|native/prism_core.py defender:627|F1|
|takedown|ran|native/turnovers.py gate_contact:75|F1|
|takedown|ran|native/prism_registry.py commit_owner:89|F1|
|takedown|ran|native/prism_registry.py commit_owner:90|F1|
|takedown|ran|native/run.py advance:122|F1|
|takedown|ran|native/run.py advance:241|F1|
|takedown|ran|native/run.py advance:247|F1|
|takedown|ran|native/port.py <lambda>:229|F1|
|takedown|ran|native/port.py <lambda>:230|F1|
|takedown|ran|native/port.py contact:203|F1|
|takedown|ran|native/port.py contact:204|F1|
|takedown|ran|native/port.py prism_decision_interval_ms:281|F1|
|takedown|ran|native/port.py selected_grip:216|F1|
|takedown|ran|native/contact_layer.py defender_carrier_contact_options:354|F1|
|takedown|ran|native/contact_layer.py defender_carrier_contact_options:363|F1|
|takedown|ran|native/contact_layer.py defender_carrier_contact_options:364|F1|
|takedown|ran|native/contact_layer.py defender_carrier_contact_options:375|F1|
|takedown|ran|native/ladder.py release_listeners:71|F1|
|takedown|ran|native/rulebook/tackle_stats.py observe:16|F1|
|takedown|not_run|native/prism_lab.py probe:134|—|
|takedown|not_run|native/prism_lab.py probe:138|—|
|takedown|not_run|native/cognition_v3.py defender_contact:76|—|
|takedown|not_run|native/cognition_v3.py defender_contact:78|—|
|takedown|not_run|native/cognition_v3.py defender_contact:81|—|
|takedown|not_run|native/cognition_v3.py defender_contact:82|—|
|throw_accuracy|ran|native/port.py uniform:122|F1|
|throw_accuracy|not_run|native/prism_lab.py probe:222|—|
|throw_accuracy|not_run|native/attr_sensitivity.py <module>:17|setup|
|throw_accuracy|not_run|native/attr_sensitivity.py _metric:47|—|
|throw_accuracy|not_run|native/throw_search.py miss_width:44|other|
|throw_power|ran|native/port.py uniform:121|F1|
|throw_power|not_run|native/prism_lab.py probe:222|—|
|throw_power|not_run|native/attr_sensitivity.py <module>:17|setup|
|throw_power|not_run|native/attr_sensitivity.py _metric:46|—|
|touch|ran|native/reaction_clock.py emit:40|F1|
|touch|ran|native/rules.py install:15|F1|
|touch|ran|native/rules.py install:194|F1|
|touch|ran|native/rules.py install:526|F1|
|touch|ran|native/rules.py sync:61|F1|
|touch|ran|native/port.py ball_motor:707|F1|
|touch|ran|native/port.py ball_motor:709|F1|
|touch|ran|native/port.py ball_motor:721|F1|
|touch|ran|native/rulebook/archery.py install:167|F1|
|touch|ran|native/rulebook/stats_ledger.py events:253|F1|
|touch|ran|native/rulebook/formation.py hold_step:492|F1|
|touch|ran|native/rulebook/formation.py snap_events:386|F1|
|touch|ran|native/rulebook/read_ball.py <module>:7|F1|
|touch|ran|b1/possession.py step:135|F1|
|touch|ran|core_src/match.py advance_ball:2145|F1|
|touch|ran|core_src/match.py catch_contacts:2299|F1|
|touch|ran|core_src/match.py catch_contacts:2307|F1|
|touch|ran|core_src/engine.py batch_events:1614|F1|
|touch|ran|core_src/engine.py c1_commit:262|F1|
|touch|ran|core_src/engine.py c1_commit:266|F1|
|touch|ran|core_src/engine.py c1_commit:267|F1|
|touch|ran|core_src/engine.py c1_commit:273|F1|
|touch|ran|core_src/engine.py dispatch:1539|F1|
|touch|ran|core_src/engine.py dispatch:1540|F1|
|touch|ran|core_src/engine.py touch:299|F1|
|touch|not_run|native/prism_lab.py probe:166|—|
|touch|not_run|native/rulebook/plays.py update:427|other|
|touch|not_run|native/rulebook/plays.py update_jet:389|other|
|touch|not_run|native/evidence/rb312/diag/offense_diagnosis.py q5:257|—|
|touch|not_run|native/evidence/rb320/diag/metrics.py missed_exit:32|—|
|touch|not_run|native/evidence/rb320/diag/offense_diagnosis.py q5:257|—|
|touch|not_run|native/evidence/rb313/diag/offense_diagnosis.py q5:257|—|
|touch|not_run|native/evidence/rb321/diag/metrics.py missed_exit:32|—|
|touch|not_run|native/evidence/rb321/diag/offense_diagnosis.py q5:257|—|
|touch|not_run|native/evidence/rb319/diag/offense_diagnosis.py q5:257|—|
|touch|not_run|native/evidence/rb314/diag/offense_diagnosis.py q5:257|—|
|touch|not_run|native/evidence/rb315/diag/offense_diagnosis.py q5:257|—|
|touch|not_run|b1/matchport.py _feed_rules:508|—|
|touch|not_run|b1/matchport.py _feed_rules:509|—|
|touch|not_run|b1/run.py collect_physical_outcomes:57|—|
|touch|not_run|b1/g1.py harvest:185|—|
|touch|not_run|b1/g1.py harvest:186|—|
|truck|ran|native/prism_core.py carrier:556|F1|
|truck|ran|native/prism_core.py evade:268|F1|
|truck|ran|native/prism_core.py evade:269|F1|
|truck|ran|native/cognition_rb3.py adjust:1002|F1|
|truck|ran|native/cognition_rb3.py choose_carrier_move:983|F1|
|truck|ran|native/port.py _submit_intent:503|F1|
|truck|ran|native/rulebook/carrier_moves.py __init__:37|F1|
|truck|ran|native/rulebook/carrier_moves.py submit:83|F1|
|truck|ran|native/rulebook/carrier_moves.py submit:84|F1|
|truck|ran|native/rulebook/carrier_moves.py submit:87|F1|
|truck|ran|native/rulebook/carrier_moves.py truck:215|F1|
|truck|ran|native/rulebook/carrier_moves.py truck:229|F1|
|truck|ran|native/rulebook/carrier_moves.py truck:230|F1|
|truck|ran|native/rulebook/carrier_moves.py truck:234|F1|
|truck|not_run|native/ep_currency.py alternatives:369|—|
|truck|not_run|native/rulebook/rb318_report.py rows:37|—|
|truck|not_run|native/evidence/rb320/diag/stages.py one:35|—|
|truck|not_run|native/evidence/rb321/diag/stages.py one:35|—|
|truck|not_run|native/evidence/rb319/diag/stages.py one:35|—|
|truck|not_run|native/evidence/rb318/measure318.py <module>:4|setup|
|vision|ran|native/port.py capture:314|F1|
|vision|not_run|native/prism_lab.py probe:93|—|
|vision|not_run|b1/g1.py condition_ratings:36|—|
|zone_coverage|ran|native/prism_core.py defender:569|F1|
|zone_coverage|ran|native/cognition_rb3.py _defender_zone:863|F1|
|zone_coverage|ran|native/cognition_rb3.py defender_baseline:114|F1|
|zone_coverage|ran|native/cognition_v3.py decide:339|F1|
|zone_coverage|not_run|native/prism_lab.py probe:134|—|
|zone_coverage|not_run|native/prism_lab.py probe:144|—|
|zone_coverage|not_run|native/prism_registry.py select_agent:81|—|
|zone_coverage|not_run|native/play_options.py directive_option:419|other|
|zone_coverage|not_run|native/play_options.py directive_option:441|other|
|zone_reads|ran|native/cognition_rb3.py _attacker_zone:810|F1|

Of 655 sites the lead labelled ran, 634 resolve to F1 functions. Ten are module-scope setup entries outside the timed call. Eleven are anonymous functions whose specific first line did not run even though another lambda in that file ran. These are not positive witnesses. The kernel player_contacts wrapper runs but C3 returns before the legacy resistance term. The remaining C3 grip decay at line 1532 does use the flat slot.

## RT-07

Local sign at insertion. Effect is scale × (rating − .70) with an agent check. Takedown lowers the subtracted threshold, increasing net value. Evasion lowers minimum time. Scales can multiply signed geometry. Disruption hold and carrier scales are 2 and 1.5, takedown load range .8. Blitz agents bypass both old Disruption terms. Includes dormant sites for contrast.

|Site|Body|Sign|Expression|F1|F2|E1|E2|
|---|---|---|---|---|---|---|---|
|native/cognition.py:22|owned_effect|legacy delegate|rating_effect(view, legacy or name, scale)|142063|150518|171806|174114|
|native/cognition.py:359|_base_decide|+|owned_effect(view, 'disruption', PRISM.DISRUPTION_CARRIER_WEIGHT if is_carrier else 0.5, agent='disruption')|198983|199364|201887|202881|
|native/cognition.py:362|_base_decide|+|owned_effect(view, 'disruption', PRISM.DISRUPTION_HOLD_WEIGHT, agent='disruption')|198983|199364|201887|202881|
|native/cognition.py:393|_base_decide|+|owned_effect(view, 'playmaking', 0.8, 'finishing', 'playmaking')|198983|199364|201887|202881|
|native/cognition.py:435|_base_decide|+|owned_effect(view, 'playmaking', 0.5, 'anticipation', 'playmaking')|198983|199364|201887|202881|
|native/cognition.py:436|_base_decide|+|owned_effect(view, 'playmaking', 0.5, 'anticipation', 'playmaking')|198983|199364|201887|202881|
|native/cognition.py:504|_base_decide|+|owned_effect(view, pursuit, 6.0, agent=pursuit)|198983|199364|201887|202881|
|native/cognition.py:506|_base_decide|+|owned_effect(view, pursuit, 1.0, agent=pursuit)|198983|199364|201887|202881|
|native/cognition.py:509|_base_decide|+|owned_effect(view, 'playmaking', 5.0, agent='playmaking')|198983|199364|201887|202881|
|native/cognition.py:520|_base_decide|+|owned_effect(view, 'defending', 0.5, 'marking', 'defending')|198983|199364|201887|202881|
|native/cognition.py:530|_base_decide|+|owned_effect(view, 'defending', 0.35, 'judgment', 'defending')|198983|199364|201887|202881|
|native/cognition.py:548|_base_decide|+|rating_effect(view, 'instinct', 2.0)|198983|199364|201887|202881|
|native/cognition.py:819|decide_v2|+|owned_effect(view, 'goalkeeping', 0.5, agent='goalkeeping')|20170|20067|21890|22818|
|native/cognition_rb3.py:369|pass_value|+|C.owned_effect(view, 'playmaking', 0.1, agent='playmaking')|44903|44367|30238|32150|
|native/cognition_rb3.py:561|missed_ball_pursuit|+|C.owned_effect(view, view.prism_agent, 1.5)|119880|117274|151438|163282|
|native/cognition_rb3.py:810|_attacker_zone|+|C.owned_effect(view, 'playmaking', 0.65, 'zone_reads', 'playmaking')|89800|90031|89137|89099|
|native/cognition_rb3.py:863|_defender_zone|+|C.owned_effect(view, 'zone_coverage', 0.65, agent='zone_coverage')|89065|89381|90391|90414|
|native/cognition_rb3.py:914|choose_block|+|C.owned_effect(view, 'playmaking', 0.35, agent='playmaking')|81420|81102|96155|108048|
|native/cognition_v3.py:110|carrier_contact|+|C.owned_effect(view, 'evasion', 0.5, 'carrier_duel')|0|0|0|0|
|native/cognition_v3.py:116|carrier_contact|−|C.owned_effect(view, 'evasion', 0.15, 'carrier_duel')|0|0|0|0|
|native/cognition_v3.py:76|defender_contact|+|C.owned_effect(view, 'defending', 1.0, 'defender_duel', 'defending')|0|0|0|0|
|native/cognition_v3.py:80|defender_contact|−|C.owned_effect(view, 'takedown', C.PRISM.TAKEDOWN_LOAD_RANGE)|0|0|0|0|

## RT-03 kernel slots

|Site|Body|Read|F1|F2|E1|E2|
|---|---|---|---|---|---|---|
|core_src/engine.py:1716|resolve_timers|p.a.decision_speed|0|0|0|0|
|core_src/engine.py:487|recovery_react|q.a.decision_speed|0|0|0|0|
|core_src/engine.py:498|recovery_committed|q.a.decision_speed|0|0|0|0|
|core_src/engine.py:534|recovery_watch|q.a.decision_speed|0|0|0|0|
|core_src/engine.py:814|zone_compliance_time|p.a.decision_speed|0|0|0|0|
|core_src/match.py:1080|c3_region|d.a.decision_speed|0|0|0|0|
|core_src/match.py:1220|c3_desired|p.a.decision_speed|2015144|2170924|2511986|2490689|
|core_src/match.py:1289|c3_move|p.a.awareness|32860|32482|36685|38510|
|core_src/match.py:1289|c3_move|p.a.decision_speed|32860|32482|36685|38510|
|core_src/match.py:1424|c3_run|d_.a.decision_speed|20674|21382|25255|25146|
|core_src/match.py:1517|c3_holds_kick|d_.a.decision_speed|207179|216582|246816|241473|
|core_src/match.py:1532|c3_holds_kick|car.a.contact_resistance|207179|216582|246816|241473|
|core_src/match.py:1701|c3_throw_off|d_.a.decision_speed|0|0|0|0|
|core_src/match.py:1743|c4a_shares|d_.a.decision_speed|4965|6134|2397|2679|
|core_src/match.py:1812|c3_driven|p.a.decision_speed|98186|112111|44968|36254|
|core_src/match.py:1842|c3_no_time|p.a.decision_speed|2|1|4|2|
|core_src/match.py:2047|player_contacts|target.a.contact_resistance|26375|26291|27009|27123|
|core_src/match.py:2138|advance_ball|p.a.awareness|28206|28003|29554|29649|
|core_src/match.py:2230|catch_contacts|p.a.awareness|9147|8938|15946|15185|
|core_src/match.py:364|c4c_keepers|p.a.awareness|0|0|0|0|
|core_src/match.py:749|move_players|p.a.awareness|32860|32482|36685|38510|
|core_src/match.py:749|move_players|p.a.decision_speed|32860|32482|36685|38510|
|core_src/match.py:930|carrier_decision|p.a.decision_speed|0|0|0|0|
|core_src/policies.py:104|targets|p.a.decision_speed|0|0|0|0|

## FN-07

Rechecked the lead’s site list for all settings. For configuration fields the last column lists reached functions containing the attribute or literal name. For assumptions it gives coverage of each lead site. A constructor, validation, serialization, fallback or flag check can reference a number without applying it to simulation.

|Source|Key|Value|Lead|Reachable mentions|
|---|---|---|---|---|
|kernel assume|gravity|9.81|yes|core_src/engine.py:go_down F1, core_src/match.py:c3_contact_kick F1, core_src/match.py:c3_fly F1, core_src/match.py:c3_free F1|
|kernel assume|ball_drag|0.015|no|—|
|kernel assume|arrow_drag|0.06|yes|native/rulebook/archery.py:arrows F1|
|kernel assume|catch_noise|0.15|no|—|
|kernel assume|tackle_rate|1.25|yes|core_src/match.py:player_contacts F1|
|kernel assume|block_force|1.0|yes|core_src/match.py:player_contacts F1|
|kernel assume|arrow_error_scale|1.0|no|—|
|kernel assume|fatigue_rate|1.0|yes|native/rulebook/config.py:__post_init__ F1|
|kernel assume|body_radius_scale|1.0|yes|core_src/match.py:c3_ground F1, core_src/match.py:c3_move F1, core_src/match.py:c3_move F1, core_src/match.py:c3_run F1|
|kernel assume|pass_release_ms|250|yes|native/cognition_rb3.py:release_time_s F1, native/port.py:own_release_ms F1, native/rulebook/port.py:view F1|
|kernel assume|grip_delay_ms|300|no|—|
|kernel assume|bow_draw_ms|600|no|—|
|kernel assume|ball_restitution|0.7745966692|no|—|
|kernel assume|frame_thickness|0.2|yes|core_src/match.py:advance_ball F1|
|kernel assume|ball_mass_kg|0.4|yes|core_src/match.py:catch_contacts F1, native/rulebook/handoff_block.py:execute_handoff F1, native/rulebook/port.py:view F1, native/rules.py:<lambda> F1|
|kernel assume|pass_aim_error_deg|3.0|no|—|
|kernel assume|catch_arrest_force_N|1100.0|no|—|
|kernel assume|catch_hand_travel_m|0.6|no|—|
|kernel assume|catch_reaction_s|0.12|yes|core_src/match.py:catch_contacts F1|
|kernel assume|deflection_speed_kept|0.2|yes|core_src/match.py:catch_contacts F1|
|kernel assume|c1_pass_planning|1|no|—|
|kernel assume|c1_receiver_routing|0|no|—|
|kernel assume|c1_chasers_read_flight|0|no|—|
|kernel assume|c1_catch_model|1|yes|core_src/match.py:advance_ball F1, core_src/match.py:advance_ball F1, core_src/match.py:process_events F1, core_src/match.py:process_events F1|
|kernel assume|c3_contact|1|yes|core_src/engine.py:__init__ F1, core_src/match.py:__init__ F1|
|kernel assume|c3_substep_ms|10|yes|core_src/match.py:c3_run F1, core_src/match.py:c3_run F1|
|kernel assume|contact_restitution|0.1|yes|core_src/match.py:c3_move F1, core_src/match.py:c3_run F1|
|kernel assume|contact_time_s|0.15|yes|core_src/match.py:c3_contact_kick F1, native/rulebook/carrier_moves.py:stiff_arm F1, native/rulebook/carrier_moves.py:stiff_arm F1, native/rulebook/carrier_moves.py:truck_advantage F1|
|kernel assume|traction_coefficient|0.8|yes|core_src/match.py:c3_contact_kick F1, native/rulebook/carrier_moves.py:stiff_arm F1|
|kernel assume|brace_speed_mps|2.0|yes|core_src/match.py:c3_contact_kick F1|
|kernel assume|shock_speed_mps|6.0|yes|core_src/match.py:c3_contact_kick F1, core_src/match.py:c3_move F1|
|kernel assume|rearm_gap_m|0.3|yes|core_src/match.py:c3_contact_kick F1|
|kernel assume|grip_gain_per_s|4.0|yes|core_src/match.py:c3_holds_kick F1|
|kernel assume|grip_resist_per_s|1.0|yes|core_src/match.py:c3_holds_kick F1|
|kernel assume|grip_slip_per_s|2.0|yes|core_src/match.py:c3_holds_kick F1|
|kernel assume|grip_slip_ref_mps|4.0|yes|core_src/match.py:c3_holds_kick F1|
|kernel assume|grip_overload_per_s|4.0|yes|core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|grip_overload_time_s|0.15|yes|core_src/match.py:c3_holds_kick F1|
|kernel assume|grip_force_N|2500.0|yes|core_src/match.py:<lambda> —, core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|topple_time_s|1.0|yes|core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|balance_recovery_per_s|1.5|yes|core_src/match.py:c3_rate F1|
|kernel assume|base_half_width_frac|0.2|yes|core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|hold_height_upper_frac|0.7|yes|core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|hold_height_lower_frac|0.45|yes|core_src/match.py:c3_holds_kick F1|
|kernel assume|lower_hold_leg_factor|0.6|yes|core_src/match.py:c3_desired F1, core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_rate F1|
|kernel assume|holder_load_factor|0.35|yes|core_src/match.py:c3_holds_kick F1|
|kernel assume|tackle_grip_threshold|0.3|yes|core_src/engine.py:dispatch F1, core_src/match.py:c3_desired F1, core_src/match.py:c3_ground F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|tackle_source_majority|0.5|yes|core_src/match.py:c3_ground F1|
|kernel assume|restraint_weight_matched|1.0|yes|core_src/match.py:c3_rho F1|
|kernel assume|restraint_weight_other|0.3|yes|core_src/match.py:c3_rho F1|
|kernel assume|restraint_speed_loss|0.5|no|—|
|kernel assume|restraint_error_deg|8.0|no|—|
|kernel assume|collision_risk_tolerance|0.5|yes|core_src/match.py:c3_move F1|
|kernel assume|contact_foul_min_shock|0.05|yes|core_src/engine.py:dispatch F1, core_src/match.py:c3_contact_kick F1|
|kernel assume|c3_prep_round_ms|0|no|—|
|kernel assume|c3_follow_distance|1|yes|core_src/match.py:c3_desired F1|
|kernel assume|c3b|1|yes|core_src/match.py:__init__ F1|
|kernel assume|slide_friction|0.8|yes|core_src/engine.py:go_down F1, core_src/match.py:__init__ F1, core_src/match.py:c3_free F1, core_src/match.py:c3_run F1|
|kernel assume|get_up_time_s|0.8|yes|core_src/engine.py:go_down F1, core_src/match.py:__init__ F1, core_src/match.py:c4c_land F1|
|kernel assume|get_up_max_slide_mps|1.0|yes|core_src/engine.py:go_down F1, core_src/match.py:__init__ F1|
|kernel assume|descent_time_s|0.5|yes|core_src/match.py:__init__ F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|containment_window_s|2.0|yes|core_src/match.py:__init__ F1|
|kernel assume|descent_window_s|2.0|yes|core_src/match.py:__init__ F1, core_src/match.py:c3_descend F1|
|kernel assume|recovery_react|1|yes|core_src/match.py:__init__ F1|
|kernel assume|exit_protection|1|yes|core_src/match.py:__init__ F1|
|kernel assume|c3c|1|yes|core_src/match.py:__init__ F1|
|kernel assume|arm_pin_grip|0.5|yes|core_src/match.py:__init__ F1, core_src/match.py:c3_holds_kick F1, core_src/match.py:c3_rho F1|
|kernel assume|tuck_after_delay_frac|1.0|yes|core_src/match.py:__init__ F1, core_src/match.py:c3_run F1, core_src/match.py:c3_run F1, core_src/match.py:c3_run F1|
|kernel assume|strip_in_motion_factor|4.0|yes|core_src/match.py:__init__ F1, core_src/match.py:c3_holds_kick F1, native/rulebook/carrier_moves.py:strip_multiplier F1|
|kernel assume|c3_region_policy|0|yes|core_src/match.py:__init__ F1, core_src/match.py:__init__ F1, core_src/match.py:__init__ F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|blindside_rear_half_angle_deg|15.0|yes|core_src/match.py:__init__ F1, core_src/match.py:__init__ F1|
|kernel assume|escape_force_N|2500.0|yes|core_src/match.py:__init__ F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|c4_zone|1|yes|core_src/match.py:__init__ F1|
|kernel assume|zone_direct_penalty|0|yes|core_src/match.py:__init__ F1|
|kernel assume|escape_allocation|1|yes|core_src/match.py:__init__ F1, core_src/match.py:__init__ F1, core_src/match.py:c3_end_hold F1, core_src/match.py:c3_holds_kick F1|
|kernel assume|contact_roster|0|yes|core_src/match.py:__init__ F1, core_src/match.py:__init__ F1, core_src/match.py:__init__ F1|
|kernel assume|c4b|1|yes|core_src/match.py:__init__ F1|
|kernel assume|gait_step_base_frac|0.25|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|gait_step_per_mps_frac|0.035|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|gait_step_max_frac|1.1|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|gait_duty_rest|0.62|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|gait_duty_per_mps|0.03|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|gait_duty_min|0.22|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|gait_half_width_frac|0.09|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_lateral F1|
|kernel assume|gait_still_mps|0.5|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|gait_reset_frac|0.75|yes|core_src/match.py:__init__ F1, core_src/match.py:c4b_step F1|
|kernel assume|c4c|1|yes|core_src/match.py:__init__ F1|
|kernel assume|keeper_depth_frac|0.25|no|—|
|kernel assume|keeper_depth_min_m|1.0|no|—|
|kernel assume|keeper_depth_max_m|4.0|no|—|
|kernel assume|keeper_reaction_s|0.2|yes|native/port.py:keeper_motor F1, native/port.py:keeper_motor F1|
|kernel assume|keeper_unset_s|0.1|yes|native/port.py:keeper_motor F1, native/reaction_clock.py:__init__ F1|
|kernel assume|keeper_set_mps|1.5|yes|native/reaction_clock.py:keeper_set_speed F1|
|kernel assume|keeper_pushoff_frac|0.4|yes|native/port.py:keeper_motor F1|
|kernel assume|keeper_extension_frac|0.3|yes|core_src/match.py:c4c_off F1, native/port.py:keeper_motor F1|
|kernel assume|keeper_dive_hand_frac|0.3|yes|core_src/match.py:c4c_off F1, native/port.py:keeper_motor F1|
|kernel assume|keeper_dive_lean|0.35|yes|native/port.py:keeper_motor F1|
|kernel assume|keeper_launch_min_s|0.1|yes|native/port.py:keeper_motor F1|
|kernel assume|keeper_parry_restitution|0.35|yes|core_src/match.py:catch_contacts F1|
|kernel assume|keeper_body_restitution|0.3|yes|core_src/match.py:catch_contacts F1|
|kernel assume|keeper_attempt_margin_m|1.5|no|—|
|kernel assume|keeper_dive_time_s|0.25|yes|native/port.py:keeper_motor F1|
|kernel assume|keeper_aim_frac|0.5|no|—|
|kernel assume|keeper_parry_swing_mps|5.0|yes|core_src/match.py:catch_contacts F1|
|kernel assume|keeper_windup_set|1|no|—|
|kernel assume|keeper_confront|1|no|—|
|kernel assume|keeper_confront_m|7.0|no|—|
|kernel assume|keeper_gather_m|6.0|no|—|
|kernel assume|c4c2|1|yes|core_src/match.py:__init__ F1, core_src/match.py:__init__ F1|
|kernel assume|reversal_rule|0|yes|core_src/match.py:__init__ F1|
|kernel assume|controller|0|yes|core_src/match.py:__init__ F1|
|kernel assume|ctrl_lookahead_s|0.6|no|—|
|kernel assume|ctrl_style_A|0|no|—|
|kernel assume|ctrl_style_B|0|no|—|
|kernel assume|ctrl_style_band|0.1|no|—|
|kernel assume|ctrl_receivers|2|no|—|
|kernel assume|ctrl_short_inbound|1|no|—|
|kernel assume|ctrl_keeper|1|no|—|
|kernel assume|keeper_height_m|0.0|yes|core_src/match.py:__init__ F1, core_src/match.py:__init__ F1, core_src/match.py:pocket_init F1|
|native/nbl_roster.py|NEUTRAL_TECHNICAL|0.784|yes|native/nbl_roster.py:load_nbl_workbook|
|native/reaction_clock.py|SET_TIME_S|0.4|yes|native/reaction_clock.py:set_speed|
|native/config.py|CANON_ARROW_SPEED|250.0|no|—|
|native/prism_core.py|FOCUS_BASE_CAPACITY|20|yes|native/port.py:core_tracks|
|native/prism_core.py|FOCUS_BASE_RETENTION_MS|2000|yes|native/port.py:core_tracks|
|native/prism_core.py|ERROR_WIDTH|0.75|yes|native/prism_core.py:choose|
|native/prism_core.py|SHOT_VALUE_OFFSET|-1.4|yes|native/prism_core.py:carrier|
|native/prism_core.py|EVADE_PRESSURE_VALUE|2.5|yes|native/prism_core.py:carrier|
|native/prism_core.py|GOAL_CARRY_VALUE|1.0|yes|native/prism_core.py:carrier|
|native/prism_core.py|AREA_DISTANCE_WEIGHT|0.045|yes|native/prism_core.py:defender|
|native/prism_core.py|AREA_INSIDE_VALUE|0.85|yes|native/prism_core.py:defender|
|native/prism_core.py|BLOCK_DISTANCE_M|3.0|yes|native/prism_core.py:defender|
|native/prism_core.py|BLOCK_VALUE|0.8|yes|native/prism_core.py:defender|
|native/prism_core.py|SUPPORT_BLOCK_VALUE|1.3|yes|native/prism_core.py:_decide|
|native/prism_core.py|PASS_WAIT_COST|0.22|yes|native/prism_core.py:passing|
|native/prism_core.py|PASS_ARC_COST|0.25|yes|native/prism_core.py:passing|
|native/prism_core.py|PASS_BOUNCE_COST|0.65|yes|native/prism_core.py:passing|
|native/prism_core.py|PASS_LANE_GAIN|0.12|yes|native/prism_core.py:passing|
|native/prism_core.py|PASS_WAIT_VELOCITY_MPS|1.6|yes|native/prism_core.py:passing|
|native/prism_core.py|KEEPER_SAVE_TIME_VALUE|0.6|yes|native/prism_core.py:keeper_options|
|native/prism_core.py|KEEPER_SHIFT_COST|0.3|yes|native/prism_core.py:keeper_options|
|native/prism_core.py|ARCHER_WAIT_VALUE|0.65|yes|native/prism_core.py:_decide|
|native/prism_core.py|PURSUIT_INTERCEPT_COST|0.12|yes|native/prism_core.py:_decide|
|native/prism_core.py|ANTICIPATION_RANGE|0.25|yes|native/prism_core.py:_decide, native/prism_core.py:future_course|
|native/prism_core.py|STRETCH_BELIEVED_RANGE_MARGIN|0.45|yes|native/prism_core.py:carrier, native/prism_core.py:finish|
|native/prism_core.py|STRETCH_VALUE|13.0|yes|native/prism_core.py:carrier, native/prism_core.py:finish|
|native/prism_core.py|GRIP_VALUE|0.3|yes|native/prism_core.py:defender|
|native/prism_core.py|GRIP_SPEED_WEIGHT|0.06|yes|native/prism_core.py:defender|
|native/prism_core.py|LATE_REFLEX_CLOSE_M|2.5|yes|native/prism_core.py:evade|
|native/prism_core.py|LATE_REFLEX_MAX_AGE_S|0.6|yes|native/prism_core.py:evade|
|native/prism_core.py|DODGE_RANGE_M|1.6|no|—|
|native/prism_core.py|WRAP_TACKLE_DISTANCE_M|2.2|yes|native/prism_core.py:defender|
|native/prism_core.py|WRAP_TACKLE_VALUE|0.35|yes|native/prism_core.py:defender|
|native/read_handoff.py|PASSING_SHARE|0.25|yes|native/read_handoff.py:exchange_options, native/read_handoff.py:stride_failure, native/read_handoff.py:support, native/rulebook/formation.py:form|
|native/read_handoff.py|APPROACH_EXTRA_S|1.0|yes|native/read_handoff.py:continue_run, native/read_handoff.py:diagnosis, native/read_handoff.py:support|
|native/blitz_archery.py|ARROWS_PER_POSSESSION|5|yes|native/rulebook/authorities.py:quota_limits|
|native/blitz_archery.py|REGULATION_POINTS|5|yes|native/rulebook/authorities.py:quota_limits|
|native/blitz_archery.py|OVERTIME_POINTS|3|yes|native/rulebook/authorities.py:quota_limits|
|native/blitz_archery.py|CARRIER_COST|2|yes|native/blitz_archery.py:choose, native/blitz_archery.py:choose_groups, native/rulebook/archery.py:freeze, native/rulebook/archery.py:release_checks|
|native/blitz_archery.py|OPPORTUNITIES_PER_POSSESSION|0.45|yes|native/blitz_archery.py:shadow_price|
|native/blitz_archery.py|PRIOR_POSSESSION_MS|11000|yes|native/rulebook/archery.py:sync, native/rulebook/atlas.py:public_state (other), native/rulebook/port.py:view|
|native/throw_speed.py|FLIGHT_TIME_S|0.4|yes|native/throw_speed.py:release_speed|
|native/throw_speed.py|MIN_SPEED_MPS|10.0|yes|native/throw_speed.py:release_speed|
|native/turnovers.py|LOST_POSSESSION_VALUE|0.0|yes|native/prism_core.py:carrier|
|native/prism_motion.py|DODGE_GAIN|0.5|yes|native/prism_motion.py:maneuver|
|native/prism_motion.py|GRIP_SWITCH_RETENTION|0.75|yes|native/port.py:__init__|
|native/prism_motion.py|STIFF_ARM_IMPULSE_RANGE|0.5|yes|native/rulebook/carrier_moves.py:stiff_arm|
|native/prism_motion.py|TRUCK_DRIVE_RANGE|0.5|yes|native/rulebook/carrier_moves.py:truck|
|native/prism_motion.py|STRETCH_REACH_RANGE|0.18|yes|native/prism_motion.py:stretch_maximum|
|native/prism_motion.py|LATE_RESPONSE_RANGE|0.65|yes|native/prism_motion.py:reflex_gain|
|native/prism_motion.py|SPIN_SPEED_LOSS|0.2|yes|native/prism_motion.py:maneuver|
|native/prism_motion.py|HURDLE_JUMP_FRACTION|0.36|yes|native/prism_motion.py:maneuver|
|native/cognition_rb3.py|CLEARANCE_M|1.6|yes|native/cognition_rb3.py:detour|
|native/cognition_rb3.py|SIDESTEP_M|2.2|yes|native/cognition_rb3.py:detour|
|native/cognition_rb3.py|MARK_STANDOFF|0.7|yes|native/cognition_rb3.py:_defender_zone, native/cognition_rb3.py:_targets|
|native/cognition_rb3.py|LEASH_STANDOFF|0.9|yes|native/cognition_rb3.py:_targets|
|native/cognition_rb3.py|REENTRY_BLOCK_MS|3000|yes|native/cognition_rb3.py:defender_baseline|
|native/cognition_rb3.py|HANDOFF_FASTER_MS|2.0|yes|native/cognition_rb3.py:carrier_options|
|native/cognition_rb3.py|HANDBACK_MS|2000|yes|native/cognition_rb3.py:carrier_options, native/read_handoff.py:exchange_failure, native/read_handoff.py:screen, native/read_handoff.py:support|
|native/cognition_rb3.py|KEEPER_CENTRE_FRAC|0.62|yes|native/cognition_rb3.py:shot_plan, native/throw_search.py:shots (other)|
|native/cognition_rb3.py|KEEPER_HAND_FRAC|0.9|yes|native/cognition_rb3.py:keeper_lateral_reach|
|native/cognition_rb3.py|CARRY_APPROACH_M|30.0|yes|native/cognition_rb3.py:carrier_to_goal|
|native/cognition_rb3.py|CARRY_CLEAR_M|5.0|yes|native/cognition_rb3.py:carrier_to_goal|
|native/cognition_rb3.py|KEEPER_LANE_M|2.5|yes|native/cognition_rb3.py:carrier_to_goal|
|native/cognition_rb3.py|ZONE_LIMIT_MS|5000|yes|native/cognition_rb3.py:carrier_to_goal|
|native/cognition_rb3.py|ZONE_MARGIN_MS|500|yes|native/cognition_rb3.py:carrier_to_goal|
|native/cognition_rb3.py|CARRY_SPEED_FRAC|0.8|yes|native/cognition_rb3.py:carrier_to_goal|
|native/cognition_rb3.py|GOAL_AIM_INSET_M|1.0|yes|native/cognition_rb3.py:_attacker_zone, native/cognition_rb3.py:carrier_to_goal|
|native/cognition_rb3.py|ZONE_LIMIT_MS_RULE|5000|yes|native/cognition_rb3.py:_attacker_zone, native/cognition_rb3.py:_defender_zone|
|native/cognition_rb3.py|EXIT_MARGIN_S|1.5|yes|native/cognition_rb3.py:_attacker_zone, native/cognition_rb3.py:_defender_zone|
|native/cognition_rb3.py|CLOSE_LEAVE_WINDOW_S|0.3|no|—|
|native/cognition_rb3.py|CLOSE_LEAVE_TIE_S|0.05|yes|native/cognition_rb3.py:_defender_zone|
|native/cognition_rb3.py|MARK_REASON_NEAR_M|5.0|yes|native/cognition_rb3.py:_defender_zone|
|native/cognition_rb3.py|EXIT_SPEED_FRAC|0.88|yes|native/cognition_rb3.py:time_to_cover|
|native/cognition_rb3.py|SUPPORT_DIST_M|8.0|yes|native/cognition_rb3.py:_involved|
|native/cognition_rb3.py|CARRIER_NEAR_BALL_M|1.8|yes|native/cognition_rb3.py:_believed_carrier_xy|
|native/cognition_rb3.py|SHOT_MIN_TIME_MS|500|yes|native/cognition_rb3.py:_attacker_zone|
|native/cognition_rb3.py|ARC_INSET_M|1.0|yes|native/cognition_rb3.py:_arc_point, native/cognition_rb3.py:_attacker_zone, native/cognition_rb3.py:_defender_zone|
|native/cognition_rb3.py|MARK_TRACK_AGE_MS|600|yes|native/cognition_rb3.py:_defender_zone|
|native/cognition_rb3.py|FINISH_CLOSE_DEPTH_M|10.0|no|—|
|native/cognition_rb3.py|FINISH_LONG_RESERVE_M|0.34|no|—|
|native/cognition_rb3.py|FINISH_CLOSE_RESERVE_M|0.18|no|—|
|native/paired_policy.py|GRAVITY|9.81|yes|native/paired_policy.py:arrival_clearance|
|native/paired_policy.py|REACTION_RELATIVE_SPEED_MPS|4.0|yes|native/paired_policy.py:fresh_ball_holder|
|native/paired_policy.py|MIN_HOLD_HEIGHT_M|0.45|yes|native/paired_policy.py:fresh_ball_holder|
|native/prism_registry.py|AVERAGE|0.7|yes|native/cognition.py:owned_effect, native/cognition.py:registry_rating, native/nbl_roster.py:load_nbl_workbook, native/port.py:__init__, native/port.py:uniform, native/prism_motion.py:reflex_gain, native/prism_registry.py:effective_ratings, native/prism_registry.py:roster_ratings|
|native/restart_metric.py|OVERHEAD_MS|1500|yes|native/restart_metric.py:observe|
|native/contact_layer.py|CONTACT_HORIZON_S|0.42|yes|native/contact_layer.py:carrier_contact_options|
|native/contact_layer.py|DODGE_MIN_ETA_S|0.15|yes|native/contact_layer.py:carrier_contact_options|
|native/contact_layer.py|DODGE_LATERAL_M|2.8|yes|native/contact_layer.py:carrier_contact_options|
|native/contact_layer.py|BRACE_LOAD_THRESH|0.55|no|—|
|native/contact_layer.py|DEFAULT_MASS_KG|226.0|yes|native/contact_layer.py:_est_mass, native/contact_layer.py:carrier_contact_options, native/contact_layer.py:defender_block_shed_options, native/contact_layer.py:defender_carrier_contact_options, native/contact_layer.py:offball_hand_options|
|native/contact_layer.py|DEFAULT_HEIGHT_M|2.39|yes|native/contact_layer.py:_est_mass|
|native/contact_layer.py|ENGAGE_RANGE_M|4.2|yes|native/contact_layer.py:defender_carrier_contact_options|
|native/contact_layer.py|HELP_NEAR_M|4.5|yes|native/contact_layer.py:defender_carrier_contact_options|
|native/contact_layer.py|SIDELINE_PIN_M|6.0|yes|native/contact_layer.py:defender_carrier_contact_options|
|native/contact_layer.py|HIT_STICK_MIN_CLOSING_MPS|4.0|yes|native/contact_layer.py:defender_carrier_contact_options|
|native/contact_layer.py|BLOCK_CONTEST_M|2.6|yes|native/contact_layer.py:defender_block_shed_options|
|native/contact_layer.py|SHED_OFFSET_M|2.2|yes|native/contact_layer.py:defender_block_shed_options|
|native/contact_layer.py|OFFBALL_CONTACT_M|1.65|yes|native/contact_layer.py:offball_hand_options|
|native/contact_layer.py|OFFBALL_CONTEST_M|1.85|yes|native/contact_layer.py:offball_hand_options|
|native/contact_layer.py|OFFBALL_BALL_CONTEST_M|5.0|yes|native/contact_layer.py:offball_hand_options|
|native/contact_layer.py|OFFBALL_OBSTRUCT_ALIGN|0.35|yes|native/contact_layer.py:offball_hand_options|
|native/contact_layer.py|OFFBALL_SEPARATE_M|2.4|yes|native/contact_layer.py:offball_hand_options|
|native/play_options.py|DIRECTIVE_VALUE|3.5|no|native/play_options.py:_lane_directive (other), native/play_options.py:directive_option (other), native/play_options.py:jet_exchange_option (other)|
|native/play_options.py|MAN_STANDOFF_M|2.0|no|native/play_options.py:directive_option (other), native/play_options.py:goal_side (other), native/rulebook/book22.py:front_job (other)|
|native/play_options.py|MAN_HELP_M|5.0|no|native/play_options.py:directive_option (other), native/play_options.py:pass_nearby (other), native/rulebook/book22.py:classify (other), native/rulebook/book22.py:front_job (other)|
|native/play_options.py|ZONE_MARK_M|10.0|no|native/play_options.py:directive_option (other), native/play_options.py:zone_entry (other), native/play_options.py:zone_job (other)|
|native/play_options.py|ZONE_HELP_M|12.5|no|native/play_options.py:directive_option (other)|
|native/play_options.py|LANE_THREAT_DEPTH_M|14.0|no|native/play_options.py:_lane_directive (other)|
|native/play_options.py|LANE_THREAT_WIDTH_M|8.0|no|native/play_options.py:_lane_directive (other)|
|native/play_options.py|LANE_READ_DEPTH_M|12.0|yes|native/play_options.py:lane_reading_option|
|native/play_options.py|LANE_WIDTH_WEIGHT|0.15|yes|native/play_options.py:lane_reading_option|
|native/play_options.py|LANE_CALLED_BONUS|0.35|yes|native/play_options.py:lane_reading_option|
|native/play_options.py|LANE_CORRIDOR_CAP_M|4.0|yes|native/play_options.py:_corridor_clearance, native/play_options.py:lane_reading_option|
|native/play_options.py|QUICK_WINDOW_MS|1500|yes|native/play_options.py:levels_order (other), native/play_options.py:quick_pass_option|
|native/play_options.py|QUICK_MIN_OPEN_M|2.6|yes|native/play_options.py:quick_pass_option|
|native/play_options.py|QUICK_MAX_DIST_M|22.0|yes|native/play_options.py:quick_pass_option, native/rulebook/plays.py:<lambda> (other)|
|native/play_options.py|QUICK_MIN_CLEAR_M|1.35|yes|native/play_options.py:quick_pass_option|
|native/play_options.py|QUICK_TIMING_BONUS|0.65|yes|native/play_options.py:quick_pass_option|
|native/cognition_v3.py|TACKLE_COMMIT_M|6.0|no|—|
|native/cognition_v3.py|TACKLE_LEAD_S|0.5|no|—|
|native/cognition_v3.py|THREAT_HORIZON_S|0.9|no|—|
|native/cognition_v3.py|DODGE_MIN_S|0.3|no|—|
|native/cognition_v3.py|DODGE_STEP_M|6.0|no|—|
|native/cognition_v3.py|BRACE_LOAD|0.7|no|—|
|native/cognition_v3.py|TRACK_FRESH_MS|1000|yes|native/cognition_v3.py:_taker, native/cognition_v3.py:_throw_options|
|native/cognition_v3.py|CLAIM_BACKOFF_MS_PER_M|25|yes|native/cognition_v3.py:_claim|
|native/cognition_v3.py|CLAIM_WIDEN_MS|600|yes|native/cognition_v3.py:_claim|
|native/cognition_v3.py|TOSS_CLEARANCE_M|3.0|yes|native/cognition_v3.py:_stand, native/cognition_v3.py:_taker|
|native/cognition_v3.py|RELEASE_MS|250|yes|native/cognition_v3.py:_taker|
|native/edge_control.py|FIELD_M|100.0|yes|native/edge_control.py:clamp_aim, native/edge_control.py:lines, native/edge_control.py:margin, native/edge_control.py:mouth_path, native/edge_control.py:update, native/edge_control.py:view_aim|
|native/edge_control.py|MIN_AIM_MARGIN_M|2.0|yes|native/edge_control.py:clamp_aim|
|native/edge_control.py|BRAKE_BUFFER_M|0.3|yes|native/edge_control.py:update|
|native/edge_control.py|AIM_BUFFER_M|0.5|yes|native/edge_control.py:clamp_aim, native/edge_control.py:margin|
|native/edge_control.py|TURN_NEAR_LINE_M|12.0|yes|native/edge_control.py:update|
|native/emergence/harness.py|FULL_PERIOD_S|600|no|—|
|native/emergence/positioning.py|STEP|6.0|yes|native/emergence/positioning.py:choose_position|
|native/rulebook/playbook.py|DURATION_MS|4000|no|native/rulebook/plays.py:update (other)|
|native/rulebook/playbook.py|QUICK_WINDOW_MS|1500|yes|native/play_options.py:levels_order (other), native/play_options.py:quick_pass_option|
|native/rulebook/playbook.py|VERT_STOP_M|21.0|yes|native/play_options.py:directive_option (other), native/rulebook/formation.py:form|
|native/rulebook/formation.py|FIELD_LENGTH|100.0|yes|native/rulebook/formation.py:place|
|native/rulebook/formation.py|SNAP_HOLD_M|5.0|yes|native/rulebook/formation.py:hold_step, native/rulebook/formation.py:snap_events|
|native/rulebook/formation.py|LANE_MIN_HALF_WIDTH_M|2.0|yes|native/rulebook/formation.py:form|
|native/rulebook/formation.py|LANE_EXTRA_M|1.0|yes|native/rulebook/formation.py:form|
|native/rulebook/formation.py|LANE_BEYOND_RECEIVER_M|1.0|yes|native/rulebook/formation.py:form, native/rulebook/formation.py:lane_intruder|
|native/rulebook/formation.py|OFFENSE_BEHIND_M|1.0|yes|native/rulebook/formation.py:form, native/rulebook/formation.py:required_spot|
|native/rulebook/formation.py|DEFENSE_MARGIN_M|0.5|yes|native/rulebook/formation.py:form, native/rulebook/formation.py:required_spot|
|native/rulebook/formation.py|WATCHDOG_REPEATS|3|yes|native/rulebook/formation.py:form|
|native/rulebook/ball_material.py|SUB_S|0.005|yes|native/rulebook/ball_material.py:fly, native/rulebook/ball_material.py:miss|
|native/rulebook/ball_material.py|ROLL_VZ_MPS|2.0|yes|native/rulebook/ball_material.py:fly|
|native/rulebook/ball_material.py|G|9.81|yes|native/rulebook/ball_material.py:fly, native/rulebook/ball_material.py:launch_for, native/rulebook/manual.py:assignment (other)|
|native/rulebook/carrier_moves.py|STRETCH_MS|200|yes|native/rulebook/carrier_moves.py:extension|
|native/rulebook/carrier_moves.py|REACH_FRACTION|0.9|yes|native/rulebook/carrier_moves.py:extension, native/rulebook/carrier_moves.py:strip_multiplier|
|native/rulebook/carrier_moves.py|LEAD_MARGIN_M|1.0|yes|native/rulebook/carrier_moves.py:submit|
|native/rulebook/plays.py|MARGIN_M|1.0|no|native/rulebook/plays.py:assign_quick_routes (other), native/rulebook/plays.py:base_zone_anchors (other)|
|native/rulebook/plays.py|JET_RECEIVER_OFFSET_M|1.0|yes|native/rulebook/formation.py:form|
|native/rulebook/plays.py|JET_LANE_BUFFER_M|0.5|yes|native/rulebook/formation.py:form, native/rulebook/plays.py:on_snap (other)|
|native/rulebook/plays.py|JET_STAGING_TOLERANCE_M|0.2|no|native/rulebook/plays.py:jet_ready (other), native/rulebook/plays.py:update (other)|
|native/rulebook/plays.py|JET_RELEASE_TOLERANCE_M|0.06|no|native/rulebook/plays.py:jet_ready (other)|
|native/rulebook/plays.py|JET_TIMING_WINDOW_M|4.0|no|native/rulebook/plays.py:jet_timing_step (other)|
|native/rulebook/plays.py|JET_TIMING_STEP_MS|10|no|native/rulebook/plays.py:jet_timing_step (other), native/rulebook/plays.py:update (other)|
|native/rulebook/plays.py|JET_TOSS_LIMIT_S|0.35|yes|native/port.py:ball_motor, native/rulebook/plays.py:update_jet (other)|
|native/rulebook/plays.py|JET_TOSS_AIM_S|0.24|no|native/play_options.py:jet_exchange_option (other)|
|native/rulebook/plays.py|JET_CLEARANCE_PAD_S|0.12|no|native/rulebook/plays.py:jet_ready (other)|
|native/rulebook/plays.py|JET_RUN_THROUGH_M|2.5|no|native/rulebook/plays.py:cross_aim (other)|
|native/rulebook/plays.py|LANE_WIDTH_M|4.0|yes|native/rulebook/formation.py:form|
|native/rulebook/plays.py|LANE_LEAD_DEPTH_M|10.0|no|—|
|native/rulebook/adaptive.py|N0|5|no|native/rulebook/adaptive.py:choose (other), native/rulebook/adaptive.py:draw (other)|
|native/rulebook/adaptive.py|MIX_WEIGHT|2|no|native/rulebook/adaptive.py:concentration (other)|
|native/rulebook/fatigue_rotation.py|FIELD_RECOVERY|0.00035|yes|native/rulebook/fatigue_rotation.py:parameters, native/rulebook/fatigue_rotation.py:reserve_after|
|native/rulebook/fatigue_rotation.py|SPRINT_DRAIN|0.0054|yes|native/rulebook/fatigue_rotation.py:parameters, native/rulebook/fatigue_rotation.py:reserve_after|
|native/rulebook/fatigue_rotation.py|BENCH_RECOVERY|0.0016|yes|native/rulebook/fatigue_rotation.py:parameters, native/rulebook/fatigue_rotation.py:reserve_after|
|native/rulebook/fatigue_rotation.py|NEUTRAL_EFFORT|0.5|yes|native/rulebook/fatigue_rotation.py:parameters, native/rulebook/fatigue_rotation.py:reserve_after|
|native/rulebook/fatigue_rotation.py|EFFORT_EXPONENT|0.3|yes|native/rulebook/fatigue_rotation.py:advance, native/rulebook/fatigue_rotation.py:parameters|
|native/rulebook/fatigue_rotation.py|STAMINA_SENSITIVITY|0.3|yes|native/rulebook/fatigue_rotation.py:parameters, native/rulebook/fatigue_rotation.py:reserve_after|
|native/rulebook/fatigue_rotation.py|STAMINA_RATE_RANGE|0.65|yes|native/rulebook/fatigue_rotation.py:parameters, native/rulebook/fatigue_rotation.py:reserve_after|
|native/rulebook/fatigue_rotation.py|PHYSICAL_LOSS|0.4|yes|native/rulebook/fatigue_rotation.py:apply_output, native/rulebook/fatigue_rotation.py:parameters|
|native/rulebook/fatigue_rotation.py|TECHNIQUE_LOSS|0.3|yes|native/rulebook/fatigue_rotation.py:parameters, native/rulebook/fatigue_rotation.py:technique|
|native/rulebook/fatigue_rotation.py|OUTPUT_UPDATE_MS|500|yes|native/rulebook/fatigue_rotation.py:advance, native/rulebook/fatigue_rotation.py:parameters|
|native/rulebook/fatigue_rotation.py|REST_THRESHOLD|0.6|yes|native/rulebook/fatigue_rotation.py:advance, native/rulebook/fatigue_rotation.py:parameters, native/rulebook/planned_rotation.py:needs_rest, native/rulebook/planned_rotation.py:rotate|
|native/rulebook/fatigue_rotation.py|RETURN_THRESHOLD|0.75|yes|native/rulebook/fatigue_rotation.py:choose, native/rulebook/fatigue_rotation.py:parameters, native/rulebook/planned_rotation.py:rotate|
|native/rulebook/fatigue_rotation.py|PLANNED_RATE_SCALE|0.52|yes|native/rulebook/fatigue_rotation.py:parameters|
|native/rulebook/handoff_block.py|HANDOFF_MS|150|yes|native/rulebook/handoff_block.py:handoff_delay_ms|
|native/rulebook/handoff_block.py|CONTACT_EPS_M|1e-06|yes|native/rulebook/handoff_block.py:relationship|
|native/rulebook/handoff_block.py|APPROACH_OVERLAP_M|0.08|yes|native/rulebook/handoff_block.py:update_blocks|
|native/rulebook/handoff_block.py|PUSH_FORCE_N_PER_KG|35.0|yes|native/rulebook/handoff_block.py:push_force_n|
|native/rulebook/handoff_block.py|SUSTAINED_REACH_SLACK_M|0.45|yes|native/rulebook/handoff_block.py:relationship|
|native/rulebook/handoff_block.py|SUSTAINED_HOLD_SLACK_M|0.75|yes|native/rulebook/handoff_block.py:relationship|
|native/rulebook/handoff_block.py|SUSTAINED_MIN_LEVERAGE|0.2|yes|native/rulebook/handoff_block.py:relationship|
|native/rulebook/handoff_block.py|SUSTAINED_FULL_LEVERAGE|0.72|yes|native/rulebook/handoff_block.py:relationship|
|native/rulebook/handoff_block.py|SUSTAINED_MAX_MS|2500|yes|native/rulebook/handoff_block.py:current|
|native/rulebook/handoff_block.py|STALEMATE_LOW_RATIO|0.42|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|STALEMATE_HIGH_RATIO|0.56|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|STALEMATE_DAMP_PER_S|14.0|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|DOUBLE_TEAM_CAP|1.85|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|DRIVE_BACK_EVENT_M|0.5|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|MIRROR_WINDOW_S|0.24|yes|native/rulebook/handoff_block.py:defender_shed_speed_mps, native/rulebook/handoff_block.py:mirror_speed_mps|
|native/rulebook/handoff_block.py|SHED_CLEARANCE_FRAC|0.55|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|SHED_BURST_MPS|3.0|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|BALANCE_SHOVE_ACCEL|8.5|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|BALANCE_SHOVE_RATE|0.55|yes|native/rulebook/handoff_block.py:_drive_sustained|
|native/rulebook/handoff_block.py|OFFBALL_PUSH_RANGE_M|2.0|yes|native/rulebook/handoff_block.py:resolve_contact_layer|
|native/rulebook/handoff_block.py|OFFBALL_COOLDOWN_MS|850|yes|native/rulebook/handoff_block.py:resolve_contact_layer|
|native/rulebook/handoff_block.py|OFFBALL_PUSH_IMPULSE_S|0.09|yes|native/rulebook/handoff_block.py:resolve_contact_layer|
|native/rulebook/handoff_block.py|OFFBALL_STAB_IMPULSE_S|0.05|yes|native/rulebook/handoff_block.py:resolve_contact_layer|
|native/rulebook/handoff_block.py|HIT_STICK_RANGE_M|2.0|yes|native/rulebook/handoff_block.py:resolve_contact_layer|
|native/rulebook/handoff_block.py|HIT_STICK_LOAD_SCALE|0.11|yes|native/rulebook/handoff_block.py:resolve_contact_layer|
|native/evidence/rb36/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb311/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb35/tools/soak_driver2.py|CAP_STEPS|200000|no|—|
|native/evidence/rb312/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb310/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb38/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb320/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb39/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb313/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb34/tools/soak_driver2.py|CAP_STEPS|200000|no|—|
|native/evidence/rb321/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb33/tools/soak_driver2.py|CAP_STEPS|200000|no|—|
|native/evidence/rb319/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb314/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|native/evidence/rb315/tools/soak_driver3.py|CAP_STEPS|200000|no|—|
|b1/runtime.py|MAX_MOVING_RELEASE_CORRECTION_DEG|60.0|no|—|
|native config FINAL5|version|native-rb/3|config|core_src/engine.py:acquire, core_src/engine.py:arrow_impact, core_src/engine.py:batch_events, core_src/engine.py:c1_commit, core_src/engine.py:dispatch, core_src/engine.py:frame_contact, core_src/engine.py:release, core_src/match.py:advance_ball, core_src/match.py:c3_ground, core_src/match.py:c3_holds_kick, core_src/match.py:c4c_due, core_src/match.py:catch_contacts, core_src/match.py:player_contacts, core_src/match.py:process_events, native/config.py:is_attr, native/config.py:is_v3, native/port.py:__init__, native/port.py:_submit_intent, native/port.py:contact, native/port.py:keeper_motor, native/port.py:own_contact, native/port.py:step, native/port.py:uniform, native/reaction_clock.py:emit, native/reaction_clock.py:hands_delay, native/rulebook/archery.py:install, native/rulebook/atlas.py:start (other), native/rulebook/ball_ground.py:enabled, native/rulebook/ball_material.py:enabled, native/rulebook/carrier_moves.py:current, native/rulebook/carrier_moves.py:submit, native/rulebook/config.py:__post_init__, native/rulebook/discipline.py:install, native/rulebook/formation.py:install, native/rulebook/handoff_block.py:execute_handoff, native/rulebook/handoff_block.py:submit, native/rulebook/port.py:__init__, native/rulebook/port.py:step, native/rulebook/port.py:view, native/rulebook/report_fields.py:foul, native/rulebook/report_fields.py:impact, native/rulebook/scoring.py:install, native/rulebook/substitutions.py:fill, native/rulebook/substitutions.py:substitute, native/rulebook/zone_residence.py:install, native/rules.py:install, native/substrate.py:build_core|
|native config FINAL5|profile|native-rb|config|native/rulebook/config.py:__post_init__, native/substrate.py:build_core|
|native config FINAL5|periods|4|config|native/port.py:__init__, native/rulebook/config.py:__post_init__, native/rulebook/fatigue_rotation.py:__init__, native/rulebook/period_start.py:period_start, native/rulebook/port.py:view, native/rulebook/stats_ledger.py:__init__, native/rules.py:add_score|
|native config FINAL5|period_seconds|600|config|core_src/match.py:__init__, native/port.py:__init__, native/port.py:verify_effective, native/rulebook/config.py:__post_init__, native/rulebook/fatigue_rotation.py:__init__, native/rulebook/planned_rotation.py:__init__, native/rulebook/port.py:view, native/rulebook/stats_ledger.py:__init__|
|native config FINAL5|overtime_seconds|300|config|core_src/match.py:__init__, native/port.py:__init__, native/port.py:verify_effective, native/rulebook/config.py:__post_init__|
|native config FINAL5|play_clock_ms|30000|config|native/rulebook/discipline.py:foul, native/rulebook/period_start.py:period_start, native/rules.py:award, native/rules.py:init, native/rules.py:sync|
|native config FINAL5|goal_radius|3.0|config|b1/emergence_intents.py:_goal_crossing, native/cognition.py:decide_v2, native/cognition_rb3.py:choose_carrier_move, native/cognition_rb3.py:keep_in, native/cognition_rb3.py:pass_exit_s, native/cognition_rb3.py:shot_plan, native/edge_control.py:clamp_aim, native/edge_control.py:mouth_path, native/edge_control.py:propulsion_step, native/edge_control.py:target, native/edge_control.py:update, native/edge_control.py:view_aim, native/geometry.py:goal_section, native/paired_policy.py:stretch_available, native/port.py:step, native/port.py:verify_effective, native/prism_core.py:carrier, native/prism_core.py:finish, native/rulebook/carrier_moves.py:submit, native/rulebook/review.py:goal, native/rulebook/scoring.py:goal, native/substrate.py:build_core, native/throw_search.py:shots (other), native/turnovers.py:boundary_risk|
|native config FINAL5|goal_depth|3.0|config|—|
|native config FINAL5|zone_radius|20.0|config|native/cognition.py:decide_v2, native/cognition.py:in_own_zone, native/cognition.py:position_from_belief, native/cognition_rb3.py:_arc_point, native/cognition_rb3.py:_attacker_zone, native/cognition_rb3.py:_defender_zone, native/cognition_rb3.py:_leave_distance, native/cognition_rb3.py:carrier_to_goal, native/cognition_rb3.py:defender_baseline, native/emergence/positioning.py:choose_position, native/port.py:__init__, native/port.py:view, native/rulebook/discipline.py:award, native/rulebook/period_start.py:period_start, native/rulebook/review.py:boundary, native/rulebook/scoring.py:carry_attempt, native/rules.py:award, native/rules.py:init|
|native config FINAL5|platform_height|5.0|config|native/port.py:platform_motor, native/port.py:verify_effective, native/rulebook/archery.py:shoot|
|native config FINAL5|platform_setback|5.0|config|native/port.py:platform_motor, native/port.py:verify_effective|
|native config FINAL5|marking_distance|5.0|config|core_src/engine.py:__init__, native/port.py:__init__|
|native config FINAL5|arrows|15|config|core_src/engine.py:arrow_impact, core_src/match.py:c3_restore, core_src/match.py:c3_save, native/blitz_archery.py:choose, native/blitz_archery.py:remaining, native/port.py:__init__, native/rulebook/archery.py:arrows, native/rulebook/archery.py:end_period, native/rulebook/archery.py:freeze, native/rulebook/archery.py:install, native/rulebook/archery.py:shoot, native/rulebook/archery.py:sync, native/rulebook/atlas.py:__init__ (other), native/rulebook/atlas.py:advance (other), native/rulebook/authorities.py:<lambda>, native/rulebook/authorities.py:arrow, native/rulebook/authorities.py:quota_limits, native/rulebook/authorities.py:remaining, native/rulebook/authorities.py:turnover, native/rulebook/period_start.py:period_start, native/rulebook/rb31_soak.py:measure, native/rulebook/report_fields.py:impact, native/rulebook/stats_ledger.py:events, native/rules.py:award, native/rules.py:sync|
|native config FINAL5|freezes|5|config|native/rulebook/archery.py:freeze, native/rulebook/archery.py:sync, native/rulebook/atlas.py:advance (other), native/rulebook/authorities.py:<lambda>, native/rulebook/authorities.py:remaining, native/rulebook/period_start.py:period_start, native/rulebook/review.py:snapshot, native/rulebook/stats_ledger.py:events, native/rules.py:award, native/rules.py:freeze, native/rules.py:init, native/rules.py:sync|
|native config FINAL5|freeze_ms|5000|config|—|
|native config FINAL5|immunity_ms|10000|config|—|
|native config FINAL5|direct_ms|500|config|native/rulebook/period_start.py:period_start, native/rules.py:init, native/rules.py:next_deadline|
|native config FINAL5|dead_stall_limit_ms|120000|config|native/run.py:advance|
|native config FINAL5|dt_ms|100|config|core_src/match.py:__init__, native/port.py:__init__, native/port.py:step, native/rulebook/config.py:__post_init__, native/rulebook/port.py:view, native/rules.py:next_deadline|
|native config FINAL5|sense_ms|100|config|native/rulebook/config.py:__post_init__, native/rulebook/port.py:capture_core_metadata, native/rulebook/port.py:view, native/run.py:advance|
|native config FINAL5|decision_ms|300|config|native/port.py:contact, native/port.py:decision_interval_ms, native/port.py:view, native/rulebook/carrier_moves.py:current, native/rulebook/config.py:__post_init__, native/rulebook/handoff_block.py:current, native/run.py:advance|
|native config FINAL5|latency_ms|200|config|native/port.py:capture, native/port.py:late_catch_gain, native/port.py:view, native/rulebook/port.py:__init__, native/rulebook/port.py:view, native/rulebook/read_ball.py:__init__, native/rulebook/read_ball.py:advance, native/rulebook/run_by.py:exchange_sample, native/rulebook/run_calls.py:__init__, native/rulebook/run_calls.py:send|
|native config FINAL5|ratings|0.7|config|native/blitz_archery.py:choose, native/port.py:active_record, native/port.py:uniform, native/prism_core.py:__init__, native/prism_core.py:_decide, native/prism_core.py:choose, native/prism_core.py:evade, native/prism_core.py:passing, native/prism_registry.py:roster_ratings, native/rulebook/port.py:view|
|native config FINAL5|catch_model|CATCH_V2-energy-placeholder|config|native/port.py:verify_effective|
|native config FINAL5|hand_fight|intent-gated-placeholder|config|—|
|native config FINAL5|throw_model|THROW_SPLIT-primitive|config|—|
|native config FINAL5|m2|null|config|native/port.py:verify_effective, native/rulebook/config.py:__post_init__|
|native config FINAL5|field_roster_limit|12|config|native/rulebook/report_fields.py:foul, native/rulebook/substitutions.py:invariants, native/rulebook/substitutions.py:substitute|
|native config FINAL5|scoring|banded|config|core_src/engine.py:acquire, core_src/engine.py:batch_events, core_src/engine.py:c4c2_touch, core_src/engine.py:release, core_src/engine.py:strip, core_src/engine.py:touch, native/rulebook/config.py:__post_init__, native/rulebook/handoff_block.py:execute_handoff, native/rulebook/review.py:boundary, native/rulebook/scoring.py:goal|
|native config FINAL5|carry_points|7|config|native/rulebook/authorities.py:points, native/rulebook/config.py:__post_init__, native/rulebook/port.py:view|
|native config FINAL5|full_award_points|3|config|native/rulebook/authorities.py:points|
|native config FINAL5|own_goal_points|2|config|native/rulebook/authorities.py:points|
|native config FINAL5|arrow_speed|250.0|config|core_src/match.py:__init__, native/port.py:__init__, native/rulebook/archery.py:shoot, native/rulebook/port.py:archer_motor|
|native config FINAL5|sudden_break_ms|60000|config|native/rulebook/authorities.py:enter_period|
|native config FINAL5|timeout_ms|45000|config|native/rulebook/authorities.py:timeout, native/rulebook/engine.py:timeout|
|native config FINAL5|review_tolerance_m|0.05|config|—|
|native config FINAL5|mapping_version|attr-map/2|config|native/rulebook/config.py:__post_init__|
|native config FINAL5|thaw_contact_buffer_ms|1000|config|native/rulebook/config.py:__post_init__, native/rulebook/discipline.py:thaw_buffer|
|native config FINAL5|zone_residence_ms|5000|config|native/rulebook/config.py:__post_init__, native/rulebook/zone_residence.py:residence|
|native config FINAL5|zone_marked_distance_m|5.0|config|native/rulebook/config.py:__post_init__, native/rulebook/zone_residence.py:residence, native/rulebook/zone_residence.py:seed_after_hold|
|native config FINAL5|defender_mark_distance_m|5.0|config|native/rulebook/config.py:__post_init__, native/rulebook/port.py:view, native/rulebook/zone_residence.py:account|
|native config FINAL5|defender_ball_leash_m|25.0|config|native/rulebook/config.py:__post_init__, native/rulebook/port.py:view, native/rulebook/zone_residence.py:account|
|native config FINAL5|carry_release_radius_m|3.0|config|native/rulebook/config.py:__post_init__, native/rulebook/config.py:record, native/rulebook/port.py:view, native/rulebook/scoring.py:install|
|native config FINAL5|rb319_parts|A1A2A3A4|config|native/rulebook/config.py:record, native/rulebook/port.py:view|
|native config FINAL5|rb321_ball_drag_k|0.0005|config|native/port.py:ball_motor, native/rulebook/ball_material.py:params, native/rulebook/config.py:record, native/rulebook/formation.py:restart_release, native/rulebook/port.py:view|
|native config FINAL5|rb321_ball_bounce_h|0.44|config|native/port.py:ball_motor, native/rulebook/ball_material.py:params, native/rulebook/config.py:record, native/rulebook/formation.py:restart_release, native/rulebook/port.py:view|
|native config FINAL5|rb321_ball_restitution|0.6|config|native/port.py:ball_motor, native/rulebook/ball_material.py:params, native/rulebook/config.py:record, native/rulebook/formation.py:restart_release, native/rulebook/port.py:view|
|native config FINAL5|rb321_ball_roll_decel|3.0|config|native/port.py:ball_motor, native/rulebook/ball_material.py:params, native/rulebook/config.py:record, native/rulebook/formation.py:restart_release, native/rulebook/port.py:view|
|native config FINAL5|rb322_technical_source|explicit|config|native/rulebook/config.py:__post_init__, native/rulebook/config.py:record|
|native config FINAL5|rb322_physical_source|roster|config|native/rulebook/config.py:__post_init__, native/rulebook/config.py:record|
|native config FINAL5|individuation|individuation/2|config|native/port.py:__init__, native/port.py:_submit_intent, native/port.py:ball_motor, native/port.py:capture, native/port.py:contact, native/port.py:decision_interval_ms, native/port.py:keeper_motor, native/port.py:prism_decision_interval_ms, native/port.py:uniform, native/port.py:view, native/rulebook/config.py:__post_init__, native/rulebook/config.py:record, native/rulebook/port.py:archer_motor, native/rulebook/port.py:capture, native/rulebook/port.py:view, native/run.py:advance, native/run.py:result, native/substrate.py:build_core|
|native config FINAL5|rotation_rhythm|PLANNED|config|native/rulebook/config.py:__post_init__, native/rulebook/config.py:record, native/rulebook/fatigue_rotation.py:__init__, native/rulebook/port.py:__init__, native/run.py:result|
|native config FINAL5|planned_rate_scale|0.58|config|native/rulebook/config.py:__post_init__, native/rulebook/config.py:record, native/rulebook/fatigue_rotation.py:__init__|
|native config FINAL5|tackles_per_possession|3|config|core_src/engine.py:__init__, native/rulebook/config.py:__post_init__, native/rulebook/config.py:record, native/rulebook/discipline.py:foul, native/rulebook/port.py:assert_invariants, native/rules.py:install|
|native config FINAL5|archer_budget|period|config|native/rulebook/archery.py:install, native/rulebook/authorities.py:budget, native/rulebook/config.py:__post_init__, native/rulebook/config.py:record, native/rulebook/port.py:view|
|native config FINAL5|traction_scale|1.0|config|native/port.py:__init__, native/port.py:uniform, native/roster.py:braking, native/roster.py:mapped_values, native/roster.py:turning, native/rulebook/config.py:__post_init__, native/rulebook/config.py:record|

The module-constant cross-check below counts reachable lexical references including attribute names across both configurations. A same-named identifier in a different module can be coincidental. The lead flag is for F1 only.

|Lead|Reached mention|Count|
|---|---|---|
|no|False|31|
|no|True|18|
|yes|True|175|
