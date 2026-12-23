_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E013: explicit-span abbreviation intervention, v1

Frozen 2026-09-19 after E012 commit 642ce61 and before alignment totals or text diagnostics. The draft remains unchanged. Preliminary format inspection saw 12 source am/ex examples and tag/container classes only; no outcome statistic or eligible-subset count informed this protocol.

## Plain-language explanation

We will compare the same selected words before and after expanding explicitly marked abbreviation signs. All letters outside the marked spans must match exactly. We will measure how this limited change affects length, repetition, local predictability and neighboring word edges. This tests a real scholarly abbreviation intervention on one historical work, not a proposed translation of Voynich.

## Frozen source and alignment


Every E012 word record receives a classification. Any E012 flag excludes it. For the remaining single alternatives, require only transparent hi/seg wrappers and plain text around zero or more nonnested am spans in facs and ex spans in dipl. Marker contents may contain hi/seg only, and must be nonempty. Reject foreign/unexpected tags, misplaced marker types, nested markers, unequal marker counts, or differing outside-text chunks. Attribute meanings are retained from source but not used to repair an excluded word.

With no markers, accept only identical readings as unchanged. With matching positive marker counts and exactly equal ordered outside chunks, align markers by order; retain identical marked pairs separately from changed pairs. This is an editorial-span correspondence, not proof that each abbreviation has one linguistic interpretation. Preserve every marker's source span/path/hash and surface text, and every excluded reason. Complete local readings remain ignored; versioned ledgers use hashes/codepoint values and source references.

## Conservative contiguous runs

Traverse the actual source body in order. Each w is one event; excluded words break runs. Ignore whitespace-only XML formatting. Transparent body/name containers do not break runs. All other outside-word elements break before and after their contents, including p/l/lg/div/head, punctuation, all milestones and every uncertainty/intervention/unsupported element. Non-whitespace text outside w also breaks. Never descend within a w to create additional word events. Applied manuscript page/line event paths from E012 must be nonmissing and equal within a run. Equal printed labels do not merge distinct events. Thus a run can be shorter than a manuscript line and retains source scholarly w segmentation, not independently verified original spaces.

All accepted tokens, including singleton runs, enter token statistics. Only original adjacent accepted words in the same run enter edge statistics. Each excluded word and each barrier remains in an event ledger. Report run and page-occurrence coverage; the selected subset is not representative of the entire work or of medieval writing generally. Do not combine source pages into inferred folios. No independent-manuscript inference from page counts.

## Fixed diagnostics and decisions

Report both levels on exactly the same accepted records, with delta expanded minus abbreviated: total/mean Unicode codepoint length, distinct-token fraction, unigram entropy, and conditional entropy of within-token adjacent codepoint pairs using the actual predecessor marginal. No transitions over word boundaries in this last measure. Save full sufficient counts. Report these diagnostics separately for all accepted records and for changed marked records only; the latter has no artificial adjacency analysis.

Codepoints are an explicitly limited measurement unit, not historical glyphs. Exact source case, combining/private-use signs and punctuation inside words remain. Finite-sample estimates have alphabet/sample-size bias; expansion changes pair counts. No test of historical population entropy or equal-information comparison is implied. No tuning or p-values.

For neighboring edge dependence require prospectively at least 100 runs of two or more tokens and 1,000 adjacent pairs. If unmet, record failed support and omit edge MI, without loosening the gate. If met, measure MI between the final codepoint of a word and initial codepoint of the next. Save raw joint counts and 100 references that shuffle only the right column within each run. Use identical index permutations for paired levels, RNG seeded('E013-right-edge-v1', E012 XML SHA-256, reference index 0..99). Corrected MI is raw minus the reference mean, descriptive, with Monte Carlo SE for the reference mean only. Short runs often cannot change under this reference; report numbers of informative (at least two edges) runs and pairs. No claim that the null isolates all positional or length influences.

Also inventory aligned sign-to-expansion occurrences and ambiguity: unique signs, expansions per sign, occurrence-weighted H(expansion|sign). This is a corpus association, not decoding accuracy; contexts and editorial decisions can resolve ambiguity. Preserve unchanged marked spans. No sign mapping is transferred to Voynich.

Direction predictions: expansion can alter length and all registered statistics; no sign of the entropy/edge effect is prespecified. These are exploratory mechanism diagnostics with a frozen analysis, not confirmatory tests. Success is an independently reconstructable source-controlled intervention. A small/biased eligible subset or a failed edge gate is a valid result. A historical abbreviation hypothesis is neither proven nor rejected by this one selected edition/subset.

## Execution and verification

Implement separate new modules without altering sealed E012/E011 code. Synthetic tests cover unchanged/marked/multiple spans, skeleton mismatch, wrong/nested/empty markers, unknown wrappers, source flags, exclusion gaps, punctuation, repeated labels, physical resets, entropy algebra and identity controls. Independent ElementTree/flattened-event reconstruction must check all classifications, marker spans, runs, sufficient counts, paired statistics, references and earlier hashes. Save failures and reruns under distinct output versions if any source result changes.

Expected local CPU under a few minutes plus verification, roughly 20–60 MB local/versioned ledgers; no GPU/Azure. No background job remains after completion. Finish the report with plain-language section, report seal, state update and local commit before starting another experiment. Check account usage at that boundary; do not start a new study near exhaustion.
