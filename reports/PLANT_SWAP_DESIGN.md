# Can two leaves of one sheet be exchanged? | 21 December 2026

**Descriptive only.** Nine eligible pairs of sides yield five sheet decisions. Losing even one sheet leaves at best 1/16 = 6.25% one-sided resolution. The six-sheet minimum fails before looking at any drawing or spelling. No scoring, replacement eligibility or registration. E2412 remains closed.

[Prior rule](../experiments/PLANT_SWAP_PREPARATION.md) · Guard · [Counter and tests](../tools/plant_swap_support.py) · Exact addresses, exclusions, lengths and distributions

Using the 80 existing herbal sides (41 leaves on 25 sheets), both hands agree under both attribution checks on all retained pairs. Both readings must have local usable words on both sides. Numbers below are IT/ZL usable ordinals, first leaf then second, with no spelling outcomes. A second enumeration of unordered pairs agrees.

|Sheet|Leaves|Recto|Verso|Hand/variety and split|
|---|---|---|---|---|
|q2-3|11,14|57/47 vs 45/40|5/4 vs 58/39|1/A train|
|q3-2|18,23|50/42 vs 72/60|71/59 vs 17/13|1/A train|
|q4-2|26,31|—|89/81 vs 108/87|2/B train|
|q4-4|28,29|4/4 vs 28/22|46/43 vs 4/2|1/A train|
|q6-4|44,45|75/53 vs 86/81|88/79 vs 21/16|1/A validation|

Of 62 unused sides, 18 lack a corresponding face in this field, 38 fail on split alone, four on split and both witness minima, two on ZL alone. These are pair exclusions, including the otherwise usable partner. A missing mate here says nothing about pictures elsewhere. Larger/smaller lengths reach 11.6 in IT and 21.5 in ZL. The [earlier 44-word comparison](PHASE1_HERBAL_WORD_FIELD_ADMISSION.md) exchanged whole sheets of similar composition in 48 arrangements. This one exchanges leaves *inside* sheets. The alternatives cannot be multiplied.

## Resolution before a reader or a model

One simultaneous leaf swap per sheet, both faces together. If m sheets have at least one observed paired face with unequal labels, at most 2^m distinct assignments remain. For m=0 through 5 the best inclusive tails are 1, 1/2, 1/4, 1/8, 1/16 and 1/32. One missing face can already remove the single-face sheet. Losing either leaf removes its whole block. Tied scores may reduce resolution further.

Assume independent invented leaves and sheets, positive chance p, independent side retention t. Each two-face leaf copies its first grade with probability ρ, otherwise draws independently. For one face the information chance is 2p(1−p)t². For two faces double that and subtract the chance of two observed discordances, 2t⁴ times (P11 P00 + P10 P01), using the two-face leaf probabilities. Direct enumeration checks this. Convolving five Bernoulli laws and independently enumerating 32 information patterns give the following chances of even having five informative sheets, in percent. The chance of six is zero throughout.

|p|t|ρ=0|ρ=.5|ρ=1|
|---|---|---:|---:|---:|
|.5|1|15.8203|11.1702|3.1250|
|.5|.8|2.6729|2.1990|1.1479|
|.1|1|.2073|.0847|.0189|
|.1|.8|.0256|.0151|.0069|

These are opportunity scenarios, not power or observed prevalences. Keeping faces together protects against counting repeated faces twice. Sheets can also share a maker, quire or template. If every earlier leaf gets a tall drawing and longer text by convention, the observed order alone can uniquely maximize a length-based match in all 32 assignments. Conditional pairing by hand and split cannot make that order random. Size, placement, available writing area and missing apices could all affect the contrast. A metadata baseline cannot prove exchangeability.

Reproduce with Python -I -B tools/check_development_groups_20261220.py then python -I -B -S tools/plant_swap_support.py metadata. The check subcommand uses inventions only.
