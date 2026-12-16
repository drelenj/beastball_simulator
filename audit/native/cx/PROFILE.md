# Python replay and profiles

Garvian Guardians vs Ala Apex on the explicit K10 workbook. Each seed 1 passed all four preflight comparisons. Each of the four instrumented games matched a separate snapshot run including step count. Raw hosted run 49924716472.

|Build|Seed|A|B|Steps|Trace|State|Config|
|---|---|---|---|---|---|---|---|
|FINAL5_K10|1|68|141|31121|52ff11dcb30ae42eef859397cb3e7958b19eb9d909eaa9e5728296154d6b98b2|4d47381c1ed98553460f87b62c6a62853053a96217729af9ede900e76866a473|19c069e3024005f14adcc85e66f46834c011128c5022440e11131ee3fcf753ea|
|FINAL5_K10|2|85|92|30841|9ec73b6ea9a497d77ddb5677f2b3757e24d69b7f98431cbf1b3feb2348c8cd50|d4feb05e86b70314fb89fabc240689925e2aac64323b6206baa33a1991eb35e0|19c069e3024005f14adcc85e66f46834c011128c5022440e11131ee3fcf753ea|
|FINAL4_K10_ATLAS_EB7|1|124|154|34329|b38e656c814843e69941dfe0c5a14e1a584b39454f261007623fe93e8699f113|763f829988a81aa07ff418f6dcc9184216fcc7fd2816d392cf29564e43da32a7|4c7f8881138e762481cb99fb025cc5495e6dd98548f28f0519b05184971e7cb4|
|FINAL4_K10_ATLAS_EB7|2|120|203|36164|f30ef29a24bd1cd5b9b47f8422999fc917adf0709639b2991fb932f30448c800|6ba9da8325bda80c2f8dbaa7084869c60a5ed3bd9d3b3448c66c0383226cf09e|4c7f8881138e762481cb99fb025cc5495e6dd98548f28f0519b05184971e7cb4|
|FINAL4_K10_PC7|1|83|106|31516|3e25b44f94b39a7923040605134e3069730b74e58ccf4daab86d89ed835c33ef|1a4a0b2a37a2933f8d3e5402f89b8337ec8dacbe924c422d0bfb7aac358a1486|830167c4e3ad434526178f456688ad865c6e5df58064419ec3fcca41341f598e|

## Throughput

Use the same soak Build, statistics enabled, recording off. Plain times exclude workbook and construction. Short runs use PC7 seed 1, separate drivers and equal terminal state digests after 500 advances. Decisions count emitted intents. Call counts include builtins.

|Environment|Python|Steps|Decisions|Plain s|Steps/s|Decisions/s|Profile s|Calls|
|---|---|---|---|---|---|---|---|---|
|Local PC7|3.13.5|500|4227|4.4161|113.22|957.18|9.746|18192793|
|Hosted PC7|3.13.18|500|4227|6.7374|74.21|627.39|13.613|18374824|
|Hosted FINAL5 full|3.13.18|31121|254227|245.7829|126.62|1034.36|—|—|

Full profiles cover soak play including setup and output. Cumulative seconds overlap. Grouped shares below use exclusive engine time, with Python library, builtins and generated helpers separate.

|Full|Profile s|Calls|
|---|---|---|
|F1|789.79|1103507759|
|F2|808.15|1118924713|
|E1|682.18|1552104504|
|E2|1081.56|1615032713|
|P1|857.79|1159027413|

## Driver time shares

Inclusive time in non-overlapping top-level calls from MatchDriver.advance. Physics includes the installed port step. Orchestration is the residual including scheduler and ledger overhead. This table includes descendants in the parent category. The self-time tables below keep library work separate.

|Profile|Sensing %|Cognition %|Physics %|Observation %|Orchestration %|
|---|---|---|---|---|---|
|Local PC7|31.31|28.41|23.4|12.06|4.83|
|Hosted PC7|32.16|29.19|22.54|11.79|4.32|
|Hosted FINAL5|30.71|29.14|24.33|11.55|4.27|

## Local 500

