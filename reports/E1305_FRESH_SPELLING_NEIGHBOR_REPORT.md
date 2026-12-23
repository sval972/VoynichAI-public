# E1305 — Fresh-spelling comparison stopped at the computation limit

## Plain language

We wanted to predict a spelling that had never appeared in
the earlier-page pool. One rule would favor any word one
glyph away from that pool. The other would give the same
total probability to that neighborhood but favor words
with more matching donor occurrences inside it.

Both transcriptions had enough suitable words. Enumerating
the possible neighbors in IT exceeded the frozen computation
limits, so neither transcription was scored. The audit
reproduced the counts. This leaves the fresh-spelling
question open. A separate next step is to qualify whether
the earlier, narrower intermediate effect can be tested
when only noninitial word records are available.

## Frozen support

Freeze `0764c57e0f`. Original cohorts reproduced, with
262 ZL and 2,214 IT exact repeats excluded. The computation
limits were four million candidate words and 25 million
spelling factors per witness. IT exceeded both.

| Witness | Fresh targets | With neighbor | Without neighbor | Variable frequency | Candidates | Factors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL | 722 | 283 | 439 | 568 | 570,616 | 2,854,037 |
| IT | 3,605 | 1,661 | 1,944 | 3,221 | 5,614,070 | 28,307,991 |

The result is `UNASSESSABLE_FRESH_NEIGHBOR_SUPPORT`. No
candidate probabilities, prediction scores or uncertainty
ranges were calculated on manuscript cases. The exact
limits and scope stay closed. This yields no evidence
for either spelling rule or for an intermediate breakthrough.

Three owned checks and both metadata preflights passed.
Producer 9.07 s, wildcard audit 27.07 s. Four derived
TRAIN frame and twelve archive passes closed. See
[the protocol](../experiments/E1305_FRESH_SPELLING_NEIGHBOR_PROTOCOL.md)
and the closure.
