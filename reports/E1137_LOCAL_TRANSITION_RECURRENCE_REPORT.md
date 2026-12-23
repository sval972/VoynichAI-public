# E1137 — Local transition composition retains much of word recurrence

31 October 2026, cycle8block3. COMPLETE/NO_SAME_DIRECTION_MISMATCH;
independent exact class-count, support and full cohort replay audit PASS.

## Plain-language account

**Question.** E1136 kept each line's entire ordered letter string and recovered
the amount of repeated words. Is that full order necessary for this result,
or does much shorter local spelling information already retain it?

**Approach.** Preserve each line's first symbol and all counts of what follows
each two-symbol context, including spaces and the end of the line. Uniformly
rearrange the longer sequence while retaining those counts. This also keeps
the line's symbol inventory, length, number of words and cross-line matching
opportunities exact. Compare 39 complete cohorts in each transcription.

**Finding.** Neither witness crosses the registered combination of envelope
and practical-margin conditions. ZL's observed repetition lies inside its
cohort envelope. IT's observation lies BELOW its envelope, but the median gap
is 0.704 per thousand pairs, below the frozen margin of 1.000. That discrepancy
is retained; it must not be described as an observation inside both envelopes.

**Why it matters.** Preserving line-specific local transition composition can
retain this much exact-word recurrence without preserving full word forms or
the complete ordered glyph stream. The global generator's earlier repetition
shortfall does not, by itself, demonstrate a need for literal wholeword memory
or longer spelling rules. A global local-rule fit and an oracle supplying each
line's own local counts answer substantially different questions.

**Limitations.** The supplied counts encode substantial information from the
very line being assessed. This is a conditional diagnostic, not a way to predict
those counts, a proper complete manuscript generator, equivalence or acceptance.
IT shows a small directional overprediction. Transcription units, related
witnesses, adaptive TRAIN reuse and general prior art remain. Neither content
causes, physical words, language, sounds nor meanings are identified. No
certified intermediate breakthrough is claimed.

**Next step.** Test whether local composition can be forecast from already
observed text, paying its prediction cost. One bounded candidate is to supply
only the first two words and compare proper suffix forecasts from unchanged
global rows with local rows updated from that prefix. Check prior work and
closures, freeze all givens/concentration/outcomes first, and avoid a cache or
context search. The conditional results here do not authorize a parameter rescue.

## Frozen support and primary results

All original 682ZL/1575IT lines and 43/45 groups retained. The conservative
four-witness support gate found 596ZL bag-mobile lines in42groups and 1409IT
in43groups, passing the >=100lines/10groups requirement in BOTH witnesses.
654ZL/1518IT lines have more than one possible string in their exact class.
All immobile lines/groups remain in the evaluation. Support witnesses were
used only for readiness; no effect score or seed selection preceded the gate.

|Witness|Observed C/1000|39-cohort median|2.5%–97.5% envelope|Flag|
|---|---:|---:|---:|---|
|ZL|7.610066|7.989472|7.499501–8.473740|NOT_FLAGGED_BY_THIS_CHECK|
|IT|7.160215|7.863844|7.372635–8.256946|NOT_FLAGGED_BY_THIS_CHECK|

Equal-group C uses42ZL/44IT multi-line groups; singleton1each has Cundefined,
retained in secondary summaries. The .001 practical margin is against the
median, separately from the envelope condition. Both negative gaps are visible;
no altered margin, additional cohorts, endpoint, lower order or pooled rescue.
All39cohorts, group cases, R and exact denominators remain available.

## Mathematical interpretation and verification

Each line defines an open directed multigraph of two-symbol contexts, with
one labelled edge per observed emission and a unique EOS-ending root. Uniform
rooted last-exit trees followed by uniformly permuted nonlast outgoing edges
produce uniform labelled Euler trails. Every distinct string has the same
parallel-edge label multiplicity, giving a uniform string law. The method is
established prior art: [uShuffle](https://link.springer.com/article/10.1186/1471-2105-9-192)
describes Euler shuffling and Wilson tree sampling. We implemented the registered
integer procedure rather than fetching or executing third-party code.

First glyph and exact context/emission counts fix every original CONT row
factor, including valid-space renormalization and EOS. They also fix the
probability under arbitrary independent per-line order2 rows with positive
support; those rows need not equal a globally fitted model. Independence given
the supplied local statistics is an explicit reference assumption. Uniform
conditional compatibility cannot establish the unconditioned row distribution.

Exact class size uses a directed matrix-tree determinant, last-exit factorials
and parallel-edge multiplicities. Producer used integer Bareiss elimination;
auditor independently used modular determinants/CRT with proved-prime moduli
and a degree-product bound. Wilson pointer-overwrite sampling was replayed with
explicit loop-erased paths, independent list traversal and random-state checks.
Every generated line has identical direct original CONT log probability; the
maximum audited difference was zero at the reported floating precision.

Six scientific tests passed before native: exhaustive tiny distinct strings
and ALL labelled tree/list plans with equal lift multiplicities; exact counts,
selfloops/parallel edges and endpoints; independent seed/support replay; modular
determinants; local factor/count/glyph conservation and collision fixtures.
All2257native class sizes/support records,88023generated lines,390checkpoints
and3432group statistics/conservation checks independently verified.

## Provenance, runtime and exact closure

Protocol experiments/E1137_LOCAL_TRANSITION_RECURRENCE_PROTOCOL.md, registration
and code freeze under data/metadata. Only sealed derivedTRAIN originals/models
from E1122/E1124 and E1126observed results; E1136report for the premise. No newfit,
raw transcription, protected VAL/FINAL/providerTEST, images or E1135VALfeatures.

The one method review was source-history checked and registered before opening
the publisher URL. It automatically redirected to the same Springer article.
Preserved normalized tool payload/checksum, NOT claimed original HTML/PDF/code.
One-open scope CLOSED; index miss is not first-use/novelty/independence evidence.
E102's earlier nonuniform modern decoder construction remains unchanged/closed.

Original source-free helper used44invented symbols instead of the frozen45.
Its receipt/log/code remain unchanged and NONCOMPLIANT for launching native.
Before any native counts, a prospective correction and separately named v2
restored45symbols using the SAME implementation/caps/gates. Conforming forecast
20.060s passed; no faster sampler, native pilot or protocol relaxation. Production
took51.174s(log55.27), audit48.199s;22,606,925output bytes before final metadata.
Forecast understated source/I/O overhead;900s/phase and128MiBcaps unchanged.
No native censor, dropped record, redraw, restart, seed or model/tolerance repair.

Exact order2 conditional/reference/support/seed/observable scope CLOSED. No
lower-order, margin, extra support witness or endpoint rescue. Old E1129Gamma
reset/family, E1133cache, E1134ordinal and all protected/source closures unchanged.
