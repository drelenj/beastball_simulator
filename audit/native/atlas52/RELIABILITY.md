# Outcome reliability

Percentages, with absolute gaps in percentage points. Bin b covers [b/10,(b+1)/10), including 1 in bin 9. Only bins of at least 50 observations enter the bin gate. All occupied bins are in reliability.csv.

## PC9

|Action|Outcome|N|Belief %|Actual %|Gap|Brier|Worst bin ≥50 (bin, n, predicted %, observed %, gap)|Gate|
|---|---|---:|---:|---:|---:|---:|---|---|
|carry|free|2377|60.10|65.63|5.52|0.2864|0, 586, 0.36, 45.39, 45.03|fail|
|carry|other|2377|0.00|3.16|3.16|0.0316|0, 2377, 0.00, 3.16, 3.16|fail|
|carry|out|2377|0.00|0.46|0.46|0.0046|0, 2377, 0.00, 0.46, 0.46|pass|
|carry|strip|2377|0.55|8.83|8.28|0.0872|0, 2377, 0.55, 8.83, 8.28|fail|
|carry|tackle|2377|39.34|21.92|17.42|0.3020|9, 581, 98.95, 32.70, 66.25|fail|
|handoff|complete|247|60.42|88.26|27.84|0.3897|0, 96, 0.11, 85.42, 85.30|fail|
|handoff|drop|247|0.00|0.00|0.00|0.0000|0, 247, 0.00, 0.00, 0.00|pass|
|handoff|immediate_tackle|247|38.86|0.00|38.86|0.3841|9, 92, 99.85, 0.00, 99.85|fail|
|handoff|rejected|247|0.72|11.74|11.02|0.1143|0, 239, 0.12, 11.30, 11.18|fail|
|pass|dead|780|0.00|0.90|0.90|0.0090|0, 780, 0.00, 0.90, 0.90|pass|
|pass|intercepted|780|0.65|2.69|2.04|0.0270|0, 768, 0.40, 2.73, 2.34|pass|
|pass|loose_opponent|780|4.24|20.77|16.53|0.1896|0, 653, 1.95, 19.14, 17.20|fail|
|pass|loose_own|780|41.38|25.38|16.00|0.2598|9, 50, 97.87, 44.00, 53.87|fail|
|pass|other_teammate|780|0.00|6.67|6.67|0.0667|0, 780, 0.00, 6.67, 6.67|fail|
|pass|out|780|0.49|18.72|18.22|0.1833|0, 765, 0.16, 18.17, 18.01|fail|
|pass|target|780|53.23|24.87|28.36|0.2970|7, 90, 75.30, 21.11, 54.19|fail|
|pass|team_completion|780|53.23|31.54|21.69|0.2809|7, 90, 75.30, 24.44, 50.86|fail|
|protect|free|4394|96.99|38.42|58.58|0.6079|9, 4188, 99.99, 37.58, 62.41|fail|
|protect|other|4394|0.00|59.38|59.38|0.5938|0, 4394, 0.00, 59.38, 59.38|fail|
|protect|out|4394|0.00|0.07|0.07|0.0007|0, 4394, 0.00, 0.07, 0.07|pass|
|protect|strip|4394|0.06|0.43|0.37|0.0043|0, 4394, 0.06, 0.43, 0.37|pass|
|protect|tackle|4394|2.94|1.71|1.24|0.0219|6, 72, 65.30, 25.00, 40.30|fail|
|shoot|blocked|2884|26.78|35.71|8.93|0.3076|8, 63, 83.77, 39.68, 44.08|fail|
|shoot|goal|2884|47.62|30.96|16.65|0.2864|9, 154, 93.32, 36.36, 56.95|fail|
|shoot|on_target|2884|48.81|62.76|13.95|0.3064|1, 370, 15.59, 61.35, 45.76|fail|
|shoot|other|2884|0.00|0.14|0.14|0.0014|0, 2884, 0.00, 0.14, 0.14|pass|
|shoot|saved_loose|2884|0.05|9.71|9.65|0.0969|0, 2884, 0.05, 9.71, 9.65|fail|
|shoot|saved_secured|2884|1.14|22.09|20.95|0.2163|0, 2766, 0.48, 21.84, 21.36|fail|
|shoot|wide_high|2884|24.41|1.39|23.02|0.0865|5, 152, 55.14, 1.97, 53.16|fail|

