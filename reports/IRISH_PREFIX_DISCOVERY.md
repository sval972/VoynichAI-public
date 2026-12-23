_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can spelling alone locate the Irish prefix?


[Freeze](../experiments/IRISH_PREFIX_DISCOVERY.md) at `e2a4fc206e` · Nominations at `55efe03955` · Transfers at `87d06d04be` · Later annotation contrasts at `d8ef8ca636`. Exploratory after the [pooled comparison](IRISH_TRAIN_PREFIX.md). No change to its estimates.

## What the reader knew

Only the existing [UD Irish IDT r2.19 TRAIN](../literature/notes/IRISH_IDT_TRAIN_2026-12-20.md) of Lynn and colleagues, CC BY-SA 3.0. See that note for full credit, pinned bytes and annotation history. Reconstructed all texts. Kept ordinary alphabetic neighbors within sentences, respecting spaces and structural barriers, lowercased and normalized to NFC. No crossing a removed word. The reader used word boundaries, direction and a proposed one-character addition at the beginning. It received no linguistic labels or vowel inventory for discovery. It searched all observed initials of right words at least two characters long.

| Pool | IDs | Sentences | Different normalized sentences | Repeated types / occurrences / equal pairs | Eligible adjacencies |
|---|---|---:|---:|---:|---:|
| N, earlier NCII | 906–2924 | 2,019 | 2,017 | 2 / 4 / 2 | 33,911 |
| A, public administration | 2925–4910 | 1,986 | 1,929 | 55 / 112 / 60 | 40,707 |

Zero shared normalized sentences. Removing receiver copies of donor sentences, even before recomputing repetitions, changes nothing. The pools can share authors, expressions and editorial practices. Independence by document is unknown.

For each candidate remove one copy if present from each neighboring word. Keep the **original last character** on the left, even when its stripped key is empty. Drop an empty right remainder. A remainder that still starts with the candidate forces the mark under this operation. It supplies no placement evidence. Keep only stripped pairs appearing once **within the pool**. Bases are right remainders. Changing a permitted mark leaves the stripped pair and the following pair's stripped predecessor and last character unchanged. This guards against leaking a held mark through the next pair. The alphabet and counting frame themselves are observed.

For each base, learn on all the other bases. Choose every ending with positive total of observed marks minus expected marks under uniform placement within each training base. Double the odds following those endings. Condition on the number of marks in each held base. One bit means the specific placement got twice the probability under that rule. Constant configurations give zero. Rank by exact products of ratios. These are conditional diagnostic gains across candidate-specific rosters, with overlapping slots and training sets. They give neither odds that one letter is the true prefix nor a probability for the full text.

## Discovery and transfer

| Donor | Candidates with + / − / zero gain | Initial and rank | Slots / marks | Bases | + / − / zero bases | Bits | Largest gain |
|---|---|---|---:|---:|---:|---:|---:|
| N | 13 / 11 / 5 | h 1 | 19,709 / 166 | 6,972 | 48 / 6 / 6,918 | 21.840 | 1.074 |
| N | same | g 2 | 19,588 / 1,048 | 6,939 | 42 / 17 / 6,880 | 10.464 | 1.150 |
| A | 8 / 9 / 12 | h 1 | 16,290 / 142 | 4,813 | 68 / 2 / 4,743 | 40.308 | 1.569 |
| A | same | g 2 | 16,248 / 714 | 4,803 | 53 / 8 / 4,742 | 14.397 | 1.266 |

No rank ties for these two places. The 54 and 70 variable h bases all gave nonzero contributions. Every positive h configuration appears with multiplicity in `positive_cells` in the donor record, ordered as slots, marks, cued slots and cued marks. No identities. Full refits recovered **a e i o á é ú** in N and **a e o á é** in A. Both are subsets of the previously supplied vowels. We committed both nominations before comparing the pools.

