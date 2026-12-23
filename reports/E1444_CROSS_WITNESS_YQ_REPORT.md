# The cross-witness y/q gain comes from junctions with identical flags

4 November 2026. Cycle 74 block 5. E1444 frozen at `d92a6a1815`.
Full CROSS_GAIN, discordant UNASSESSABLE_SUPPORT, AUDIT_PASS.

## Plain-language account

We asked whether the `y` at the end of one word helps predict a
`q` at the start of the next when the two signs come from different
transcriptions. We compared the same numbered word junction only
when both words agreed after removing the optional `y` and `q`.
Both forecasts used the same word lengths and position controls.

The cue improved the forecast in both directions. The two
transcriptions recorded the same `y` and `q` flags at every
retained junction, so the gain is the same as when both signs
come from one transcription. This verifies the association on
the selected agreement subset. It leaves open what happens at
disputed junctions and how well a model learned from the
agreement subset predicts words outside it.

## Observations

The union held 1,578 loci. One witness lacked an eligible record
at 899, and 95 shared loci had different word counts. Of 584
equal-count loci, 583 supplied retained junctions. The local
mask rejected 317 junctions and retained 3,909 in 43 physical
groups. Each witness had 770 q openings and 3,139 other openings
on those targets. Neither y nor q disagreed.

| q target | CROSS minus BASE, bits per target | Paired 95% interval | OWN minus CROSS |
|---|---:|---:|---:|
| ZL | .02452 | [.00279, .04658] | .00000 |
| IT | .02452 | [.00190, .04556] | .00000 |

The intervals differ because the two directions use their
registered resampling seeds on identical score vectors. The
full gate passes. The discordant gate requires 50 y disagreements
with additional group and outcome support. It has zero.

The audit reproduced the union identities, exact local masks,
flags, all 7,818 directed scores and group summaries. It used
alternate masking, fold subtraction and rational probabilities.
Four exact TRAIN-derived passes closed.

## Inference and next decision

The result reproduces the earlier boundary cue on a conditionally
aligned TRAIN subset. The two target vectors coincide and cannot
act as separate confirmations. The test supplies no evidence
about cue transfer when witnesses disagree, which was the
discriminating part of the comparison. No intermediate
breakthrough.

At review, consider transport from the agreement subset to
its complement. Fit the same length-and-role baseline and y cue
on agreed junctions only, then test on each witness's own
within-line junctions excluded from alignment. No cross-witness
position or reading would be assumed in the complement. A
positive result would limit the selection explanation for the
agreement-subset gain. A weak result could reflect changes in
coverage, editorial practice or spelling rather than a
historical mechanism.
