# E1877 - Join association adds no reliable score gain on known removed spaces

## In plain language

We deliberately removed spaces in a known historical edition
and compared those words with unchanged words of the same length
that also looked splittable. Earlier work showed that combining
familiar words already detects this intervention well. We added
two rules for the signs where the pieces join. One came from
inside words and the other from across recorded spaces.

Neither new rule improved the forecast reliably. The original
model still identifies the altered word about 95% of the time,
and nearly all accepted cut locations remain correct. The
Voynich result favoring within-word sign patterns has therefore
shown predictive value, but this control has not shown that
the added association identifies a removed space. Next test
whether whole and fragment branches prefer different association
rules when they also have to predict width.

## Frozen evidence

**KNOWN_SPACE_JOIN_OPEN**. Both forms meet support and reproduce
the exact E1860 pair counts, 2,928 abbreviated and 2,801 expanded,
across 123 page events per form. Positive cases retain the true
removed cut. Both fitting maps draw the same number of pairs
from the same accepted runs. Score in bits per matched assignment.

| Contrast | Abbreviated [range] | Expanded [range] |
|---|---:|---:|
| ACROSS minus FUSE | -.001338 [-.002698,-.000130] | +.001135 [-.000048,.002376] |
| WITHIN minus FUSE | -.003220 [-.006897,.000553] | +.001818 [-.001922,.005517] |
| ACROSS minus WITHIN | +.001883 [-.001799,.005739] | -.000683 [-.004453,.003007] |

None clears the .005 minimum and all deletion requirements.
The true-cut probability differences are small. ACROSS minus
FUSE means are +.000150 and +.000146 bits. Both true-cut
lower endpoints are above the -.005 guard. They cannot rescue
the missed assignment criterion.

| Model | Abbreviated accuracy / accepted correct | Expanded accuracy / accepted correct |
|---|---:|---:|
| FUSE | .95478 / 2919 of 2921 | .94739 / 2791 of 2795 |
| WITHIN | .95600 / 2919 of 2921 | .94776 / 2789 of 2793 |
| ACROSS | .95468 / 2919 of 2921 | .94721 / 2790 of 2794 |

The test concerns a high-accuracy intervention on one edition
in two related forms. It does not determine whether association
could be useful in other contexts or with less informative
complete-word evidence. No Voynich text entered.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.22e-15. Four
exact E013 derived passes closed. No raw edition, manuscript
text, protected data, image or outside access. Each fold retains
a checksum of its matched assignment identities.
[Protocol](../experiments/E1877_KNOWN_SPACE_JOIN_ASSOCIATION_PROTOCOL.md)
and closure.
