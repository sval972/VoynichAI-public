# E1312 — Too few exact sign swaps for the planned comparison

4 November 2026. Cycle 48 block 2. Freeze `498d398767`.
Outcome `UNASSESSABLE_SWAP_SUPPORT`. Independent `AUDIT_PASS`.

## Plain-language account

Two words that differ at exactly two positions can sometimes be
made identical by exchanging those two signs. We asked whether
these swaps occur more often than the local spelling model
expects. We held the earlier donor and target length fixed and
planned to compare a rule favoring swaps with a rule favoring
other replacements and the unchanged spelling model.

Swaps were rare in the observed pairs. ZL supplied seven in
four leaf groups, short of the required 15 in six groups. IT
supplied 38 in 15 groups. The audit reproduced the counts.
The frozen rule stopped the score comparison in both views.
The counts describe the eligible donor-target pairs. They
leave any excess over the spelling baseline unmeasured.

This closes the exact swap comparison and meets no intermediate
breakthrough standard. The next question is whether one-sign
replacements learned on other leaves can predict a different
word with a different unchanged spelling. That could separate
shared replacement rules from preferences tied to a local word
family. Check prior work, support and a fair local spelling
baseline before registering the comparison.

## Frozen evidence

| EVA view | Two-change pairs | Groups | Swaps | Groups with swaps | Other replacements |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 1,687 | 28 | 7 | 4 | 1,680 |
| IT | 13,087 | 41 | 38 | 15 | 13,049 |

All included pairs had both an exchange and a nonexchange
alternative under the local law. The two observed swap shares
were about .41% and .29%. Multiple pairs can share a target,
so these shares do not estimate the prevalence of a historical
editing operation. Both views passed the workload gate.
ZL failed both observed-swap support minima. No probability
scores or group ranges were calculated.

Fifteen owned checks passed after a three-change example was
corrected to a two-change replacement. The initial check
result was retained before registration. Producer 2.47 seconds
and audit 2.94 seconds. Both output digests are identical.
Four derived TRAIN frame and eight numeric archive passes
closed. See [the protocol](../experiments/E1312_SWAP_VERSUS_REPLACEMENT_PROTOCOL.md)
and the exposure and closure record.
