# E1163 — Does the early word process separate from line word count?

31 October 2026, cycle14block5. Prospective decision and protocol, before new
source-frame hashes, decompressions, projections, algorithm code or effects.

## Plain-language question and bounded decision packet

If a writing process first chooses how many words a line will contain and then
uses the same word-making process regardless of that number, its second word
should have the same length distribution in short and long lines on a page.
A process where early word size and line termination interact need not do so.
Test this necessary independence before fitting another latent-state generator.
The measured units are EVA transcription characters and words, not physical
letter width or interpreted linguistic units.

Three candidates checked: SELECT this necessary count–prefix separability
test; PARK a new fitted hidden-state generator until this obstruction is known
(and preserve E1118's closed two-class model, not add states as a rescue);
rank targeted physical joining/name-role evidence lower for this block because
it needs separately bounded source/role evidence. No acquisition chain begins.

Constraint/exclusion review: E006 supplied-length words; E1118 two hidden word
classes, supplied first word/slot roles, negative predictive criterion and closed
state/smoothing/seeds; E1107 earlier-ending/complete-word prediction negative;
E1133 fixed cache negative; E1140 first-word-status fit negative; E1143/45 known
first-versus-interior length discrepancy; E1144 hard group count/style coupling
negative; E1150/55 marginalized firstword/shape; E1157/58 calibration limitation;
E1160/61 count dependence across leaves; E1162 uncertain-gap population mixed.
These do not compare a FIXED word2 length with total K within literal pages.
E1115 shuffles whole lines, keeping their K/word2 pairing; E022/23 and E713
condition on different word/endpoint inventories. E1136 supplies ordered letters;
E1139's N/K sampler failed cost and remains closed: NO total glyph-amount input,
new sampler, optimization or old cap rescue here. E277 is a supplied-rule latent
channel qualification; E177 an image reader; E743 finite presentation symmetry;
E687–690/E996 finite resource/edge restrictions stay unchanged. This bounded
authored review is not an assertion of literature novelty or global absence.

## Competing predictions and exact scope of inference

H0: in this selected TRAIN population, conditional on literal source page,
K and the line-reset word process are independent; the word process does not
use K. Word2 length L2 therefore satisfies P(L2|K,page)=P(L2|page), even if that
word process has arbitrarily many hidden states or internal word memory.
Selection must preserve this independence. Original >=3-word eligibility and
K<=64 alone are K-only restrictions, but other transcription/eligibility
selection, omitted paragraph/line position or nonexchangeability can matter.
The conditional pairing reference explicitly also requires line exchangeability
within page under H0. A departure rejects that COMBINATION, not every process
that can be factored into a count-first probability. Any joint law admits such
a factorization if its word process is allowed to depend on K.

Rival: shared line extent/termination or content state couples an early word's
size and how many words follow. A finite integer capacity example predicts a
negative association; other content/stopping rules can predict positive. No
specific physical width, layout capacity, historical causation or language is
identified by either sign. No statistical null result establishes independence.

This is a single prospective linear association endpoint. It cannot detect all
forms of dependence. Both related transcriptions are required, not independent
replications. Adaptive TRAIN history is retained; no fresh confirmation claim.

## Sources, history, pass budget and projection

Only these completed E1155 minimal length-only TRAIN outputs, with SHA from its
production_output_freeze metadata (not by new opening):

- results/E1155/v1/ZL_EVA/length_frame.json.gz —
  7a9ba663f3a1878c47ea1d3cc66a1c4a255b382992871a8ab36138b68b801635
- results/E1155/v1/IT_EVA/length_frame.json.gz —
  a7d88ad850623b5fe98f4e27ef373147498b8caec6fcd2152a553f68995b1a69

History lookups saved as logs/research_run_20261026/E1163_{ZL,IT}_length_history.json
both UNKNOWN_IN_INDEX_COVERAGE; this proves neither first use nor independence.
Manual E1155 protocol/report/exposure and E1157 exposure/closures reviewed.
E1155's original 2257 query-file passes and E1157's scalar-analysis scope remain
closed0. New aggregate frames get one producer and one auditor pass/file,
four new TRAIN passes total. No original E1150 predictions, raw source, teacher,
E007 metadata, images, STA, VAL, FINAL or provider TEST; no retrieval/page reading.
No original-source validation function may be called. Known original identities
and split/fold exclusions must remain; no glyph names exist in these frames.

Hash the bytes already read, then decompress once per phase/file, max16MiB
compressed/64MiB decoded. Exclusive source-start markers consume the pass before
I/O. Read all rows without dropping exceptions; preserve original source path/SHA,
locus, source_index, page, group, fold, analysis_role and complete length list.
Validate original TRAIN split/page membership and excluded-fold fit disjointness
using parameter/registration metadata only. Expected682ZL/1575IT,43/45groups;
unique source_index/locus; lengths positive ints, len(lengths)=K-1,3<=K<=64;
observed_words=K-1; actual_glyphs_or_firstword_supplied=False. K is the FULL
word count; L2=lengths[0]. Word2 is always present and never last here. No first,
third, last, q/y, lag, length-bin or positional substitute after the outcome.

## Fixed statistic, conditional reference and gates

Partition rows by literal page, preserve source occurrence order within page
(sort source_index) and page name order. Every page has one group and fold.
All pages/lines retained, including singletons and zero-variance cases.
For page p with n_p lines, define C_p=sum K_i L_i-sum K_i sum L_i/n_p,
V_Kp=sum K_i^2-(sum K_i)^2/n_p and V_Lp analogously. Primary r=sum C_p /
sqrt[(sum V_Kp)(sum V_Lp)], an observation-weighted pooled within-page Pearson
correlation, not equal-page/equal-group correlation. Also report descriptive
slope sum C_p/sum V_Kp, no independent decision endpoint.

Use D=lcm(all n_p); integer-scaled C,V eliminate rounding and retain exact ties.
The exact reference mean C=0 and variance=sum V_Kp V_Lp/(n_p-1) for n_p>1,
with corresponding D^2 scale. Rearrangement gives exact attainable min/max C
by oppositely/similarly sorting L against K within every page. Page extrema are
jointly attainable. Audit with independent Fraction centering and pair-difference
variance/covariance formulas, exhaustive tiny permutations and exact extrema.

BEFORE native effects require both views >=100 score-mutable line positions
across >=10 physical groups: a page is mutable iff BOTH K and L2 vary, and all
its n_p positions count. Identity mobility alone does not qualify. Also require
positive total V_K,V_L. Otherwise UNASSESSABLE_SUPPORT with all rows/support
preserved and no native association/permutations/one-view/gate rescue.

If gate passes, draw1999 independent within-page uniform permutations of L2
occurrence labels over FIXED K slots, duplicates remain distinct occurrences.
NumPy Generator(PCG64(1163000+view_index)), view order ZL_EVA,IT_EVA. Singleton
pages still call permutation(1); fixed page order and draw-major traversal.
Save every donor index array and all1999 exact integer scores. Rebuild original
score and each reference score independently in auditor, replay RNG/indices.
Two-sided Monte Carlo rank p=(1+#{|C_perm|>=|C_obs|})/2000, inclusive exact ties,
never zero; this is not the fully enumerated permutation p or a population CI.
Store exact reference mean/variance and sample moments as diagnostic checks,
not extra significance decisions. Conditional associations only, no text samples.

NEGATIVE_PREFIX_COUNT_ASSOCIATION iff BOTH r<=-.10 and BOTH ranks<=.05;
POSITIVE_PREFIX_COUNT_ASSOCIATION iff BOTH r>=+.10 and BOTH ranks<=.05;
otherwise NO_ROBUST_PREFIX_COUNT_DEPARTURE. All sign disagreements, zero scores,
immutables and margins retained. No threshold/sample-count/null-family tuning.

## Correctness, qualification, finite execution and follow-through

Source-free tests: exhaustively enumerate tiny pairings with duplicate lengths;
independent exact moments/extrema/correlation; singleton/constant handling and
score-mutable gate; K-independent balanced controls versus enumerated capacity8
renewal control with word lengths1/2; rank/tie/conjunction boundaries; malformed
roles/identities/lengths/sources/pass guards. No manuscript pilot. Benchmark full
2257 invented lines with typical unequal page sizes through1999 permutations
and independent audit. Admission<=240s per phase and forecast<=32MiB; hard300s
per phase/32MiB after passing. Local CPU, no installs/cloud. Preserve any failure
and partial, no rerun/source/cap/seed/auditor rescue. Freeze code/qualification/
bindings and locally commit BEFORE new native-frame I/O.

After run: verify all identities/rows/scores/draws/moments and gates independently,
close four new passes0, preserve negative results, write plain-language report,
update registries/state/session and commit. If departure occurs, park K-invariant
word generation as a stand-alone explanation under the selected-population H0;
content-dependent stopping or a conditional-K grammar remains a different route.
If no departure, only this obstruction is unsupported; no latent model adopted.
No intermediate breakthrough without evaluation standards/appropriate robustness.
Continue the research loop after the block, account usage check and strategy
review at cycle14block6, never stop merely because this packet/study is complete.
