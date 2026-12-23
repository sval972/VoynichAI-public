# E730 — Explicit sound lexer and source-derived rule compiler qualification

16 October 2026. Register before implementation/new outputs. Inputs only the
exact E728/E729 pinned sources at8da2f90bee3ce1c07505fa432fc3729e3f7e02ea.
No new source, corpus/native/protected text or outcome, package install,
original Rust execution, GPU, Azure or reset. E724–729 scopes stay CLOSED.

PART A: restricted inert parser for named IAST/SLP1 constant tables and their
key declarations. Reject unsupported syntax, missing/conflicting declarations
or mappings, never evaluate Rust/source instructions. Bind every row to source
line and SHA256. Explicit sound-only canonical key list:
A AA I II U UU R RR L LL EE AI OO AU;
KA KHA GA GHA NGA CA CHA JA JHA NYA TTA TTHA DDA DDHA NNA TA THA DA DHA NA
PA PHA BA BHA MA YA RA LA VA SHA SSA SA HA LLA ANUSVARA VISARGA.
Additional separately typed marker keys: CANDRABINDU AVAGRAHA.
Exclude dependent-vowel SIGN_* keys, empty VIRAMA, OM whole-symbol mapping,
digits, accents, noncore extensions and compound-letter keys. Preserve their
source rows in an exclusion ledger; exclusion is this control's declared
policy, not a claim about the upstream transliterator or Sanskrit generally.

For each selected canonical key, require one unambiguous single ASCII SLP1
output. Retain ALL literal IAST aliases under that selected key; conflicts
across keys reject unless the SLP1 output is identical (retain provenance).
IAST word lexer chooses the longest matching literal token at each code-point
position; equal-length conflicting results reject. This maximal-matching
policy is explicit and not claimed to reproduce full upstream runtime.
No Unicode normalization/casefold/unknown passthrough/drop. Unknown input ->
NOT_CONVERTIBLE with original string/offset and no accepted unit stream.
Preserve exact source spans/aliases so concatenating consumed token strings
reconstructs original input. Convert supplied components separately; never
form a diphthong/aspirate across a component boundary. Marker units are not
called ordinary phonemes. No script resemblance/native evidence from tables.

PART B: Python source-derived port of COMPLETE E728 generator semantics,
including helper predicates, exact iteration order, omissions, duplicates,
literal spaces, avagraha/nasal marker and empty-right rule. Do not improve
apparently odd/incomplete cases from linguistic intuition or comments. Trace
each emitted triple to function/source branch/range/loop inputs. Keep raw
literal triple, plus a DISTINCT named derivative with ASCII U+0020 spaces
removed, matching splitter193–195; do not silently replace raw results.
Preserve rule IDs/duplicates. No full-splitter/pronoun/terminal-hack/heuristic/
dictionary/ranker reproduction. Source-derived port is not original Rust
runtime parity. E727 restricted grammar not changed or silently extended.

QUALIFICATION: scientific fixtures for parser rejection, vowel/consonant
mapping, literal aliases, no normalization/casefold, unknown symbols, exact
span reconstruction, digraphs versus separate components, excluded OM/empty
mapping, and markers. Check every admitted IAST alias alone and all ordered
alias pairs CONVERTED AS SEPARATE COMPONENTS. Independently audit maximal
matching on every whole concatenated pair too, without assuming two units
when whole-word parsing can merge a digraph. Corpus remains closed.

Independently derive all expected generator rows in source order from a
separately written declarative rule inventory/conditions; audit every triple,
duplicate/order/source anchor, literal/compact variants and trace. No import
of producer parser/lexer/generator helpers in verifier. Check source predicates
and omissions explicitly (e.g. ik-loop excludes x/X despite comment; ec-loop
has no general o case). Published example rules are unblinded unit checks only.

P1 all scientific fixtures pass; P2 every selected alias/pair/source span agrees
with independent lookup/lexer and separate-component policy; P3 every generated
triple/order/trace/space derivative matches independent source-derived inventory;
P4 unknown/unsupported cases remain explicit, no silent character loss.
No coverage/accuracy/translation prediction or language promotion.

Freeze code before tests/output; freeze output before independent audit.
Preserve failed attempts and use additive repairs. CPU expected<2min,
600s/64MiB qualification phase, storage guard and checkpoints; report with
plain-language section. Close grid after qualification; then separately
register a natural-language compatibility experiment if justified.
