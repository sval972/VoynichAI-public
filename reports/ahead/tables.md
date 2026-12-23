# E2425 | Numeric tables, 22 December 2026

Read-only summaries. No new estimates from the source. See the [decision](../E2425_ONE_ROW_DECISION.md).

## Paired calibration

Calls out of 20 with Wilson 95% intervals. Failure counts overlap.

|Mechanism|IT|ZL|Both|
|---|---|---|---|
|planted|20 (0.839–1.000)|20 (0.839–1.000)|20 (0.839–1.000)|
|null|0 (0.000–0.161)|0 (0.000–0.161)|0 (0.000–0.161)|
|position|0 (0.000–0.161)|1 (0.009–0.236)|0 (0.000–0.161)|
|style|1 (0.009–0.236)|1 (0.009–0.236)|1 (0.009–0.236)|

[All simultaneous failures by criterion](calibration.json). Each caseNN.json records every gain, omission and matched credit by view.

## IT all

Graded 1745, marks 345. Unseen held tokens 2642/14433 before censoring. Across fitting folds 45586/52920 movable occurrences. Fraction actually changed across 39 disruptions 0.5975–0.6047. Maximum gradient 4.6e-08.

Sheet means. Losses are bits and gain is base loss minus added loss. Bounds include hypothetical extensions. Each answer is shared for the paired gain.

|Measure|Estimate|Completion minimum|Completion maximum|
|---|---:|---:|---:|
|Base loss|0.5529478|0.4993422|1.0819953|
|Added loss|0.5546028|0.5013163|1.0813558|
|Gain|-0.0016550|-0.0068131|0.0054785|

Base and added Brier 0.115671 and 0.115964. Bootstrap -0.003935 to +0.000452. Beats 8/39 disruptions.

Row calibration. Each triplet gives row count, average forecast and observed rate. A dash denotes an empty cell.

|Lower edge|Base|Added|
|---|---|---|
|0.0|696, 0.0472, 0.0977|702, 0.0473, 0.0983|
|0.1|367, 0.1451, 0.1444|361, 0.1459, 0.1524|
|0.2|193, 0.2487, 0.1917|196, 0.2487, 0.1888|
|0.3|140, 0.3510, 0.2786|134, 0.3503, 0.2463|
|0.4|116, 0.4454, 0.4828|111, 0.4438, 0.4505|
|0.5|114, 0.5501, 0.4386|121, 0.5502, 0.4793|
|0.6|83, 0.6410, 0.4096|83, 0.6417, 0.3976|
|0.7|25, 0.7333, 0.2000|27, 0.7372, 0.2593|
|0.8|11, 0.8308, 0.2727|10, 0.8323, 0.3000|
|0.9|–|–|

Matched ranking after sealing. Direction refers to the marked example. Gaps count recorded line numbers, bucketed for display. Exact distances are in the linked receipt.

|Orientation|Sheets|Cells|Pairs|1–3|4–6|7–12|13+|Base|Added|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|all|24|132|1263|118|180|287|678|0.505437|0.491842|
|earlier|23|121|607|97|90|136|284|0.487135|0.476430|
|later|19|91|656|21|90|151|394|0.616289|0.587523|

Exact estimates and grading details · 41-column probability receipt

