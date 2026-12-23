_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2188. The historical expansion order effect survives attached marks

## Plain-language summary

An earlier comparison in a readable medieval manuscript
found that expanding documented abbreviations made a longer
sign history more useful for ordering the signs inside a
word. Some of the comparison spellings could put a combining
mark next to a different base character. We repeated the
comparison on the same pairs in both arms, with fixed outer
signs, and required one arm to keep each mark attached to
its original base.

The longer-history advantage still increased after expansion.
It also increased among the 110 pairs where keeping marks
attached changed which spellings could be considered. The
difference between the two ways of making candidates stayed
uncertain. Too few pairs preserved identical outer signs to
settle that stricter question. This is evidence about the
known expansion in this edition. Next assess Voynich ordering
against both recorded versions of an intact line.

## Frozen result

All paired words preserve codepoint width and the original
E2099/E2112 line and page event provenance. Both arms use
the E2112 fitted codepoint choice laws with common longer
continuation and position factors. At each version the same
literal first and last two codepoints stay fixed. INTACT keeps
each block of base plus following marks together, and RAW
permutes middle codepoints individually. Only words with
the fixed edge cuts outside marked blocks are eligible.
Every recorded spelling remains in both candidate sets.

| Panel | Pairs / page events | Intact change [range] | Raw change [range] | Intact minus raw [range] |
| --- | ---: | --- | --- | --- |
| Common | 636 / 122 | +.143 [.070, .227], positive | +.124 [.064, .194], positive | +.019 [−.007, .049], open |
| Candidate set affected | 110 / 70 | +.536 [.224, .847], positive | +.482 [.164, .799], positive | +.054 [−.108, .192], open |
| Identical edges | 86 / 62 | Unassessable | Unassessable | Unassessable |

Units are equal-page-event bits. Each arm's change is the
expanded minus written long-over-short contrast. The
common minimum deletion is +.114 in INTACT and +.106 in RAW.
The affected comparison changes permitted orders in the
written form of all 110 pairs. Every expanded candidate
set is identical between arms on the matched roster.
The 526 remaining matched pairs share the exact candidate
sets in both versions. Practical support for the effect
in both arms leaves their differential open.

Of 25,839 eligible noninitial slots, 2,575 have a documented
equal-width intervention. The common current disposition has
1,659 short, 152 cut-through edges, 104 invariant cases,
24 work-censored, no leading-mark forms, and 636 matched.
The 636 are a different subset from E2112's 782 broader
cases, with their own reconstructed raw estimate. The
earlier exact stable-edge nonpass stays in its original
scope. This single editorial intervention in a readable
source supplies evidence that the earlier broad ordering
effect can persist without detached marks. It gives no
analogous diagnosis of how the Voynich is written.

## Verification and closure

The registered primary is POSITIVE. Both precise derived
page events, original counts and excluded tokens are kept.
Two full invented phases, explicit multicodepoint examples,
independent emitted-result reconstruction and 84 tests pass.
Native phases took 5.294 and 5.758 seconds with maximum audit
delta 1.421 × 10⁻¹⁴. No new source acquisition or protected
data. No novel Voynich reading or certified intermediate
breakthrough.

[Protocol](../experiments/E2188_HISTORICAL_ATTACHED_MARK_PROTOCOL.md) ·
Closure