Unresolved or unlaunched actions — handoff interrupted 1, handoff rejected_ineligible_hands 1, pass interrupted 2, pass no motor 3, pass rejected_geometry 1, shoot interrupted 10, shoot no motor 2.

## r000

|Action|Outcome|N|Belief %|Actual %|Gap|Brier|Worst bin ≥50 (bin, n, predicted %, observed %, gap)|Gate|
|---|---|---:|---:|---:|---:|---:|---|---|
|carry|free|2323|68.87|63.88|4.99|0.2542|0, 340, 0.75, 37.65, 36.90|fail|
|carry|other|2323|0.00|1.29|1.29|0.0129|0, 2323, 0.00, 1.29, 1.29|pass|
|carry|out|2323|0.00|0.47|0.47|0.0047|0, 2323, 0.00, 0.47, 0.47|pass|
|carry|strip|2323|0.57|6.07|5.50|0.0597|0, 2323, 0.57, 6.07, 5.50|fail|
|carry|tackle|2323|30.56|28.28|2.28|0.2420|9, 327, 98.72, 48.62, 50.10|fail|
|handoff|complete|234|62.02|86.75|24.73|0.3875|0, 86, 0.02, 86.05, 86.02|fail|
|handoff|drop|234|0.00|0.00|0.00|0.0000|0, 234, 0.00, 0.00, 0.00|pass|
|handoff|immediate_tackle|234|36.39|0.00|36.39|0.3571|9, 81, 99.53, 0.00, 99.53|fail|
|handoff|rejected|234|1.59|13.25|11.66|0.1156|0, 219, 0.31, 9.13, 8.82|fail|
|pass|dead|821|0.00|1.10|1.10|0.0110|0, 821, 0.00, 1.10, 1.10|pass|
|pass|intercepted|821|0.79|2.07|1.28|0.0211|0, 802, 0.45, 2.12, 1.67|pass|
|pass|loose_opponent|821|4.88|26.80|21.92|0.2447|0, 650, 1.79, 25.54, 23.75|fail|
|pass|loose_own|821|46.29|28.87|17.42|0.2874|9, 111, 98.28, 41.44, 56.83|fail|
|pass|other_teammate|821|0.00|4.87|4.87|0.0487|0, 821, 0.00, 4.87, 4.87|fail|
|pass|out|821|0.29|15.96|15.66|0.1576|0, 814, 0.16, 15.72, 15.56|fail|
|pass|target|821|47.75|20.34|27.41|0.2611|8, 90, 84.04, 27.78, 56.26|fail|
|pass|team_completion|821|47.75|25.21|22.53|0.2526|7, 122, 75.48, 26.23, 49.25|fail|
|protect|free|5514|96.51|31.74|64.77|0.6613|9, 5228, 99.98, 31.43, 68.56|fail|
|protect|other|5514|0.00|65.36|65.36|0.6536|0, 5514, 0.00, 65.36, 65.36|fail|
|protect|out|5514|0.00|0.13|0.13|0.0013|0, 5514, 0.00, 0.13, 0.13|pass|
|protect|strip|5514|0.07|0.45|0.38|0.0044|0, 5514, 0.07, 0.45, 0.38|pass|
|protect|tackle|5514|3.42|2.32|1.10|0.0210|5, 55, 55.57, 14.55, 41.03|fail|
|shoot|blocked|2642|26.21|32.40|6.19|0.2923|7, 112, 74.32, 31.25, 43.07|fail|
|shoot|goal|2642|42.60|34.29|8.31|0.2824|8, 215, 85.66, 23.72, 61.94|fail|
|shoot|on_target|2642|43.92|65.93|22.02|0.3313|1, 403, 16.03, 65.01, 48.98|fail|
|shoot|other|2642|0.00|0.08|0.08|0.0008|0, 2642, 0.00, 0.08, 0.08|pass|
|shoot|saved_loose|2642|0.03|3.86|3.83|0.0386|0, 2642, 0.03, 3.86, 3.83|fail|
|shoot|saved_secured|2642|1.28|27.78|26.50|0.2722|0, 2510, 0.47, 27.53, 27.06|fail|
|shoot|wide_high|2642|29.88|1.59|28.29|0.1177|6, 55, 63.72, 7.27, 56.45|fail|

