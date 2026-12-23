_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Did averaging hide a difference between the two generated controls?

18 December 2026 • **It can. Whether it did on the old layouts is unknown.** In one invented two-triple example the greatest possible difference in call rates between the controls is 35.2 percentage points using the positions, 22.1 with the three old averages and 4.9 with the local advantage alone. Other layouts with the same counts have exactly zero separation. The decisive missing information is which paragraph-relative positions recur.

This is an internal analysis of two artificial mechanisms. The [3 December decision](GC_COMPULSORY_CUTS_AND_PARAGRAPH_SCALE.md) stands. No manuscript outcome, paragraph location, keyed offer, other reading's answer, pilot file or database was inspected. Nothing here is evidence for a four-line cycle in the manuscript.

## What the program actually samples

Final generator and enrollment, functions mask, families, roster and simulations. [Reader dependency](../tools/reader_vote_address.py) supplies the read-only connection and sheet spans. Neither was imported or run.

* The old projection visited development groups outside the three exclusions. On each side it used numbered rows in order. Gaps, a missing view, a non-prose role or disagreeing start/end flags reset the paragraph. Both roles must be P0/P1, but they need not be identical subtypes. An agreed start supplies the current paragraph number p. An end row contributes before closure. A structurally continuous but ineligible row can consume a line number without offering tokens.
* In each witness independently, a strict eligible word with exactly one qualifying bench and one of the two following vowels gives a template with that choice erased. Other tokens keep their place as nulls. Pages need two paragraphs with at least two families each. Family components pool the two bench variants and link masked forms by one edit. Greedy sorted targets take an unused different-family same-paragraph predictor on another row, then a predictor from a different paragraph with the identical masked predictor template and start/end role. Triples (t,a,b) are token-disjoint, including across triples within each reading. Paragraphs, sheets and normalized positions can repeat. Role and template matching do **not** require equal positions.
* Both final arms give each (page,p) an independent fair source bit s. Its probability of a one is r₀ = .16 or r₁ = .68. In **paragraph**, each token draws afresh conditional on its source. In **copy**, let k = ((line−p) mod 4, zero-based word index). The first visit to (page,s,k) draws a bit with probability rₛ. Every later visit returns it exactly. k is visible in a full layout, s is hidden. Word, template, family and role are absent from this key. Matching k on different pages never shares a draw.
* With N calls and P occupied paragraphs in one simulated panel, paragraph makes P preference choices and N Bernoulli draws. Copy evaluates the random default of Python's setdefault **N times**, retains P choices and makes D Bernoulli draws, one per occupied hidden key. Ignored draws change the seeded stream. The laws below assume ideal independent random draws, not reproducibility by aligning random-number calls. The preliminary copy arm instead drew fresh outcomes with preferences assigned by two-line block. Neither page-only control has the paragraph law.
* The old comparison averaged indicators t=a, t=b and the target bit within sheet, then equally over sheets. It used 200 generated panels per arm to set centers, pooled scales and the largest rival 190th ordered local-advantage value. A strict exceedance called paragraph. In 400 further draws the detector called 28 IT and 38 ZL paragraph panels versus 21 and 20 copy panels. The four-way standardized nearest-center decision also used only three averages. A poor decision at that threshold does not measure optimal distinguishability.

## Coupling, support and probability

Use the same paragraph choices in both arms. Give copy the first fresh bit at each hidden key. If no hidden key repeats, the full panels coincide. Conditional on the choices, a key visited m times has probability h(m,r) = r^m + (1−r)^m of all fresh bits agreeing. Thus total variation (TV), the best possible difference in event probabilities, is bounded by

**TV ≤ 1 − E[product of h over occupied keys] ≤ Pr(any hidden collision).**

Equal-prior optimal accuracy is (1+TV)/2. With W visible pairs at the same k within a paragraph and A between paragraphs on a page, expected colliding pairs are W+A/2. A further union bound is TV ≤ .352 W + .176 A. The fresh disagreement rate conditional on sharing one source averages 2r(1−r) over both sources, giving .352. Two different paragraphs agree in source with probability 1/2. Across pages add only for a union bound, or multiply independent no-event probabilities. A single repeated k already makes the two laws different by the corresponding two-site marginal. Without one they coincide.

