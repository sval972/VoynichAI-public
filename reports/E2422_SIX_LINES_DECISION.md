_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2422 | Same-position agreement across six recorded lines

**Closed on 21 December 2026.** Both readings gave only about one third of a percentage point of extra agreement, against a required three points. Removing one sheet or gathering could reverse either estimate. End this comparison without advancing to a forecast. The data do not rule out other kinds of local repetition.

[Registration and rules](../experiments/E2422_SIX_LINES.md) · [Prior work and control plan](six_lines/PLAN.md) · [All estimates and omissions](six_lines/tables.md) · [Mathematics, advances and invented forecast](six_lines/IDENTIFICATION.md)

## What we measured

For each group of six consecutive ordinary lines within a recorded paragraph, compare the same character index with an index shifted one sign in either direction. Repeat with the two lines in the opposite order. Use the common shortest length, leaving four positions off each end of the anchor range. Ignore word spaces. This measures correspondence in the written records. Equal indices do not locate ink.

Call the excess above displaced agreement H. Combine the values at separations of one, three and five rows as D = h1 − 1.5 h3 + .5 h5. The [fixed weights](../experiments/E2422_SIX_LINES.md) cancel expected agreement under independent linear changes in sign preferences, even with different trends on alternating lines. Average all overlapping windows within sheet and give each sheet equal weight. Keep the two transcriptions separate. The comparison was exploratory throughout.

|Result in percentage points|IT|ZL|
|---|---:|---:|
|Adjacent H|+.637|+.276|
|Three lines apart H|+.236|−.354|
|Five lines apart H|+.095|−.927|
|**D**|**+.331**|**+.343**|
|Same weights without displacement correction|−.187|+1.712|
|95% fixed-sheet resampling range for D|−2.775 to +3.379|−5.233 to +4.814|
|D after deleting one sheet|−.372 to +.928|−.670 to +2.493|
|D after deleting one gathering|−.339 to +1.331|−1.359 to +2.493|

Both views met the required ordering h1 above h3 and h5. Both missed the size and stability requirements. IT also missed the positive unshifted contrast. Of the individual D values, IT had 211 positive, two zero and 212 negative windows, 19 positive sheets of 33 and nine positive gatherings of 13. ZL had 45 positive, one zero and 53 negative windows, six positive sheets of 13 and four positive gatherings of seven. No individual sheet or gathering estimate was zero. D remained positive under 30/33 and 9/13 sheet deletions and 11/13 and 5/7 gathering deletions respectively. The resampling ranges from 2,000 whole-sheet draws include zero and three points in both views. They describe variability over the available sheets. Shared gatherings and editorial choices limit interpretation.

## Opportunity and exposure


|From geometry|IT|ZL|
|---|---:|---:|
|Ordinary records / E2420 accepted / ≥24|2,978 / 2,491 / 2,258|2,979 / 1,924 / 1,732|
|Runs / runs with at least six rows|560 / 98|721 / 38|
|Sliding / disjoint windows|425 / 129|99 / 40|
|Sheets / gatherings|33 / 13|13 / 7|
|Distinct contributing rows / used six times|915 / 140|289 / 10|
|Distinct rows with spacing waiver|0|131|
|Windows with any spacing waiver|0|94|
|Interior indices / disjoint only|14,673 / 4,420|3,197 / 1,342|
|Windows in gatherings 13 and 20|167 and 103|60 and 14|
|Largest sheet window count|67|25|

|Descriptive subset|IT windows / sheets / D in points|ZL windows / sheets / D in points|
|---|---|---|
|Original TRAIN|323 / 24 / +1.247|62 / 10 / −1.635|
|Released VAL|102 / 13 / −2.126|37 / 4 / +4.643|
|Disjoint at offsets 0, 6, …|129 / 33 / +1.063|40 / 13 / +2.247|
|Common six addresses|99 / 13 / −.822|99 / 13 / +.343|

All ZL windows share recorded addresses with IT. The minimum lengths agree in 85 windows, with 3,193 indices in the intersection. Each view retains its own minimum. A common address guarantees neither equal sign divisions nor independent evidence. A sheet can span original splits. Overlapping windows can share five lines. None of these subsets replaces the original decision.

## Known answers and strongest objection

We generated all distinct artificial rows once per draw on the two layouts, preserving overlap. The table gives mean D ± sample SD in points, then the number passing the entire screen in 20 draws. [Per-law diagnostics and seed records](six_lines/calibration.json).

|Law|IT|ZL|
|---|---:|---:|
|Stationary|−.17 ± 1.12 · 0|+.07 ± 1.27 · 0|
|Opposite affine drift|−.01 ± 1.30 · 0|+.39 ± 2.15 · 0|
|One shared template per run|+.51 ± 1.43 · 0|+.19 ± 1.70 · 0|
|10% sequential persistence|+7.79 ± 1.06 · 20|+7.32 ± 2.01 · 20|
|Abrupt change, diagnostic|+6.23 ± .65 · 20|+6.81 ± 2.11 · 19|

The required calibration passed before registration, with at least 16 persistence calls and at most one for each of the first three laws in each view. Approximate 95% Wilson intervals for 0, 20 and 19 passes are 0–16.1%, 83.9–100% and 76.4–99.1% respectively. Small fixed examples do not certify general detection rates. Abrupt independent changes fooled the comparison almost every time. Expected jump bias alone was +6.00 and +7.34 points. In addition, preassigned random blocks give the entire same observable distribution as sequential persistence. No interpretation about writing actions, physical alignment, meaning or language follows.

## Audit and stopping point

Planning lock 781ae33bfd, registration and code lock 0e8d17f5f2, single terminal run 55c08f24eb. The E2412 indexed development projection and checked source order reproduced the frozen layout. Only the verified windows contributed to sign counts. The driver checked segment concatenation against the independently stripped recorded field. Two implementations agreed on all nine pairs, same and four displaced counts in every window, lag components, weighted totals, omissions and decision. The independent readback also checked the resampling ranges. Counts · [Audit](six_lines/audit.json). The one attempt is spent. No other study scores, protected groups, images, historical holds or reviewer actions.

**Readback only.** Stop on any failed command. Never repeat the once command.

    python -I -B tools/check_development_groups_20261220.py
    python -I -B -S tools/six_run.py verify
    python -I -B -S tools/six_tables.py check
    python -I -B -S tools/six_centers.py check

