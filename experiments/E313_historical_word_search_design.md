# Prospective E313 historical bounded-word resource design

Unexecuted design while E312 source-free qualification is audited. Do not adopt
or execute before its independent result is sealed. Measure the unchanged
source-only admissible-bound search on the four fixed E301 queries under the
same supplied-source/30units/10uniform TOP1 rules/bound8/epsilon1/1000 setting.
Cold model per query, expansion cap500; source kernels can extend to48characters
for the already fixed six-codepoint historical raw query. Word length bound is
derived from output length, never from a hidden original length.

Expect resource failures to be possible: q<=1 is a correct but loose source
bound, so many high-source-probability words may require inspection. A frontier
result is not a recovered word. Freeze per-case180seconds/512MiB, worker900s/1GiB;
watch extended source-kernel stages and each expansion, checkpoint case outputs.
Time/memory interruption retains limit snapshot and unscored partial status;
expansion limit saves complete frontier/lower+upper bounds. Independently verify
all complete and saved partial certificates; no approximation of mode. Compare
one-marker incumbent bounds/any certified winner with exact E311 answer. Register
predictions of all4complete and both longercomplete before outcomes, preserve
failures, do not tune the old recovery grid or call an incomplete incumbent a
translation. CPU minutes/under100MB new results, no GPU/Azure.

If this source-only bound fails practical gates, a separately qualified writing-
aware admissible bound is a next option. For any known nonempty source prefix,
every compatible complete output must begin with a matching first writing
action. A possible upper bound sums matching background/literal/confirmed-rule
actions and includes every compatible unresolved *matching* rule in numerator
and denominator; confirmed nonmatching rules remain in denominator. Adding
matching possible weights can only increase a normalized ratio, while omitting
unresolved nonmatching weights can only increase it. Maximization across allowed
remaining word lengths is necessary; no assumed mutually exclusive rule masks.
Then sourceprefix times max_t(V_t * first-action-upper(prefix,total-length))
is an admissible wordjoint bound. This is only a proposed proof; it requires
explicit exhaustive counterexample tests before any historical adoption. No
code or output-bound experiment is executed as part of E313 from this proposal.

## Plain-language explanation

**Question.** Does the verified longer-word search remain practical with the real
historical source and its full character inventory?

**Approach.** Try four fixed queries with modest limits and save proofs or honest
unfinished-search records.

**Findings.** None yet; this is a design pending E312's independent audit.

**Limitations.** The language and writing rules are supplied, and a correct search
bound may still be too loose for a practical decoder.

**Next step.** Register the resource pilot if qualification passes; if needed,
separately test a bound that accounts for possible writing actions.
