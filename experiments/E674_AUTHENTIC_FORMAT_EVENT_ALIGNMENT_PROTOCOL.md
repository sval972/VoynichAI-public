# E674: disclosed header grammar extension and exact format-event correspondence

E673strict parser/source artifacts remain immutable. Outcome-informed metadata
extension: source has two ##PAGEheaders without an intervening space, in each
file. Apply a GENERICoptional-horizontal-space rule to all raw line payloads,
not selected page IDs. No source spelling/field/word normalization or decoder.

Build a new sidecar from complete E673indexes. New exact header grammar:
## +zero/more ASCIIspace/tab+ PAGE +one/more space/tab+ ASCIIdigits +optional
trailing horizontal whitespace. Leading horizontal indentation ignored only
for classification. Preserve raw digits/byte positions; no renumbering.
Only old COMMENT/PAGE_HEADER may become a new PAGE_HEADER. All BODY/CATCHWORD/
BLANK fields/raw pieces and lineindices remain unchanged and referenced.
Recompute conditional page ownership with all header events, retaining original
line kind/page/header occurrence in comparison fields for every changed record.

Create ordered NONBLANKevent signatures from each source, retaining every
blank line separately: PAGE_HEADER=>literal pageID; COMMENT=>exact comment
payload after leading/trailing ASCIIspace/tab only for format comparison;
BODY/CATCHWORD=>typed role alone, no source text matching. This defines a
format hypothesis, not proof that arbitrary same-type lines are translations.

Compare entire signature sequences position-for-position. Save every position,
signature and source reference, including mismatch/missing suffix. NOgreedy
resynchronization, approximate matching or automatic source repair.
Candidate pairing requires all signatures equal, nonempty unique page-IDsets,
no preheader body and no unparsed page-like comments. Duplicate/nonmonotonic
headers remain explicit; nonmonotonic prevents candidate readiness as well.
Only after this whole-sequence gate, emit ALLBODYline pairs and separate
CATCHWORDpairs with source line/field/page/byte references. No chosen examples.

P1extension changes metadata classification/ownership only, no raw field bytes.
P2claimed event correspondence is exact and complete; all nonmatches retained.
P3all emitted pair roles/page/field refs audit, no plaintextword joining, glyph
identity, exact decoding or blind holdout claim. Counts matching alone cannot
prove translation; even a passing gate only admits a paired-control hypothesis.

16fixtures +1024seed674synthetic source pairs before real source. Include
unseen header IDs, optional spacing, malformed headers, blanks, same BODYrole
with different text, comment/header/count mismatch, duplicate/preheader/order
readiness blocks, catchwords, preserved fields and source-role/censor rejection.
Generate source inputs using unchanged E673qualified formatter. Code freeze,
qualification output freeze/independent audit then real source; source freeze
before independent manual metadata/signature/ordinal/source-ref audit without
sidecar/matcher producer import. No retry/resynchronization on a failed gate.

CPUunder2minutes/stage,max600s/256MiB. Marker
cache/E674_STOP_AFTER_CURRENT_PAIR preserves CENSORED prefixes. Physical
Disk154/NTFS140stops research. No new source/image/protected exposure, LM/model
fit, GPU/Azure/download/install/contact/publication/reset. Whole authentic work
remains DEVELOPMENT. Plain report, seal/localcommit; exact decoder scoring
still requires a separately registered representation/interpreter qualification.
