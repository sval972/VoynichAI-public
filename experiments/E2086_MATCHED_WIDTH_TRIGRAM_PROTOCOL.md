# E2086 — Complete word prediction with a shared exact width law

## Fixed complete probability law

Use one strict E008 derived TRAIN pass per phase.
Use the original typed noninitial positions, roles
and folds in both witnesses, as in E1716. No actual
first word, true target length, class, spelling or
membership is supplied to the predictor. Each whole
word score includes start, width-dependent content
and stop. Learn only on the other physical folds,
with literal pages separate.

Fit the E1740/E1719 fresh CAL_CLOCK model as the
strong comparator. E1722's exact width routine
supplies its probabilities W(length | role). No
earlier-page copy term enters these three laws.
BIGRAM uses the pure E1716 nonempty word law with
no literal empirical mixture. TRIGRAM uses E2085's
same-role two-predecessor sign law and 20-count
smoothing toward E1716 transition rows. Both stop
with positive probability from every state.

Compute raw BIGRAM and TRIGRAM length probabilities
by exact finite-state recurrences through every
length needed for scored or fitted types. For either
pure law F each complete replacement word probability
is `W(n | role) * F(word | role) / F(length=n | role)`,
where n is that word's own length. Thus every
alternative retains the same group and role-specific
width mass, with no observed width supplied at
forecast time. Partitioning by all possible lengths
proves normalization for the unrestricted word law.
The existing full law already has W and remains
the strong reference. Compute exact probabilities
only through the maximum length needed for the
evaluated score and finite trained stock. Support
outside that computation remains in the model.

## Held scores and absolute readouts

Score FULL, BIGRAM and TRIGRAM per complete word.
Compare all three pair differences, with TRIGRAM
over both rivals primary. Use 2,000 paired physical
group resamples, all single-group deletions, .02
bits/word practical margin and a 10^−9 arithmetic
guard. Give physical groups equal weight. Require
1,000 held positions in 20 groups for both views.
Report a separate off-fold unfamiliar observed
cohort with 150 words in 15 groups and the same
decision rule. This describes the exact whole-word
score on those outcomes without conditioning the
forecast on that status.

For each role and fold calculate the exact unfamiliar
mass as one minus the sum on the complete train
stock. Compare actual minus expected unfamiliar
rates at equal physical-group weights. A separate
conditional repeat check compares exact observed
same-role predecessor repeats on each literal page
to probabilities of those observed predecessor
words under each independent law. Neither predictive
comparison uses that observed history to change
its spelling forecast. Use the .05 novel-rate and
.005 repeat-rate margins with the same paired range
and deletion logic, at 500 eligible positions in
20 groups. Preserve absolute checks separately from
the relative forecast. A common-width score winner
is useful evidence within complete word prediction,
even if independent words still miss recurrence.

## Verification and custody

Run source-free exact small alphabet enumeration of
all words at selected lengths, independent forward and
backward stop recurrences, and the E2085 trigram score
against a directly built normalized transition table.
Reuse E1722's independent convolution/automaton
calculation for FULL width. Qualify both full-size
invented phase launchers and output-only numerical,
fold and input checks. Local CPU, 240 s and 768 MiB,
one MiB progress and eight MiB encoded result cap
per phase. Preserve originals and retire unopened
phases after native failure. No actual retry, source
or threshold expansion, earlier result body, raw,
image, outside or protected access.
