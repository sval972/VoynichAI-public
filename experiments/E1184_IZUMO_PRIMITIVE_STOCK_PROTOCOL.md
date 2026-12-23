# E1184 Exact primitive stock for Izumo's fitted shelf

Registered 3 November 2026, cycle 23 block 4, before interpreting inventory
records or writing the reduction implementation. This is a documentary model
audit using the public externally fitted stock, with local f7 exposure flagged.

## Inputs and predictions

Use the two manifest-verified CSVs at author commit
`72dd72b0e9e6d1d4248b76ac78f7f435634a932c`. Their raw bytes and Git blob receipts
are preserved under the C23 stock acquisition scope. One producer and one audit
read of each exact local file. The only earlier schema peek read their headers.
Use the PDF sections 3.1–3.5 and 3.8 as the registered semantics and comparison.
Start from neutral `(SPACE, SPACE, 0)` or the state after each possible paragraph
START draw. Follow every positive-probability tablet with replacement. Test
the stopping number after emission at age `prior_age + 1`. An ordinary word
boundary sets the next context to `(glyph, SPACE, 0)`.

The source comparison expects 430 main rows and 600 main tablets in 127
occupied compartments. It expects 414 reachable rows and 584 reachable tablets
in 113 reachable compartments, with no reachable empty state. The eight START
tablets have the weights 6:1:1 specified in the PDF. An identity or reachability
mismatch is preserved as a source-model discrepancy and does not establish a
publication-matched minimum. There is no search over alternate initialization.

Primary question. Can the same observable law be stocked with fewer tablets
than the 584 already reported reachable? Hold fixed the compartment labels,
START and neutral entry laws, with-replacement sampling, and the emission and
stopping mechanism. If the minimum equals 584, the reachable stock is primitive
under these constraints. Record changes in threshold-row count separately from
changes in physical tablet count. This is a finite, exact probability comparison.

## Exact calculation and audit

Producer uses queue reachability. For each reachable compartment and emitted
glyph, merge rows whose threshold produces the same stop decision at every
reachable emission age. Keep the smallest source threshold in each such class.
Divide the class multiplicities by their common gcd within the compartment.
Apply the gcd rule separately to START. Verify that the reduced shelf reaches
the identical states and matches every joint glyph/stop probability by exact
rational arithmetic. The successor is deterministic given that outcome.

Auditor uses successive support expansion. For each compartment/glyph, recover
the class probability masses by taking successive differences of joint stop
probability over ordered reachable emission ages, with the remaining glyph mass
after the final age. The least common multiple of the reduced denominators is
the minimum integer stock for that compartment. Verify the producer's full
emitted-glyph/stop law, START law, state set, row counts, and per-compartment
minimum. This proves minimality within the declared address system. It gives
no bound for a different transducer or merged address system.

Run source-free exact controls for unreachable states, threshold equivalence,
non-equivalent thresholds, gcd/lcm agreement and one-word stopping. Reject a
CSV schema or positive threshold outside 1–1,024 as a technical nonpass,
without clipping. Whole-phase cap 300 s and 64 MiB, with exclusive start markers,
checksummed output and preserved failure/partial receipts. Expected under ten
seconds per phase. No native scoring or raw corpus access. No third-party code,
schedule, or simulation-output dependency. Follow the result with a separate
mechanism selection under the roadmap.
