# How many spellings need long sequences?

**With at most 22 fixed outputs, at least 129 of the 1,733 agreed literal spellings require four or more units or cannot be produced.** Counting sequences alone allows all types by three units. If all types are possible, even the shortest choices require at least 4,800 units in total, 129 above counting. With 44 outputs at least 107 spellings need more than two and 63 need more than three, counting missing types in either case.

These are consequences of the [published E2389 widths](E2389_THREE_STOCK_DECISION.md), [Hand 3](E2393_PRIVATE_HAND_STOCK_DECISION.md) and [exception argument](STOCK_EXCEPTION_COROLLARIES.md). No underlying data, certificates or private outputs entered this arithmetic. The result applies to distinct types only, one vote per type. It predicts neither word frequencies nor language.

## Agreed literal types

A book has at most K distinct nonempty written outputs. Each word is assembled internally, with unlimited reuse. The minimum number of units for a word is its shortest parse length. The last two columns mean that at least the indicated number of types exceed s or are absent. Totals and means require full coverage. The exact mean bound is the total divided by 1,733. Displayed means are rounded.

| K | Counting total | Combined total | Extra units | Mean | Last positive s | Types above s |
|---:|---:|---:|---:|---:|---:|---:|
|2|15304|16074|770|9.2752|17|4|
|4|8586|8869|283|5.1177|8|46|
|6|6805|7003|198|4.0410|6|81|
|7|6470|6732|262|3.8846|6|40|
|8|6268|6440|172|3.7161|5|58|
|20|4759|4894|135|2.8240|3|135|
|22|4671|4800|129|2.7698|3|129|
|24|4575|4698|123|2.7109|3|123|
|26|4471|4588|117|2.6474|3|117|
|44|3422|3592|170|2.0727|3|63|

For example with K=8, use {0,2}, {0,2}, {0,1}. The sums include 1 through 5. Role sizes are at most 65, 65 and 9 including empty. Even after any one type deletion, width 66 is required. Thus with width 65 we could add another 56 exceptions whole to the third role. Losing at most 57 types would contradict the width floor. Hence at least 58 types are longer than five or absent.

## Why the bounds work

For threshold s let e(s) count types with shortest length greater than s, including infinite lengths. For T required nonempty spellings e(0)=T. Through length s there are at most K + K² + … + K^s different nonempty strings. Colliding sequences only weaken this ceiling. Allowing erasure emissions adds no nonempty output beyond those available by dropping them. Restricting legal source sequences cannot produce any extra outputs.

For any finite nonnegative length sets I,J,H whose sumset covers 1 through s, form each role's stock from all codeword sequences of its specified lengths. Every short parse can be split after the appropriate numbers of whole units. Zero costs one place and provides empty. Any one length i costs at most K^i places. Free recombination can create surplus words, which is allowed. No assumption on uniquely decodable messages, output lengths or the segmentation selected for another occurrence.

Take a published width floor L after **any** d type deletions. Only use triples with all three cost ceilings below L. Delete d long or missing types (if e≤d delete all of them and any others, an immediate contradiction). At width L−1 distribute additional missing words whole into remaining places. A receiving role requires empty in both other roles. If two or more roles receive, all three require empty. Pay for a missing empty only where needed. With R places usable this way, even e=d+R would fit, so e≥d+R+1. Take the maximum over these arguments and counting, without summing overlapping demands for the same s.

**Exhaustion certificate for this construction.** To cover 1, two sets must contain 0 and the third 1. Relabel the roles accordingly for this symmetric width argument. Let m be the largest integer with K^m<L. Any larger exponent alone reaches L, and a total length above 3m is impossible for these sets. Enumerate every nonempty subset of 0 through m with cost <L. For each exact pair sumset of the first two sets keep only their largest combined slack A at L−1, since both already include empty. If the third has slack B and includes empty, R=A+B. If it lacks empty and B=0, R=0. Otherwise R=B+max(0,A−1), including the option of filling only the third. Thus no discarded pair can improve a bound. Find the longest consecutive prefix of positive sums and propagate its credit to every smaller s. Count up to the first threshold where both families give zero, checking all remaining length-set credits are zero. This optimizes the specified length-set and whole-exception construction only. It does not exploit particular output collisions or more general covers.

For complete coverage, summing e(s) from zero counts each shortest unit once per threshold below its length. The inequalities hold simultaneously for every book even when the maximizing sets differ. For incomplete coverage retain the separate long-or-missing counts. A missing word cannot be charged as a recovered length.

## Comparisons

Additional units above counting, conditional on covering the respective distinct inventories. H3 has 883 types. Caesar and Vitruvius each have 1,733 in the exact historical context panels. IT and ZL have 1,829 and 1,818. A star requires outputs to be sequences of whole established compound units with **no cuts inside a compound**. No pooling. All counts, means, thresholds and tail vectors.

| K | Caesar | Vitruvius | H3 | Agreed* | H3* | IT | ZL | IT* | ZL* |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|2|4850|7460|543|794|564|858|860|884|906|
|4|2028|3592|202|292|208|316|318|327|334|
|6|1348|2845|195|204|204|220|220|226|232|
|7|1445|2039|0|271|128|296|296|305|314|
|8|1351|1945|0|178|0|194|196|202|206|
|20|529|727|85|138|88|146|146|149|152|
|22|523|721|79|132|82|140|140|143|146|
|24|517|715|73|126|76|134|134|137|140|
|26|511|709|67|120|70|128|128|131|134|
|44|958|1354|70|176|76|192|192|198|204|

Hand 3 has no improvement at K=7 or 8 in literal units and none at K=8 in compound units. A bound on one panel cannot replace another. In particular, the [483-line comparison](E2392_BOUNDARY_STOCK_DECISION.md) used a smaller roster.

## Checks, priority and limits

The [reproducible calculation](../tools/stock_length_tails.py) uses only numerical constants transcribed from the reports. Run `python -I -B tools/stock_length_tails.py`. It checks all winning triples by enumerating possible receiving roles and explicit sumsets. Independent tiny enumeration compared 3,474 triples including equality and one-role padding, and checked 14,112 tail inequalities on short binary examples including ambiguous parses and erasures. Single-letter demands provide larger checks. The first 315 or 1,154-token conditions from unrelated work play no part here.

The earlier [savings](FIXED_STRING_SAVINGS.md), [price](STRING_PRICE_INVENTED.md) and [inverse-code](E569_INVERSE_CODEWORD_AND_DECODABILITY_REPORT.md) questions concern retaining literals, interval costs or unique decoding. The [observed-margin alternatives](E2391_STOCK_MARGIN_DECISION.md) and [occurrence proof](E2389_OCCURRENCE_ROBUSTNESS.md) do not give these short-parse tails. A same-panel lower bound from distinct first signs, last signs, compulsory singletons or count rank could already exclude a small K. A known ceiling on total written units across distinct types could also contradict a total here. I found no such exact matched counts in the published panel reports consulted. An alphabet's size alone is insufficient as a lower bound, since one output can contain multiple signs. Counts from other lines or the separate zodiac subset do not transfer. No feasibility conclusion is drawn at any K.

The exclusions concern claims of uniformly short representations or insufficient total units. The largest gains for very small K may be conditional on impossible premises. No new measurement, access request or change to the fixed-string comparison follows.
