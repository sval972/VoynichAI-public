# E705 — Frozen-key prediction on later passages and a false forced completion

## Plain-language explanation

**Question.** Do learned keys work on different passages, and can filling the
last unknown mapping create false certainty?

**Approach.** We froze every best/possible-best key set from E702, including the
weak ones. We encoded two new passages with the original private codebooks and
applied those maps without refitting. One mode left unseen symbols unanswered.
The other allowed the narrowly defined case where one new symbol and one unused
letter force a completion under the supplied bijection assumptions.

**Findings.** The nearly correct map predicts2,021 of2,023 later letters correctly,
with one wrong letter and one abstention. It supplies all letters correctly in
478 of480 reference word occurrences. The weak maps remain weak. Forcing the
remaining mapping fills the abstention with another wrong letter; it adds no
correct prediction. Both models had the same nearly correct saved map, so their
matching results are duplicate conditions, not independent replications.

**Limits.** This is a constructed known-language/alphabet control, not Voynich.
The reference word boundaries are supplied only for evaluation; they were not
predicted here. Almost-correct future text does not establish an entirely correct
key. A mathematically unique extension can be wrong when the earlier map is wrong.
No future passage is entirely correct under any of the16 query conditions.

**Next step.** Consolidate the audited methods/results into the internal paper
and turn attention to independently documented semantic or visual anchors.
Keep these model/search grids closed, rather than repairing them with answers.

## Frozen inputs and roles

[Protocol](../experiments/E705_FROZEN_KEY_FUTURE_TRANSFER_PROTOCOL.md).
All four E702 saved key sets were extracted before new future values: continuous
best retained maps and space-aware possible-best retained maps. Every actual
set contains one33- or35-unit map, with no global uniqueness proof. Extraction
uses predictions, not teacher truth or future accuracy. Failed maps are retained.

Future source starts240000/260000 each contain240 unchanged E653 WORD candidates,
1,021/1,002 letters. All480 raw WORD spans/cuts and the original E702 private
codebooks remain bound. Each future passage is encoded separately under both
discovery codebooks. Four key sets×two future windows×two modes=16 dependent
conditions. Entire source is exposed DEVELOPMENT, not a new blind corpus.

The predictor receives only units, saved maps, explicit complete alphabet36 and
mode. It does no language scoring, fitting, majority voting or target lookup.
OBSERVED_ONLY emits only unanimous saved-map values. Unknown symbols abstain;
saved-key conflicts remain ambiguous. SINGLE_REMAINDER_EXTENSION adds a value
only if exactly one distinct new input unit and exactly one unused alphabet
value remain per saved map. It extends a newly observed unit, not imaginary
unobserved cipher symbols. Complete alphabet/injective/literal knowledge is
an explicit strong assumption. Predictions freeze before labeled comparison.

## Results across both future passages

Each row below describes one key-set/mode aggregate over the same2,023 reference
positions and480 reference WORD occurrences. Identical modes/maps are combined
for readability; all16 conditions remain separately in the machine ledger.

| Discovery / model | Mode | Correct | Wrong | Unseen abstentions | All letters correct in reference WORDs |
|---|---|---:|---:|---:|---:|
| 140000 continuous | Both modes identical | 662 | 1,358 | 3 | 6/480 |
| 140000 space-aware | Both modes identical | 501 | 1,519 | 3 | 3/480 |
| 160000 continuous and space-aware, identical map | Observed only | 2,021 | 1 | 1 | 478/480 |
| 160000 continuous and space-aware, identical map | Single remainder | 2,021 | 2 | 0 | 478/480 |

The good-map observed-only conditional accuracy is2,021/2,022 emissions, coverage
2,022/2,023 and all-position correct fraction2,021/2,023. With forced extension,
coverage becomes1 and accuracy2,021/2,023. No new correct letter is obtained.
There are no saved-key ambiguities in these actual singleton sets. Whole future
exactness0/16; conditional word counts use oracle reference cuts, not recovered
word divisions. Do not multiply these figures with E704's separate cut metrics
to claim end-to-end reading accuracy.

## Forced completion witness

The discovery160000 map already assigned true `آ` to `ؤ`. On futureF240000, new
unitW1_P35 appears, and only `آ` remains unused by that saved map. The optional
rule therefore assigns it `آ`; its source value is `ؤ`, so that prediction is
wrong. The conditional full bijection now exchanges these two values.

The event occurs in two model conditions because their saved maps are identical:
two recorded forced emissions but one distinct source position. There is no
independent second replication. On all other conditions the optional extension
does not apply. The case shows a valid conditional completion under a wrong
earlier map, not a failure of integer logic or a proof against bijective ciphers.

## Verification and preservation

Twenty-four forecast fixtures plus512 synthetic cases/two modes agree with an
independent enumerator of all legal new-unit completions. It checks unanimous
values, conflicts, abstentions and conditional extensions. Twenty metric fixtures
separate emissions from placeholders, conditional from all-position accuracy,
and reference-word letter correctness from word-division prediction.

The actual audit rederives all four selected key sets from every frozen E702
candidate, reconstructs all480 future WORDs/raw bytes/encodings, independently
recomputes every forecast/extension, all counts/ratios and all5,774 conditional
error or abstention rows with source word/byte origins. These rows count query
conditions, not distinct source letters. All16 forecasts complete.

Per-query outcomes,
key/mode aggregates,
summary,
independent audit.

All guards physically clean; computation is a small CPU lookup job. No new
keysearch, prior tuning, native/protected exposure, new source, GPU, Azure,
image, contact, publication or reset. Integrity hashes can read raw truth bytes,
while parsed future labels are withheld from prediction. This fixed transfer
is closed; no answer-specific key repair, future-window replacement or padding.
