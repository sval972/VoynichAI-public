# How often must a word contain a sign from an f1r alphabet column?

**The historical floor falsely excluded genuine Latin in 32/521 charters for the left column and 33/521 for the right. Both exceed the prespecified 5% whole-document ceiling.** The effect depended on scale. All 26 manuscript-sized pools of complete charters passed, as did the final shorter pool. This closes the frozen whole-document calibration before manuscript scoring. The pooled results preserve a narrower question about ensembles with independently justified source composition.

## The necessary prediction

If the left column literally replaces Latin e with the central sign o, every uncontracted, space-preserving word containing e must show o somewhere. Letters elsewhere in that word may have entirely unknown values. For each of the twelve documented rows of each column, count every reliable slot containing its rendered sequence, including substring matches within or across compound spellings. Add every unreadable or ambiguously bounded slot. Dividing that sum by **all recorded slots** gives an upper bound on the fraction of latent words that could contain the Latin letter. Spurious matches from other rows only raise the bound. A missing portion of a manuscript containing an unknown number of additional words falls outside this finite denominator. A compatible frequency supplies no evidence for the key.

The published twelve-row record fixes the input letters, outputs and rejected ambiguous assignments. The center sequence *in* occupies one row and can produce an incidental *n* hit. Normalization merges i/j and u/v. If the disputed right j/k row can supply an alternative for i whose spelling is unknown, any slot remains possible for right i. Both the literal canonical calculation and this conservative alternative are reported. This question differs from E2366's missing middle-sign predictions and the later positive whole-word identification attempt. [Documentary rows and source exposure](F1R_FORWARD_WHOLE_WORD_CONTROLS.md) · [Calibration plan fixed before the Tuscan counts](F1R_ONE_SIDED_CONTROL_PLAN.md)

## How much could the two transcriptions resolve?

The inventory counted original P0/P1 word slots on twenty nonempty validation sheets after excluding the previously specified sheets. IT had 718 uncertain slots among 7,490 (9.59%). ZL had 1,869 among 7,612 (24.55%). The largest pooled uncertainty after omitting any one sheet was 12.48% and 27.10%, respectively. An ambiguous adjacent boundary makes the slot uncertain. The counts retain separately readable slots elsewhere on the same line. This admission used lengths and masks only.

For each input letter the historical floor was the minimum incident fraction among 71 Fontenay charters in 27 cartons, Pliny's *Natural History* XVI, and Alcherio recipes 1–20, rounded down to one percentage point. We took the lower floor of the written and expanded readings. Only left e (33%) and canonical right i (36%) exceed ZL's worst-omission uncertainty. In the alternative reading of i, only left e retains that opportunity. The figure below is the upper bound for e in the hardest ZL omission under different allocations of missing slots. It assumes no extra matches from other rows. These are calculated capacities, without a native sign count.

| Actual fraction containing e | Smallest possible upper bound | Expected if erasures are independent | Largest possible upper bound |
|---|---:|---:|---:|
| 23% (ten points below floor) | 27.10% | 43.86% | 50.10% |
| 13% (twenty points below floor) | 27.10% | 36.57% | 40.10% |
| 0% | 27.10% | 27.10% | 27.10% |

For missing fraction m and compatible fraction p these values are max(m,p), m+(1−m)p and min(1,m+p). An extreme left-row deficit is therefore measurable in principle. A representative ten- or twenty-point deficit could disappear in the transcription uncertainty. Historical floors, document counts and masks · Original mask denominators

## Whole-work calibration

The first held collection contained 33 Fontenay charters from 13 other cartons and Vitruvius's *De architectura*. The correct column was always retained when source uncertainty was granted every possible sign. The written layer had 2,765 unresolved source slots in 62,541 words and the expanded layer had 903. These charters share the fitting archive and formulas. Vitruvius is one other technical author. Fontenay edition and rights · [Technical editions](F1R_FORWARD_WHOLE_WORD_CONTROLS.md)

The independent challenge used all 521 Tuscan charter IDs in the Late Latin Charter Treebank. The four underlying editions preserve regional documentary Latin dated AD 774–897. We reunited all three UD splits by charter ID, retained surface multiword tokens once, omitted punctuation, and counted 207,126 word slots, including 442 undecidable slots. Known letters outside the documented rows received distinct opaque signs, a legitimate completion with few accidental matches. The rule tested all fixed rows simultaneously in each column. A single strict deficit excluded the generating column. [Release and licence](https://universaldependencies.org/treebanks/la_llct/index.html) · Pinned source bytes

| Control unit | Left false exclusions | Right false exclusions | Either column |
|---|---:|---:|---:|
| Individual charters | 32/521 (6.14%) | 33/521 (6.33%) | 33/521 |
| Consecutive pools of at least 7,500 words | 0/26 | 0/26 | 0/26 |
| Remaining 5,395 words | 0/1 | 0/1 | 0/1 |

The historical 3% floor for f accounted for **every** left failure and 32 right failures. Charter 85:4 offers seven compatible words in 381 fully readable slots, or 1.84%, even though the stipulated column generated every word. On the right one charter each fell below q and u, with overlapping failures. No left e deficit appeared. Duplicate span metadata occurred twice in the UD release. Its distinct sentence IDs were retained, including two identically transcribed subscriptions to charter 80:19. All 521 documents are historical units within a regional corpus. The 26 pools reuse the same documents and supply a volume sensitivity. Per-document replay, floors and pool membership · [Code](../tools/f1r_independent_charters.py)

**Decision.** The failing rows are already below the ZL missing-slot fraction. The archival failures demonstrate that the proposed twelve-row historical floors can reject real whole works in good transcription. They do not demonstrate that the present masked manuscript panel would yield a false deficit. The pooled success and the absence of a left e failure could motivate a separate, prospectively justified test tied to a comparable genre and document scale, with fresh whole-work controls. Selecting e alone after these returns would reuse the challenge. Neither f1r column received a manuscript verdict.
