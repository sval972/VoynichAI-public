# E540 — Frozen character prior fails even on equal-length valid-unit alternatives

The unchanged E522character prior does not identify the intended known reference reading among E537's independently complete16known-unit keys. Actual total-score ranks at context0/2/5are6/13/13; mean-score ranks are8/16/15. Both registered predictions fail: order5does not select actual under either score, and it loses against wrong readings with exactly the same eventcount. This is a stronger diagnostic than attributing the earlier E522failure entirely to length differences.

| Context | Actual total rank | Actual mean rank |
|---:|---:|---:|
| 0 | 6 | 8 |
| 2 | 13 | 16 |
| 5 | 13 | 15 |

Exactly8candidate keys have6276scored events, including actual and7wrong keys; the other8have6277. Length therefore ties actual with seven alternatives and cannot choose a key. All candidates have the same2UNKoccurrences. At context5the best wrong total exceeds actual by14.4841337752logunits, and its reading has the same eventcount as actual. The score difference is not a calibrated posterior, error probability, grammar judgment or translation confidence.

## What was frozen and checked

All16keys were independently completely enumerated before this experiment. The correct BASE_MARK unit rule and original vocabulary remain supplied, with the fixed external-word superset. We prepared every literal reading and the same52legacysegments/714scoredwords, preserving fouruncertaintyboundaries. OpaqueSHA256identities prevent actual-key labels from entering scoring inputs. The prior receives only candidateidentities/texts and its unchanged frozen model; the actual key is consulted only after allscores are saved. No refit, smoothing change, source repair, spelling normalization, alternate score choice or new corpus exposure.

The actual reading's scores and eventcounts match frozen E522oracle values, confirming representation/model parity. Nine existing scientific probability fixtures pass. Independent reconstruction of33080modelcountrows, all48aggregate results and2496segment scores agrees, as do allrankings/equal-lengthfacts/keycost/length and missing-answer controls. Removing actual still yields rawwrongwinners and no calibrated abstention. No new native/protected text/images, GPU/Azure, model training or language ranking; all physicalguards close cleanly.

The family is narrower and better matched to this known generator than E522's broader variable-string pool. Thus this result does not revise E522 or constitute a contextual rescue. It shows that known grouping and dictionary-compatible words can leave alternatives the current small prior ranks badly. E525's weaker fresh equal-length letter-swap success remains valid for its distinct task. Modern reference spelling/punctuation/view parity with the heterogeneous external corpus remains unestablished. A literal source mismatch is called wrong here; neither original nor alternate form receives independent semantic or grammatical certification.

## Implication and next step

Structural consistency narrows possible readings but does not establish the intended meaning; the small character prior is insufficient for this fine discrimination. Do not promote a preferred likelihood reading, tune until this exposed case wins, or assume a larger model automatically solves it. First characterize which specific local unit substitutions create the equal-length alternatives and which score footprints drive their preference. That can reveal whether the remaining decisions are locally independent at the model's short context horizon. Independent physical and semantic evidence is still needed for manuscript progress.

## Plain-language explanation

**Question.** Can the same language model choose the correct answer once every candidate obeys the known test cipher's grouping rule?

**Approach.** We scored all16previously verified answers with the unchanged model, then compared with the known source and checked every score independently.

**Findings.** It still prefers wrong answers. Seven wrong options have exactly the same length as the correct one, so choosing shorter text cannot explain away this failure.

**Limitations.** This is a known reference test; the model sees short character patterns, not a guaranteed understanding of grammar or meaning. The corpus and reference also have unresolved representation differences. It does not read Voynich.

**Next step.** Find precisely which small substitutions fool it, while continuing toward independent manuscript-image and picture/text evidence.
