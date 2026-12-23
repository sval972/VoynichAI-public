# E2414 | Controls before manuscript outcomes

**Calibration failed.** A geometry-only vocabulary gave 19 joint calls in 20, above the limit of one. Drift gave two. Calibration failed before the geometry output correction on drift alone. The registered descriptive comparison may proceed. No follow-up nomination.

Each row uses 20 paired seeds. Counts show calls and Wilson 95% intervals for this generator. Contrasts per thousand are means over draws in earlier-same, later-same, balanced order. Positive favors the flank within the recorded paragraph.

|Generator|IT|ZL|Both|IT contrasts|ZL contrasts|
|---|---|---|---|---|---|
|geometry_draws|20 (83.9–100.0%)|19 (76.4–99.1%)|19 (76.4–99.1%)|+7.118 / +4.045 / +5.582|+6.272 / +4.044 / +5.158|
|drift|3 (5.2–36.0%)|4 (8.1–41.6%)|2 (2.8–30.1%)|-0.732 / -0.279 / -0.506|-0.126 / +0.441 / +0.157|
|copy|1 (0.9–23.6%)|3 (5.2–36.0%)|1 (0.9–23.6%)|-7.709 / -1.275 / -4.492|-5.313 / +0.756 / -2.278|
|reset|19 (76.4–99.1%)|17 (64.0–94.8%)|17 (64.0–94.8%)|+5.148 / +5.491 / +5.320|+4.741 / +5.012 / +4.876|

The reset is deliberately large. Copying misses and drift calls vary across seeds. The geometry mechanism gives similar lines similar word classes purely by flags, width and position. Two directions do not undo that dependence. A simple example has every opening and closing line use a distinctive vocabulary, while middles use another. A center in the middle often faces an across-flank that opens or closes a paragraph and a same-flank that is also in the middle. Reversing all such examples preserves this contrast. These are possibilities, not estimates of scribal behavior. [Frozen definitions](../../experiments/E2414_CONTROL_LOCK.md) · [filename incident](write_failure.md).

## Farmer directions

The [fixed public edition](../../literature/notes/E2412_COOKBOOKS_20261221.md) supplies 688 ordered first directions, 32,536 words and 4,348 imposed lines. No list, heading, chapter crossing or invented filler. Later paragraphs and recipes outside the fixed markup are absent. Each contributing chapter gets equal weight per direction. The ends of the selected paragraphs stand for changes of recipe, without assuming that the end is the final instruction. Full denominators, widths, losses, omissions and resampling.

|Division|Windows|Used marks|Chapters|Earlier / later / balanced|Omission range|Bootstrap range|
|---|---:|---:|---:|---|---|---|
|true|1693|617|29|-1.477 / +1.928 / +0.226|-1.254 to +0.829|-3.128 / +4.109|
|shift|1662|611|29|-7.203 / -5.070 / -6.137|-6.686 to -5.364|-9.201 / -3.383|

The real divisions failed the single-reading check, including opposite directions. The much lower shifted value cannot isolate the role of recipe identity. Of 657 internal marks, 95 real versus 633 shifted follow eight-word lines. Of 1,693 and 1,662 windows respectively, only 1,170 centers coincide. There were 428 versus 456 short-interior losses after the one-mark test.

Below, each cell gives window count and within minus across per thousand. A missing direction has no mean. No chapter-specific criterion.

|Chapter|Recipes|Rows|Real earlier|Real later|Shift earlier|Shift later|
|---|---:|---:|---|---|---|---|
|III|20|117|26 (-5.342)|26 (+8.547)|26 (-14.957)|23 (-15.700)|
|IV|26|225|39 (+5.128)|38 (+4.825)|38 (-2.047)|39 (-5.271)|
|V|46|246|46 (+3.140)|48 (-0.405)|46 (+1.630)|45 (+0.000)|
|VI|12|89|15 (+5.185)|16 (-5.556)|15 (-0.370)|15 (+3.333)|
|VII|20|139|30 (+0.741)|29 (+11.303)|30 (-7.593)|30 (+2.593)|
|VIII|41|285|64 (-3.733)|64 (-3.082)|65 (-4.103)|64 (-3.516)|
|IX|24|187|34 (+2.042)|34 (+5.147)|34 (-2.042)|32 (+1.128)|
|X|11|62|14 (-9.127)|12 (-2.315)|14 (-13.095)|8 (-13.889)|
|XI|21|149|31 (-0.627)|30 (-1.481)|30 (-1.111)|31 (-4.122)|
|XII|5|48|6 (-9.259)|6 (-9.259)|6 (+13.889)|6 (+4.630)|
|XIII|1|10|—|—|—|—|
|XIV|1|14|—|—|—|—|
|XV|0|0|—|—|—|—|
|XVI|0|0|—|—|—|—|
|XVII|16|60|9 (+13.889)|10 (+10.833)|9 (-29.321)|10 (-21.111)|
|XVIII|27|112|22 (-6.692)|23 (+3.019)|21 (+2.249)|19 (-2.193)|
|XIX|4|15|2 (-13.889)|4 (+20.833)|3 (+0.000)|4 (-20.833)|
|XX|2|15|1 (+27.778)|1 (+55.556)|1 (-55.556)|1 (+0.000)|
|XXI|12|73|11 (-5.051)|11 (-7.576)|11 (-22.727)|10 (-8.333)|
|XXII|49|348|70 (-3.452)|69 (-1.047)|70 (-5.040)|69 (-1.852)|
|XXIII|39|265|56 (+1.587)|58 (+4.789)|56 (-8.333)|55 (-3.182)|
|XXIV|18|61|11 (-5.051)|11 (-15.152)|12 (-1.157)|10 (+1.389)|
|XXV|39|241|50 (-3.000)|50 (+6.778)|50 (-4.667)|47 (-2.364)|
|XXVI|67|319|71 (+3.013)|74 (-5.255)|71 (-1.369)|72 (-7.562)|
|XXVII|7|80|10 (-13.889)|10 (-16.667)|10 (-5.556)|10 (-8.333)|
|XXVIII|15|83|17 (-8.170)|14 (+0.000)|16 (+0.000)|15 (-11.111)|
|XXIX|7|46|5 (-5.556)|5 (-27.778)|6 (-4.630)|6 (+4.630)|
|XXX|37|245|56 (+3.423)|56 (+1.042)|55 (+2.576)|52 (+0.374)|
|XXXI|50|309|57 (-1.413)|52 (+8.280)|56 (-17.312)|53 (-7.075)|
|XXXII|23|141|27 (-9.877)|27 (-8.025)|27 (-9.259)|25 (-13.111)|
|XXXIII|25|244|36 (+0.077)|35 (+5.238)|36 (-3.781)|36 (+0.849)|
|XXXIV|0|0|—|—|—|—|
|XXXV|15|77|23 (-1.932)|22 (+16.414)|23 (-15.217)|20 (-9.444)|
|XXXVI|8|43|10 (-2.778)|9 (-3.086)|10 (+0.000)|8 (-6.944)|
