# What E1102 taught us

This companion explains the [original technical report](E1102_FIXED_STATE_PREFIX_ELIGIBILITY_REPORT.md).
The original report, protocol, prediction and results remain unchanged.

**Question.** A copying program tries to add a starting piece to a word. After
a particular previous-word ending, it strongly favors one piece. Does that
preference make its first attempt more likely to pass the program's next check?

**Approach.** We examined every registered instance in two saved runs. For each
instance, we kept the original word state and random draw fixed, then compared
the favored choice with the ordinary choice. Two separately written
implementations agreed on every selected case and its exact source location.
We did not generate another text or change the program to improve its scores.

**Finding.** The ordinary choice passed more often. In one run it passed59 of162
first attempts, compared with21 for the favored choice. In the other it passed34
of103, compared with19. Each choice still won some individual cases; this is a
comparison of the complete totals within each of these two runs.

**Why it matters.** A strong preference written into a program does not guarantee
that the suggested piece will fit the next condition. Here, favoring the piece
reduced the number of eligible first attempts. This helps explain the program's
behavior more precisely than counting how often its preference was triggered.

**Limits.** A failed first attempt can be followed by more attempts. These counts
do not tell us how many finished words would change or explain the earlier
whole-text mismatch with the manuscript. The runs and rules were already informed
by Voynich examples, so they are reused development material. Software agreement
does not establish a historical writing process or an independent physical
reading. No Voynich word, language, sound, key or translation has been identified.

**Next step.** Close this specific program test without tuning it or adding
seeds. The decipherment program still needs independently supported evidence
about real writing units, meanings, or a complete constrained encoding mechanism.
