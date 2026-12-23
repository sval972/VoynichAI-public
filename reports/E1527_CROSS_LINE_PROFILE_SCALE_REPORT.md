# E1527 — Archived score semantics stopped the scale comparison

5 November2026, cycle92block3. **UNASSESSABLE_ARCHIVE_SCORE_SEMANTICS**.
No manuscript scientific score, support aggregate or audit was completed.

## Plain-language account

The planned question was whether the fixed spelling-and-boundary profile should
reset at every line or persist across a page. All models would give each line
the same probability when considered alone. Invented examples verified that
comparison, but the first archived-record check failed before scoring began.

The archive calls one value “full”, yet that value is a gain relative to the
unmodified spelling mixture, not the absolute line probability. The new check
incorrectly compared the reconstructed absolute probability to that gain. The
finite tests used the same mistaken field convention, so they did not expose
this mismatch. This is an avoidable implementation error, not manuscript evidence.

One new owned-numeric file pass was consumed and closed. The auditor pass is
retired unopened. The original code, failed receipt, zero-byte progress and
protocol remain unchanged. No corpus, protected material, source page, image or
annotation was opened. No result meets an intermediate-breakthrough standard.

Next register E1528 as a new bounded numeric study using new scoped passes,
not a reopening of this study’s retired pass. Correct only the archived invariant
by adding its saved baseline log probability. Independently qualify the actual
ratio-score schema and a deliberately wrong absolute-score control before input.
Keep all intended models, support and decision thresholds unchanged. Routine new
owned TRAIN-numeric study execution is already authorized by the current user;
this does not override an old closed native scope or protected-data rule.

## Exact diagnosis and limits

Freeze5826fbbfc7, firstrecord4725 discrepancy57.794680358311155nats. Source
results/E1505/producer.json.gz SHA6c90e4254171e4a5e674878bf21326eecfec304ca65958431e924328c3a4294d.
Only static code tools/E1505_math.py:mixture was examined after failure, not
another source-payload pass. Its full=numerator-base, where base=logsum(logW).
The reconstructed numerator is the intended absolute D line log density. Thus
its archival check must compare numerator-base to saved full*log(2). This is
not a change to a probability law, but it is a change to a frozen check and
cannot be patched into E1527 after its consumed pass. E1505’s original failed
sign diagnostic remains UNASSESSABLE_AUDIT; no later invariant repairs it.

1024 finite joint laws normalized and shared single-line marginals before
input. Those mathematical checks remain useful, while the archive qualification
failed to represent actual semantics. All original failures remain visible.
