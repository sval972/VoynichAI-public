# E738 — Corridor package documents an intermediate-data reproduction limit

16 October2026. Two exact source documents read completely: README65lines and
license9lines,6415bytes total. No code, native table, image or other member read.

## Source-qualified findings

**README (complete).** The author says image analysis is reproducible from an
intermediate geometry layer, while original facsimile extraction was not preserved
as one complete pipeline. It excludes source transliterations, facsimiles and
contact sheets. It states that exploratory plotting code does not regenerate the
finished figures under their deposited names. A validation sample, source-data
document and conceptual codebook are listed, but were not read in this scope.
Fixed seeds, clustered inference and specific power conventions are described;
we have not checked those computations. Exact README,
particularly lines23,36,43–45,53,57–65.

**License (complete).** The deposit, including documentation and derived data, is
declared CC BY4.0. Original scripts additionally have MIT terms in another file.
Source transliterations are excluded and retain separate terms. The uninspected
MIT file and underlying source rights are not independently certified here.
Exact license, lines3–9.

Attribution: Rubén Molano Gómez, *Reproducibility package for The corridor as a
positional unit in the Voynich Manuscript: final shortening and initial
lengthening*, version1.0.0, [Zenodo22023334](https://zenodo.org/records/22023334).
Documents are retained unchanged; numbered text derivatives are separately marked.

## Consequences for our research

P1 extraction integrity passes; P3 distinguishes deposit/code/source licensing.
P2 remains **NOT_READY**: these two documents do not establish exact source-image
identity, image-to-coordinate semantics, original extraction procedures or
independent annotation accuracy. Their overview should not be treated as a
verified image-to-text pipeline.

An analysis can be reproducible from intermediate measurements without those
measurements being independently reproduced from pixels. That is a limit on what
a rerun would verify, not evidence that the measurements or estimates are wrong.
The author explicitly states the limit. Likewise, finished figures need not have
been produced entirely by one script; matching their displayed values and tracing
their measurements are separate tasks.

The newly read documents refine LR106's metadata-only assessment; they do not
change E717's frozen results or supply fresh confirmation. Public pooled native
counts in the README are documentary exposure only. No protected values or
experimental data were opened. Exact versions of listed source transliterations,
geometry units and validation criteria require separately scoped documentation
review before any new empirical design.

## Verification and preserved failure

The independent audit imports neither zipfile nor extraction helpers. It locates
only the two selected members from raw local ZIP headers, decompresses withzlib,
and checks exact bytes, CRC32, SHA256 and all74 numbered lines. It shares the
standard zlib primitive with the production stack, not an independent compressor.
Source-derived claim anchors and frozen selection agree.

The first audit expected LF-only numbered derivatives; Windows produced CRLF.
Raw source bytes were written in binary mode and are unchanged. The additive v2
checker verifies the actual CRLF convention and passes; original audit/failure
and both derivatives remain intact. The receipt's no-normalization flag applies
to source bytes, not the derivative with added line numbers. All guards have
no physical disk events. No external code, GPU, cloud, network, publication,
contact or reset was used in this stage.

## Plain-language explanation

**Question.** Can we retrace the new study's measurements all the way back to the
manuscript photographs?

**Approach.** Read its exact README and license, then independently verify that
our copies match the archive.

**Finding.** The author provides intermediate geometry data for rerunning the
analysis, but says the original photograph-to-measurement process is not preserved
as one complete pipeline. The finished figures also include work outside the
automatic plotting step. Those limits are stated openly in the documentation.

**Significance and limits.** The package may still be useful, but rerunning its
tables would not independently check the original measurements. It provides no
decipherment or verified letter identities.

**Next step.** Inspect the separately listed source-data and codebook documents
to establish exact inputs and measurement definitions before deciding on a new
training-only test. Keep the manuscript data unopened until that design is ready.

[Protocol](../experiments/E738_CORRIDOR_DOCUMENTATION_PROTOCOL.md) ·
Independent audit.
