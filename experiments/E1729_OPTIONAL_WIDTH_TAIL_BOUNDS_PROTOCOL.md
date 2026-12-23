# E1729 — Do optional width encoders predict too many longer runs?

## Bounded decision

1. Select a direct finite-width test on eligible TRAIN. E1728
   independently doubles a known source letter and reproduces
   sharp stopping plus two scaffold-conflict floors. It also
   shows line sharing can match the two page thresholds. These
   two mechanisms predict specific longer runs that were outside
   those three summaries. E1621 records a very short i tail.
   Test the new conditional probability bounds without fitting
   latent source run counts. A separate per-mark model may
   escape the six-mark prediction and must face its own bound.
2. Park more historical letters, rate choices and artificial
   control variations. They cannot resolve actual tail evidence.
3. Park new source, protected or physical inspection. Existing
   recorded lengths suffice for these explicitly conditional laws.

## Cohort and alternatives

One exact E008 derived TRAIN pass per phase. History UNKNOWN,
reconciled with E008, E1621, E1700, E1703 and E1728. Use the
two strict EVA views separately. Keep every retained word with
one internal i run and nonempty flanks. Actual first words
remain omitted. Keep exact widths, line, page and physical
group identities. The agreed complete-tail subset is descriptive
and receives no extra independent decision.

Each law conditions on supplied recorded boundaries and the
eligible roster. Latent source run lengths are arbitrary fixed
positive integers. The chance of doubling is at least .60
and at most .80 for each decision. It may vary freely between
eligible decisions within that range. The interval is fixed
around E1728's .70 and is not estimated from these tail counts.

1. WHOLE_WORD chooses independently for each source run whether
   to leave length r or write length 2r. Condition on the exact
   positions recorded as 3 or 6. A latent 3 is always admitted
   and gives 3 with chance at most .40. A latent 6 can only
   contribute a failure. Other latent lengths cannot enter.
2. WHOLE_LINE shares this scaling across a line, independently
   between lines. Condition on the exact set of lines containing
   a 3 or 6. A line with a latent triple is always admitted,
   and contains a recorded triple with chance at most .40.
   Other admitted lines contribute failures. Score one outcome
   per line, avoiding a false word-independence assumption.
3. PER_MARK chooses width independently for every latent
   source sign. Condition on the exact positions with width at
   least 3. A latent pair gives 3 versus 4 at conditional chance
   at most 4/7 for 3, attained at both doubling rates .60. A
   latent triple gives 3 only if all three choose one mark, at
   probability at most .064. Larger source runs cannot give 3.

## Exact decision

For each view and law, require at least 15 admitted units in
eight physical groups. The conditional number of successes is
stochastically bounded by a binomial with the stated cap.
Use its exact upper-tail probability as a conservative bound.
Call a law incompatible in this scope only when both views
pass support and both full and worst one-group-deleted bounds
are at most 1/300. Report support and outcomes separately for
all three laws. No narrower rate, sign, group or cohort rescue.
Also report how many eligible success labels must be flipped
to make the full bound exceed the threshold. This is a formal
count sensitivity and does not model transcription errors.

The experiment follows already known broad tail summaries on
reused TRAIN. It tests new explicit mechanism predictions,
not an independent discovery of the recorded widths. It does
not exclude dependent, context-gated, lower-rate or different
physical-width laws. No historical sign values or meaning.

Qualify exact conditional caps by enumerating latent lengths
and decisions, heterogeneous rates, line dependence, exact
binomial recurrences and full invented replay. Expected under
one minute per phase. Hard 120 s, 512 MiB, 16 MiB output and
4 MiB progress. No raw, image, protected, outside access or
native retry. Preserve original failures and unused passes.
