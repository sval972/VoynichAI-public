# E662: a fresh known-source testbed for composite signs

## Plain-language explanation

**Question.** Can we prepare controlled tests in which one written sign stands
for several underlying letters, using actual source text and later unseen word
types rather than reusing the earlier synthetic examples?

**Approach.** Use exactly the first20000words of the preserved medical work to
design artificial sign systems. Reserve the next20000as DEVELOPMENTprobes.
Select the first16distinct design words as a fixed known-word clue pool.
Make three systems: single-letter signs only, then add8common two-letter signs,
then add24common signs covering two to four letters. These are artificial
control systems, not claimed historical writing conventions.

**Findings.** All60000generated canonical probe records decode exactly under
their known generating maps. The probe text has6172word types, including3630
absent from the design portion. The16clue words cover only23/36,27/44and29/60
signs respectively. The composite systems shorten the probe unit sequences
by about10.7%and15.8%relative to their plaintext character counts.

**Significance.** This gives the next recovery experiment fresh data and a real
coverage challenge: correct handling of the clue words will not establish every
sign value. There are also two artificial written spellings for many words,
both read consistently by the same map. That lets us test whether a method
mistakes spelling aliases for different meanings.

**Limitations.** The generating maps are known TEACHERS, not recovered keys.
No recovery or Voynich reading was attempted in E662. The entire medical
work is already exposed DEVELOPMENT; these sequential windows are not an
independent hidden test. The source's provenance/accuracy/rights limitations
remain. Frequent chunks and60opaque units are engineering choices, not claims
about Voynich's inventory, language, chronology or medicine.

**Next step.** Register recovery with0/1/2/4/8/16known word clues, fixed caps,
and later-word reading scores. Keep teacher maps/probe answers outside fitting.
Track wrong clues, incomplete maps, conservative complete-enumeration consensus
and abstentions; never fill unknown signs just to produce readable output.

## Frozen control corpus

Exactly40000unchanged accepted E653word records, with original E651span indices
and raw LR077UTF8byte offsets. Design indices0..19999, probes20000..39999;
6104design types/6172probe types. The first16distinct design strings are the
clue pool, selected without length/frequency/coverage filtering.
Probe roles:139occurrences/4types from the clue pool;15309occurrences/2538types
elsewhere in design;4552occurrences/3630NEW_AFTER_DESIGNtypes.
All probes fall inside the design36-character teacher alphabet; no undefined
probe is dropped or invented. Fixtures still cover that possible outcome.

|System|Total signs|Composite signs|Signs covered by16clues|Probe units/plaintext characters|Different all-single surface aliases(tokens)|
|---|---:|---:|---:|---:|---:|
|C1|36|0|23|1.0000|0|
|C2|44|8|27|0.8931|8532|
|C4|60|24|29|0.8419|9142|

Chunk counts are overlapping WITHINword occurrences, never across original
word boundaries. Top8per declared length by count/Unicode tie-break; only
design words contribute. All code values are unique/nonempty and labels are
fixed opaque integer permutations. Canonical encoding chooses longest prefix;
reading a supplied sign sequence concatenates values. Source spelling/
normalization/token boundaries remain unchanged.

C1distinct length1codes are UDby construction. C2/C4have32explicit non-UD
certificates in total: one composite sign versus its single-character signs
produce the same plaintext. This does not make forward READINGof a supplied
native-sign sequence ambiguous; it concerns recovering original sign segmentation
from the plaintext value stream. These are deliberate surface aliases, not
new meanings or multiple languages.

## Verification and future answer separation

All13scientific fixtures and8160binary-word/codebook roundtrips pass an
independent longest-prefix matcher. Full medical audit verifies every40000raw
source byte interval/lossless WORDspan, all design-only chunk counts/ranks/
permutations,60000probe records, anchors, source novelty roles,32alias proofs,
length/coverage summaries and exact canonical/all-single decodings.
Code/qualification/output freeze before the declared audits.

WORKER_INPUTholds known labeled anchor pairs and probe sign sequences.
TRUTH_ONLYholds teacher maps/recipes/alias proofs and probe plaintext answers.
Source windows remain separately source-bound. This logical separation does
not create double-blind research: root construction/source exposure is disclosed.
A later query pack must omit UNUSEDanchor labels as well as teacher/probe truth.

Four physical storage guards finish cleanly. Construction about13s, independent
source audit about64s, within the declared600s/phase/256MiB scope.
No native/protected text/image, changed active dictionary, recovery/key search,
GPU/Azure, download, publication/contact, reset or optical gate extension.

[Protocol](../experiments/E662_MEDICAL_COMPOSITE_SIGN_CONTROLS_PROTOCOL.md),
control summary,
independent audit.