|Subsystem|Self s|%|
|---|---|---|
|Library and generated|3.90615|40.08|
|Cognition|1.49754|15.37|
|Perception and memory|1.45873|14.97|
|Orchestration and records|0.78766|8.08|
|Locomotion and body|0.7507|7.7|
|Observation construction|0.43395|4.45|
|Contact and blocking|0.36882|3.78|
|Rules and referee|0.30806|3.16|
|Fatigue and rotation|0.09937|1.02|
|Ball flight and material|0.08091|0.83|
|Catch and transfer|0.0269|0.28|
|Coaching and ATLAS|0.01697|0.17|
|Restarts|0.01042|0.11|

|Top 40 cumulative|Calls|Cum s|Self s|
|---|---|---|---|
|`audit/native/cx/reference.py:40 <lambda>`|1|9.74617|0.0|
|`native/run.py:312 play`|1|9.74617|0.00649|
|`native/run.py:54 advance`|500|9.73942|0.10311|
|`native/rulebook/port.py:213 capture`|462|3.05139|0.00547|
|`native/cognition.py:665 decide`|4227|2.76863|0.02184|
|`native/prism_core.py:701 decide`|4227|2.73764|0.0259|
|`native/port.py:296 capture`|462|2.63191|0.99347|
|`native/run.py:43 observed_step`|500|2.31301|0.00309|
|`native/rulebook/port.py:148 step`|500|2.28016|0.02046|
|`native/port.py:863 step`|500|2.11861|0.04897|
|`core_src/match.py:1149 c3_step`|426|1.76807|0.01247|
|`native/prism_core.py:737 _decide`|4227|1.6724|0.08784|
|`core_src/match.py:727 move_players`|518|1.31326|0.00246|
|`core_src/match.py:1261 c3_move`|518|1.31079|0.204|
|`native/rulebook/port.py:260 view`|4279|1.17581|0.23422|
|`native/turnovers.py:31 planning_belief`|4227|1.03044|0.04362|
|`/usr/lib/python3.13/dataclasses.py:1580 replace`|43270|0.948|0.04877|
|`/usr/lib/python3.13/dataclasses.py:1599 _replace`|43270|0.87637|0.45881|
|`core_src/match.py:1393 c3_run`|278|0.72528|0.04408|
|`native/turnovers.py:34 <genexpr>`|78984|0.68008|0.0843|
|`native/cognition.py:293 _base_decide`|3329|0.59387|0.09261|
|`native/turnovers.py:18 projected`|89021|0.52037|0.20452|
|`/usr/lib/python3.13/random.py:555 gauss`|478308|0.49699|0.31157|
|`native/rulebook/handoff_block.py:619 drive_with_blocks`|29685|0.49473|0.03624|
|`native/port.py:377 view`|4279|0.43995|0.14145|
|`native/rulebook/port.py:236 capture_core_metadata`|462|0.41402|0.25058|
|`core_src/match.py:1191 c3_desired`|29685|0.34728|0.17166|
|`native/cognition.py:194 position_from_belief`|3095|0.30534|0.02663|
|`builtin:0 <built-in method builtins.getattr>`|2465711|0.27929|0.2791|
|`native/port.py:475 submit`|4227|0.26716|0.01088|
|`core_src/match.py:1485 c3_holds_kick`|3009|0.25834|0.07617|
|`native/emergence/positioning.py:38 choose_position`|3095|0.25777|0.08349|
|`builtin:0 <built-in method builtins.round>`|738832|0.25336|0.25336|
|`native/prism_core.py:106 displayed`|4717|0.24259|0.00366|
|`<string>:2 __init__`|13452|0.22065|0.22065|
|`native/prism_core.py:561 defender`|801|0.21908|0.0202|
|`native/rulebook/port.py:416 _submit_intent`|4227|0.21517|0.01866|
|`builtin:0 <built-in method math.hypot>`|1635686|0.2026|0.2026|
|`native/perception.py:8 visibility`|462|0.20254|0.16256|
|`<string>:2 __init__`|159986|0.18549|0.18549|

## Hosted 500

