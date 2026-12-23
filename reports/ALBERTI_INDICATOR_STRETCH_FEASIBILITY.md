# Do gallows predict writing at a distance?

Forty-six stretches on 17 development sheets have the same readable flanking indicators in both transcriptions. A historical test identified switches at that support, but copying a phrase associated with each indicator passed just as often. The proposed comparison stops at feasibility. No sign profiles from the manuscript were measured.

## What the transcriptions supply

The source model is Alberti's chapter XIV. A writer may reposition a movable index after several words and write a capital to communicate the change. An initial Voynich gallows as that indicator is a proposed analogy. The November 27 comparison concerned separate marginal signs and immediate three-word groups. E1438 tested the next word, E1420–21 tested q-count persistence with page and position alternatives, and E2361 tested alternation of a pair of tall signs. Historical edition receipt · [November 27 pilot](../literature/notes/POST_FLOWER_STUDY_SELECTION_2026-11-27.md)

Starting from the split manifest, admit only development pages in each witness and the ordinary P0/P1 lines with complete, eligible strict word slots. The SQL projection exposes only a plain initial p, f, k or t, or a dot for an ordinary word. A bench compound cannot begin with any of the four literal initials. Within a line, take consecutive indicators of different identity and omit their own words and both inside neighbors. This leaves at least one middle word when their ranks differ by four or more. Neither page nor line endings are bridged. A joint stretch requires the same line length, endpoints, and both marker identities; the middle spellings were concealed.

| Witness | Usable lines / ordinary rows | Stretches | Middle words | Physical sheets | Directed transitions represented |
|---|---:|---:|---:|---:|---:|
| IT | 2,512 / 2,978 | 168 | 497 | 31 | 12 of 12 |
| ZL | 1,099 / 2,979 | 53 | 146 | 19 | 11 of 12 |
| Shared | Same structural opportunity in both | 46 | 127 | 17 | 11 of 12 |

Of the shared stretches, 36 carry hand label 3, five label 2, four label 1, and one label 5. The largest transitions are p to k (11), t to k (9), and p to t (9); other transitions have four or fewer. The linked file gives each physical line and every sheet's transition counts. Outcome-blind roster

## The historical control

Twelve disjoint 127-word samples each from Genesis, Exodus and Leviticus supplied ordinary text for the 46 middle stretches. Using one shared disk and fixed state shifts with a new set of shifts for each seed, compare the character likelihood under the preceding versus following state, fitted on other sheets' stretches with add-one smoothing. Give each sheet equal weight. The feasibility criterion was a mean advantage above 0.05 natural-log units per character with a positive advantage on at least 70% of sheets. This is a descriptive operating point. The three books, reused layouts, and twelve seeds per book do not give 36 independent historical sources.

| Control | Genesis / 12 | Exodus / 12 | Leviticus / 12 |
|---|---:|---:|---:|
| Planted disk switch at each indicator | 12 | 12 | 12 |
| Same positions, locally permuted state labels | 2 | 2 | 1 |
| No switch | 5 | 0 | 3 |
| Cipher fixed independently per page | 3 | 1 | 2 |
| Copy the preceding indicator's passage-specific phrase | 12 | 12 | 12 |
| Topic/rubric changes with indicator | 7 | 7 | 7 |

The topic control uses real unencrypted prose from four types of section in Gerard's herbal. Its twelve samples are identical across the three book columns and count once. An initial source-title normalization check stopped before producing results; using the original pilot's punctuation-normalized heading rule recovered all four sections. The copied control repeats the same label-associated phrase across stretches of each simulated book. This is a deliberately explicit rival. Even at the same positions and on held sheets, both mechanisms produce the sought directional effect. A way to predict a particular new sign or to identify the plaintext independently could distinguish them. Historical control counts · [Implementation](../tools/indicator_state_controls.py)