Unresolved or unlaunched actions — handoff interrupted 4, handoff no motor 3, pass interrupted 1, pass rejected_geometry 5, shoot interrupted 8.

## r001

|Action|Outcome|N|Belief %|Actual %|Gap|Brier|Worst bin ≥50 (bin, n, predicted %, observed %, gap)|Gate|
|---|---|---:|---:|---:|---:|---:|---|---|
|carry|free|2148|65.35|68.44|3.08|0.2988|0, 440, 0.33, 57.27, 56.94|fail|
|carry|other|2148|0.00|2.37|2.37|0.0237|0, 2148, 0.00, 2.37, 2.37|pass|
|carry|out|2148|0.00|0.00|0.00|0.0000|0, 2148, 0.00, 0.00, 0.00|pass|
|carry|strip|2148|0.53|6.15|5.62|0.0608|0, 2148, 0.53, 6.15, 5.62|fail|
|carry|tackle|2148|34.12|23.04|11.07|0.2755|9, 436, 98.96, 33.26, 65.70|fail|
|handoff|complete|243|42.27|83.95|41.68|0.4891|0, 139, 0.00, 79.14, 79.14|fail|
|handoff|drop|243|0.00|0.00|0.00|0.0000|0, 243, 0.00, 0.00, 0.00|pass|
|handoff|immediate_tackle|243|56.34|0.00|56.34|0.5546|9, 129, 99.75, 0.00, 99.75|fail|
|handoff|rejected|243|1.39|16.05|14.65|0.1443|0, 229, 0.21, 12.66, 12.45|fail|
|pass|dead|842|0.00|0.83|0.83|0.0083|0, 842, 0.00, 0.83, 0.83|pass|
|pass|intercepted|842|0.63|2.49|1.86|0.0250|0, 830, 0.41, 2.41, 2.00|pass|
|pass|loose_opponent|842|4.55|27.08|22.53|0.2526|0, 676, 1.79, 27.07, 25.28|fail|
|pass|loose_own|842|43.13|26.48|16.64|0.2691|9, 90, 98.07, 35.56, 62.51|fail|
|pass|other_teammate|842|0.00|5.46|5.46|0.0546|0, 842, 0.00, 5.46, 5.46|fail|
|pass|out|842|0.39|17.34|16.95|0.1708|0, 831, 0.15, 17.21, 17.06|fail|
|pass|target|842|51.30|20.31|30.99|0.2781|7, 133, 75.06, 24.81, 50.25|fail|
|pass|team_completion|842|51.30|25.77|25.53|0.2595|7, 133, 75.06, 31.58, 43.48|fail|
|protect|free|4838|97.05|34.81|62.24|0.6434|9, 4599, 99.99, 33.90, 66.09|fail|
|protect|other|4838|0.00|63.62|63.62|0.6362|0, 4838, 0.00, 63.62, 63.62|fail|
|protect|out|4838|0.00|0.00|0.00|0.0000|0, 4838, 0.00, 0.00, 0.00|pass|
|protect|strip|4838|0.07|0.41|0.35|0.0041|0, 4838, 0.07, 0.41, 0.35|pass|
|protect|tackle|4838|2.88|1.16|1.73|0.0183|5, 71, 54.76, 9.86, 44.90|fail|
|shoot|blocked|2690|25.69|28.51|2.82|0.2706|7, 140, 74.04, 33.57, 40.47|fail|
|shoot|goal|2690|45.22|35.43|9.79|0.2782|8, 192, 85.52, 32.29, 53.23|fail|
|shoot|on_target|2690|46.60|69.63|23.02|0.3185|1, 322, 15.82, 64.29, 48.47|fail|
|shoot|other|2690|0.00|0.15|0.15|0.0015|0, 2690, 0.00, 0.15, 0.15|pass|
|shoot|saved_loose|2690|0.03|7.25|7.22|0.0724|0, 2690, 0.03, 7.25, 7.22|fail|
|shoot|saved_secured|2690|1.36|26.95|25.59|0.2649|0, 2547, 0.51, 26.93, 26.42|fail|
|shoot|wide_high|2690|27.71|1.71|26.00|0.1051|6, 54, 63.71, 7.41, 56.30|fail|

Unresolved or unlaunched actions — handoff interrupted 3, pass interrupted 2, pass no motor 2, pass rejected_geometry 3, shoot interrupted 10, shoot rejected_geometry 1.

