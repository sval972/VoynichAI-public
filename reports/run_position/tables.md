# Ordinary role tables | 21 December 2026

Opportunity counts · Structural projection · Ordinary calibration only · [Freeze](../../experiments/RUN_POSITION_CONTROLS.md).

The three numbers in each gain cell compare the fitted position class to global, length alone, and the within-row permutation mean respectively. All are composite bits per usable word, positive for position. Each row is averaged first, then each sheet. Positive counts are numbers of contributing sheets above zero. Role subsets have their own denominators.

## IT

|Position or width|Rows|Sheets|Words|Bits vs global / length / permutation|Positive sheets|
|---|---:|---:|---:|---|---|
|all|456|26|2228|+0.6755 / +0.1646 / +0.0867|26 / 18 / 19|
|second|434|26|434|+0.5346 / -0.0751 / -0.0363|18 / 13 / 17|
|penultimate|433|26|433|+0.4753 / -0.0852 / -0.1997|20 / 14 / 12|
|both|21|9|21|+0.3524 / +0.0000 / +0.0000|6 / 0 / 0|
|deeper|381|26|1340|+0.7648 / +0.2988 / +0.1412|25 / 16 / 17|
|length3|21|9|21|+0.3524 / +0.0000 / +0.0000|6 / 0 / 0|
|length4|54|14|108|+0.2806 / +0.2113 / +0.3545|11 / 12 / 9|
|length5|76|18|228|+0.4867 / +0.0207 / +0.0662|13 / 10 / 11|
|length6|90|19|358|+0.4056 / +0.0172 / +0.0144|14 / 10 / 12|
|length7|43|16|215|+0.7532 / +0.4326 / +0.2243|13 / 10 / 10|
|length8|52|19|312|+0.7038 / +0.2115 / +0.1206|16 / 12 / 11|
|length9|44|19|306|+0.7836 / +0.0944 / -0.0199|17 / 10 / 11|
|length10|32|14|255|+0.6519 / +0.0563 / -0.1587|12 / 7 / 4|
|length11|26|11|233|+0.9242 / +0.5735 / +0.1679|11 / 9 / 8|
|length12|8|5|80|+0.5302 / +0.4205 / +0.1121|4 / 4 / 4|
|length13|7|3|77|+0.6242 / -0.0124 / +0.0604|2 / 2 / 1|
|length14|3|1|35|+0.9258 / +0.9258 / +0.0321|1 / 1 / 1|

### Number of slots able to change class

|Layout|Rows|Sheet counts|Left / total|Right / total|Both informative rows|Equivalent sheets if row weighted|
|---|---:|---|---:|---:|---:|---:|
|admitted|130|30, 15, 15, 10, 7, 6, 6, 6, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1|241/391|193/219|130|9.814|
|supported|9|4, 3, 2|17/29|11/12|9|2.793|

### Constructed panels

C uses one full control, R uses a stretch of its own length. Letters give the left and right sources in that order. CC uses one record once. Other pairs use two different records. The decisions include omissions. Raw sign patterns ignore omissions. Half estimates are panel averages of equal-sheet means.

|Truth|Call C / R / abstain|Signs CC / RR / RC / CR|Left / right / combined bits|Available ordered panels|Records touched / available|Mean distinct / uses per panel|Peak uses in one panel / all panels|
|---|---|---|---|---:|---:|---:|---:|
|CC|60 / 0 / 140|84 / 0 / 0 / 116|-0.4919 / +0.1414 / -0.1753|243|11 / 11|6.345 / 9|3 / 600|
|CR|134 / 0 / 66|181 / 0 / 0 / 19|-0.4172 / -0.8026 / -0.6099|5248800|27 / 27|13.730 / 18|3 / 600|
|RC|26 / 25 / 149|71 / 26 / 9 / 94|-0.3432 / +0.1896 / -0.0768|209952|25 / 25|13.915 / 18|3 / 600|
|RR|139 / 0 / 61|156 / 0 / 22 / 22|-0.4375 / -0.8205 / -0.6290|9331200|21 / 21|13.530 / 18|4 / 400|