For **collision opportunity**, connect paragraphs sharing k, with loops for within-paragraph repeats. Avoiding every collision requires a proper two-coloring. The probability of avoiding them is zero for a loop or odd cycle, otherwise 2^(components−P) including isolated vertices. Two links between the same paragraphs do not give two independent chances. A cell seen in u different paragraphs uses an expected 2(1−2^−u) source draws.

For **observed feasibility**, instead connect paragraphs only where the two bits at a shared k **differ**. A loop or odd cycle excludes perfect copy. Conversely, any proper coloring assigns the two sources consistently. Then every occupied hidden key has one well-defined bit and both values have positive probability. Equal bits do not force equal sources. Even three paragraphs on a single cell with both values need not conflict fatally. A triangle can arise from three different shared cells, each with opposite bits. In the invented triangle a collision is certain, yet only 11.50% of fresh panels rule out perfect copy. Exact TV is 25.74%. Flipping any one bit of the contradictory six-bit example repairs it.

For likelihood, average over all 2^P source assignments with equal weights. Multiply rₛ for ones and 1−rₛ for zeros once per observation under paragraph, once per occupied hidden key under copy, assigning zero to contradictions. Multiply page laws. Coloring alone does not give likelihood. Shared biases couple even different positions within a paragraph. Equal likelihood supplies no preference. A missing outcome contributes no constraint if missingness is ignorable. An unknown address must not be assigned a convenient cell. A hard exclusion with uncertain addresses requires contradiction under every allowed completion. The counter refuses incomplete addresses.

## Information lost by pooling

For the expected old within-minus-away statistic, fresh has .648−.5128 = .1352. Copy adds **.352 times the share with k(t)=k(a) minus .176 times the share with k(t)=k(b)** under the same sheet weights. Cross-triple collisions can change the distribution without moving this mean.

One invented sheet has two triples. Paragraphs P,Q and their (offset,slot) values in t,a,b order are

* P(1,0), P(2,0), Q(3,1)
* P(3,0), P(5,0), Q(2,1).

All can be body rows with distinct eligible families for the targets and matching donor templates. Only t₁ and a₂ share a hidden key. Outcomes 000 / 011 and 011 / 000 have the same three averages (½,½,0). Both have fresh probability .01030610944. The first is impossible under copy, the second has probability .016062464. Enumerating every outcome gives the following equal-prior ceilings.

| Observation | TV | Optimal accuracy |
|---|---:|---:|
| All six located bits | .352 | 67.6% |
| Three averages | .22117376 | 61.058688% |
| Local advantage | .04932096 | 52.466048% |

The first test guessed .176 for the middle TV and failed. Enumerating the entire hidden source tables including unused bits independently verified the larger value. Changing the period to five removes the one repeat. The proofs apply to any **fixed** address partition. An unknown period long enough can avoid within-paragraph repeats, though different paragraphs can still share offsets. Giving every phrase occurrence an independent table while retaining the same paragraph bias and never revisiting a cell reproduces fresh exactly. Giving only each paragraph a private table removes cross-paragraph reuse alone. A new independent preference at every site would also remove paragraph dependence and is a different model.

**Fragility.** A single mistaken bit can create or repair the only conflict. With independent flips at rate ε, a repeated pair from copy conflicts with probability 2ε(1−ε). At an illustrative 1% this is 1.98%, rising to 13.06% for at least one of seven disjoint pairs. With arbitrary errors, the minimum number of flips to fit is the minimum over source assignments of the sum of minority counts at their hidden keys. Two disjoint within-paragraph disagreements survive one bad site as evidence against a perfect underlying table with at most one error. A phase or indexing mistake moving many cells is outside that guarantee.

## What the old counts establish

The unchanged closure tree 5c794c33c7c7db5caaf7083d215d52c76b6ff346 pins the generator e72970a13ac35fe763adf42e32f95be14405d4d8, reader dependency 27bab6e2939e7ccb7198068c85be2319e16fbe77, report 3af4cece2d3a88c185ad416934dc1d11813141d7 and published final counts ed747a1fd9afd5274ed3ee867167603e6ad8f4fb. The [arithmetic](../tools/paragraph_page_ceilings.py) authenticates that last Git object and uses only the values of per_page, separately. No page identities, cross-reading joins or simulation data enter the calculation. Sheet totals are from the published report.

