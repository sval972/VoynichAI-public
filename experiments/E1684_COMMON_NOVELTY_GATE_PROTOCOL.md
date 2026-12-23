_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1684 — Separate vocabulary coverage from same-page recurrence

## Bounded decision

1. Select a factorial comparison of stock coverage and earlier-word
   reuse. In E1683, exact memory improves all-word forecasts and raises
   the repeated occurrence rate without resolving excess novelty.
   E1671 separates coverage from conditional spelling for static laws.
   E1674 group deletion reduces that static binary error but undershoots
   actual novelty. E1675 shows the assigned folds have modest extra
   novelty relative to matched folds. Estimate coverage by deleting
   whole internal fitting folds, then test whether page memory retains
   a score and repeat advantage at a shared coverage forecast. A gain
   that disappears is consistent with coverage explaining the earlier
   score gain. A retained gain identifies within-branch recurrence
   information. A joint rate miss leaves the respective processes
   inadequate for this conditional account.
2. Park a fixed copy/edit blend. Its two donor mechanisms answer
   different forecast questions and neither fixes the coverage error.
3. Park new physical/source access given current scope limits.

## Frozen scope and laws

Read the pinned E008 derived TRAIN archive once per phase. Bounded SHA
history UNKNOWN, reconciled with E008, E1588, E1620 and E1670–75/83.
Preserve views, 3,047/7,704 E1670 positions, 816/1,850 original novel
occurrences, actual offsets and line gaps. Omit actual word one. Supply
length, role, endpoints and layout. No target membership or earlier

Q and COPY are E1683's exact static and past-page laws. Freeze the
original memory strength. Within each outer fit, a fitting occurrence
is NOVEL-INNER when all eligible occurrences of its spelling have its
own inner physical fold. Use all eligible fitting words as E1674.
Use the same global, role-length and role-shape smoothing (1/1 then
8/8 pseudo-events) as E1674. Compute GROUP deletion on that same fit
as a binary diagnostic. An inner fit uses three original folds and
outer queries use four. This budget mismatch is retained explicitly.

For GATE and GATECOPY, draw off-fold stock membership from the same
fitted fold-deletion chance before choosing a spelling. The spelling
law in that branch is Q or COPY renormalized over the chosen branch.
The COPY branch mass is (7 times Q branch mass plus earlier same-shape
occurrences in the branch) divided by 7+n. Generation uses the model's
own earlier words. Draw the gated COPY branch by weighting conditioned
Q and the restricted uniform occurrence list by those two terms.
Known Q draws use the finite weighted stock. Novel Q draws reject
known forms from a fresh Q draw, with a 65,536-attempt safety stop
classified as incomplete. Score full proper conditional likelihood
for all four laws and save separate binary/conditional contributions.

## Decisions and limits

Require 1,000 scored positions, 100 in each stock branch, 300 with
earlier history, and 20 groups in each view. Primary discrimination
requires GATECOPY over GATE by >.02 bits per word with positive
group-bootstrap lower endpoint in both views. Secondary assess GATE
over Q and GATECOPY over COPY at the same threshold, and compare
fold versus group deletion binary scores. Use 2,000 paired group
draws at 1684000 plus view index. No alternate thresholds or retuning.
Use E1672's unchanged five-rate panel, 49 draws per law and view,
seed 1684100 + 10000*view index + 100*law index + replicate.
All rates must be within five per 1,000 and in the envelope in both
views. Keep score and generation outcomes separate.

Qualify exact gate construction under two methods, branch normalization
and weighted draws, invented outer-fold leakage and recursive generation
controls, full-size owned gzip and complete audit. Expected under two
minutes per phase. Hard caps 180 s, 512 MiB, 16 MiB final and 4 MiB
progress. Preserve failures and retire unused passes. No native retries.
The laws condition on recorded layout and literal units; no historical
chronology, spelling mechanism, language or meaning is established.
