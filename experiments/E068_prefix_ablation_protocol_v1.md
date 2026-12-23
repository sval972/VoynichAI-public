# E068 - Previous-dy prefix branch ablation, v1

Frozen 2026-09-24 before altered generator outcomes. Follow E068 design; no parameter or native-data exploration.

## Intervention and controls

Same E026 pinned30-file Java source, configs, seeds19/55, runtime binary hashes and flags. Insert the E067 observation schema under helper E068Trace. One executable change: guard the existing `j == 0 && previousGroup != null && previousGroup.endsWithDyToken() && rand < 90` branch with `!E068Trace.NO_SPECIAL`. NO_SPECIAL is a public static final boolean read once from e068.noSpecial, false by default. BASE usesfalse, NO_SPECIAL usestrue. The ordinary else ladder uses the same already-drawn rand; no extra random call or prefix probability edit. Strip observation lines and remove only the guard to reconstruct original sources byte-for-byte. Helper logs actual special-branch use; the counterfactual trigger condition remains recoverable from j/state/draw.

Runs: BASE19,BASE55,NO_SPECIAL19,NO_SPECIAL55,NO_SPECIAL19 repeat. Trace enabled throughout. Require BASE raw/generated-only/trace equality to E026/E067 (trace helper names never enter records); repeated NO_SPECIAL raw/generated-only/trace equality. Preserve differing outputs without wordwise causal alignment. Record first differing trace record (must be a P at the initial trigger, with previous rows identical) and first differing generated output line. No synchronization assumption after that point.

## Mechanism endpoints

Copy E067 parser into a new module accepting no_special flag. Actual special must equal trigger AND NOT no_special; do not assert that NO_SPECIAL never chooses ordinary q. Validate all proposal/gate/slot/line invariants and independently rebuild output. Record600 draw bins, trigger count, actual special count, actual prefix histogram on trigger opportunities, overall generated words/lines and complete E067 stage summaries. BASE must reproduce E067 summaries plus newly defined trigger histogram; NO_SPECIAL actual special count must be0, while ordinary q may remain. E067 counts are reference observations, not a prospective ablation result.

Whole-text surface endpoint: for every within-line adjacent word pair, classify previous word's literal EVA spelling ending with `dy` and next word beginning with `q`. Save exact2x2 table, total boundaries, unsmoothed P(q|dy), P(q|not-dy), difference and binary MI. Empty conditioning groups produce null, not zero. Surface dy suffix is explicitly distinct from generator token-level endsWithDyToken. No shuffle/p-value or native surface table is added in this experiment.

## Fixed broad endpoints

Reuse unchanged E027 window/scoring code and E015 reference recipe for NO_SPECIAL outputs: disjoint four-word windows with incomplete tails excluded;128/256-window budgets;32 deterministic samples/budget;100 within-window right-edge shuffles/sample; EVA and fixed STA_IT/STA_ZL mappings. Require complete roundtrip including tail forms, at least256 windows and fixed-artifact support; keep one generated document as one group, never fake pages. Preserve all six metrics: mean units/word, distinct-word fraction, unit unigram entropy, within-word conditional entropy, raw neighboring-edge MI and raw-minus-reference MI.

BASE exactly reuses sealed E027 statistics because generated text is byte-identical. Compare NO_SPECIAL minus BASE means and descriptive sample-index differences for each seed/representation/budget; sample indices are bookkeeping, not paired words or independently replicated documents. Compare sealed E015 native summaries with NO_SPECIAL exactly as E027 (all12 native views and both budgets/seeds,48 contrast groups). No new native text or holdout access. No composite fit score, chosen representation, p-value or interval from overlapping samples.

## Predictions and interpretation

If this branch materially supplies the registered neighboring-word signal, NO_SPECIAL should lower reference-relative MI in both fixed seeds; measure the full endpoint vector, not only the narrow dy/q association. If effects are small/inconsistent, other mechanisms or limited branch survival matter, but this does not prove the rule has no effect. A narrow surface change can coexist with weak or reversed broad-MI changes. Either direction is about this program/config/two trajectories; not a universal copying-process rejection or historical mechanism claim. No retuning after outcomes.

## Verification and resources

Scientific tests: preserve E067 fixtures; NO_SPECIAL ordinary q on a trigger, false actual-special rejection, whole-line2x2 counts/no cross-line pairs, empty denominators and MI sanity; existing25 E027-relevant metric/unit tests. Independent verifier checks guarded-source diff, original binary hashes, all exact/repeat replays, raw-event prefix classifications, emitted line reconstruction, narrow tables and first divergences. Reconstruct all new windows/samples, unit mappings, shuffled count tables, metric values and comparisons using E027's independent arithmetic without rerunning sealed outputs.

Local CPU expected2-5minutes including metrics verification. Generator subprocess timeout60seconds/heap256MB; pertrace100MB/500,000events and total outputs400MB. Numerical output directories refuse overwrite; preserve failures and checkpoints. No GPU/Azure. Do not start a new variant on any failure without a documented correction/amendment.
