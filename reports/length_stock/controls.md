# S–T · Does the rule flag a length relation in invented records?

[Freeze](ST.md) · [Whole-stream controls](../../tools/length_wrap.py) · [Fixed graph controls](../../tools/length_design.py). 22 December 2026. S frozen efebb2dade, T code 91f48991be. No recorded outcomes.

## S · Same ordered words, different lines

Each cell gives the mean signed contrast ± book SE, mean eligible pairs, then books retaining a positive/negative sign through all five omissions. Forty independent books per row of the table. All had support under every reflow and deletion. Shared draws within a row.

|Filler and frequency|External word counts|Free gaps|Paid gaps|Compressed|
|---|---|---|---|---|
|Short equal|.0126±.0011 · 321 · 33/0|−.0019±.0014 · 286 · 4/10|.0056±.0013 · 264 · 16/3|.0009±.0015 · 271 · 12/6|
|Short ranked|.0099±.0014 · 530 · 23/1|−.0007±.0015 · 444 · 7/6|.0055±.0018 · 412 · 15/1|.0069±.0014 · 451 · 17/2|
|Long equal|.0051±.0005 · 870 · 34/2|−.0001±.0006 · 855 · 6/7|.0023±.0006 · 773 · 18/4|.0012±.0005 · 833 · 13/5|
|Long ranked|.0046±.0005 · 1052 · 30/0|−.0007±.0007 · 1002 · 10/11|.0023±.0006 · 859 · 17/5|.0001±.0005 · 936 · 8/7|

**0/40 in every cell** reached +.05 with positive omissions or −.05 with negative omissions. Wilson 95% interval 0–.088 per cell. Whole-book values ranged −.0251 to +.0307. Every signed result, support count and deletion in gathering order 0–4 followed by full, retained in wrap-*.json (one book per line). The window can straddle unintended word combinations too. Counting a fixed number of words lets a split use an extra slot while keeping its letters unchanged, so it can reduce total letters per row. This mechanical effect survives repeated omissions. A second exact example uses free width nine with nine-letter guard words on both sides of eight letters plus one singleton. A fair split of the eight at four yields three tokens, a join two. The middle line always fits, but only the split survives. Against a 17-letter partner with enough other words and an independent fair division, expected admitted contrast at that center is +.5. The tested simulations cannot bound all such effects. The verifier enumerated every break set for all 243 five-word toy streams under all four rules.

## T · One simulated decision per recurring site

The invented choices have context, sheet and row dependence. For coefficients c from R and fixed random effects the mean is the sum of c times logistic probabilities. The same site contributes the same binary value to every incident pair. Direct pair differences averaged over cells and classes agreed with both matrix calculations within 1e−11 on full and all deletions. A tiny exhaustive Bernoulli calculation verifies the conditional expectation. Each entry is mean realization / mean conditional expectation, then number clearing .05 and every positive deletion.

|Coupling and mechanism|IT|ZL|Joint / 40|
|---|---|---|---:|
|Shared, baseline|−.0014 / −.0007 · 0|−.0010 / .0019 · 0|0|
|Shared, edge|.0180 / .0199 · 3|.0218 / .0244 · 4|0|
|Shared, planted|.1725 / .1749 · 40|.1720 / .1739 · 40|40|
|Independent, baseline|−.0045 / −.0025 · 1|.0016 / .0028 · 2|0|
|Independent, edge|.0150 / .0179 · 4|.0243 / .0249 · 7|1|
|Independent, planted|.1696 / .1722 · 40|.1735 / .1734 · 40|40|

The independent ZL edge case had eight raw positives, seven surviving deletions. Otherwise raw counts agree. Joint Wilson 95% ranges 0–.088 (zero), .004–.129 (one), .912–1 (40). Thus both **numerical joint screens pass**. The planted effect is large and the position rival narrow. These trials do not establish sensitivity at .05 or low false alerts under arbitrary edge laws. See [R](R.md) for selection. Saved controls only, no release or recommendation to measure from T alone.

Read-only checks from root use `python -I -B tools/length_design.py check paired` and the same with `independent`. For S use `python -I -B -S tools/length_wrap.py read short-equal` and replace the final argument by short-ranked, long-equal or long-ranked. No held reruns.