|Omitted unit|Fixed-fit gain|
|---|---:|
|q1-1|-0.0018353|
|q1-2|-0.0014459|
|q1-4|-0.0017743|
|q10-1|-0.0017584|
|q13-1|-0.0017777|
|q13-2|-0.0014969|
|q13-3|-0.0016427|
|q13-4|-0.0017257|
|q13-5|-0.0018546|
|q14-1|-0.0015130|
|q15-1|-0.0017988|
|q15-2|-0.0018579|
|q17-1|-0.0015679|
|q17-2|-0.0018991|
|q19-1|-0.0014957|
|q19-2|-0.0018193|
|q2-1|-0.0013185|
|q2-2|-0.0016303|
|q2-3|-0.0015870|
|q2-4|-0.0014353|
|q20-1|-0.0016242|
|q20-2|-0.0018608|
|q20-3|-0.0015547|
|q20-4|-0.0015306|
|q20-5|-0.0019057|
|q20-6|-0.0017967|
|q3-1|-0.0015937|
|q3-2|-0.0017825|
|q3-3|-0.0015170|
|q3-4|-0.0017808|
|q4-1|-0.0016924|
|q4-2|-0.0013800|
|q4-3|-0.0015891|
|q4-4|-0.0020302|
|q5-2|-0.0014232|
|q5-4|-0.0017300|
|q6-2|-0.0011986|
|q6-3|-0.0014935|
|q6-4|-0.0017223|
|q7-1|-0.0015473|
|q7-3|-0.0016243|
|q7-4|-0.0017853|
|q8-1|-0.0017394|
|q8-2|-0.0016173|
|q9-1|-0.0017212|
|q1|-0.0017497|
|q10|-0.0017584|
|q13|-0.0018999|
|q14|-0.0015130|
|q15|-0.0020098|
|q17|-0.0018157|
|q19|-0.0016601|
|q2|-0.0009586|
|q20|-0.0020417|
|q3|-0.0017129|
|q4|-0.0017320|
|q5|-0.0014945|
|q6|-0.0010782|
|q7|-0.0016465|
|q8|-0.0017028|
|q9|-0.0017212|

## IT reduced

Graded 1041, marks 111. Unseen held tokens 1829/7872 before censoring. Across fitting folds 23015/27560 movable occurrences. Fraction actually changed across 39 disruptions 0.5652–0.5734. Maximum gradient 7.4e-08.

Sheet means. Losses are bits and gain is base loss minus added loss. Bounds include hypothetical extensions. Each answer is shared for the paired gain.

|Measure|Estimate|Completion minimum|Completion maximum|
|---|---:|---:|---:|
|Base loss|0.4714616|0.4148476|1.0881225|
|Added loss|0.4705057|0.4149253|1.0857989|
|Gain|0.0009558|-0.0036050|0.0058508|

Base and added Brier 0.093460 and 0.093218. Bootstrap -0.001504 to +0.004251. Beats 34/39 disruptions.

Row calibration. Each triplet gives row count, average forecast and observed rate. A dash denotes an empty cell.

|Lower edge|Base|Added|
|---|---|---|
|0.0|689, 0.0464, 0.0914|688, 0.0463, 0.0887|
|0.1|224, 0.1375, 0.0982|227, 0.1380, 0.1101|
|0.2|81, 0.2433, 0.1728|74, 0.2407, 0.1486|
|0.3|36, 0.3356, 0.2500|40, 0.3284, 0.2750|
|0.4|7, 0.4341, 0.1429|8, 0.4266, 0.1250|
|0.5|3, 0.5653, 0.6667|3, 0.5584, 0.6667|
|0.6|1, 0.6180, 0.0000|1, 0.6386, 0.0000|
|0.7|–|–|
|0.8|–|–|
|0.9|–|–|

Matched ranking after sealing. Direction refers to the marked example. Gaps count recorded line numbers, bucketed for display. Exact distances are in the linked receipt.

|Orientation|Sheets|Cells|Pairs|1–3|4–6|7–12|13+|Base|Added|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|all|18|63|175|17|40|45|73|0.574981|0.523915|
|earlier|17|58|94|14|25|26|29|0.591570|0.555497|
|later|13|33|81|3|15|19|44|0.463974|0.453590|

Exact estimates and grading details · 41-column probability receipt

|Omitted unit|Fixed-fit gain|
|---|---:|
|q1-1|+0.0009085|
|q1-2|+0.0009488|
|q1-4|+0.0009414|
|q10-1|+0.0009731|
|q13-1|+0.0010032|
|q13-2|+0.0009706|
|q13-3|+0.0009600|
|q13-4|+0.0008599|
|q13-5|+0.0009433|
|q14-1|+0.0011133|
|q15-1|+0.0008367|
|q15-2|+0.0006975|
|q17-1|+0.0009913|
|q17-2|+0.0010565|
|q19-1|+0.0010943|
|q19-2|+0.0009362|
|q2-1|+0.0010055|
|q2-2|+0.0010405|
|q2-3|+0.0011513|
|q2-4|+0.0011088|
|q3-1|+0.0010732|
|q3-2|+0.0008746|
|q3-3|+0.0011077|
|q3-4|+0.0010184|
|q4-1|+0.0009781|
|q4-2|+0.0011588|
|q4-3|+0.0010065|
|q4-4|-0.0001374|
|q5-2|+0.0011756|
|q5-4|+0.0009317|
|q6-2|+0.0012475|
|q6-3|+0.0011708|
|q6-4|+0.0010105|
|q7-1|+0.0010288|
|q7-3|+0.0009956|
|q7-4|+0.0009127|
|q8-1|+0.0002696|
|q8-2|+0.0009297|
|q9-1|+0.0009842|
|q1|+0.0008832|
|q10|+0.0009731|
|q13|+0.0009087|
|q14|+0.0011133|
|q15|+0.0005682|
|q17|+0.0010956|
|q19|+0.0010779|
|q2|+0.0014800|
|q3|+0.0012278|
|q4|+0.0000685|
|q5|+0.0011568|
|q6|+0.0015483|
|q7|+0.0010293|
|q8|+0.0002242|
|q9|+0.0009842|

