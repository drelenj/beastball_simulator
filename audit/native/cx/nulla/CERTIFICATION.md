# OWNER BRIEFING

1. The table records the scripted action checks.
2. Each row can be reproduced from the frozen trials.
3. A pass covers the measured fixture and observable only.
4. Any failure leaves that action open. NOT POSSIBLE indicates a missing comparison, including an unspecified anchor.
5. Review the [checkpoint](../CX6N_CHECKPOINT.md) before advancing a rung.

## Certification evidence

The five columns test the motor outcome, a best-case reference, technique noise, ordered rating sweeps and the specified anchor. [Raw trials](raw) and [ordering by axis](ordering.csv) give the denominators and intermediate values.

| Group | Action | 1 Outcome | 2 Optimum | 3 Error | 4 Monotone | 5 Anchor | Evidence and failing stage |
|---|---|---|---|---|---|---|---|
| ball | p50 bank | FAIL | FAIL | PASS | PASS | FAIL | 1096/1354 secured. 1143 centred windows. See first touches in catch.csv |
| tackling | straight | PASS | NOT POSSIBLE | PASS | PASS | PASS | p50 24 attempts, 24/24 tackles |
| tackling | curve | PASS | NOT POSSIBLE | PASS | FAIL | FAIL | p50 24 attempts, 16/24 tackles |
| tackling | cut | PASS | NOT POSSIBLE | PASS | FAIL | FAIL | p50 24 attempts, 12/24 tackles |
| locomotion | sprint | PASS | PASS | NOT POSSIBLE | PASS | PASS | 105/105 commands |
| locomotion | accelerate | PASS | PASS | NOT POSSIBLE | PASS | PASS | 105/105 commands |
| locomotion | brake | PASS | PASS | NOT POSSIBLE | PASS | PASS | 105/105 commands |
| locomotion | cut | PASS | PASS | NOT POSSIBLE | PASS | PASS | 105/105 commands |
| locomotion | turn | PASS | PASS | NOT POSSIBLE | PASS | PASS | 105/105 commands |
| locomotion | backpedal | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 105/105 commands |
| locomotion | shuffle | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 105/105 commands |
| locomotion | open_hip | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 105/105 commands |
| locomotion | torso | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 105/105 commands |
| locomotion | gaze | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 105/105 commands |
| keeper | step | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 105/105 commands |
| keeper | set | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 105/105 commands |
| airborne | standing_jump | PASS | PASS | NOT POSSIBLE | PASS | PASS | 63/63 commands |
| airborne | running_jump | PASS | PASS | NOT POSSIBLE | PASS | PASS | 63/63 commands |
| airborne | lunge | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 63/63 commands |
| airborne | dive | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 63/63 commands |
| airborne | landing | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 63/63 commands |
| airborne | get_up | PASS | PASS | NOT POSSIBLE | PASS | PASS | 63/63 commands |
| keeper | keeper_jump | PASS | PASS | NOT POSSIBLE | PASS | PASS | 63/63 commands |
| keeper | keeper_dive | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 63/63 commands |
| ball | two_set | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1018/1024 at contact |
| ball | one_set | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 925/1024 at contact |
| ball | two_unset | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 925/1024 at contact |
| ball | one_unset | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 29/1024 at contact |
| ball | moving | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1018/1024 at contact |
| ball | trap | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 663/1024 at contact |
| ball | swat | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1024/1024 at contact |
| ball | tip | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1024/1024 at contact |
| ball | pickup | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1024/1024 at contact from prone |
| keeper | keeper_catch | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1018/1024 at contact |
| keeper | reach | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1018/1024 at contact |
| keeper | parry | PASS | PASS | PASS | PASS | NOT POSSIBLE | p50 1024/1024 at contact |
| carrying | load_exposed | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| carrying | load_tucked | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| carrying | load_braced | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| carrying | security | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| carrying | planned | PASS | NOT POSSIBLE | PASS | PASS | PASS | 2048/2048 reachable and 2048 compatible |
| carrying | signalled | PASS | NOT POSSIBLE | PASS | PASS | PASS | 2048/2048 reachable and 2048 compatible |
| carrying | opportunity | FAIL | NOT POSSIBLE | PASS | PASS | FAIL | 2048/2048 reachable and 1071 compatible. Separating velocity rejected |
| throwing | over_standing | PASS | PASS | FAIL | PASS | FAIL | Speed clipped at physical ceiling. Target hits 363 / 839 of 1024 |
| throwing | over_planted | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | over_running | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | side_standing | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | side_planted | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | side_running | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | touch_standing | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | touch_planted | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | touch_running | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | pitch_standing | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | pitch_planted | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | pitch_running | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | spin | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| throwing | bounce_pass | PASS | NOT POSSIBLE | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling. Second flight measured, no destination oracle |
| throwing | bounce_shot | PASS | NOT POSSIBLE | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling. Second flight measured, no destination oracle |
| throwing | lob | PASS | NOT POSSIBLE | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| keeper | distribute | PASS | PASS | FAIL | PASS | NOT POSSIBLE | Speed clipped at physical ceiling |
| tackling | upper | PASS | PASS | PASS | PASS | NOT POSSIBLE | 84/84 commands |
| tackling | lower | PASS | PASS | PASS | PASS | NOT POSSIBLE | 84/84 commands |
| tackling | hip | FAIL | FAIL | PASS | PASS | NOT POSSIBLE | 56/84 commands at requested site, upright reach |
| tackling | arm | PASS | PASS | PASS | PASS | NOT POSSIBLE | 84/84 commands at requested site, upright reach |
| tackling | wrist | PASS | PASS | PASS | PASS | NOT POSSIBLE | 84/84 commands at requested site, upright reach |
| tackling | thigh | FAIL | FAIL | PASS | PASS | NOT POSSIBLE | 0/84 commands at requested site, upright reach |
| tackling | ankle | FAIL | FAIL | PASS | PASS | NOT POSSIBLE | 0/84 commands at requested site, upright reach |
| tackling | jersey | PASS | PASS | PASS | PASS | NOT POSSIBLE | 84/84 commands |
| tackling | hit | PASS | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 84/84 commands |
| tackling | drag | PASS | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 84/84 commands |
| tackling | contain | PASS | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 84/84 commands |
| tackling | drive | PASS | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 84/84 commands |
| tackling | retention | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 84/84 commands matched tear verdict |
| strips | punch | PASS | PASS | PASS | PASS | NOT POSSIBLE | 84/84 commands obeyed security threshold, p50 loose 1/1 |
| strips | rip_strip | PASS | PASS | PASS | PASS | NOT POSSIBLE | 84/84 commands obeyed security threshold, p50 loose 1/1 |
| evasion | escape | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 84/84 commands matched overload verdict |
| evasion | descent | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 84/84 commands |
| blocking | engage | PASS | PASS | PASS | PASS | NOT POSSIBLE | 672/672 commands |
| blocking | sustain | PASS | NOT POSSIBLE | PASS | PASS | FAIL | 21/128 retained past 1580 ms |
| blocking | steer | PASS | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 672/672 commands |
| blocking | rip | FAIL | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 439/672 commands cleared against a resisting set |
| blocking | swim | FAIL | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 439/672 commands cleared against a resisting set |
| blocking | refit | PASS | NOT POSSIBLE | PASS | PASS | NOT POSSIBLE | 672/672 commands |
| evasion | juke | PASS | PASS | NOT POSSIBLE | FAIL | FAIL | Escapes of 36 by technique 10 8 10 10 11 12 9 |
| evasion | spin | PASS | PASS | NOT POSSIBLE | PASS | FAIL | Escapes of 36 by technique 0 0 0 0 0 0 0 |
| evasion | hurdle | PASS | PASS | NOT POSSIBLE | PASS | PASS | Escapes of 36 by technique 0 0 1 1 1 1 1 |
| evasion | stiff_arm | PASS | PASS | PASS | PASS | FAIL | Escapes of 36 by technique 0 0 0 0 0 0 0 |
| evasion | truck | PASS | PASS | NOT POSSIBLE | PASS | FAIL | Escapes of 36 by technique 0 0 0 0 0 0 0 |
| physics | collision | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 84/84 commands |
| physics | fall | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 84/84 commands |
| physics | avoidance | FAIL | NOT POSSIBLE | NOT POSSIBLE | PASS | NOT POSSIBLE | 53/84 commands cleared stationary obstacle |
| archer | draw | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| archer | hold | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| archer | aim | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| archer | abort | PASS | PASS | NOT POSSIBLE | PASS | NOT POSSIBLE | 42/42 commands |
| archer | release | PASS | NOT POSSIBLE | PASS | PASS | PASS | 138/1536 in band, p50 |
