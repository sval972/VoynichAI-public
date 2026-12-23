# E1207 — Does immediate duplication improve complete-word prediction?

Cycle 28 block 2. Registered before implementation and new input reads.

E1206 found too few exact adjacent tail repeats under the frozen AGE_SEP law,
even with observed word counts. E1133 tested an accumulating cache, E1159
tested page memory and edits with matched first-glyph probabilities, and
E340/E346 tested earlier fixed edit mixtures. Those procedures remain closed.
Test the distinct prediction that the missing probability belongs to a single
immediate exact duplicate, rather than to a copy at a nearby but different lag.
No edits, cache, donor search, rate fit, or favorable repetition subset.

Use the exact two E1165 TRAIN frames and each phase's E1193, E1198 and E1205
numeric outputs, one pass per named file and phase. Exact frame history
lookups missed the index. Manual review establishes prior identities and
closed uses. Preserve E1182 grouping, line eligibility, f2/f7 exclusion and
physical folds. No raw text, protected data, external stock, or new fit.

## Frozen rivals

Base is E1205 AGE_SEP. Supply the first word, then predict the count and every
tail word including its full spelling and stopping. The common E1205 shared
count law is charged for the observed group count vector. Every spelling factor
is conditioned on only the already paid prefix. Both copy rivals equal the
base on the first two tail words. At each remaining tail word, draw from the
unchanged base with probability 127/128 and output the exact donor word with
probability 1/128. The donor is the previous tail word for NEAR and two tail
words back for FAR. Both use the same baseline context, donor eligibility,
weight and target. No prior word is uncharged except the supplied first word.
After any generated word the next context uses its actual last glyph.

The weight is a single small fixed approximation to E1206's pooled repeat
shortfall per opportunity. This is adaptive TRAIN design, with no new rate
estimation or claim of optimality. Sum the base and copy routes when they
agree, and charge the probability of foregoing a copy on every other word.
The first-glyph distribution may change when the exact copy route is added.

Require 600 common donor opportunities and 20 leaves with at least ten in
each witness before the comparison. Score complete tails, including words
that cannot use a donor. Denominator all tail glyphs, equal leaf weights.
Use 2,000 paired draws, seeds 1207000 plus view index. NEAR must beat both
BASE and FAR by more than .005 bits/glyph with positive lower bounds in both
witnesses. Otherwise `MISSED`, or `UNASSESSABLE_SUPPORT` if the gate fails.
Keep all signed effects, donor match counts and nonmatch costs. This is a
predictive comparison on observed word boundaries, not proof of historical
copying or adequate free generation.

Qualify normalization, multiple routes, zero-copy reduction, paid donor
order and stable probability arithmetic. Audit independently cut words at
stop positions and sum both routes with separate arithmetic. Verify original
event hashes and baseline spelling scores, counts and resampling. Forecast
under one minute per phase and 16 MiB output, hard caps 600 s and 128 MiB.
Preserve partials and close consumed and retired passes without retries.