## ZL all

Graded 1581, marks 325. Unseen held tokens 2243/11662 before censoring. Across fitting folds 36314/41760 movable occurrences. Fraction actually changed across 39 disruptions 0.6052–0.6126. Maximum gradient 3.7e-08.

Sheet means. Losses are bits and gain is base loss minus added loss. Bounds include hypothetical extensions. Each answer is shared for the paired gain.

|Measure|Estimate|Completion minimum|Completion maximum|
|---|---:|---:|---:|
|Base loss|0.5510811|0.4833879|1.1986241|
|Added loss|0.5517810|0.4846445|1.1971687|
|Gain|-0.0006999|-0.0073880|0.0075868|

Base and added Brier 0.113580 and 0.113874. Bootstrap -0.003548 to +0.002677. Beats 13/39 disruptions.

Row calibration. Each triplet gives row count, average forecast and observed rate. A dash denotes an empty cell.

|Lower edge|Base|Added|
|---|---|---|
|0.0|625, 0.0472, 0.1088|629, 0.0472, 0.1002|
|0.1|307, 0.1442, 0.1466|305, 0.1443, 0.1574|
|0.2|165, 0.2437, 0.1879|165, 0.2443, 0.1939|
|0.3|153, 0.3515, 0.2876|153, 0.3499, 0.3007|
|0.4|117, 0.4469, 0.4359|110, 0.4474, 0.4364|
|0.5|92, 0.5441, 0.4348|92, 0.5427, 0.4348|
|0.6|76, 0.6458, 0.4605|78, 0.6448, 0.4231|
|0.7|37, 0.7405, 0.2432|39, 0.7354, 0.3077|
|0.8|9, 0.8334, 0.2222|10, 0.8346, 0.3000|
|0.9|–|–|

Matched ranking after sealing. Direction refers to the marked example. Gaps count recorded line numbers, bucketed for display. Exact distances are in the linked receipt.

|Orientation|Sheets|Cells|Pairs|1–3|4–6|7–12|13+|Base|Added|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|all|23|125|1181|115|174|265|627|0.498184|0.512988|
|earlier|21|114|575|94|86|128|267|0.437637|0.445050|
|later|19|84|606|21|88|137|360|0.533569|0.562102|

Exact estimates and grading details · 41-column probability receipt

