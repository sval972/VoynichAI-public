# E1614 — The two-neighbor gain carries to the reused validation roster

## Plain-language account

We froze the missing-sign forecasts using training data alone, then
tested the same task on the previously used validation pages you
authorized. The model had to choose a missing sign from all 26
transcription signs. It knew the word's other signs and the position
of the missing one. One forecast used each neighbor separately.
The other also learned how the two neighbors interact.

The interaction improved the probability of the recorded sign
in both readings, both overall and when the masked word was absent
from training. The gains were about .065 and .074 bits per sign
overall, and .053 and .052 on unseen masks. The result passed the
frozen transport rule and the independent audit.

This is useful evidence that the specific local relationship carries
to another previously used set of folios. The data and readings are
related and the validation roster has prior exposure. It is neither
a fresh decipherment confirmation nor evidence of meaning. The next
training study, selected before these outcomes were inspected, asks
about predicting two separated missing signs at once.

## Frozen results and scope

`TRANSPORTED_LOCAL_INTERACTION_FOR_HIDDEN_SIGN`, `AUDIT_PASS`,
freeze `cca695710e5ffbea016dcdb3b8b56d29602a2277`.
Equal-group correct-sign log2 gains per target, with descriptive
fixed-data ranges on the full reused roster.

| Witness and cohort | Joint minus Additive | Template minus Joint |
|---|---:|---:|
| ZL, all | +.065299 [.043733, .088640] | +.009287 [−.001536, .020571] |
| IT, all | +.073539 [.048055, .101549] | +.012871 [.000247, .026750] |
| ZL, unseen mask | +.053291 [.035327, .072566] | exactly zero |
| IT, unseen mask | +.052305 [.023412, .080216] | exactly zero |

Both support gates pass. The 307/702 original lines and
2,022/5,130 tail words yield 1,970/4,364 targets, including
859/1,576 unseen masks. All cohorts span all 17 groups. The
TEMPLATE diagnostic supplies no change to the primary decision.
No historical writing system or certified intermediate breakthrough.

The existing exact E1111 standing authorization was applied to
the same 17 groups and 34 pages, excluding f57. Each of the two
ledgers was read once per phase, with the same byte-identical
audited TRAIN parameter archive read once per phase. Two earlier
TRAIN parameter-build passes also close. All protected outputs
are `VAL_EXPOSED_NEVER_TRAIN_DESIGN`. No raw, images, STA,
FINAL, provider TEST, other validation, or old protected results.

All exact posterior digests and rank fields agree. Maximum
resampling difference 2.776e-17. Native runtime 6.630 and
6.529 seconds, working set below 106 MB. No retry or scope
expansion.