|Subsystem|Self s|%|
|---|---|---|
|Library and generated|5.61895|41.28|
|Cognition|2.13562|15.69|
|Perception and memory|2.03107|14.92|
|Locomotion and body|1.08603|7.98|
|Orchestration and records|0.99539|7.31|
|Observation construction|0.55945|4.11|
|Contact and blocking|0.47131|3.46|
|Rules and referee|0.39967|2.94|
|Fatigue and rotation|0.12478|0.92|
|Ball flight and material|0.11109|0.82|
|Catch and transfer|0.04189|0.31|
|Coaching and ATLAS|0.025|0.18|
|Restarts|0.01246|0.09|

|Top 40 cumulative|Calls|Cum s|Self s|
|---|---|---|---|
|`audit/native/cx/reference.py:40 <lambda>`|1|13.61267|0.0|
|`native/run.py:312 play`|1|13.61267|0.00726|
|`native/run.py:54 advance`|500|13.60512|0.1364|
|`native/rulebook/port.py:213 capture`|462|4.37763|0.00505|
|`native/cognition.py:665 decide`|4227|3.97422|0.0282|
|`native/prism_core.py:701 decide`|4227|3.93405|0.034|
|`native/port.py:296 capture`|462|3.7511|1.40886|
|`native/run.py:43 observed_step`|500|3.10354|0.00202|
|`native/rulebook/port.py:148 step`|500|3.06813|0.02325|
|`native/port.py:863 step`|500|2.85717|0.05015|
|`core_src/match.py:1149 c3_step`|426|2.39911|0.01264|
|`native/prism_core.py:737 _decide`|4227|2.30594|0.10263|
|`core_src/match.py:727 move_players`|518|1.8567|0.00307|
|`core_src/match.py:1261 c3_move`|518|1.85363|0.28425|
|`native/rulebook/port.py:260 view`|4279|1.60464|0.31412|
|`native/turnovers.py:31 planning_belief`|4227|1.58042|0.05645|
|`/opt/hostedtoolcache/Python/3.13.18/x64/lib/python3.13/dataclasses.py:1629 replace`|43270|1.41229|0.06482|
|`/opt/hostedtoolcache/Python/3.13.18/x64/lib/python3.13/dataclasses.py:1648 _replace`|43270|1.31722|0.61634|
|`native/turnovers.py:34 <genexpr>`|78984|1.06789|0.11591|
|`core_src/match.py:1393 c3_run`|278|1.02393|0.06495|
|`native/turnovers.py:18 projected`|89021|0.81489|0.30119|
|`native/cognition.py:293 _base_decide`|3329|0.79483|0.114|
|`native/rulebook/handoff_block.py:619 drive_with_blocks`|29685|0.74785|0.05203|
|`/opt/hostedtoolcache/Python/3.13.18/x64/lib/python3.13/random.py:555 gauss`|478308|0.63341|0.43111|
|`native/rulebook/port.py:236 capture_core_metadata`|462|0.62149|0.37668|
|`native/port.py:377 view`|4279|0.57156|0.1768|
|`core_src/match.py:1191 c3_desired`|29685|0.5337|0.27728|
|`builtin:0 <built-in method builtins.round>`|738832|0.4524|0.4524|
|`builtin:0 <built-in method builtins.getattr>`|2465711|0.44034|0.44012|
|`native/cognition.py:194 position_from_belief`|3095|0.40206|0.03816|
|`<string>:2 __init__`|13452|0.36777|0.36777|
|`native/prism_core.py:106 displayed`|4717|0.36095|0.00406|
|`native/emergence/positioning.py:38 choose_position`|3095|0.33547|0.11542|
|`native/port.py:475 submit`|4227|0.32881|0.01499|
|`core_src/match.py:1485 c3_holds_kick`|3009|0.3276|0.11596|
|`native/cognition.py:16 registry_rating`|158665|0.32081|0.18206|
|`<string>:2 __init__`|159986|0.31725|0.31725|
|`native/prism_core.py:561 defender`|801|0.30465|0.02398|
|`native/rulebook/port.py:416 _submit_intent`|4227|0.25923|0.02268|
|`builtin:0 <built-in method math.hypot>`|1635686|0.2473|0.2473|

## Hosted FINAL5 full

