# LR103 — Independent rule inventory candidate

16 October 2026. Two queries and six primary retrieval attempts complete;
scope CLOSED. Candidate selected for separate static-source admission, not
approved as an empirical decoder or full Sanskrit grammar.

## Plain-language explanation

**Question.** Can we obtain real, documented word-joining rules without learning
them from the examples on which we want to judge them?

**Approach.** We searched for maintained Sanskrit software and inspected one
project's own description, file list, package manifest and part of its rule
generator. We did not install it or run its examples.

**Finding.** Ambuda's Vidyut provides a promising independent candidate. Its
boundary component generates explicit rules and openly warns that its simple
model can allow incorrect word splits. More rigorous analysis needs dictionary
and grammatical information. That limitation fits our need for a bounded
control rather than a translation claim.

**Limits.** The inspected pages follow a moving branch, and the generator
return was only a partial excerpt. We have not yet pinned exact source bytes,
verified its full character scheme, acquired a license payload or generated
the rules. One source-file retrieval returned an internal error. Nothing here
shows accuracy on Voynich or even on our Sanskrit controls.

**Next step.** Pin one repository commit, preserve only the necessary inert
source files and provenance, and inspect the complete rules, units and license
evidence before any execution or test. Keep that separate from corpus analysis.

## Candidate and reasons

The primary [Vidyut repository](https://github.com/ambuda-org/vidyut) identifies
the Ambuda project and advertises MIT licensing. Its
[boundary-component README](https://github.com/ambuda-org/vidyut/blob/main/vidyut-sandhi/README.md)
describes generated triples of left piece, right piece and result. It expressly
acknowledges morphology-dependent exceptions and possible invalid splits, and
refers users needing more constraints to its dictionary/ranking component.
This gives an explicit, independently documented rule-generator candidate;
it does not make the output linguistically complete or uniquely correct.

The [package manifest](https://github.com/ambuda-org/vidyut/blob/main/vidyut-sandhi/Cargo.toml)
reports version 0.1.0, Rust edition 2021 and dependencies including a local
sound-unit crate. These are page observations, not a frozen executable release.
The [source directory](https://github.com/ambuda-org/vidyut/tree/main/vidyut-sandhi/src)
lists generator, sounds, splitter, library, errors and WebAssembly files.

The returned [generator excerpt](https://github.com/ambuda-org/vidyut/blob/main/vidyut-sandhi/src/generator.rs)
shows a three-string rule structure, explicit vowel/consonant character sets,
and the beginning of vowel rule generation. Only returned managed lines
1046–1255 were reviewed as code; the page reports 406 source lines but the
complete source was not delivered/read. The exact scheme name, full coverage,
remaining exceptions, rule count and spacing semantics remain UNKNOWN here.
The sounds-file click returned an internal error with no body. No retry.

## Other discoveries and selection boundaries

Search results also identified a Python interface to Heritage, a Python
Samsaadhanii-derived implementation, neural sandhi research, educational
material and Heritage documentation hosted elsewhere. These are discovery
leads only; their code, licenses and accuracy were not reviewed. The Heritage
wrapper advertises remote or separately installed services, which does not
itself supply an independently frozen rule table. The alternate Heritage
site was not opened; the earlier service denial remains closed.

Only Vidyut was inspected as an implementation. Selection follows the fixed
criterion of a primary, explicit rule generator, not a favorable fit to our
data. The root MIT statement is an advertisement, not a checked license file.
Neither mutable `main` nor a package version alone pins exact source. No
dependency archive, dictionary, code execution, protected text, corpus example
admission, native image, Azure resource or model fit occurred.

## Retention and audit

Four complete managed-return records preserve arguments, times and returned
text, including navigation noise, partial code and failed sounds retrieval.
These are managed page returns, not original HTTP response bytes. Mechanical
checks verify the two-query/six-retrieval cap, candidate anchors, error and
scope qualifications. They do not certify the unreturned source or linguistic
accuracy. E727 and all older fixed experiment grids remain unchanged.
