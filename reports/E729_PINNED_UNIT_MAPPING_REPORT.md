# E729 — Sound-notation table readiness

16 October 2026. COMPLETE/CLOSED static-source review. No conversion,
generated rule inventory, corpus analysis or original software execution.

## Plain-language explanation

**Question.** How can we compare our Sanskrit examples with software that uses
a different spelling system, without mistaking written characters for sounds?

**Approach.** We preserved the exact version's two spelling tables and the
code that names them. We inspected the IAST and SLP1 entries, relevant Unicode
documentation, and a separately located license file.

**Finding.** Several written characters can encode one sound; conversely, one
table entry may represent several sounds or an entire symbol. For example,
the entry for the sacred syllable is different from just converting its
ordinary vowel and nasal mark. A reliable sound-based test must select its
units explicitly rather than treating every table entry as one sound.

**Limits.** These are tables, not the complete transliteration program. The
program also refers to Unicode-handling data outside this download. We have
not converted a manuscript or tested a Sanskrit example in this scope.

**Next step.** Register a conservative, explicitly named conversion using
the basic sound entries, preserving the original text and reporting unsupported
characters. Qualify that conversion and a separately identified source-derived
rule generator before any new corpus outcome is examined.

## Preserved sources and actual reading

Three complete HTTP200/client-EOF GETs admitted 140567 bytes at the existing
commit `8da2f90bee3ce1c07505fa432fc3729e3f7e02ea`. Every file matches the
previously frozen tree's size and git blob SHA1, with independent SHA256 checks.
No branch lookup, retry, redirect or substitute source was used.

The [generated table source](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/autogen_schemes.rs)
was read at lines1–155, 4833–4959 (IAST), and5258–5360 (SLP1). The declaration
range incidentally includes the first eleven entries of another script's table;
those entries are not a new script comparison or corpus admission. The file
attributes its generated data to the indic-transliteration/common_maps project;
that upstream source/version/license was not acquired or independently reviewed.

The [scheme source](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/scheme.rs)
was read at lines280–325,525–615,860–884. It dispatches IAST/SLP1 to the named
tables and IAST to additional Latin decomposition data. The unacquired
`unicode_norm` implementation and the main transliteration runtime remain
outside this review. A source test asserts NFC-form table entries; that test
was read, not run, and does not authorize normalization of our raw corpus.

The complete [binding-directory license](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/bindings-python/LICENSE.md)
is an MIT payload bearing ambuda.org's 2022 notice. It is preserved in its
original directory context. E728's root README/manifest MIT declarations remain
separate evidence; this does not certify every upstream table or dependency's
licensing. No publication or redistribution was performed.

## Consequences for a future conversion

Table keys distinguish independent vowels from dependent vowel signs even
where their Latin outputs coincide. There are aliases, empty outputs, digraphs,
compound-letter entries, accents, digits and punctuation. Joining on every
table key without declaring a policy could create duplicated alternatives or
mistake symbols for atomic sounds. The syllable-symbol entries, for example,
pair IAST `oṃ` with SLP1 `AUM`; that differs from converting the ordinary
vowel and nasal-mark entries separately. This is an observation of the pinned
tables, not a claim that the complete transliterator is incorrect.

Future phonemic conversion should declare a basic-sound key list, retain
source line references and original spellings, handle digraphs explicitly,
and refuse unknown or conflicting spellings. Converting separately supplied
word components must preserve their boundaries: concatenating them before
recognizing digraphs can merge units across a word junction. This is a proposed
experimental policy, not behavior established for the entire upstream runtime.

Literal aliases present in the admitted tables can be documented separately
from Unicode normalization. No case folding, character dropping, punctuation
deletion or normalization of raw source is licensed by this review. Any
conversion derivative and spacing policy must receive distinct provenance.

## Audit and disposition

The mechanical audit independently checks all three response/source bindings,
sizes/git blobs/SHA256 values, exact selected table boundaries, key anchors
and request limits. Manual read scope and source/runtime/licensing limits
are explicit. No code port, grammar count, Sanskrit coverage, native inference,
protected exposure, install, GPU, Azure or reset occurred. Guards were clean.
This mapping-readiness scope is closed; implementation qualification is next.
