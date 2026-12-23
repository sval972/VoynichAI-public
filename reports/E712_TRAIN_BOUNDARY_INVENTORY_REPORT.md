# E712 — TRAIN boundary structure conditional on complete-word inventories

Completed 16 October 2026. Existing training text only. No decipherment,
language identification, sound assignment or semantic anchor.

## Plain-language explanation

**Question.** The manuscript often puts an ending-style symbol beside a
beginning-style symbol across a word boundary. How much of that pattern
depends on the actual order of words?

**Approach.** Keep each line's complete words, and calculate what would happen
if their order were random. Then repeat while keeping the first and last
words in their original places. Use both transcriptions separately, and both
existing symbol conventions. No word was removed, repaired or translated.

**Finding.** Most of the large raw boundary rate is already expected from
the words present. Fixing the line endpoints brings the expectation still
closer. For example, ZL with atomic STA units has an observed rate of 83.14%,
a free-order expectation of 80.43%, and a fixed-edge expectation of 82.88%.
All eight views retain a positive fixed-edge excess, but it is only about
0.18–0.41 percentage points. The broad pattern alone is therefore a weak
guide to how the writing was produced.

**Limitations.** The eight views overlap and are not eight independent
replications. A small excess may reflect writing or line-structure rules;
it does not establish natural language, a cipher, random text or meanings.
The conservative reference bounds are not probabilities that a language
theory is true. The information measurements below ask a more detailed
question about particular symbols, and have not been adjusted for finite
sample effects or for shuffled complete words in this experiment.

**Next step.** Test whether the more detailed information between neighboring
word endpoints also exceeds what these same-word, same-line references
produce. This can separate broad endpoint preferences from finer ordering
structure. Register that distinct diagnostic before running it.

## Design and source scope

The [prospective protocol](../experiments/E712_TRAIN_BOUNDARY_INVENTORY_PROTOCOL.md)
precedes the new analysis implementation and outputs. The source is the
unchanged, already exposed E030 TRAIN record file. ZL and IT strict eligible
sets remain separate. Each also has its frozen E030 witness-matched cohort:
679 shared locus identifiers, with transcription-specific word contents.
Native cohorts have 682 ZL and 1,575 IT lines; their coverage differs.

EVA units are literal token codepoints. STA units are the existing canonical
per-word code lists, not the two characters of each serialized identifier.
Every admitted token was checked against frozen maps and original spans.
The inherited strict policy excludes uncertain/ineligible lines and requires
at least three words. It is a selected TRAIN subset, not the whole manuscript.
No uncertainty repair, policy change, witness merge, protected-text read or
external aggregate calibration occurred.

Within each configuration, START means initial count > 2 × final count;
END means final count > 2 × initial count; all others are NEUTRAL. Exact
equalities remain neutral. These classes use TRAIN only and remain invariant
under the declared references. Each line's score counts adjacent END/START
meetings. E711 exact rational moments are summed across independently
permuted lines, without creating a cross-line boundary. The two references
are FREE all-word order and FIXED_EDGE interior-word order.

## Observed counts and conditional reference expectations

Percentages below have the observed number of within-line word boundaries as
denominator. “pp” means percentage points. The last column is an exact
one-sided Cantelli upper bound for a reference score at least the observed
score, rounded for display. It is conditional on the declared permutation
reference, not an asymptotic or population p-value. All exact moments, both
tail bounds, signed excesses and per-folio summaries are retained in results.

| View / cohort / units | Lines | Boundaries | Observed % | Free-order % | Fixed-edge % | Fixed-edge excess (pp) | Upper reference bound |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL / native / EVA | 682 | 5000 | 84.4600 | 83.1670 | 84.2814 | 0.1786 | 0.190067 |
| ZL / native / STA | 682 | 5000 | 83.1400 | 80.4349 | 82.8752 | 0.2648 | 0.112933 |
| ZL / witness_matched / EVA | 679 | 4968 | 84.4605 | 83.1827 | 84.2757 | 0.1848 | 0.180222 |
| ZL / witness_matched / STA | 679 | 4968 | 83.1320 | 80.4513 | 82.8605 | 0.2715 | 0.108420 |
| IT / native / EVA | 1575 | 12676 | 83.6936 | 82.5238 | 83.3204 | 0.3732 | 0.026046 |
| IT / native / STA | 1575 | 12676 | 81.9265 | 79.7305 | 81.5132 | 0.4133 | 0.025644 |
| IT / witness_matched / EVA | 679 | 5023 | 84.6307 | 83.2948 | 84.4350 | 0.1957 | 0.167259 |
| IT / witness_matched / STA | 679 | 5023 | 83.0181 | 80.2941 | 82.7009 | 0.3172 | 0.087667 |

