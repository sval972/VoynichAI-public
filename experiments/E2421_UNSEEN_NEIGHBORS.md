_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2421 | Can a shared neighbor place a new link?


## Locked opportunity


|Panel|Questions|Distinct lexical pairs|Centers|Reused centers|Max degree|Lines|Center-disjoint|Sheets|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|IT local|10018|1312|5286|3806|27|1889|2080|44|
|ZL local|5830|929|3652|2481|24|1558|1427|41|
|IT strict|9844|1287|5227|3763|27|1864|2053|44|
|ZL strict|1609|314|1393|785|14|624|537|27|

Common local keys 3,937 (1,088 disjoint) on 40 sheets, strict 1,102 (416) on 25. All exceed 200/75/15 individually. All 39 disruptions use the original masks, as does pooling. Strict uses new strict fitting counts and admissions. No filtering for path availability.

## Prediction

In each of five assessment folds, fit directed word-to-clue incidence C on the other four whole-sheet folds. A neighbor to the right contributes one right edge and its reverse one left edge. All intact adjacencies including edges count. With row sums r and column sums d, p(c)=d[c]/Σd. Use

    T(w,c)=Σu,z C[w,u]/r[w] × C[z,u]/d[u] × C[z,c]/r[z]
    Q(w,c)=(T(w,c)+p(c))/2.

Each step sums to one on its support, so both T and Q are normalized. Direct replacement of T by C[w,c]/r[w] gives p(c)/2 on every retained link to either choice. The same positive factors occur once on each side, hence exactly half. A direct link invalidates intake. Score the two assignments by products of Q, including repeated clues, normalized between those two products. Save signed log2 odds for the sorted candidate order before consulting assignment labels. Use double precision, compensated sums and a 1e−12 numerical tie band for odds, changes and disruption comparisons.

Pool columns by direction, width and both end letters, recomputing all normalizations while leaving rows separate. For each disruption permute whole normalized row profiles in the last step alone, preserving column prior, first steps and row bins. Use the [frozen seeds and diagnostics](../reports/unseen/DIAGNOSTICS.md), CASE native/Latin/Gothic, VIEW IT/ZL, ARM local/strict, FOLD 0–4. No other predictors. [Walk](../tools/unseen_walk.py) sees only counts, surviving clues, options and seed. [Driver](../tools/unseen_run.py) seals a prediction block with binding before writing any labels. The separate check reconstructs the fitting matrix, all questions and degrees directly from the slots and checks rational path sums on up to six evenly spaced offers per fold. Independent [readback](../tools/unseen_verify.py) checks sheet weights, losses, summaries, movement and decision including all 39 disruptions.

## Interpretation and execution

Within sheet use the inverse maximum of the two retained endpoint degrees and normalize to one. For diagnostic subsets restrict these same weights and normalize again by represented sheet. Average sheets equally. Credit ties ½. Use paired true log2 gains over half, pooled and each disruption. Report fixed prediction 95% ranges (2,000 whole-sheet resamples with replacement, seed prefix as above ending at ARM followed by /bootstrap, sorted indices 49 and 1949), sheet and gathering deletions, ties, zero-path and concentration diagnostics. False pairing clues count equally in zero-cell denominators. A pass needs both local views at ≥55%, ≥.01 bits against both equal and pooled, both gains positive after every single-sheet deletion, ≥38/39 disruption wins and actual movement in every fold. Strict, common sites, frequency and readability are descriptive. A miss closes this method. Only a full pass goes back for a future independent assessment. No grammar, language, meaning or rating inference. No confirmation.

[Tests](../tools/unseen_check.py) cover normalization, reversed or missing links, all four presentation orders and a high-frequency bridge. [Rehearsal](../tools/unseen_rehearsal.py) verifies all five invented folds and swapped held answers. Known-answer inputs and outcomes gave 3,903 correct and 97 ties on planted links. No tied case had a path. No rival met the partial screen. No changes in response.

After guard, run `python -I -B -S tools/unseen_run.py native once` and separately Latin and Gothic in place of native. Local-only evidence, estimated <150 MiB total and 10 minutes per source. Stop affected branch on integrity failure. Only a genuine interruption permits resume in place of once with the same frozen files and completed prediction blocks retained. Recheck with `python -I -B -S tools/unseen_verify.py native` or corresponding language. No remote action.
