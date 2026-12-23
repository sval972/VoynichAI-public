_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E844 — Repeated initials occur in a fixed Arabic development sample

19October2026. Registered953cdfa02, qualifiedfreeze657d2cd28 before new lexical
selection/counting. Independent final ran once and passed191bindings. This is
a source-specific electronic-text control, not a Voynich reading.

## Plain-language explanation

**Question.** Does a long run of identical word initials by itself make ordinary
language implausible, as suggested by the known paper's broad Assumption12?

**Approach.** Take a fixed40,000eligible-token sample from the first previously
assigned fitting book of an Arabic medical work. Preserve the existing reading
rules, paragraph breaks, rejected tokens and source uncertainty. Count runs
using two different methods and reconstruct the selected records from raw XML
paragraph spans. Examine a second, more inclusive reading as a sensitivity.

**Finding.** The primary sample contains three runs of at least eight identical
initials; the longest has ten. They produce five overlapping eight-token windows.
The sensitivity contains two runs, longest nine, and three matching windows.
The two samples overlap; these are not independent confirmations. Four distinct
locations occur across them. No location was selected by searching for a meaning.

**Why it matters.** The equal-frequency random model is a poor basis for a broad
language exclusion. Keeping the actual initial frequencies changes expected
counts substantially: about1.57matching windows under a pooled independent-letter
reference, and2.16under a within-segment permutation reference, for the primary
sample. Five observed windows are a count, not a tail probability. Correct
arithmetic under an unrealistic reference cannot establish that a manuscript
has no linguistic content. This result does not identify Arabic as Voynich's
language or establish any word's meaning.

**Limits and next step.** This is one electronic edition of one work, not a
certified medieval writing control or a language survey. Inspect the four fixed
qualifying contexts to distinguish continuous prose, lists, repetition and
possible editorial artifacts before stronger claims about ordinary prose.
Do not expand the quota or tune views/thresholds. No native holdout is needed.

## Frozen source, roles and selection

Source Canon0.4.0 was acquired in E111 and prepared in E115. Raw XML SHA256
4b28ffd17a2612dc557d7f53bb7e217b4e6d218ab300df54dca01acad53970bc;
retain the distinct older OpenITI version and its separate terms/history.
The retained primary edition identifies a NewDelhi1981–89 printed basis;
historical fidelity and editorial notation semantics remain unestablished.

E115's hash-ordered first FIT book is book3,
/TEI[1]/text[1]/body[1]/div[3]. Each view uses its first40,000eligible chunks in
unchanged source order, with no fill from other books. UNMARKED_PARAGRAPHS is
primary and INCLUSIVE sensitivity; they contain different text and cannot
isolate an editorial-mark effect. Neither uses book1/4, calibration5 or evaluation2.
E130 previously exposed book2 for its registered statistical evaluation; it
must not be described as pristine/unexposed. Its model-tuning closure remains.

E115 tokenization/normalization is unchanged: whitespace chunks, listed edge
punctuation trimmed, NFC, only listed vowel marks removed, no letter folding,
unsupported internal characters reject the whole chunk. Paragraphs and rejected
chunks reset adjacency. Punctuation is not newly reinterpreted as sentence
boundaries. The final partial paragraph stops at quota. Initial means first
Unicode scalar in this electronic view, not physical glyph, phoneme or native unit.

The producer metadata-filters book identity before decoding lexical JSON and
filters inactive paragraphs as quotas complete. The reference seeks only FIT
paragraph byte spans and independently scans their decoded XML text. Whole
selected paragraph fragments are parsed, including a possible final unused tail;
only quota-selected chunks enter statistics. Other source-book bodies are not
parsed. File hashes do not authorize additional body use.

Selected-view union:385paragraph identities,73,593chunks,73,526eligible chunks.
These are exposure counts, not a larger third statistical sample. Retained source
spans/hashes, original E115surfaces and normalized-token hashes remain distinct.

## Observations and descriptive references

| View | Eligible segments | Eight-token windows | Maximal runs>=8 | Matching windows | Longest run | iid expected windows | Segment-permutation expected windows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary unmarked |346|37,614|3|5|10|1.569994|2.155968|
| Inclusive sensitivity |151|39,016|2|3|9|1.667879|2.103961|

