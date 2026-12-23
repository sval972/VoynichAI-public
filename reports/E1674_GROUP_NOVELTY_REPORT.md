# E1674 — Group-aware coverage improves novelty forecasts but still misses the rate

## In plain language

The earlier models generated far too many spellings absent from the
training stock. We tested two ways to estimate that probability
from observed vocabulary. One counts spellings seen only once.
The other counts spellings confined to one manuscript group, even
when they occur many times there. Both predict the same held-out
words given their length, endpoints and line role.

Both estimates scored substantially better than the old novelty
forecasts. The group-aware estimate was closer to the observed
rate in both readings, while the score difference between the
two estimates missed the joint rule. Both still underpredicted
novelty. The next block will check whether the composition of the
fitting stock explains some of that remaining difference.

## Frozen evidence

UNRESOLVED_GROUP_NOVELTY, AUDIT_PASS 2.220e−16. Freeze
e1443d239177aecf2e62941dc5dbea7030e62e7f. The exact 3,047/7,704
admitted and 816/1,850 novel counts reproduce.

| Novel words per 1,000 | ZL | IT |
|---|---:|---:|
| Observed | 329.435 | 301.847 |
| Occurrence removal | 255.572 | 217.079 |
| Group removal | 281.925 | 232.407 |
| BASE | 578.693 | 489.309 |
| SPLICE | 558.315 | 488.762 |

GROUP minus OCCURRENCE is +.00663 bits [−.01133,+.02330]
ZL and +.01442 [.00769,.02251] IT. GROUP minus SPLICE is
+.19514 [.08694,.31101] and +.15250 [.08657,.21769]. Both new
forecasts beat both original rivals, with no joint winner under
the rule requiring all three comparisons. None fits the novelty
rate within five per 1,000 in both views. Counts and labels use
the same fixed physical TRAIN folds. This predicts a binary
coverage event given word shape. It gives no spelling, historical
causality or meaning result.

Two exact E008 derived TRAIN passes consumed and closed. Both
phases under seven seconds and 188 MB. No raw, protected, images,
outside input, earlier result payload or retry.
