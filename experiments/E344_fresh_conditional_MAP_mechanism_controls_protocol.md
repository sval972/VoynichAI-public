_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E344: fresh controlled test of conditional MAP fitting adequacy

Preregister before new draws, fits or grades. Sole corpus-like inputs are new
artificial chains. E342/E343 qualified conditional law/fitting; E338's controls
used heuristic fitting and different streams. E340 remains negative/closed.
No native, natural-language, historical, protected or visual text is accessed.

Three proper source-free roles IID, ENDING_ONLY, FULL_WORD_EDIT; exactly eight
fixed seeds per role in spec. Generator laws identical to qualified E338 laws,
new E344-prefixed seeds. 512chronological fitting pairs then256reserved pairs;
one initial generated word/world. All24worlds generated/bound before fitting.
No target length supplied, redraw/truncation or seed/sample/rate rescue. Fixed
action300/length128 caps, any hit retained as an operational failure.

Same fitting pairs for RAW/ENDING and three edit estimators:
HEURISTIC (unchanged E336 minimum alignment), STANDALONE_MAP (E343 objective with
weight1), MIXTURE_MAP (E343 objective with weight1/4 and qualified fixed fitted
ENDING word probabilities). Both MAP fits initialize from the heuristic rows and
perform exactly16 updates; no restarts/best-iteration selection. Action pseudo-count
1/2, emission1/10, ENDINGstrength20/backoff unchanged. Mixture weight1/4 fixed.
The background is trained on fitting pairs once, then fixed during MAP training.

Evaluate every reserved pair under11 densities: RAW/ENDING and each estimator's
EDIT/LOCAL/POOL. POOL retains fitting-parent occurrence weights including actual
parent, matched by length and last observed character. No matching stratum makes
both LOCAL and POOL equal ENDING, all targets retained. Record known/novel support
and original pair index. The quarter mixture is selected once per word.

Exact-normalized evaluation: convert each final binary64 MAP row element to its
exact represented rational, then divide by that row's exact sum. Preserve pre-
projection values, row sums, projected rows and exact perturbation ratios. This
restores exact normalization and permits reuse of qualified E336/E337 Fraction
word/pool calculations. It is a small numerical projection, not exact MAP fitting.
Allowed relative change per element<=1e-12; otherwise typed failure. All projected
STOP/emission/action probabilities positive. Each labelled path has at most
len(x)+len(y)+1 parameter factors; exact row sums bound projection changes.
No objective improvement or mechanism claim is inferred from that bound.

Before any draws, 630source-free probability/pool fixtures (three E342 profiles,
seven previous/fifteen target words/two fixed frequency pools) independently
checked using recursive exact enumeration of the projected rows and fixed
artificial background. Include actual-parent weights, empty parents, novel
supported and unsupported strata, whole-word mixing and row projection. Scientific
unit fixtures exercise invalid/typed input and no refitting. Failure stops draws.
Independent producer/audit stages in this experiment; all code/reference frozen.

Independent audit: replay every generator draw/trace using qualified independent
E338 routines with separately written512+256 replay loop; independently fit
heuristic alignments/ENDING counts, reconstruct initial rows, and verify all48
MAP histories/768updates using80-digit ordinary-probability posterior counts
under each stored pre-step numerical row and fixed original background. Check
updates/objectives/row projection, then all6144*11=67584 exact reserved densities
with independent backwards path sums and weighted pools. Shared forward/backward
math with E343 is disclosed, not independent mechanism truth. All prediction
records freeze before role grading. Audit-only traces do not enter fitting.

Frozen predictions/gates:
1. Source-free630 qualification cases and scientific fixtures pass before draws;
   every chain/fit/prediction/projection/reference and numerical guard matches.
2. Every world has >=128 of256 supported pairs, with no target filtering.
3. MIXTURE_MAP LOCAL beats both ENDING and its POOL by >0.05bits/pair in all8
   FULL_WORD_EDIT worlds; no near-margin ambiguity within1e-8.
4. No IID or ENDING_ONLY world passes that same joint margin (0/16).
5. FULL_WORD_EDIT held-out gain of MIXTURE_MAP LOCAL over HEURISTIC LOCAL has
   both arithmetic mean and median >0.05bits/pair. This is the fitting-adequacy
   primary prediction; a higher training objective alone does not satisfy it.
All five required to adopt this fitting path for later controls. Report every
arm, world and failed gate. Standalone MAP is a fixed diagnostic, not fallback.
Finite controls provide no population specificity/copying identification.

Numerical tolerances unchanged from E343 for training; exact projection/prediction
Fractions must match independent reference. Density loss displays tolerance1e-10;
near decision margins abstain, no relaxed threshold. CPUfirst: producer<=1200s,
per-world checkpoints. Guardv4/physicalfaultSTOP; notify before machine-bound work.
Immutable frozen versions retain interrupted/negative outputs; no retries under
same version. Plain-language report/localcommit. No GPU/Azure/contact/publication/
reset. Natural and native trials require separate controls/exposure/support gates.
