# E740 — The width model and its units are operational, not recovered signs

16 October2026. Complete static review of2 exact files:18643bytes,483lines,
16 top-level definitions. No external source was imported or executed, and no
native table, image or source text was opened.

## Source findings and interpretation

The image-analysis source loads supplied
token spans in pixels. It selects high geometry quality, stable alignment,
multi-token segments, present widths and recognized folio identifiers. It fits
width against boundary indicators and transcription-character counts, with locus
fixed effects and physical-folio clustered CR1 covariance. Its scale in character
units is a ratio of summed widths to supplied lengths. It does not derive letter
boundaries or widths from original images. Thus raw-image replication remains
unavailable within these selected files. This confirms the author's stated limit,
not a newly discovered numerical failure.

The parser treats `<->` as a segment break.
It retains ambiguity flags and handles uncertain separators through a strictness
argument. Its named glyph length counts alphabetic transcription codepoints after
specified escape/markup handling. The width model's character identity function
keeps ASCII letters and lowercases them. A sensitivity uses a fixed greedy grouping
of six multi-character sequences. These are different operational conventions;
none establishes a physical sign or phoneme. We do not adopt them into our corpus.

Attribution: Rubén Molano Gómez, corridor-study reproducibility packagev1.0.0,
[Zenodo22023334](https://zenodo.org/records/22023334), CC BY4.0 deposit perE738.
All claims concern the acquired code, not uninspected article equations or results.

## Reproduction cautions for a future comparison

The character inclusion threshold is applied to the loaded geometry before the
model subset is selected. A future TRAIN-only design must define its input scope
before that kind of aggregate operation. Shared source text is development data,
not held-out evidence simply because another script processes it.

The displayed selection-flow routine does not include every check in the model
subset: missing physical-folio identity is one such difference. That is a static
possibility, not a measured count of misclassified rows. The regression uses least
squares/pseudoinverse without an explicit rank/contrast-estimability gate; whether
any actual design is deficient was not tested. No numerical claim about biased
effects, wrong significance, failed robustness or the dataset follows from these
code observations.

The supplied width units, image scale/crop and original token-to-ink construction
remain unverified. Exact model formulas are more traceable now; physical truth is
not. P1 source qualification passes; P2 raw-image extraction is absent; P3 is
partial because parser/selection/model definitions are available but the original
measurement frame is not established.

## Scientific verification

An independent raw ZIP-header/zlib audit verifies both exact member streams,
CRC32/SHA256 and every numbered line. A separate AST walk reproduces all16
top-level definitions, and17 line-specific claim anchors agree. The checker
shares standard AST/zlib primitives, imports no source/producer helpers, and does
not execute a downloaded function. Full read ranges are image_analysis.py1–291
and ivtff_utils.py1–192. External dependencies, raw inputs, tables and the full
article remain unread. Public code constants and native-related strings are
quarantined methods documentation, not adopted features or confirmation. Both
guards have no physical disk events; no network, GPU, Azure or reset.

## Plain-language explanation

**Question.** Does the new study actually identify letters in photographs, or
measure patterns using letter descriptions supplied by a transcription?

**Approach.** Read its image-analysis and text-parser code without running them.

**Finding.** It starts with supplied word widths and typed transcription units.
It tests width differences after accounting for those units. Its grouped-unit
version is a predefined alternative way to count the typed text. It does not
discover the manuscript's alphabet directly from pixels.

**Significance and limits.** We can describe the analysis more accurately and avoid
mistaking a unit-count convention for a decipherment. We have not verified its
numbers or shown that they are wrong. The original measurement process remains
the key unresolved dependency.

**Next step.** Close this source review. A distinct native question can use our
already exposed training transcriptions to check whether drawing interruptions
have enough paired, unambiguous support for a future layout test. That would be
explicitly about transcription markers, with physical interpretation qualified;
it would not require adopting the external geometry or reopening protected pages.

[Protocol](../experiments/E740_CORRIDOR_STATIC_METHODS_PROTOCOL.md) ·
Claim/read ledger ·
[Independent audit](../results/E740/v1/independent_audit.json).
