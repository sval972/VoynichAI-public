_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can repeated unpaired spellings supply a missing string?

15 December 2026. Fitting-only opportunity freeze. No registration, new reader fit, historical prediction, answer scoring or held access.

## Prior evidence and input boundary

[The E013 extension](../reports/E013_ABBREVIATION_DIRECTION_TRANSPORT.md) created six offers. The two editions each have a genuine pair, an unchanged duplicate and a position-matched artificial rival. The latter four supply no independent written evidence. Use the two genuine offers only. [The builder](../tools/abbr_direction_custody.py) assigns one anonymous handle to each literal code point in each offer, with a shared relabeling on both sides. No regrouping of marks or cross-offer interpretation. This differs from the earlier lexical pilot's grouped units.

[The existing fit custodian](../tools/mark_identity_fit_custody.py) established the split. The new [counts-only custodian](../tools/h003_fit_frames.py) verifies four committed metadata digests, all six offer commitments, the two released fold assignments, fit group totals and the archived run totals. Reproduce the descending-size allocation with the original group tie order. Match the exact complement and fold-zero receipt. Metadata-only preflight confirms 9,420 positions in 20 Fontenay dossiers and 10,103 in six BnF groups. Expect 1,954 and 2,722 paired fitting runs.

Use whole-file digest checks on the two original opaque containers before and after projection. Seek fixed run headers in their committed byte format. Decode word arrays only after a group is on the fold-zero allowlist. No JSON decode of a whole container or an excluded array. Join only accepted runs by group, order and token number inside custody. Do not read original editions, withheld answer files, other arms or any later predictions. Output numbers and fixed labels only. Never display spellings, handles, group names or an edit key. Treat a custody discrepancy as a stop.

## Counting rule

1. Count fitting occurrences where the editorial form differs. Enumerate all ways to replace exactly one input handle by two, three or four consecutive handles, with both literal flanks unchanged and at least one character retained in total. Stay inside one word. Record number of occurrences and routes, separating unique and multiple sites.
2. The answer spelling must occur literally as an unchanged token in another fitting group. This uses the editor only to set the opportunity ceiling. A reader would have no access to the editor's judgement, change flags, list of answers or site hints.
3. Independently index all ordered short/long relationships in the **written** vocabulary. Require both words of each relation outside the query group, possibly in different remaining groups. Count a frame once regardless of repetition. Remove the query's own ordered pair of retained flanks. Require two distinct remaining frames with the same input handle and ordered replacement. The strict count requires a unique site on the query and each supporting written pair. Also show optimistic ceilings allowing ambiguous donors and then any qualifying route on the query. No choice among ambiguous explanations.
4. Report occurrence counts and distinct short types, full types, short/full pairs, frames, local rules and groups for strict support. Include largest marginal counts and per-group opportunity totals. For each whole-group deletion remove it from query and evidence pools, additionally exclude each surviving query's own group from donors, and recompute. Compare supported to changed occurrences. This bounds coverage of this design even with perfect disambiguation among competing rules. A literal frame is not a lexical family. A recurrent input at another location is not a new spelling.

## Invented checks and execution

[Checks](../tools/h003_fit_frames_check.py) cover an unreadable excluded array, a retained invalid array, exhaustive literal edits on 15,876 ordered binary word pairs, edge cases, within-token boundaries, repeated words, 720 relabelings and 305 brute-force omission comparisons. The invented option finder never runs on historical data. The historical command uses the existing project interpreter with `-I -B tools/h003_fit_frames.py counts`. A 60 CPU-second checkpoint limit, 16 MiB per source container and 128 KiB exclusive aggregate output limit apply. Checkpoint after each omitted group. Expected seconds locally. No score-dependent adjustment or model search.