The fixed-edge expectation is closer to the observed rate in all eight
configurations. These are observations about this scalar statistic. They do
not imply that all word ordering, or the manuscript as a whole, is explained
by inventories. No cutoff-based family rejection was registered or claimed.

## Descriptive information decomposition

All entries are finite TRAIN plug-in bits. C and D are deterministic
three-way endpoint classes. The identity is
I(X;Y) = I(C;D) + I(X;D|C) + I(C;Y|D) + I(X;Y|C,D).
Total minus coarse includes both mixed terms as well as within-class
information; it is not synonymous with the final term alone.

| Configuration | Total MI | Coarse class MI | Mixed X→D given C | Mixed C→Y given D | Within fixed classes |
|---|---:|---:|---:|---:|---:|
| ZL / native / EVA | 0.209049 | 0.000833 | 0.013783 | 0.007815 | 0.186618 |
| ZL / native / STA | 0.236521 | 0.001792 | 0.015368 | 0.017869 | 0.201491 |
| ZL / witness_matched / EVA | 0.209367 | 0.000813 | 0.013991 | 0.007786 | 0.186777 |
| ZL / witness_matched / STA | 0.237621 | 0.001791 | 0.015474 | 0.017990 | 0.202366 |
| IT / native / EVA | 0.208024 | 0.001406 | 0.010774 | 0.009106 | 0.186737 |
| IT / native / STA | 0.230324 | 0.002941 | 0.013106 | 0.020248 | 0.194029 |
| IT / witness_matched / EVA | 0.210728 | 0.000259 | 0.011355 | 0.006157 | 0.192958 |
| IT / witness_matched / STA | 0.240147 | 0.002469 | 0.015542 | 0.021170 | 0.200966 |

These detailed symbol identities carry substantially more sample information
than the coarse START/END/NEUTRAL labels. This is descriptive: E712 has not
computed the shuffle distribution of those information terms. In particular,
MI of an expected count table is not expected MI. No bias correction,
historical source attribution, external-paper replication or language claim
follows from these numbers. E010's older, different column-shuffle reference
and all closed experiments remain unchanged.

## Correctness, provenance and research decision

All 15 source-free adapter fixtures passed. The independent audit reconstructed
all eight configurations, 7,230 line records, 62,564 word projections across
overlapping configurations, and 2,257 distinct source origins. It rebuilt
classes/categories/matrices and checked 679 distinct moment questions using
the independently implemented ordered-event oracle. Rational comparisons
were exact; maximum information disagreement with the independent entropy
oracle was 3.54e-15 bits, below the frozen 1e-11 tolerance. Every line and
folio summary was checked, not a selected sample. Both storage guards
completed normally with no physical disk events.

The fixed E712 grid is COMPLETE and CLOSED. The next question should measure
fine endpoint information against the stronger whole-word references, rather
than tune class thresholds or search for a favorable subset. This is a
mechanism diagnostic toward a defensible decipherment model; a semantic
reading still needs independent anchors and successful unseen-text predictions.

Frozen input/code/output/audit bindings are under data/metadata/E712_*.json.
Full lines, preference counts, matrices, terms, folio results and the explicit
TRAIN reuse exposure log are in results/E712/v1/. Validation and final-test
text remain closed. The report manifest freshly verifies this checkpoint's
artifacts and frozen bindings, linking older manifests without claiming a
fresh check of every historical byte. No source download, GPU, Azure, reset,
researcher contact or publication was needed. Sealing follows closed guards.