Ordered panels count independent choices of **record addresses** per template allowing reuse across rows. Distinct choices may have identical observations. Repeated panel draws never multiply independent sheets.

## ZL

|Position or width|Rows|Sheets|Words|Bits vs global / length / permutation|Positive sheets|
|---|---:|---:|---:|---|---|
|all|309|26|1311|+0.7598 / +0.0433 / +0.0246|25 / 15 / 15|
|second|281|26|281|+1.0117 / +0.1657 / +0.4297|24 / 17 / 19|
|penultimate|280|26|280|+0.5659 / -0.3268 / -0.1723|19 / 9 / 12|
|both|17|8|17|-0.3001 / +0.0000 / +0.0000|2 / 0 / 0|
|deeper|245|26|733|+0.7281 / +0.0701 / -0.1317|24 / 15 / 11|
|length3|17|8|17|-0.3001 / +0.0000 / +0.0000|2 / 0 / 0|
|length4|46|14|90|+0.5591 / +0.0332 / +0.3186|10 / 8 / 9|
|length5|68|17|198|+0.8284 / -0.2046 / -0.0194|16 / 6 / 8|
|length6|55|17|207|+0.6184 / -0.1648 / +0.0606|13 / 8 / 9|
|length7|32|14|153|+0.8822 / +0.5189 / +0.2157|12 / 10 / 10|
|length8|29|16|168|+0.6173 / +0.1417 / -0.0391|13 / 10 / 9|
|length9|27|12|179|+1.0375 / -0.2515 / +0.0237|12 / 5 / 7|
|length10|18|10|140|+0.8219 / +0.0284 / -0.1845|7 / 7 / 4|
|length11|8|7|68|+1.0330 / +1.1265 / +0.0885|7 / 7 / 4|
|length12|6|4|57|+0.8906 / +0.3121 / -0.3817|4 / 3 / 2|
|length13|2|2|22|+0.0672 / -0.3570 / -0.3237|2 / 0 / 1|
|length14|1|1|12|+0.5786 / +0.5786 / -0.3922|1 / 1 / 0|

### Number of slots able to change class

|Layout|Rows|Sheet counts|Left / total|Right / total|Both informative rows|Equivalent sheets if row weighted|
|---|---:|---|---:|---:|---:|---:|
|admitted|74|18, 11, 7, 6, 4, 4, 3, 3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1|132/201|104/115|74|8.977|
|supported|1|1|2/2|1/1|1|1.0|

### Constructed panels

C uses one full control, R uses a stretch of its own length. Letters give the left and right sources in that order. CC uses one record once. Other pairs use two different records. The decisions include omissions. Raw sign patterns ignore omissions. Half estimates are panel averages of equal-sheet means.

|Truth|Call C / R / abstain|Signs CC / RR / RC / CR|Left / right / combined bits|Available ordered panels|Records touched / available|Mean distinct / uses per panel|Peak uses in one panel / all panels|
|---|---|---|---|---:|---:|---:|---:|
|CC|0 / 0 / 200|52 / 0 / 0 / 148|-2.2154 / +1.2737 / -0.4709|4|4 / 4|1.000 / 1|1 / 59|
|CR|0 / 0 / 200|135 / 0 / 0 / 65|-2.4718 / -0.6037 / -1.5378|12|7 / 7|2.000 / 2|1 / 74|
|RC|0 / 0 / 200|27 / 77 / 22 / 74|-0.3110 / +1.3437 / +0.5164|16|8 / 8|2.000 / 2|1 / 58|
|RR|0 / 0 / 200|62 / 34 / 63 / 41|-0.2922 / -0.3849 / -0.3385|12|7 / 7|2.000 / 2|1 / 75|

Ordered panels count independent choices of **record addresses** per template allowing reuse across rows. Distinct choices may have identical observations. Repeated panel draws never multiply independent sheets.

