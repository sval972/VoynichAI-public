# E1681 — Cross-page lexical sharing helps but misses the joint score margin

## In plain language

We compared a model that starts a fresh spelling repertoire on
each page with one that carries its preferences across pages of
the same physical group. On a single isolated page, the two give
exactly the same probabilities. The test therefore asks only whether
sharing across pages improves predictions.

Both sharing models beat independent word draws. Sharing across
pages also improved the score in both readings, but the ZL gain
over a page reset fell short of the declared margin. The group
model predicted unfamiliar-word repeats within five per 1,000 in
both readings. It missed the all-word repeat rate in ZL. The next
test will compare full-interior copying with reuse of a shorter
prefix in near neighbors.

## Frozen evidence

UNRESOLVED_CROSS_PAGE_REPERTOIRE, AUDIT_PASS 3.553e−15.
Freeze 9de6dc3ef6576f1bfe5d202b7b687ef982eedf24.
Cross-page support 678 positions in 27 groups in ZL and
2,169 in 33 IT groups. All 3,047/7,704 queries retained.

GROUP minus PAGE is +.01622 [.00457,.02991] bits ZL and
+.02224 [.00880,.03795] IT. The ZL point estimate misses .02.
PAGE minus IID is +.05575 [.02726,.09407] and +.04682
[.02715,.06680]. GROUP minus IID is +.07197 [.03904,.11368]
and +.06906 [.03982,.10062]. Novel-only GROUP minus PAGE
is +.01676 [−.00238,.04202] and +.03650 [.00760,.07036].

Observed group-history repeat rates are 131.505 and 180.340
per 1,000. GROUP predicts 119.763 and 176.917. Novel observed
rates are 13.866 and 13.720 versus GROUP 11.662 and 18.085.
The novel diagnostic does not replace the main all-word decision.
All laws receive lexical membership, word geometry and layout.
These results concern predictive dependence on typed spellings.
They give no historical order, physical reading or word meaning.

Two exact derived E008 TRAIN passes closed. Both phases under
9.1 seconds and 215 MB. An initial invented fixture had no
matching word lengths across its invented page sides. Corrected
before the native freeze, with the original fixture retained.
No E1680 result file, protected output, raw, images, outside
access or retry.
