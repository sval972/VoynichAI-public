_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1586 · Do recorded marks locate changes in word interiors?

## Comparison and source identity

Use only the ten phase-specific passes in the registration. These comprise
the original two E1165 strict TRAIN frames and two E1108 EVA boundary ledgers
once in each phase, with each phase's audited E1533 fitting record. Source
history returned UNKNOWN for all six digests. The E1165, E1108, E1364, E1533
and E1559 records reconcile previous uses. No raw transcription, new annotation,
physical anchor, image, VAL, FINAL, provider TEST, network access, historical

Build maximal chains using only direct recorded continuations and verified
successors across an explicit mark in the E1108 ledger. Require matching
page, group, fold, increasing source order and consecutive numeric loci.
Retain every line, including singleton, missing edge and absent successor.
A gap breaks the chain. A mark means the previous line's recorded end or
next line's recorded start, as inherited. Unmarked edges are continuations
in this bookkeeping, with unknown physical or semantic paragraph status.
The scored population is every chain containing at least one mark.

Reuse the original two E1533 productive word profiles and off-fold prior.
Rebuild the fit membership and word/class count certificates from E1165.
Use E1559's finite scaffold mass, with independently computed forward and
backward enclosures, for each literal length and first/last sign combination.
The middle of a scored word has conditional probability equal to its fixed
profile probability divided by that profile's full scaffold mass. Require a
relative interval width below 1e-10 before using the midpoint. A length-one
or length-two word is fully supplied and has log probability zero. Retain
such words in denominators. Give both retained endpoint words by excluding
them from the score and from class evidence. Actual manuscript word one was
already unused. No class law models line counts or scaffold probabilities.

## Predictions and outcomes

- **SHARED** draws one productive class for a whole verified chain.
- **MARKED** draws the same prior independently at the start and after each
  recorded mark.
- **SHIFT** averages the complete likelihood over distinct cyclic rotations of
  the observed segment-size sequence. It includes the actual placement. Its
  alternative cuts retain the counts and sizes of segments within each chain.

The single-line conditional marginal is identical in all three laws. The
complete-chain mixtures are normalized and are scored relative to the common
independent-line law. They differ only through how evidence on different
lines shares a latent class. Marks can locate a change even if the pooled
word lengths shorten there. By supplying lengths, signs and counts, the
comparison excludes their direct contribution to the score. A mark could
still locate a stylistic or positional interior effect that the laws do not
model explicitly. Distinct marked and shifted placements protect against a
win driven solely by the number and sizes of partitions.

Before any conditional scoring, each witness needs at least 16 structurally
informative chains in at least eight groups and 120 unfixed interior words in
those chains. A chain is structurally informative only if two lines containing
an unfixed body can change between sharing and not sharing a segment across
the allowed placements. This is evaluated from scaffolds and cuts alone.
The gate is sized against E1364's narrower 16 ZL marks in eight matched groups.
That earlier count does not guarantee support for this rotation criterion.
On failure retain all support and row ledgers, and omit all comparative scores.

After support, keep every marked chain regardless of rotation or content.
The primary statistic is equal physical-group mean gain in bits per original
interior tail slot in the marked chains. A group with zero scored slots has
no rate and remains in the identity and support ledger. Use 2,000 fixed-fit
paired group draws with seeds 1586000 and 1586001. One law is favored only if
it beats both rivals by more than .01 bit per slot and the 95% lower endpoints
are positive beyond 1e-10 in both readings. MARKED favors the recorded
locations. SHARED favors persistence across the marks in this fixed family.
SHIFT favors segmentation without evidence for the exact marked locations.
Any other result is unresolved. No post hoc threshold, source, subgroup,
prior, profile or shift menu. These are conditional probability comparisons.
The prior E1559, E1561 and generation results govern absolute adequacy of the
tested productive word laws. This study cannot certify a complete generator,
written chronology, language or meaning.

## Qualification and operational guardrails

Check exact complete mixtures and direction on all 64 outcomes of an owned
problem with three genuinely distinct laws. Exercise gap/missing successors,
shift duplicates, absent body evidence and the structural placement gate.
Test the actual compressed framing, full-volume input, fitting certificates,
forward/backward scaffold paths and saved-output auditor. Check all exact
ledgers exactly and floats within 1e-10. Preserve the complete auditor candidate
before comparison. At failure keep the original receipts and partials, retire
unused passes and run no native retry. A verification-only serialization fix
may use retained complete outputs only without a new pass or changed decision.
Expected under a minute per phase. Hard caps 180 seconds, 768 MiB, 16 MiB
encoded output and 4 MiB progress. Journal each input before opening. Checkpoint
both support outcomes, every completed scaffold fold and scored chain.