Each row has exactly40,000eligible tokens.32/31initial codepoints were observed;
these are source-specific electronic counts, not proposed manuscript alphabets.
Primary qualifying initials are U+0627(length8), U+0648(length10), U+0648(length8).
Sensitivity shares that first length8location and adds U+0627(length9).
Every qualifying run retains paragraph/ordinal ranges and normalized-token hashes.
No source word meaning or native sound value was assigned.

Both preregistered predictions pass: primary contains a run>=8, and each pooled
iid expected-window count exceeds the E843m26/n40000uniform expectation by>10.
The sensitivity also contains qualifying runs, reported separately. Absence
would not have confirmed a universal rarity claim; a positive sample is not a
population probability estimate. The source's 'negligible' has no numerical
threshold supplied for this comparison; no formal significance rejection is made.

Pooled iid reference uses W*sum(c_a^8)/N^8, with frequencies fitted to the same
sample. Segment-permutation expectation sums
max(L-7,0)*sum((c_a)_8)/(L)_8 over eligible segments. It preserves each segment's
initial counts and randomizes their order in a hypothetical comparison, with no
random draws. Expectations are not occurrence probabilities or p-values.
Observed/permutation expectation displays are about2.319/1.426; no tail test,
threshold, preferred seed or causal attribution follows. Raw margins, grammar,
morphology, enumeration, clitics and source conventions are possible explanations,
not isolated mechanisms. French nonuniform replication is still not ready.

## Independent verification and qualified limits

P0PASS_SCOPED_PROVENANCE191bindings; P1QUALIFIED_FIXED_DEVELOPMENT_CONTROL;
P2both registered predictions true; P3NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE.
All selected records/counts agree. Grouped maximal runs versus independent
sliding windows; producer80digit decimal expectations versus exact rational
reference and60digit outward enclosures, widths<=1e-35. Final independently
reconstructs both raw-fragment selections and verifies the assessment. It reuses
the reference implementation, not a third mathematical method or external review.

Qualification:60core checks plus14adapter/guard checks;76dependent enumeration
questions over5,327unique opaque strings,20exact multiset-permutation cases,
overlap/reset/Unicode/source-span/quota/role/strictJSON controls. Seven actual
staged paths cover good/disagreement/failures/deadline/missing/corrupt analysis;
three real owned-process controls end/wait. Synthetic evidence is labeled and
cannot certify source semantics.151frozenfiles/sixselected runtime fingerprints.

was detected before source use and not substituted. Two algorithms share Python,
Unicode and Decimal arithmetic; no independent implementation of Unicode/edition
reading. XML span identity is not independent historical authorship confirmation.

Preserved pre-source failures: registrationv1 absent E843metadata path, additive
registrationv2; qualificationv1 dummy XML view label, additivev2; adapterv1
wrong total-row expectation because a synthetic tatweel token is rejected,
additivev2 correctly retains nine rows for eight eligible tokens. Source adapters
were unchanged by fixture corrections. Original scripts/logs/guards/fixtures kept.
No additional actual historical P0partial or original-final rerun/backfill.

Actual pipeline33.32seconds, guarded elapsed35.59; final guarded7.12seconds.
All children ended and storage guards clean. Result tree before display summary
42,272,346bytes (~40.31MiB), exceeding the expected30MiB storage estimate because
complete producer/reference selected records are retained. That was an estimate,
not a hard admission gate; no frozen cap was silently changed or data discarded.

## Preservation and next scope

Protocol experiments/E844_AUTHENTIC_INITIAL_RUN_PROTOCOL.md; registration/freeze
data/metadata/E844_preregistration.json and E844_code_freeze.json. Results and
original independent final under results/E844/v1/. Display summary is additive;
original exact certificates/outputs remain authoritative.

Next register source-bound contextual review of all four fixed locations,
retaining literal surfaces, uncertainty and exact exposure limits. This checks
what the positive counts actually represent; it does not tune the E844result,
authenticate medieval scribal practice or introduce a native crib. E708's main
semantic-anchor gap and the physical-writing readiness limits remain unresolved.

No network/new download, native/protected body, image, new public native example,
feature fitting for manuscript data, GPU/new environment/cloud/contact/push/
publication/reset. Prior public-paper examples remain quarantined/local protected
relationUNKNOWN. All11actual P0partials and original E839/E841partial source gates,
raw checksums, witnesses, split/exposure records, LFS and commit map are preserved.
Structural fit is not translation; no language/key/decipherment is established.
