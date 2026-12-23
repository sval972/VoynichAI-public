# E1671 — Splicing still predicts which known spelling occurs

## In plain language

A model can gain by predicting that a word will be familiar, or
by choosing the right spelling after deciding how likely familiar
words are. We separated those two parts of the earlier forecast.
Every new model used the same chance of a familiar word. One
hybrid used splicing to choose among familiar spellings and
two edits to choose among unfamiliar ones.

Splicing was better at choosing a known spelling in both
transcriptions, even after removing its advantage at predicting
whether the word would be known. Two edits chose unfamiliar
spellings better in IT. The ZL range remained wide and crossed
zero. The hybrid improved on most comparisons but did not
beat the splice forecast by the required amount in ZL.

The comparison supplies length, role and endpoints. The next
test asks whether the frozen rules reproduce recurrence and
nearby spelling relationships when they generate the interiors.

## Frozen evidence

UNRESOLVED_MEMBERSHIP_DECOMPOSITION, AUDIT_PASS 4.441e−16.
Freeze 738808845237e06af9d51cfe2abb7df39055731a.
All E1670 admitted totals reproduce, with 2,231/5,854 known
and 816/1,850 novel words in ZL/IT. The exact fitting stock
mass is independently checked in 803/1,425 role-fold-shape
slots. Active sums are rational; baseline sums use compensated
and high-precision arithmetic. Score decomposition reproduces
the original complete log scores.

| SPLICE minus EDIT2, bits per word | ZL mean [range] | IT mean [range] |
|---|---:|---:|
| ALL membership | +.30651 [.24331,.37969] | +.21405 [.16872,.27396] |
| ALL conditional spelling | +.14805 [.00692,.28628] | −.03031 [−.10904,.04430] |
| KNOWN conditional spelling | +.31225 [.17432,.48509] | +.14745 [.06487,.22260] |
| NOVEL conditional spelling | +.04824 [−.25224,.35452] | −.39163 [−.60364,−.19472] |

The common-membership hybrid minus SPLICE is +.01018
[−.10941,.13671] in ZL and +.12922 [.06713,.19511] in
IT. ZL fails both the .02 point criterion and positive lower
endpoint. The other hybrid comparisons clear both views.
No joint hybrid or specialization verdict. The recurrence
decomposition concerns the supplied off-fold stock and gives
no interpretation of the sign system or word meanings.

Two exact derived E008 TRAIN passes closed. Producer 10.04 s,
auditor 7.52 s, under 216 MB. Before freezing, qualification
removed an arbitrary numerical floor on valid very small
probability masses and added a stable complement check. The
earlier draft and full owned runs are retained. No raw,
protected, images, outside input, prior payload or retry.
