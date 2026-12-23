# LR104 — Reconstruction provenance clarified; exact export-flag contract unresolved

16 October 2026. Two searches/six primary retrieval attempts complete; scope
CLOSED. E731 remains NOT_READY, unchanged. No corpus admission or code run.

## Plain-language explanation

**Question.** What does it mean when a modern Sanskrit corpus supplies a
word form that has been reconstructed?

**Approach.** We checked research papers describing how DCS-based word forms
are obtained, and attempted to read the creator's current export documentation.
We kept published examples separate from our experimental data.

**Finding.** The papers describe filling missing word forms using other corpus
occurrences and heuristic rules. That is useful annotation, but it is different
from observing the exact form in an original document. The current export
documentation request failed, and the papers do not establish the precise
contract of our retained `UnsandhiedReconstructed` field/version.

**Why it matters.** Agreement between our rules and a supplied reconstruction
would be agreement between analyses. It would not independently prove what
was originally written or spoken. Conversely, disagreement could arise from
the annotation method, word-joining rules, or our restricted representation.

**Limits and next step.** The exact flag semantics remain unresolved. Keep the
completed whole-block test closed. A future annotation-consistency experiment
could be useful if registered under that narrower interpretation; it must not
be advertised as accuracy against verified historical word forms or as evidence
for Voynich's language.

## Primary evidence and scope

The creator-coauthored 2023 paper
[Data-driven dependency parsing of Vedic Sanskrit](https://link.springer.com/article/10.1007/s10579-023-09636-5)
was returned through managed line172. In §4.1, lines170–171, it explains that
missing unsandhied forms are recovered using the complete DCS and heuristics.
The stated task uses these forms as parser/embedding inputs. This supports a
documented reconstruction mechanism, not a promise that every supplied form
is directly attested or that the exact MISC field in our snapshot is defined.
The paper also distinguishes presegmented input from end-to-end analysis.

A [ResearchGate-hosted copy of One Model is All You Need: ByT5-Sanskrit, a Unified Model for Sanskrit NLP Tasks](https://www.researchgate.net/publication/384267544_One_Model_is_All_You_Need_ByT5-Sanskrit_a_Unified_Model_for_Sanskrit_NLP_Tasks)
was initially returned as metadata only. A targeted find subsequently delivered
text including §5.5. That passage describes heuristic completion of missing
unsandhied forms, occasional unattested outputs, and an R marker in its derived
training lines. Its validation/test exclude reconstructed forms, causing a
Vedic bias. That R marker is not demonstrated to be the same field or contract
as our retained MISC key. The paper's April2024 snapshot and final-edition
equivalence remain separate from our pinned creator revision. Its later error
review examines selected model/source disagreements; it is not a random estimate
of the entire DCS error rate.

The current creator `master/dcs/data/conllu/readme.md` managed request timed
out. No retry or alternate fetch was made. The creator repository root was
accessible, but its returned directory/README material did not define the key.
The old E511 pinned README is unchanged and still does not define it. Searching
the hosted paper for an ACL link found none; no alternate paper URL was invented.

## Observations, inference and unknowns

**Observation:** primary paper text describes a corpus-wide/heuristic path for
missing forms; our retained field's exact normative definition was not obtained.
**Inference:** flag presence should remain explicit provenance/uncertainty,
rather than be silently turned into either verified truth or known error.
**Unknown:** exact field-generation code, meaning of every literal flag value,
whether absence guarantees direct/manual recording in our version, and any
independently measured accuracy for our eight retained TRAIN chapters.

No published reconstruction rate or error estimate is assigned to our retained
sample. No complete DCS lookup/dictionary is opened to reproduce the papers'
heuristics: such a resource could mix protected material into feature design.
The lexical examples in papers and search snippets stay documentary discovery.

## Exposure, retention and decision

Four full managed-return records preserve arguments/times, failures, long
returned excerpts and repository metadata. Search included an incidental public
forum CoNLL-U example, with unknown membership in our protected split, and
published lexical illustrations. These are explicitly quarantined; no text was
admitted as a corpus row, dictionary entry, conversion fixture or model input.
The third-party corpus mirror and package advertisements were discovery only,
not newly reviewed ground truth or source versions.

The mechanical audit checks the two-query/six-retrieval budget, retained primary
method passages, timeout, unmatched link search and exposure qualifications.
It does not certify unreturned documentation, a complete paper read, snapshot
equivalence, or linguistic correctness. No raw dataset/version change,
protected aggregate, native analysis, installation, resource provisioning,
contact/publication or reset occurred.

The source mechanism is better documented, but the precise export-field
contract remains UNKNOWN. E731's gate is not reopened. Distinguish a separately
registered comparison with supplied annotations from validation against original
historical language evidence; both remain distinct from deciphering Voynich.
