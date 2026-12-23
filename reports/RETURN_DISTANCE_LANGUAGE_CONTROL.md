# Return distances did not identify the withheld works

**Close this diagnostic before Borg.** On the complete menu the rule abstained on all six independent control works. It accepted zero wrong answers when the true language was absent and zero shuffles. It did not meet the requirement to recognize at least one work in each language. No Cordus data were used and no methods packet was submitted.

The question was whether the order of short-distance repetitions carries enough information to choose a language even under arbitrary renaming of letters, while refusing a choice when every answer is wrong. Previous E058 accepted few frequency matches. E226 forced a closed choice, and E327 often accepted a wrong channel. Here ordering could add evidence beyond frequency, and refusing every case could not pass.

Twelve independent authors of historical prose supplied one profile, one threshold work, and two held works per language. Each held score used eight separate 96-letter excerpts, sampled deterministically and evenly across eligible body windows. Every class used the same length and genre. The three language scores were saved before masking choices. Two different sign bijections per work gave identical score vectors. Each shuffled window retained exactly its original counts. The frequency method consequently assigned identical scores to the shuffled and unshuffled versions. [Methods frozen at ca0c67e7ed](../experiments/RECURRENCE_LANGUAGE_PILOT.md) · Authors, edition URLs, versions, licences and hashes

| Held work | Language | First choice before cutoffs | Accepted with all three offered | Accepted with truth removed |
|---|---|---|---|---|
| Caesar, Gallic War | Latin | Latin | abstain | abstain |
| Tacitus, Histories | Latin | Italian | abstain | abstain |
| Machiavelli, Florentine Histories | Italian | French | abstain | abstain |
| Guicciardini, History of Italy | Italian | Italian | abstain | abstain |
| Michelet, History of France | French | Italian | abstain | abstain |
| Thiers, History of the French Revolution | French | Latin | abstain | abstain |

The first-ranked recurrence profile was already wrong for **all three threshold authors**. Varying an absolute cutoff and winning margin cannot turn an incorrectly ranked work into a correct full-choice acceptance. The conservative threshold procedure therefore had no positive full-choice example to retain. On the held works, forced ranking got 2/6 with order and 4/6 with the frequency baseline. Both fixed classifiers had 0 correct, 0 false and 6 abstentions on the full choice. The six true-language-absent and six full-choice shuffled controls also all abstained for each method. Applying the other withdrawal masks to the same saved scores yielded no acceptance. These repeated masks do not increase the count of independent works.

The source windows excluded marked quotations and shared 20-letter strings across works. The custodian used source text for deduplication and partitioning; held scores played no part in fitting or choosing cutoffs. Topic, era, unmarked borrowing and edition remain limitations. Each profile was learned from just one work. This closes the specified diagnostic on this pilot and does not estimate performance on Borg. Scores, thresholds and all masked decisions · [Replay](../tools/recurrence_language_pilot.py)
