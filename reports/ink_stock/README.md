_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Stage I · Finding pages and interpreting small counts


**20 disjoint IT pairs are possible, 17 with paired catalogue references, zero independently localized by this evidence.** The previous 16 was conditional on a different, confirmed subset. All 530 documentary pairs were eligible for this inventory, no selection or measurements.

## Reference reconciliation

After the initial bounds the full assignment authorized [checking existing catalogue metadata](../../tools/ink_catalogue.py). The pinned 502adcf4…518f5 catalogue was used only for uniqueness, descriptive identities and dimensions at approved simple labels. Results. Unique references cover 82 of 97 incident faces, 418 of 459 lines and 573 of 627 sites. Thirteen composite/panel labels and two unresolved plain labels remain. Both sites have a reference for 433 pairs involving 534 distinct sites, one for 92, neither for five. At most 17 can avoid sheet reuse, also with distinct strings. These tighten the label-only bounds. The distinction between a catalogue match and the correct physical location still governs.

[E1274](../E1274_SINGLE_CUT_PHYSICAL_REPORT.md) recognized rows using surrounding text but the margins did not support a robust comparison. [E2192](../E2192_PHYSICAL_SPACING_REPORT.md) could not deliver the display. [E2214](../E2214_FULL_ROW_PHYSICAL_BOUNDARY_REPORT.md) overcame delivery on part of its panel but could not assign every flank and internal control. [Room geometry](../GALLOWS_ROOM_FEASIBILITY.md) concerned a different word-level frame with very few verified repeats. In [E2417](../E2417_TRACE_DECISION.md) inherited parent boxes tied and the letter placements ranked the recorded choices. This cannot certify a second, independent source. See [the audit](capacity.md) for the provenance chain. No old trial inputs were consulted.

## Sign planning, no native responses

[Original non-tie law](plan.md) · Exact outputs · [Additional fixed rule](fixed.md) · Exact outputs. Define k(n) as the smallest win count whose fair inclusive tail is at most .05. There is no attainable count below five. Minimum fair probability is 2^−n. With independent binary win chance p the call probability sums choose(n,j)p^j(1−p)^(n−j) over j≥k. The jumps at 15, 17 and 19 arise from integer cutoffs. No automatic threshold decision is being proposed.

|n|k|Fair|.65|.80|.90|
|---:|---:|---:|---:|---:|---:|
|14|11|.02869|.22050|.69819|.95587|
|15|12|.01758|.17270|.64816|.94444|
|16|12|.03841|.28921|.79825|.98300|
|17|13|.02452|.23484|.75822|.97786|
|18|13|.04813|.35500|.86708|.99358|
|19|14|.03178|.29676|.83694|.99141|
|20|15|.02069|.24540|.80421|.98875|

When evaluating only agreed non-ties, let u and v be unconditional probabilities of a retained positive and negative. Given m retained, use u/(u+v) and k(m). Before filtering, average over m distributed binomial(n,u+v). This can reward selection. With fair true signs, perfect correctness when retained, but .9 versus .5 agreement, retained positive chance is 9/14. At 16 retained signs, probability of passing is .269. Starting with 16 allocations and independent .9 availability per endpoint and .1 ties gives .106. Under .95 versus .60 observer accuracy, independent conditional on direction, retained positive probability becomes (.95²+.40²)/(.95²+.40²+.05²+.60²)=.746. The analogous probabilities are .614 and .266. Reversing the accuracy asymmetry gives .254 positive probability. Neither sheet separation nor identical instruments guarantees fairness.

**Fixed rule.** Eligibility precedes the judgments. Stop if fewer than 14 eligible or more than two disagreements. Within eligible n count all zero means and unresolved disagreements against a win. With magnitudes, compare the arithmetic mean of signed differences to zero. A nonzero discordant mean can win but still consumes a disagreement. From 16 with .8 underlying wins, removing two before eligibility gives .698 power at k(14)=11. Keeping two as non-wins gives .448 at k(16)=12. Three disagreements stop either way.

Illustration for **16 allocated**, .9 availability per exposure, .1 ties. Columns show the probability of clearing both stops, making a positive call with the full rule including stops, the same if dropping disagreements and ties from the denominator after both stops, and those last two probabilities conditional on clearing the stops. Equal magnitudes. Symmetric means .9 observer accuracy either direction. Shared book replaces both observers' signs by one common fair sign across all non-ties in one book in five.

| True win | Errors | Survive | Full | Agreement | Full given survival | Agreement given survival |
|---|---|---:|---:|---:|---:|---:|
|.50|Symmetric|.2243|.0006|.0060|.0026|.0269|
|.50|Directional|.0917|.0060|.0352|.0653|.3838|
|.50|Shared book|.2574|.0377|.0438|.1464|.1702|
|.80|Symmetric|.2243|.0355|.1249|.1581|.5571|
|.80|Directional|.2361|.1014|.2142|.4296|.9070|
|.80|Shared book|.2574|.0656|.1389|.2548|.5398|

Even the full procedure can exceed .05 before conditioning. For 20 assigned, the shared-book fair case gives .0919. Independent shared errors within pairs are different. With 16 assigned and .80 true wins, copying one fair sign independently in a fifth of pairs gives .0250 full power. With symmetric independent errors, making the first instrument twice as large raises .0355 to .0636. Giving the positive instrument twice the magnitude raises it to .0957. Such changes do not improve the sign judgments. Common acquisition, hand, material, conventions and training can couple losses across nominally disjoint sheets.

The two implementations check fair thresholds by brute force through ten signs, enumerate exposure and observer states, verify retained power against a multinomial sum and the fixed model against independent conditioning on discordances and ties. Five-case exhaustive checks validate the fixed recursion. Fixed outputs use triples (pass stops, full call, agreement call) for eligibility and allocation respectively. No view, human or historical input entered these laws.

Read-only from project root:

```powershell
python -I -B tools/check_development_groups_20261220.py
if ($LASTEXITCODE) { throw 'scope' }
foreach ($step in 'stock test','packs verify','audit','exposure check','catalogue check','sign verify','fixed verify') {
    $parts=$step.Split(' ')
    python -I -B -S ("tools/ink_"+$parts[0]+".py") @($parts | Select-Object -Skip 1)
    if ($LASTEXITCODE) { throw $step }
}
```
