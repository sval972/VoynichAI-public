# Can spelling tell us whether writing restarts across a drawing?

26 November 2026 · E2369 · Closed before target scoring

If a drawing breaks a herbal line into two pieces, the last word before the drawing and the first one after it might behave like the end and start of an ordinary line. If the writing continues over the blank, both might behave like interior words. Both transcriptions agree on the adjacent words and their positions at 98 interruptions on 27 eligible leaves. At 23 of those interruptions on 16 leaves we could compare each word with ordinary words of exactly the same length on at least two other lines of the same leaf, at both relevant positions.

Before asking how the 23 interruptions behave, we gave the method examples with known answers. For each interruption we substituted ordinary line ends, starts or interior words from that leaf. We asked the rule to identify a known end followed by a known start as a full restart, two interior positions as continuation, and to withhold a joint conclusion when only one side resembled a line boundary. We kept the number of cases, leaves and exact word lengths fixed. Each known probe and its entire source line were withheld from its own comparison set.

| Positions supplied before / after | Called restart | Called continuation | Unresolved |
|---|---:|---:|---:|
| End / start | 21 | 1 | 178 |
| Interior / interior | 0 | 26 | 174 |
| End / interior | 0 | 10 | 190 |
| Interior / start | 1 | 1 | 198 |

The frozen rule required at least 160 correct calls out of 200 for each of the first two rows. It recognized only 21 and 26. It usually withheld a joint call on the two mixed cases. An independent implementation reproduced all 36,800 single-side ranks, 800 verdicts and every leaf omission. The substitutions reuse real words on a small set of leaves; the 200 panels measure performance under resampling and cannot be interpreted as 200 independent manuscripts.

The twenty-three real interruptions received no score. We cannot use this spelling test to decide whether a drawing restarts the writing routine. Evidence that could change the decision would be a rule that can first recover the known positions at these widths, across multiple leaves, while distinguishing a reset on only one side. The underlying reading order and H001–H004 ratings remain open.

[Preregistration](../experiments/E2369_DRAWING_RESTART.md) · Exact control results · Independent audit