|Omitted unit|Fixed-fit gain|
|---|---:|
|q1-1|-0.0009446|
|q1-2|-0.0004848|
|q1-4|-0.0008364|
|q10-1|-0.0007921|
|q13-1|-0.0009680|
|q13-2|-0.0003342|
|q13-3|-0.0007354|
|q13-4|-0.0007249|
|q13-5|-0.0007807|
|q14-1|-0.0006226|
|q15-1|-0.0006945|
|q15-2|-0.0006144|
|q17-1|-0.0006982|
|q17-2|-0.0006855|
|q19-1|-0.0006904|
|q19-2|-0.0006842|
|q2-1|-0.0005291|
|q2-2|-0.0004997|
|q2-3|-0.0006545|
|q2-4|-0.0007085|
|q20-1|-0.0005542|
|q20-2|-0.0009198|
|q20-3|-0.0005943|
|q20-4|-0.0005697|
|q20-5|-0.0009706|
|q20-6|-0.0009082|
|q3-1|-0.0007381|
|q3-2|-0.0007252|
|q3-3|-0.0005705|
|q3-4|-0.0006074|
|q4-1|-0.0006499|
|q4-2|-0.0007489|
|q4-3|-0.0007674|
|q4-4|-0.0018385|
|q5-2|-0.0004805|
|q5-4|-0.0007018|
|q6-2|-0.0001771|
|q6-3|-0.0004407|
|q6-4|-0.0008238|
|q7-1|-0.0006006|
|q7-3|-0.0007443|
|q7-4|-0.0007171|
|q8-1|-0.0006042|
|q8-2|-0.0006081|
|q9-1|-0.0007520|
|q1|-0.0008739|
|q10|-0.0007921|
|q13|-0.0007479|
|q14|-0.0006226|
|q15|-0.0006069|
|q17|-0.0006834|
|q19|-0.0006740|
|q2|-0.0002624|
|q20|-0.0010580|
|q3|-0.0005298|
|q4|-0.0019932|
|q5|-0.0004773|
|q6|-0.0000105|
|q7|-0.0006604|
|q8|-0.0005081|
|q9|-0.0007520|

## ZL reduced

Graded 893, marks 95. Unseen held tokens 1494/6078 before censoring. Across fitting folds 17217/20348 movable occurrences. Fraction actually changed across 39 disruptions 0.5696–0.5810. Maximum gradient 5.5e-08.

Sheet means. Losses are bits and gain is base loss minus added loss. Bounds include hypothetical extensions. Each answer is shared for the paired gain.

|Measure|Estimate|Completion minimum|Completion maximum|
|---|---:|---:|---:|
|Base loss|0.5024413|0.4138756|1.2629958|
|Added loss|0.5015280|0.4140527|1.2623765|
|Gain|0.0009133|-0.0055784|0.0060205|

Base and added Brier 0.096380 and 0.096342. Bootstrap -0.001661 to +0.004374. Beats 34/39 disruptions.

Row calibration. Each triplet gives row count, average forecast and observed rate. A dash denotes an empty cell.

|Lower edge|Base|Added|
|---|---|---|
|0.0|592, 0.0430, 0.0929|594, 0.0432, 0.0926|
|0.1|190, 0.1360, 0.1105|189, 0.1375, 0.1058|
|0.2|71, 0.2445, 0.1972|67, 0.2423, 0.2388|
|0.3|27, 0.3432, 0.1111|29, 0.3359, 0.0690|
|0.4|10, 0.4480, 0.2000|11, 0.4468, 0.1818|
|0.5|2, 0.5509, 0.0000|2, 0.5394, 0.0000|
|0.6|1, 0.6418, 0.0000|1, 0.6353, 0.0000|
|0.7|–|–|
|0.8|–|–|
|0.9|–|–|

Matched ranking after sealing. Direction refers to the marked example. Gaps count recorded line numbers, bucketed for display. Exact distances are in the linked receipt.

|Orientation|Sheets|Cells|Pairs|1–3|4–6|7–12|13+|Base|Added|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|all|17|55|147|15|37|35|60|0.448745|0.450743|
|earlier|15|50|85|12|23|23|27|0.377664|0.381937|
|later|13|26|62|3|14|12|33|0.470032|0.450801|

Exact estimates and grading details · 41-column probability receipt

|Omitted unit|Fixed-fit gain|
|---|---:|
|q1-1|+0.0005166|
|q1-2|+0.0009982|
|q1-4|+0.0008446|
|q10-1|+0.0009323|
|q13-1|+0.0008382|
|q13-2|+0.0009322|
|q13-3|+0.0009192|
|q13-4|+0.0008400|
|q13-5|+0.0009505|
|q14-1|+0.0009503|
|q15-1|+0.0009781|
|q15-2|+0.0009505|
|q17-1|+0.0009107|
|q17-2|+0.0010100|
|q19-1|+0.0009623|
|q19-2|+0.0010777|
|q2-1|+0.0009662|
|q2-2|+0.0010966|
|q2-3|+0.0009458|
|q2-4|+0.0009933|
|q3-1|+0.0008845|
|q3-2|+0.0009693|
|q3-3|+0.0011035|
|q3-4|+0.0009721|
|q4-1|+0.0009248|
|q4-2|+0.0010747|
|q4-3|+0.0008396|
|q4-4|-0.0005105|
|q5-2|+0.0009692|
|q5-4|+0.0009439|
|q6-2|+0.0012876|
|q6-3|+0.0012108|
|q6-4|+0.0010036|
|q7-1|+0.0009459|
|q7-3|+0.0008266|
|q7-4|+0.0008891|
|q8-1|+0.0009532|
|q8-2|+0.0008170|
|q9-1|+0.0009012|
|q1|+0.0005115|
|q10|+0.0009323|
|q13|+0.0008167|
|q14|+0.0009503|
|q15|+0.0010180|
|q17|+0.0010100|
|q19|+0.0011325|
|q2|+0.0012919|
|q3|+0.0012132|
|q4|-0.0005249|
|q5|+0.0010021|
|q6|+0.0017177|
|q7|+0.0008305|
|q8|+0.0008554|
|q9|+0.0009012|