| Fit → receiver | Receiver subset | Slots / marks | Bases | + / − / zero | Gain, bits | Largest | After dropping largest |
|---|---|---:|---:|---|---:|---:|---:|
| N → A | All retained | 16,290 / 142 | 4,813 | 70 / 1 / 4,742 | 41.115 | 1.569 | **39.546** |
| | Familiar base | 12,342 / 73 | 1,935 | 48 / 1 / 1,886 | 30.165 | | |
| | New base | 3,948 / 69 | 2,878 | 22 / 0 / 2,856 | 10.949 | | |
| A → N | All retained | 19,709 / 166 | 6,972 | 52 / 5 / 6,915 | 26.795 | 1.144 | **25.651** |
| | Familiar base | 13,431 / 75 | 2,056 | 39 / 3 / 2,014 | 21.603 | | |
| | New base | 6,278 / 91 | 4,916 | 13 / 2 / 4,901 | 5.193 | | |

“New” excludes every eligible donor right remainder, even those removed as repeated pairs. Full plus/minus counts exhaust the 71 and 57 variable bases. Gains add before rounding. No refitting on the receiver.

## What the hints bought

The vowel opening restriction retained 11,877 N and 14,313 A slots before removing repeated keys, then 6,557 / 164 marks and 5,623 / 141 marks respectively. It changed zero keys among retained openings. All those singleton pairs survived in the open selection. Removing the restriction added 13,152 and 10,667 selected slots respectively, including two and one extra h marks. **Every full h gain below was identical in the open and vowel-restricted versions**, with each learner fitted separately. The extra bases supplied no placement information. Prior pooling removed repetitions across both pools and therefore used a different population.

| Fit → receiver | Roster | Learned endings | Supplied ten vowels | Best single ending | Whole stripped predecessor |
|---|---|---:|---:|---:|---:|
| N → A | Unique | 41.115 | 37.202 | e 23.284 | 43.877 |
| A → N | Unique | 26.795 | 26.432 | e 10.717 | 32.512 |
| N → A | With repetitions | 139.707 | 135.223 | a 44.917 | 172.333 |
| A → N | With repetitions | 76.534 | 83.355 | e 24.965 | 100.580 |

With repetitions the set rule still ranked h first at 82.929 and 131.921 bits, ahead of g at 37.705 and 95.017. Transfer signs were 101 / 1 / 5,452 and 78 / 6 / 7,356 with 122.733 and 70.581 bits left after the largest removal. Repetitions amplify recurring contexts. They are no independent replication.

The single-ending rule changed the nomination. In N it chose t (6.792 bits, h third at 2.813), in A h (23.284 bits). Their transfers were 2.387 and 10.717 bits, respectively. Including repetitions, it chose g in both, with h third in N and second in A. The g transfers were 81.763 and 50.197 bits. These comparisons concern alternative surface patterns, without a linguistic grade. No change to the primary rule. All candidate ranks, tied maxima, abstentions, contribution counts and the corresponding receiver checks are in the linked records.

## Could familiar words suffice?

The whole-word rule learned 17 and 18 positive predecessor categories, respectively, using exactly the same selection and odds. Its new-base gains were 13.891 and 8.100 bits. Even unfamiliar right bases can follow familiar trigger words.

| Fit → receiver | Most frequent stripped predecessor slots | Ending gain after removal | Whole-word gain after removal | Lowest gain after any single predecessor removal, ending / whole |
|---|---:|---:|---:|---:|
| N → A | 468 | 39.365 | 42.423 | 22.296 / 19.917 |
| A → N | 820 | 24.755 | 30.974 | 17.615 / 22.046 |

These deletions kept the fitted cues and original selection, then recomputed receiver margins. No one category was indispensable. A small set of words could still explain the result.

| Fit → receiver | Unseen literal predecessor slots / marks | Unseen stripped predecessor slots / marks | Also new base, literal / stripped slots |
|---|---:|---:|---:|
| N → A | 4,523 / 5 | 4,463 / 5 | 626 / 621 |
| A → N | 6,203 / 17 | 6,145 / 17 | 1,240 / 1,231 |

