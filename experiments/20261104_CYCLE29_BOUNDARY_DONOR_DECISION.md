# Cycle 29 — Does exact recurrence extend across the line break?

E1211 recovered most of the pooled within-line repeat shortfall with a fixed
shared word, but did not establish equivalence. The fixed model is closed.
The next question is whether an excess of exact repetitions also crosses a
transcribed line boundary when the target word and spelling context are held
fixed. A rule whose word state restarts at each line gives no special role to
the immediate preceding line. A cross-boundary carry rule favors the terminal
word of that line. Broader local vocabulary can also favor terminal words from
other preceding lines, so include a second preceding line as a comparison.

## Prior-work screen

- E1115 ranked complete line orders by shared-word affinity and found no
  improvement over the layout rule. E1126 found that free local generators
  underpredict broad cross-line word collisions. Neither fixes the same target
  and contrasts the two preceding terminal words at a verified line break.
- E1134's exact within-line ordinal alignment test was unassessable in ZL.
  Its interior-position, supplied-inventory and same-length allocation
  scope remains closed. E1189's disjoint positive quartets also had thin
  ZL support. Neither can establish readiness for a terminal-donor test.
- E1173 tests repeated two-word phrases across arbitrary lines within a leaf.
  E1190 audits strict links and tests a leaf-wide spelling profile. Its 226 ZL
  and 1,213 IT links are upper bounds for available current targets, since
  a target here needs two links and stricter E1182 line admission.

## Selected design pending feasibility

Use the first tail word of each eligible third line in an unbroken same-page
chain of three lines. Supply its first word, with the last glyph determining
the frozen E1205 AGE_SEP base context. Compare exact matches to the previous
line's terminal word and the terminal word two lines back. Both donors are
already observed, play the same line-terminal role, and compete for the same
target. Subtract the BASE probabilities of the two donor spellings before
aggregating the difference. The proximal carry model predicts a positive
remaining difference. A broad lexical preference can raise both without
favoring the immediate neighbor. A nonpositive or imprecise difference
would leave immediate cross-boundary carry unsupported in this test.
The design does not identify physical writing order or copy direction.

Before registration, verify exact source histories, the boundary ledger's
geometry and roles, and the cohort identity joins. Choose a bounded
geometry-only readiness gate before any match or spelling score. A missing
eligible geometry source or inadequate support parks this design. Retain all
equal-donor pairs in the denominator, document their inability to distinguish,
and treat physical groups as the resampling units. No window sweep, fallback
alignment or protected scope. Use existing local CPU code and document exact
per-phase input passes before any source body access. This decision opened
only prior reports and code. It authorizes no input pass.
