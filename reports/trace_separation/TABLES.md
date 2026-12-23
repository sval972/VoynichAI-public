# E2417 | Tables for the [decision](../E2417_TRACE_DECISION.md)

Credit is 1 for a larger separation at the kept site and ½ for equality. Box credit is 0.5 and every box comparison ties, including every deletion and stratum. Gains are trace minus box credit. The omission columns remove just the named sheet.

|Sheet|Pairs|Line-disjoint|Trace ties|Trace|Box|Gain|Omit trace|Omit gain|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|q1-4|10|3|0|0.700000|0.500000|0.200000|0.742115|0.242115|
|q13-2|2|1|0|1.000000|0.500000|0.500000|0.724468|0.224468|
|q13-3|10|2|0|0.700000|0.500000|0.200000|0.742115|0.242115|
|q15-1|2|1|0|0.500000|0.500000|0.000000|0.753880|0.253880|
|q15-2|4|1|0|1.000000|0.500000|0.500000|0.724468|0.224468|
|q2-1|5|2|1|0.900000|0.500000|0.400000|0.730351|0.230351|
|q2-3|1|1|0|1.000000|0.500000|0.500000|0.724468|0.224468|
|q20-1|88|9|1|0.823864|0.500000|0.323864|0.734829|0.234829|
|q20-2|52|6|5|0.413462|0.500000|-0.086538|0.758971|0.258971|
|q20-3|90|10|5|0.505556|0.500000|0.005556|0.753553|0.253553|
|q20-4|276|18|5|0.653986|0.500000|0.153986|0.744822|0.244822|
|q20-5|190|16|8|0.589474|0.500000|0.089474|0.748617|0.248617|
|q20-6|170|11|6|0.511765|0.500000|0.011765|0.753188|0.253188|
|q3-4|1|1|0|1.000000|0.500000|0.500000|0.724468|0.224468|
|q4-3|1|1|0|1.000000|0.500000|0.500000|0.724468|0.224468|
|q5-4|1|1|0|1.000000|0.500000|0.500000|0.724468|0.224468|
|q7-1|4|1|0|0.500000|0.500000|0.000000|0.753880|0.253880|
|q8-2|28|3|3|0.517857|0.500000|0.017857|0.752830|0.252830|

## Descriptive strata

Trust is ordered by the kept site, then the omitted site. At each site both adjacent letters have the same trust code here. No eligible between-word case. Each row weights its represented sheets equally. Strata overlap in sheets.

|Stratum|Sheets|Pairs|Trace ties|Trace|Box|Gain|
|---|---:|---:|---:|---:|---:|---:|
|all|18|935|34|0.739776|0.500000|0.239776|
|class/within|18|935|34|0.739776|0.500000|0.239776|
|split/train|13|477|12|0.754713|0.500000|0.254713|
|split/validation|8|458|22|0.668089|0.500000|0.168089|
|trust auto-checked / auto-checked|5|9|0|0.700000|0.500000|0.200000|
|trust auto-checked / auto|1|4|0|1.000000|0.500000|0.500000|
|trust auto-placed / auto-placed|10|851|28|0.626413|0.500000|0.126413|
|trust auto-placed / owner-answered|2|21|0|0.187500|0.500000|-0.312500|
|trust auto-placed / owner-traced|1|5|0|1.000000|0.500000|0.500000|
|trust auto / auto-checked|4|10|1|0.850000|0.500000|0.350000|
|trust auto / auto|2|2|0|1.000000|0.500000|0.500000|
|trust owner-answered / auto-placed|3|25|4|0.537879|0.500000|0.037879|
|trust owner-answered / owner-answered|1|1|0|1.000000|0.500000|0.500000|
|trust owner-traced / auto-placed|2|7|1|0.250000|0.500000|-0.250000|

## Outer bounds for unknown membership

These use the [missingness proof](MISSING.md) and the sheet credit totals above. The hypothetical additions can change both numerator and denominator. They do not change the observed decision.

* Currently represented sheets allow 0.409839 to 0.821885 trace credit under the conservative completion envelope.
* All potentially represented sheets allow 0.273226 to 0.881257 trace credit under the conservative completion envelope.