**Zero bases with both mark states** within any of these unfamiliar-predecessor subsets, even retaining repeated pairs. Both rules score zero there. The whole-word model is constant on unseen stripped keys by construction. The ending rule also had no chance to show generalization there. Restricting to vowel openings changes which predecessors count as unfamiliar. On that weaker definition the unique subset has just one and two mixed bases, giving 0.585 and 0.893 bits. No evidence here that endings can replace known word identities.

## Can the rule identify what an individual h means?

Only after fixing the surface results, for each marked target compare its lowercase lemma with the stripped base and the full spelling. “Positive” requires the former plus an ordinary plain spelling with that lemma in the receiver. “Lexical” requires the latter. “Other” is unresolved. A call means the donor ending set fires. Pairs in the next table are calls / noncalls.

| Fit → receiver | Marked | Positive | Lexical | Other | Defined | Precision | Recall | Accuracy | Constant majority |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| N → A | 142 | 53 / 1 | 7 / 5 | 74 / 2 | 66 | 88.3% | 98.1% | 87.9% | 81.8% |
| A → N | 166 | 40 / 8 | 6 / 34 | 72 / 6 | 88 | 87.0% | 83.3% | 84.1% | 54.5% |

Metrics exclude “other”. One of 142 had multiple lemmas on the plain spelling, in “other”. Of 166, one lexical case had multiple plain lemmas and one each in positive and other had multiple lemmas on both spellings. Excluding these leaves the first defined table unchanged. In the second, positive 39 / 8, lexical 6 / 33, other 71 / 6, precision 86.7%, recall 83.0%, accuracy 83.7%, majority 54.7%. Evidence tables store **noncalls first**, include both repetition and opening sensitivities and flag both spellings independently.

The automatic feature HPref appeared on all 54 and 48 positives, zero lexical cases and 74 of 76 and 78 of 78 others. The [documentation](../literature/notes/IRISH_IDT_TRAIN_2026-12-20.md) gives no basis to count that agreement as independent. Lemma review also used the writing itself. **Zero shared bases** supplied both defined classes in either receiver, including sensitivities. The within-base table is empty and all four metrics undefined. Between-base discrimination cannot establish which of two uses of the very same written form occurred.

## Check and decision

A lexical table can select the marked form after one particular predecessor and the plain one after another. On four invented bases this produces perfect cue accuracy and the same likelihood ratio (4/3)⁴ as literal prefix addition. Two equally useful endings can also beat a tied single cue that must abstain. Enumeration through nine slots checked the normalizer. Overlapping-key flips, rare cues, deterministic cells, repeated initials, one-letter words, changes to hidden annotations and renaming the alphabet passed. The separate reader reconstructed every edge, calculated the contributions via discordant pairs and the normalizer via successive probability ratios, verified ranks and exact products in both directions, and checked the most frequent predecessor deletion. Separate post-decision checks counted ambiguity, HPref, shared bases and the lack of mixed states on novel predecessors.

From the project root with the existing pinned TRAIN bytes, run these in order using Python with assertions enabled. Existing aggregate files must agree byte-for-byte.

```
python -I -B -S tools/check_irish_discovery.py invented
python -I -B -S tools/irish_discovery_evidence.py invented
python -I -B -S tools/irish_prefix_discovery.py donors
python -I -B -S tools/irish_prefix_discovery.py transfer
python -I -B -S tools/check_irish_discovery.py verify
python -I -B -S tools/irish_discovery_evidence.py evidence
python -I -B -S tools/check_irish_discovery_evidence.py
```

[Earlier predictors](JUNCTION_PREDICTION_AUDIT.md) already used endings. [E1116](E1116_UNSEEN_BASE_TRANSFER_REPORT.md) assessed a fixed adjustment on unfamiliar remainders, with positive point gains but intervals crossing zero. [E1449](E1449_RECOMBINED_BOUNDARY_COUPLING_REPORT.md) tested fixed coupling on new pairs of familiar stripped forms. Here the reader must select the candidate initial and ending group, while receiving the receiver's count of marks per base. This is easier than predicting unknown counts and answers a different question.

