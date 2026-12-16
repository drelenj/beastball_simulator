# Measurement probes

Garvian vs Ala FINAL5_K10 seed 1. Same final hash as the unmodified run. Raw event joins, sums and denominators are in data/measured.json. These are descriptive observations within one game.

## BM-06 and FN-01

Live step endpoints, active surface athletes. Speed in m/s, other rows in m. Potential uses current rated v²/a lateral or v²/2a braking. Observed equivalents use finite differences including impacts and numerical near-straight motion. Stopped path is measured through contiguous deceleration to ≤0.3 m/s. Latency and decision are actual travelled distances to the first sampled endpoint at or after each interval, grouped by initial speed in 5 m/s bands. Restarts interrupt windows.

|Quantity or lower speed edge|n|P10|P50|P90|
|---|---|---|---|---|
|decision 0|91809|0.0|0.0406|1.4984|
|decision 10|24479|2.7244|3.2511|4.1795|
|decision 15|1805|4.1748|4.9964|6.1946|
|decision 20|292|5.6144|6.5083|7.8235|
|decision 25|36|6.9229|7.6087|8.5935|
|decision 30|1|8.5228|8.5228|8.5228|
|decision 5|56188|1.5478|2.5592|3.3442|
|latency 0|138658|0.0|0.0|0.9347|
|latency 10|38031|1.8599|2.1383|2.7253|
|latency 15|2892|2.8426|3.2934|3.8858|
|latency 20|453|3.8103|4.3082|4.8647|
|latency 25|58|4.7759|5.2146|5.6931|
|latency 5|86574|1.0872|1.6605|2.1278|
|radius observed|341627|0.8611|5.9813|417.7879|
|speed|631258|0.0|4.2954|10.5966|
|stop observed|192844|0.06|2.4155|11.9908|
|stop potential|631258|0.0|0.7319|4.5094|
|stopped path|12131|0.0|0.2366|13.881|
|turn potential|631258|0.0|1.5202|9.3656|

Carrier ≥ half current maximum speed on 144 samples. 12 meet or exceed nominal lateral acceleration. 0 of 143 tackle events have this same-carrier proxy in the preceding 300 ms. Causation is unidentifiable from a replay. This is neither a count of failed evasions nor a counterfactual treatment effect.

## PM-01

Once per new delivered track capture, gap to previous observed frame in ms, compared with velocity at capture. Horizontal is mean Euclidean error, vertical is mean signed course error for matched ball frames. No interpolation over unseen seconds.

|Entity and gap|n|XY m/s|n Z|Z m/s|
|---|---|---|---|---|
|ball 1-100|116129|1.0309|115315|0.1609|
|ball 101-200|11892|16.3824|11820|-0.299|
|ball 201-400|3799|7.0978|3781|-0.0257|
|ball 401+|5653|10.6723|5634|0.0836|
|ball first|35|5.3802|35|0.0142|
|field 1-100|2319924|0.7792|0|—|
|field 101-200|234746|5.0336|0|—|
|field 201-400|54171|2.4765|0|—|
|field 401+|105509|4.1401|0|—|
|field first|869|1.5634|0|—|
|keeper 1-100|160278|0.664|0|—|
|keeper 101-200|16602|0.5137|0|—|
|keeper 201-400|3327|0.5225|0|—|
|keeper 401+|7133|0.7747|0|—|
|keeper first|54|0.1238|0|—|

## KA-08

Release-to-target base distance in 20 m bands. Δv is horizontal vector change by first terminal arrow event. Hits mean intended geometric impact, including off-panel impacts.

|Distance m from|Δv m/s from|n|Hits|Rate|
|---|---|---|---|---|
|20|0|1|1|1|
|20|1|19|16|0.8421|
|40|0|1|1|1|
|40|1|15|6|0.4|
|60|1|5|0|0|

41 releases. 0 without a matched terminal event.

## CN-05

All hit-stick events. Pair with first same-pair collision at or after firing within one configured decision interval. Gaps are centre distances. A missing collision is not a zero impulse.

61 firings, 10 matched collisions.

|ms|Gap m|Hit Δv m/s|J N·s|Collision Δv m/s|
|---|---|---|---|---|
|112151|1.55|2.312|—|—|
|132478|1.8037|2.551|—|—|
|137592|1.829|3.333|—|—|
|202880|1.0362|2.457|501.7|1.884|
|264203|1.5372|1.819|—|—|
|264703|1.2108|2.962|—|—|
|300008|1.4691|2.882|—|—|
|399284|1.7912|3.743|—|—|
|404051|1.3192|0.554|—|—|
|406751|1.1304|1.404|213.0|0.496|
|445080|1.5742|1.642|—|—|
|483266|1.5714|2.196|865.7|1.687|
|488396|1.7481|1.069|—|—|
|504159|1.685|1.249|—|—|
|507063|1.7288|5.985|—|—|
|533031|1.3968|3.213|—|—|
|536940|1.6634|2.186|—|—|
|543783|1.8335|6.5|—|—|
|578045|1.8718|1.754|—|—|
|794002|1.9766|3.043|—|—|
|933680|1.9901|3.945|331.1|1.096|
|1005954|1.7632|3.006|—|—|
|1022226|1.5869|2.776|—|—|
|1231012|1.4711|2.891|662.0|2.486|
|1245487|1.9753|3.134|—|—|
|1245487|1.4091|1.608|—|—|
|1307901|1.9301|2.242|—|—|
|1368627|1.7946|1.688|—|—|
|1462991|1.4339|5.448|—|—|
|1476984|1.9415|2.576|565.9|2.204|
|1505955|1.5026|3.458|—|—|
|1613078|1.7128|1.037|—|—|
|1614878|1.4669|2.042|968.7|2.258|
|2240947|1.9401|4.754|—|—|
|2357908|1.9202|1.246|—|—|
|2430566|1.7121|2.276|—|—|
|2565155|1.9809|6.26|—|—|
|2594815|1.7062|1.411|—|—|
|2613767|0.6447|3.625|929.1|2.289|
|2696803|1.5939|5.863|—|—|
|2853754|1.7726|3.861|—|—|
|2872368|1.9191|1.995|—|—|
|2889012|1.93|2.257|—|—|
|2969574|1.5776|3.948|—|—|
|2981745|1.9108|2.068|—|—|
|3413702|1.955|2.02|—|—|
|3428536|1.2186|0.647|—|—|
|3468781|1.6316|4.856|—|—|
|3489784|1.8375|1.37|—|—|
|3508483|1.8198|3.771|—|—|
|3560125|1.2435|1.55|—|—|
|3668323|1.1386|1.699|762.3|1.7|
|3738889|1.4465|6.5|—|—|
|3756004|1.2185|3.809|—|—|
|3764672|1.983|2.857|—|—|
|3786402|1.7168|2.177|—|—|
|3795781|1.5855|3.429|—|—|
|3808226|1.8525|3.596|—|—|
|3890264|1.6179|1.244|—|—|
|3968321|1.9535|1.776|266.7|0.0|
|3976604|1.7105|1.785|—|—|

## AT-01 and AT-08

Calls 0. Review events 0. See ACTIVE_PATH separately for review utility/constructor calls.
