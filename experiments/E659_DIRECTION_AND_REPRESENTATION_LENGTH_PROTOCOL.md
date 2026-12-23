# E659: encoder direction, faithful unit views and length necessities

Exploratory TRAIN analysis after E655/656/658. No new key search, translation or
exception selection. The previous length exclusion was explicitly
plaintext-letter -> transcription-codepoint expansion, not its reverse.
Changing direction changes both length bounds AND the valid type-count argument.

## Three distinct finite model families

For every original witness word type, let r be its length in one of TWOunchanged
faithful views: literal EVA Unicode codepoints, or source-specific formal STA
units already saved in E030. STA is a reversible transcription convention,
not certified physical glyphs. Plaintext dictionary word length ell remains its
original E377or E653Unicode-letter view. No token/character folding or deletion.

E: PLAIN_TO_NATIVE. A deterministic nonerasing source letter emits1..Lnative
units. Necessity ell<=r<=L*ell. Different native word types require different
source word types, since one source word has one encoded output. Injectivity/UD
of letter codes is NOT required for this type-count necessity. Use exact
maximum length-bin matching and a checked deficient-subset certificate.

D: NATIVE_TO_PLAIN_ALLOW_COLLISIONS. A deterministic native unit emits1..Lplain
characters, with no word-sequence injectivity/UDassumption. Necessity
r<=ell<=L*r. Distinct native words may decode to the SAMEplaintext string,
even with distinct unit codewords (a->x,b->xx makes aa and b both xx).
Therefore do NOTreuse E655's distinct-source type capacity. Each occupied
native length needs at least ONEeligible source length. Preserve all dictionary
neighbors and unsupported length bins/counts; passing is only length coverage,
not an actual shared code or discovered aliases.

DU: NATIVE_TO_PLAIN_WITH_UD. Add unique decodability of native-unit codewords,
so distinct native sequences must yield distinct plain strings. Same reversed
length bound r<=ell<=L*r, but now distinct-source word matching is necessary.
A passed length matching does not establish UDor a code; only a failed necessary
test excludes this exact finite resource/view/assumption combination.

All2witnesses x2native representations x6fixed dictionaries x3L(1,2,4)
x3families =216questions, all reported. For36E/EVAquestions reproduce E655's
exact lengths/maximum matching/deficits. No outcome-selected small-word removal
or new vocabulary admission. Dand DUare separate families, not reversed writing
direction (whole-word reversal leaves lengths unchanged).

## Frozen inputs and verification

Use original E596type/ref/locus membership, E030TRAIN strict records,
folio_split, E377four dictionaries and E653FULL/SYS10000medical resources.
Verify unique full-word->STAsequence across every occurrence and E030token
units/spans aligned; literal word remains original type identity. Read no native
validation/test text/images or uncertain-spacing views. Save complete type
length ledgers, counts and all216model questions, source versions and exposure.
The E030strict retained corpus is already P0/P1prose/at least3tokens; this is
not every manuscript token. Medical entire work remains DEVELOPMENT.

Before native aggregation, qualify both matching edge directions against all
small injective word assignments (35multisets each side x3L x2directions =
7350questions), and collision-allowed coverage on the corresponding3675cases.
Independent integer matching/Hall check imports no flow producer and verifies
all neighbors, deficits, full/partial assignment capacity. Coverage audit
checks every occupied native length independently. Fixtures explicitly distinguish
non-UDcollisions, codeword injectivity versus UD, long-word coverage, repeated
dictionary tokens, faithful multi-codepoint STAunits and original E655direction.

P1 exact reproduction of36old E/EVAanswers; P2DUfeasibility implies Dcoverage;
P3monotonic maximum matching/coverage with increasing L; P4E/DUequal maximum
matching atL1. These are mathematical correctness checks, not language
predictions. No required positive/negative count or representation preference.

Freeze code/qualification/input/output before their audits. Full source/reference
replay and all216necessary certificates required. Preserve negatives/censors.
CPU<=600s/phase, <=256MiB, stop/checkpoint after question via
cache/E659_STOP_AFTER_CURRENT_QUESTION. Expected seconds to minutes. No
GPU/Azure, downloads, publication/contact, reset, E648rescue or optical extensions.
Plain-language report, update concise live state/roadmap, useful local commit.

