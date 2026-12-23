# E728 — Exact boundary-rule source admitted for static review

16 October 2026. COMPLETE; acquisition/static-review scope CLOSED. No source
execution, generated inventory, corpus test, language identification or translation.

## Plain-language explanation

**Question.** What does the selected word-joining software actually do, and
can we preserve a reproducible version before testing it?

**Approach.** We fixed one repository revision, downloaded ten selected text
files, and checked every file against that revision's own file hashes. We
read the complete rule generator and its sound definitions, plus the relevant
splitting and documentation code. We did not install or run the software.

**Findings.** The component uses a named sound notation called SLP1. Its rules
include literal spaces and punctuation, and its loader deliberately accepts
some results both with and without spaces. It also has special cases outside
the rule generator. One rule has an empty right-hand input even when another
word follows, which our previous small solver deliberately did not allow.
These details matter: silently dropping them would test our own approximation
rather than the documented implementation.

**Limits.** We have exact source bytes, not a working installation or evidence
of linguistic accuracy. The component warns that its simplified rules can
produce invalid splits. We still need a checked conversion from the notation
in our Sanskrit examples, and a separately declared implementation/control.
None of this identifies Voynich's language or sounds.

**Next step.** Admit only the pinned character-mapping source needed to make
that conversion explicit. Then register a source-derived rule implementation
and qualify it before examining any new natural-language outcomes.

## Acquisition and source identity

Repository [ambuda-org/vidyut](https://github.com/ambuda-org/vidyut), commit
`8da2f90bee3ce1c07505fa432fc3729e3f7e02ea`, tree
`d02308127dbb478ca407171caa5f31fecd8a43b7`.
Twelve GETs returned complete HTTP200/client-EOF responses: commit metadata,
an untruncated 450-entry tree, and ten fixed required files totaling 49051
source bytes. Every admitted file matches both its git blob SHA1/size and
the preserved SHA256. No retries, redirects or substituted files were used.
Earlier managed moving-branch excerpts remain distinct; they do not establish
byte equivalence to this coherent snapshot.

The fixed root/component license-file selection found no eligible payload.
The pinned root README and Cargo manifest declare MIT. The tree separately
lists `bindings-python/LICENSE.md`, outside this intake's fixed locations;
its body was not acquired or read here. Do not infer repository-wide license
absence, a verified license payload, or permission conditions for every
dependency. No redistribution/publication occurred.

## Static observations, not execution results

The complete [generator](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-sandhi/src/generator.rs)
is 406 lines. It produces string triples by explicit vowel, consonant and
visarga routines. It emits spaces, avagraha punctuation and a nasalization
marker in some results. These are not all interchangeable with phoneme units.
Its special `s + empty -> H` rule is documented as useful for inconsistently
applied joining; assigning every empty-right rule only to sentence endings
would lose this behavior.

The complete [sound helper](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-sandhi/src/sounds.rs)
explicitly names SLP1 and lists recognized characters. This establishes the
component's expected notation, not an admitted IAST conversion table. Its
set implementation uses ASCII-indexed membership; we must not feed arbitrary
Unicode text directly to it.

The [splitter](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-sandhi/src/splitter.rs)
was read through line395, excluding its unit-test body. CSV loading retains
literal result keys and adds versions with ASCII spaces removed. Splitting
also trims leading remainder whitespace, adds special pronoun-like cases,
allows two sentence-final visarga analyses, exposes heuristic validity checks,
and flags recursive proposals. Thus generating triples alone does not reproduce
the full splitter, its filtering, morphology or dictionary/ranker.

The [component README](https://github.com/ambuda-org/vidyut/blob/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-sandhi/README.md)
states that the simplified approach may overgenerate and needs more
morphological awareness for rigorous analysis. We retain that limitation.
The standalone generator's rule count and empirical coverage were not computed.

## Relationship to E727 and future controls

E727 deliberately restricts nonoptional internal rules to nonempty left,
right and emitted pieces. The generator's empty-right internal rule falls
outside that class. A future extension must be explicit and separately tested;
E727's successful fixed grid remains unchanged. Likewise, adding both spaced
and unspaced result variants requires a named source-derived policy, not a
silent change to raw corpus tokenization.

No Rust executable was found on the current command PATH; this is not an
exhaustive machine inventory. The admitted set is not a complete buildable
crate: for example, `lib.rs` names a WebAssembly module outside the fixed file
list. Future work may use an explicitly identified port, but must not claim
original-runtime parity without running and comparing that original runtime.
No toolchain/dependency install is necessary for this static review.

## Audit and retained scope

All ten source copies, twelve response bodies/headers/error ledgers, tree and
commit identities, selection timing and freezes are preserved. The independent
audit recomputes all source git blobs and SHA256 values and verifies request
caps and relevant static anchors. Eight files were read completely; root
README was read only at recorded selected lines, and splitter lines1–395.
The audit does not certify manual interpretation, software correctness,
Sanskrit validity or legal conclusions. Both guards reported no disk events.
No source execution, model/corpus change, native/protected exposure, network
service challenge, GPU use, Azure resource or reset occurred.