|Subsystem|Self s|%|
|---|---|---|
|Library and generated|333.63978|42.24|
|Cognition|118.40094|14.99|
|Perception and memory|110.49113|13.99|
|Locomotion and body|66.97001|8.48|
|Orchestration and records|57.85522|7.33|
|Observation construction|31.74449|4.02|
|Rules and referee|26.17929|3.31|
|Contact and blocking|24.84156|3.15|
|Ball flight and material|8.16426|1.03|
|Fatigue and rotation|7.71543|0.98|
|Catch and transfer|3.06337|0.39|
|Restarts|0.72504|0.09|
|Substrate and installers|0.0023|0.0|
|Coaching and ATLAS|2e-05|0.0|

|Top 40 cumulative|Calls|Cum s|Self s|
|---|---|---|---|
|`audit/native/cx/reference.py:109 <lambda>`|1|789.79282|8e-05|
|`audit/native/soak/run.py:133 play`|1|789.79274|0.00012|
|`native/run.py:312 play`|1|788.36265|0.5026|
|`native/run.py:54 advance`|31130|787.84353|7.55944|
|`native/rulebook/port.py:213 capture`|27745|242.52419|0.30714|
|`native/cognition.py:665 decide`|254344|230.15232|1.50043|
|`native/prism_core.py:701 decide`|254344|227.9194|1.82013|
|`native/port.py:296 capture`|27745|206.13944|75.01615|
|`native/run.py:43 observed_step`|31121|194.05427|0.10308|
|`native/rulebook/port.py:148 step`|31121|192.13448|1.13574|
|`native/port.py:863 step`|31115|180.20569|3.12359|
|`core_src/match.py:1149 c3_step`|26375|150.30182|0.69733|
|`native/prism_core.py:737 _decide`|254344|135.9494|5.87401|
|`core_src/match.py:727 move_players`|32860|111.85729|0.16761|
|`core_src/match.py:1261 c3_move`|32860|111.68968|17.30347|
|`native/rulebook/port.py:260 view`|254438|91.22923|17.99759|
|`native/turnovers.py:31 planning_belief`|254344|89.19996|3.28838|
|`/opt/hostedtoolcache/Python/3.13.18/x64/lib/python3.13/dataclasses.py:1629 replace`|2597286|86.98159|4.03712|
|`/opt/hostedtoolcache/Python/3.13.18/x64/lib/python3.13/dataclasses.py:1648 _replace`|2597286|81.12288|39.50256|
|`core_src/match.py:1393 c3_run`|20674|60.96684|4.09466|
|`native/turnovers.py:34 <genexpr>`|4500195|58.68085|6.21758|
|`native/rulebook/handoff_block.py:619 drive_with_blocks`|2015144|46.9983|3.28441|
|`native/turnovers.py:18 projected`|5165647|45.87874|16.91883|
|`native/cognition.py:293 _base_decide`|198983|45.39889|6.59607|
|`/opt/hostedtoolcache/Python/3.13.18/x64/lib/python3.13/random.py:555 gauss`|27224124|37.00288|24.57755|
|`native/rulebook/port.py:236 capture_core_metadata`|27745|36.07761|21.5461|
|`core_src/match.py:1191 c3_desired`|2015144|35.18412|17.38765|
|`native/port.py:377 view`|254438|32.5626|10.18437|
|`builtin:0 <built-in method builtins.getattr>`|148723394|26.74792|26.73117|
|`native/prism_core.py:106 displayed`|309758|24.46408|0.27858|
|`native/cognition.py:194 position_from_belief`|175461|23.19459|2.39145|
|`builtin:0 <built-in method builtins.round>`|42158119|22.99832|22.99832|
|`<string>:2 __init__`|836019|21.29609|21.29609|
|`native/prism_core.py:561 defender`|45261|20.11905|1.33715|
|`native/emergence/positioning.py:38 choose_position`|175461|19.24419|6.50432|
|`native/port.py:475 submit`|254344|18.91056|0.8579|
|`native/cognition.py:16 registry_rating`|9017812|17.26623|9.59127|
|`<string>:2 __init__`|9094002|16.63718|16.63718|
|`core_src/match.py:2380 process_events`|26375|15.77618|0.8023|
|`core_src/match.py:1485 c3_holds_kick`|207179|15.36469|4.5566|