## recipe all

Graded 3629, marks 623. Unseen held tokens 974/21960 before censoring. Across fitting folds 48140/87096 movable occurrences. Fraction actually changed across 39 disruptions 0.1869–0.1902. Maximum gradient 9.6e-10.

Sheet means. Losses are bits and gain is base loss minus added loss. Bounds include hypothetical extensions. Each answer is shared for the paired gain.

|Measure|Estimate|Completion minimum|Completion maximum|
|---|---:|---:|---:|
|Base loss|0.6622779|0.6547873|0.7025172|
|Added loss|0.6611846|0.6538388|0.7011450|
|Gain|0.0010933|0.0006987|0.0016222|

Base and added Brier 0.141790 and 0.141348. Bootstrap -0.001495 to +0.003580. Beats 38/39 disruptions.

Row calibration. Each triplet gives row count, average forecast and observed rate. A dash denotes an empty cell.

|Lower edge|Base|Added|
|---|---|---|
|0.0|1222, 0.0631, 0.0859|1237, 0.0629, 0.0800|
|0.1|1245, 0.1446, 0.1639|1226, 0.1444, 0.1680|
|0.2|657, 0.2447, 0.2466|638, 0.2442, 0.2476|
|0.3|297, 0.3445, 0.2929|314, 0.3443, 0.2866|
|0.4|128, 0.4390, 0.2891|130, 0.4427, 0.3077|
|0.5|61, 0.5339, 0.2787|62, 0.5392, 0.3065|
|0.6|16, 0.6306, 0.5625|19, 0.6308, 0.4737|
|0.7|2, 0.7653, 0.5000|2, 0.7609, 0.5000|
|0.8|1, 0.8308, 1.0000|1, 0.8364, 1.0000|
|0.9|–|–|

Matched ranking after sealing. Direction refers to the marked example. Gaps count recorded line numbers, bucketed for display. Exact distances are in the linked receipt.

|Orientation|Sheets|Cells|Pairs|1–3|4–6|7–12|13+|Base|Added|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|all|28|214|8888|99|233|518|8038|0.616065|0.623625|
|earlier|28|203|4899|92|163|271|4373|0.639451|0.639628|
|later|28|179|3989|7|70|247|3665|0.540705|0.547039|

Exact estimates and grading details · 41-column probability receipt

|Omitted unit|Fixed-fit gain|
|---|---:|
|III|+0.0011941|
|IV|+0.0011328|
|IX|+0.0010709|
|V|+0.0010435|
|VI|+0.0012024|
|VII|+0.0011171|
|VIII|+0.0012609|
|X|+0.0008519|
|XI|+0.0011801|
|XII|+0.0008655|
|XIII|+0.0013463|
|XIV|+0.0006743|
|XIX|+0.0011527|
|XVII|+0.0012337|
|XVIII|+0.0010977|
|XX|+0.0016579|
|XXI|+0.0012440|
|XXII|+0.0009962|
|XXIII|+0.0008946|
|XXIV|+0.0016438|
|XXIX|+0.0009612|
|XXV|+0.0007812|
|XXVI|+0.0011386|
|XXVII|+0.0013177|
|XXVIII|+0.0010666|
|XXX|+0.0010690|
|XXXI|+0.0009805|
|XXXII|+0.0012158|
|XXXIII|+0.0010587|
|XXXV|+0.0004390|
|XXXVI|+0.0010034|
