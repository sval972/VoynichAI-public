# A page-specific closing-word list can reproduce every shared mark

## Plain-language account

Can we tell where a transcriber recorded a paragraph break just by seeing a short line or a particular final word? We compared lines on the same page. Each proposed rule could inspect the answers and use a different cutoff or closing-word list on every page. That gives an upper limit on how well a fitted rule can do. It also lets a word list memorize a line whose last word occurs only once.

The two readings agreed on the identity and mark status of 254 junctions. Of these, 132 were on 18 pages with both kinds of junction: 39 marked and 93 ordinary, in 12 physical groups. On those pages, **no final word was used before both types of junction on the same page** in either reading. A separate list per page therefore fits all 132 cases exactly. A rule based only on line length, counting one unit per sign and gap and choosing the best cutoff per page, made three errors in each reading and both sign representations. The certified lower bound was zero when the widths could vary. A perfect width-only fit is unresolved.

| On pages with both outcomes | Marked / ordinary | Best word list, errors | Equal-width cutoff, errors (typed / grouped) | Short line or listed final word, attainable errors (typed / grouped) |
|---|---:|---:|---:|---:|
| Same recorded junctions, both readings | 39 / 93 | 0 in both | 3 / 3 in both | 0 / 0 in both |
| Complete ZL roster | 40 / 94 | 0 | 4 / 4 | 0 / 0 |
| Complete IT roster | 189 / 1,003 | 9 | 34 / 38 | 4 / 3 |

On the larger IT roster, eight groups forced errors in the last-word-only rule. Using widths in a four-to-one range forced at least six errors with typed signs and four with grouped signs; the lower and upper bounds leave the best width-only fit unresolved. Adding a closing-word list to an equal-width cutoff produced three to four misses on IT and zero on ZL, passing the registered feasibility criterion. The four-to-one width bound is an analytical assumption. Neither the typed width nor the transcribers' marks were verified against the ink.

The shared sample establishes feasibility for a separate, answer-informed lookup list on each page. It leaves open whether conventional closing words explain anything on an unfamiliar page. The next test should hide the marks on whole leaf groups, give each rival the same number of marks per page, and compare actual predictions from length versus the closing vocabulary of other leaves. No language identification or intermediate breakthrough.

[Protocol](../experiments/E2350_MARKED_LINE_CUTOFFS.md), freeze `048c624790d828ccc09483d33482b59847f6e097`. Full bounds and group omissions, SHA256 `3ed8d2b7254272f5bc1f76336fe12cb9584bf285d7bb0a2907eb8cf0442add76`. The two passes verified the packing and cover certificates, and every reported packing size was checked against its output. Six source admissions are closed.
