# E2426 | Exposure, diagnostics and controls

All credit figures weight sheets equally after averaging supported doubles in each sheet. Held cases keep half on ties. Empty means unavailable.

## Placement sensitivity

|View|Tied mass|Heaviest pair|Heaviest shape|Maximum mass seeing one source sheet|Maximum score movement from losing one source|
|---|---:|---:|---:|---:|---:|
|IT|0.10495|0.05280|0.15279|0.33922|0.04747|
|ZL|0.07238|0.04615|0.19634|0.37030|0.05615|

The last column bounds absolute movement on the original evaluation weights, giving half if the last source is lost. Each changed sign can move one unit of credit, a tie transition half a unit. A common source need not move all outcomes in the same direction.

|Reading and diagnostic|Doubles|Sheets|Ties or absent|Credit|
|---|---:|---:|---:|---:|
|IT primary|236|29|23|0.50481|
|IT without20|68|22|11|0.48613|
|IT absent_half|494|41|281|0.51412|
|IT adjacent|49|17|7|0.45735|
|IT holes|1|1|0|0.00000|
|IT masked|1|1|0|0.00000|
|IT same_n|115|20|14|0.56012|
|IT separated|187|27|16|0.54155|
|IT sole_source|75|20|12|0.42040|
|IT strict|235|29|23|0.51056|
|IT train|162|23|16|0.48135|
|IT validation|74|10|7|0.57205|
|ZL primary|186|26|13|0.40950|
|ZL without20|65|18|11|0.38443|
|ZL absent_half|413|39|240|0.46606|
|ZL adjacent|40|17|4|0.47230|
|ZL holes|92|23|8|0.41039|
|ZL masked|92|23|8|0.41039|
|ZL same_n|83|17|14|0.46106|
|ZL separated|146|24|9|0.45985|
|ZL sole_source|56|20|7|0.31916|
|ZL strict|58|15|18|0.43750|
|ZL train|133|19|9|0.45335|
|ZL validation|53|10|4|0.31638|

## Synthetic panels

Calls out of 20 with Wilson 95% intervals. Last column requires both primary and whole-line screens.

|Mechanism|IT|ZL|Joint|Joint plus stability|
|---|---|---|---|---|
|strong|20 (0.839–1.000)|20 (0.839–1.000)|20 (0.839–1.000)|20 (0.839–1.000)|
|fair|1 (0.009–0.236)|1 (0.009–0.236)|0 (0.000–0.161)|0 (0.000–0.161)|
|single|2 (0.028–0.301)|2 (0.028–0.301)|1 (0.009–0.236)|0 (0.000–0.161)|
|sheet|1 (0.009–0.236)|1 (0.009–0.236)|1 (0.009–0.236)|0 (0.000–0.161)|
|weak|12 (0.387–0.781)|9 (0.258–0.658)|7 (0.181–0.567)|1 (0.009–0.236)|

## Readable streams

Funnel starts with eligible singles and all double choices, then counts doubles with both labels found, found on one page, found at a common width there. The last count is the supported denominator.

|Work and mask|Singles|Doubles|Both|Page|Equal n|Sheets|Ties|Credit|Sole source|Possible sign reversals|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Latin IT|16129|42|24|18|15|9|3|0.42593|8|1|
|Latin ZL|13908|33|20|12|8|7|1|0.21429|4|0|
|Gothic IT|15889|53|31|20|11|11|1|0.68182|3|0|
|Gothic ZL|13703|36|14|7|5|5|0|0.40000|3|1|
|Farmer IT|15824|255|250|245|243|35|2|0.51264|2|42|
|Farmer ZL|13596|198|196|195|191|31|2|0.41438|1|75|