## held_out

|Action|Outcome|N|Belief %|Actual %|Gap|Brier|Worst bin ≥50 (bin, n, predicted %, observed %, gap)|Gate|
|---|---|---:|---:|---:|---:|---:|---|---|
|carry|free|4471|67.18|66.07|1.11|0.2756|0, 780, 0.51, 48.72, 48.20|fail|
|carry|other|4471|0.00|1.81|1.81|0.0181|0, 4471, 0.00, 1.81, 1.81|pass|
|carry|out|4471|0.00|0.25|0.25|0.0025|0, 4471, 0.00, 0.25, 0.25|pass|
|carry|strip|4471|0.55|6.11|5.56|0.0603|0, 4471, 0.55, 6.11, 5.56|fail|
|carry|tackle|4471|32.27|25.77|6.50|0.2581|9, 763, 98.86, 39.84, 59.01|fail|
|handoff|complete|477|51.96|85.32|33.37|0.4393|0, 225, 0.01, 81.78, 81.77|fail|
|handoff|drop|477|0.00|0.00|0.00|0.0000|0, 477, 0.00, 0.00, 0.00|pass|
|handoff|immediate_tackle|477|46.55|0.00|46.55|0.4577|9, 210, 99.66, 0.00, 99.66|fail|
|handoff|rejected|477|1.49|14.68|13.19|0.1302|0, 448, 0.26, 10.94, 10.67|fail|
|pass|dead|1663|0.00|0.96|0.96|0.0096|0, 1663, 0.00, 0.96, 0.96|pass|
|pass|intercepted|1663|0.71|2.29|1.57|0.0231|0, 1632, 0.43, 2.27, 1.84|pass|
|pass|loose_opponent|1663|4.71|26.94|22.23|0.2487|0, 1326, 1.79, 26.32, 24.53|fail|
|pass|loose_own|1663|44.69|27.66|17.03|0.2781|9, 201, 98.18, 38.81, 59.38|fail|
|pass|other_teammate|1663|0.00|5.17|5.17|0.0517|0, 1663, 0.00, 5.17, 5.17|fail|
|pass|out|1663|0.34|16.66|16.32|0.1643|0, 1645, 0.16, 16.47, 16.32|fail|
|pass|target|1663|49.55|20.32|29.22|0.2697|8, 180, 83.96, 31.11, 52.85|fail|
|pass|team_completion|1663|49.55|25.50|24.05|0.2561|7, 255, 75.26, 29.02, 46.24|fail|
|protect|free|10352|96.76|33.17|63.59|0.6530|9, 9827, 99.99, 32.58, 67.40|fail|
|protect|other|10352|0.00|64.55|64.55|0.6455|0, 10352, 0.00, 64.55, 64.55|fail|
|protect|out|10352|0.00|0.07|0.07|0.0007|0, 10352, 0.00, 0.07, 0.07|pass|
|protect|strip|10352|0.07|0.43|0.36|0.0043|0, 10352, 0.07, 0.43, 0.36|pass|
|protect|tackle|10352|3.17|1.78|1.39|0.0197|5, 126, 55.11, 11.90, 43.21|fail|
|shoot|blocked|5332|25.94|30.44|4.49|0.2814|8, 63, 83.10, 33.33, 49.76|fail|
|shoot|goal|5332|43.92|34.86|9.06|0.2803|8, 407, 85.59, 27.76, 57.83|fail|
|shoot|on_target|5332|45.27|67.80|22.53|0.3248|1, 725, 15.94, 64.69, 48.75|fail|
|shoot|other|5332|0.00|0.11|0.11|0.0011|0, 5332, 0.00, 0.11, 0.11|pass|
|shoot|saved_loose|5332|0.03|5.57|5.54|0.0557|0, 5332, 0.03, 5.57, 5.54|fail|
|shoot|saved_secured|5332|1.32|27.36|26.04|0.2685|0, 5057, 0.49, 27.23, 26.74|fail|
|shoot|wide_high|5332|28.78|1.65|27.13|0.1114|6, 109, 63.71, 7.34, 56.38|fail|

Unresolved or unlaunched actions — handoff interrupted 7, handoff no motor 3, pass interrupted 3, pass no motor 2, pass rejected_geometry 8, shoot interrupted 18, shoot rejected_geometry 1.