| Count or separate upper bound | IT | ZL |
|---|---:|---:|
| Candidate / matched sides |86 / 64|65 / 40|
| Candidate / matched sheets |38 / 30|30 / 21|
| Sides with ≥2 triples / odd number of triples |54 / 34|29 / 24|
| Triples / calls |472 / 1,416|128 / 384|
| Max pairs at shared visible positions |26,373|2,598|
| Max within-paragraph pairs W |14,337|1,358|
| Max cross-paragraph pairs A |25,901|2,470|
| Max expected hidden colliding pairs |20,355|1,978|
| Max expected fresh draws saved by copy |1,320|324|
| Max disjoint within-paragraph pairs |691|180|

On a side with t triples let M = choose(3t,2). A paragraph supplies at most 2t tokens. Concentrating them into 2t and t maximizes within pairs by convexity, giving Wmax = choose(2t,2)+choose(t,2). At least t within **paragraph** pairs exist before comparing positions, giving A≤M−t. The expected colliding-pair ceiling is (M+Wmax)/2, not the sum of separate maxima. Every occupied side uses at least two paragraphs, hence at least 1.5 expected hidden draws even if all calls use one visible cell. Disjoint within-pair capacity is at most floor(3t/2), attained in the relaxed two-paragraph allocation. The script checks the incidence bounds against all assignments through three triples. A single triple can already yield a within conflict. A purely cross-paragraph odd cycle needs at least two triples on that page.

These are arithmetic ceilings under unknown row lengths and position multiplicities. Assign every site a different slot to get zero repeats, or place two same-paragraph sites four rows apart at the same slot for certain hidden reuse. The counts specify neither placement. Same-role matching does not fix the slot. No positive lower bound follows for the opportunity, TV or hard-exclusion power. Even 1,416 calls need not imply 1,416 independent observations. The two readings cannot be pooled as independent replications.

## Smallest next decision

A **generated-control-only** check could distinguish information loss from absent opportunity if an authorized custodian can supply the original position partition safely. No such file is established by the old producer. It constructed offers in memory and saved counts. Reproducing totals would not authenticate every original choice. The [present exclusions](DEVELOPMENT_SCOPE_AUTHORITY.md) and later structural guard protect candidate passages on both pilot and final faces. Do not run the old routine.

1. For exact opportunity alone, per anonymous page the custodian needs just incidence multiplicities n(p,k), with page-local arbitrary IDs. Compute W, A, repeated sites, expected draws, the overlap coloring probability and disjoint within pairs. For the expected shift in the old metric also retain only counts of direct t,a and t,b cell coincidences and triples per anonymous sheet. To compare **realized generated** summary distributions later would additionally require the triple roles and page-to-sheet nesting. No reader needs a manuscript outcome.
2. Inside any separately approved boundary, require the original version, split, parsing and offer order, uniqueness of every physical token, paragraph and role checks, strict disjoint triples and matching published denominators. Reject unknowns, drift and missing cells. The original SQL passes strict words to a Python masking function, so rerunning it exposes raw choices inside that process. Masking substitutes the same placeholder for either eligible vowel at fixed segmentation. This protects a direct exchange conditional on eligibility. It exposes membership, remaining context and a bench distinction, which can identify a site. The pilot has different masking, other readings can disagree, and released keys or sparse cells could enable reconstruction. Even projected layout must stay private until an independent scope and leakage check, with no key, template, cell list, sparse breakdown or cross-view link exported. If the exact partition cannot be authenticated or access would reopen protected records, stop.
3. Release separately by reading only aggregate opportunities, denominators, probabilities and gross concentration. Fresh probability of **no within conflict** is the product over paragraphs of the average over the two biases of the product over cells of h(n(p,k),r). Cross conflicts can only increase rejection. For a one-site robustness floor, take floor(n/2) disjoint pairs per cell. Conditional on each paragraph's bias, mismatch counts are binomial with rate 2r(1−r). Mix once per paragraph, then combine independent paragraphs and retain the probability of at least two mismatches. Seven pairs in different paragraphs alone would give 95.2% fresh within rejection with perfect copies. This illustration is no proposed threshold.

