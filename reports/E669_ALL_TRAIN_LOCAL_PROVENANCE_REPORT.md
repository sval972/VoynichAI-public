# E669: local transcription evidence survives many whole-line exclusions

## Plain-language explanation

**Question.** Are we losing useful local passages when one uncertain feature
causes us to exclude an entire transcription line?

**Approach.** Preserve all 5,464 training records from both transcriptions and
trace all 39,916 segments to their raw source fields. Separately mark plain
spellings recorded exactly between literal periods. Block lines with drawing
interruptions, truncation, invalid identifiers or linked fragments; retain
uncertainty elsewhere on the line as explicit accompanying information.

**Findings.** This conservative local view contains 9,772 interior occurrences
in ZL and 11,301 in IT. Compared with the original strict interior view, it
adds 5,455 ZL occurrences and 200 IT occurrences, while withholding one ZL
interval whose cleaned text was not verbatim between the raw boundaries.
The original corpora and results remain unchanged.

**Significance.** Whole-line filtering removed substantial locally literal
recorded material, especially in ZL. We now have a source-traceable way to ask
whether the two transcriptions agree locally even when their complete lines
cannot pass the same strict rule. This can improve evidence selection for
future falsification tests; it does not assign any meaning or sound.

**Limitations.** A transcription period is a transcriber's recorded boundary,
not physical proof of a manuscript word. These are overlapping observations,
not independent samples. Source confidence does not tell us whether a word is
in an unknown language's dictionary. Line-edge sensitivity is reported apart.

**Next step.** Register a generic local-neighborhood comparison across both
witnesses, preserving missing, ambiguous and conflicting cases. Do not choose
exceptions from a favored repeated word or rerun old models on a cleaned subset.

## Preserved implementation error and additive correction

The first selector accepted only the header Eva-, which inadvertently blocked
all IT conservative selections: IT's documented header is EvaT. The original
independent audit repeated that mistaken domain assumption. We detected it
from the zero IT coverage, preserved all v1 code, outputs and audit, registered
an explicit amendment, and froze a separate v2 selector before correction.
The zero v1 IT count is an implementation artifact, not manuscript evidence.

V2 requires exact documented witness/header pairs ZL:Eva- and IT:EvaT. Fifteen
fixtures include the original twelve plus supported IT, cross-witness header
mismatch and unknown-source cases. Every ZL descriptor is unchanged; every
RAW_DOT_INTERIOR and OLD_STRICT_INTERIOR descriptor is unchanged in both sources.
All IT changes are exactly explained by the alphabet guard correction. Raw
ledgers are linked, never regenerated or rewritten. Correction follows exposed
outcomes, so it is a repair rather than independent validation of a prediction.

## Full prospective descriptor inventory

|Witness|Descriptor|Occurrences|Literal types|Loci|
|---|---|---:|---:|---:|
|IT|CONSERVATIVE_P0P1_EDGE_SENSITIVITY|13920|3548|1616|
|IT|CONSERVATIVE_P0P1_LOCAL|11301|2762|1600|
|IT|OLD_STRICT_INTERIOR|11101|2725|1575|
|IT|RAW_DOT_INTERIOR|14060|3410|2060|
|ZL|CONSERVATIVE_P0P1_EDGE_SENSITIVITY|12033|3123|1612|
|ZL|CONSERVATIVE_P0P1_LOCAL|9772|2424|1585|
|ZL|OLD_STRICT_INTERIOR|4318|1385|682|
|ZL|RAW_DOT_INTERIOR|12228|2989|2041|

RAW_DOT_INTERIOR has no global exclusions and is not an adopted corpus.
CONSERVATIVE_P0P1_LOCAL is the primary descriptive view; EDGE_SENSITIVITY
also permits locus edges and remains separate. OLD_STRICT_INTERIOR preserves
the original E030 eligible loci and interior token indices. None of the new
views silently replaces the others. Counts by original flags, locus types,
boundary origin and overlap are retained in the full tables.

The raw sidecars distinguish 630 drawing-generated periods from literal
periods, plus 1,458 uncertain commas in ZL. Retaining these distinctions avoids
counting a software substitution as a literal source boundary.

## Verification and scope

All source rows/order, source hashes, physical-line pointers and raw_source_lines
are retained. Original parser cleaned text, segments, boundaries, annotations,
alternatives, flags and strict tokens replay exactly. All 2,257 strict-retained
loci reproduce their original E030 membership and tokens. All raw-piece and
character-origin certificates replay with the independently qualified E668
checker; all corrected masks and aggregate denominators replay independently
of either selector. Original12 and corrected15 fixtures pass, with the v1
domain mistake explicitly retained. Four monitored stages finish in seconds,
without physical storage errors. No protected text features, new images,
downloads, GPU/Azure resources, source replacement or old model rerun.

[Protocol](../experiments/E669_ALL_TRAIN_LOCAL_PROVENANCE_PROTOCOL.md),
[amendment](../experiments/E669_ALPHABET_GUARD_AMENDMENT_V2.md),
corrected tables,
corrected audit.
