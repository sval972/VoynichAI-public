# How much of a hidden output alphabet does an actual Naibbe message reveal?

**114 space-delimited emissions fixed 17 of the 20 output glyphs, including every glyph seen in calibration.** The other three were absent and could still be permuted in six ways. On two fresh passages the frozen constraints uniquely recovered 126 of 127 canonical output spellings, 90 of them absent from calibration. One spelling remained ambiguous and none was called incorrectly. The comparison reveals the printer's output names given its published codebook and preserved emission boundaries. It supplies no plaintext letters or manuscript reading.

### Complete inventory

We checked Greshko’s pinned v2 CSV and writer, the default 78-card deck, the 23 canonical input letters and all six tables. There are 137 distinct unigram surfaces. For a bigram an ordinary accepted draw must be a unique prefix–suffix code pair and must avoid unigram collisions. The earlier retry proof was executed again: only input *my* can sustain the required rejected decks, adding ten possible single emissions. Seven of these are outside the ordinary freely concatenated language. A fallback can change which previously irreducible strings can be factored, so an increment of ten in the emission count need not add ten irreducibles. [Published writer](https://doi.org/10.1080/01611194.2025.2566408) · Source and licence · [Independent deck proof](../tools/naibbe_fallback_certificate.py)

| Permitted writer outputs | Distinct single emissions | Irreducible emissions | Distinct glyph totals among the irreducibles | Global automorphisms |
|---|---:|---:|---:|---:|
| Normal accepted trials | 18,848 | 4,449 | 20/20 | Identity only |
| Including reachable final retry | 18,858 | 4,452 | 20/20 | Identity only |

A nonempty emission is irreducible if it cannot be split into at least two legal emissions. Dynamic programming checked every possible split, and an independent length-ordered construction produced the same basis. Every generator decomposes into these words, and a new longer concatenation already has a cut. They are therefore exactly the irreducibles of the language that allows arbitrary concatenation. An alphabet bijection preserving that language must permute its irreducibles. Consequently it must preserve each character's total count over the **distinct** irreducibles. All twenty totals differ in both inventories. For example, with fallback, the totals for x, g and q are 60, 87 and 90, respectively; those for k, t, p and f are 867, 620, 500 and 320. This is a source-wide symmetry proof. It assumes no frequency distribution for a sampled message. A real writer also has a particular plaintext segmentation, finite shuffled decks and rejected card draws. Free recombination supplies a lexical bound; it is not a certificate of a legal deck trajectory. Every emission, every irreducible and all counts

### Finite test

The source was Vitruvius, *De architectura*, Krohn’s 1912 edition, first paragraph of chapter 1 in books I–III. The original writer processed 180 cleaned letters in I and, separately, 96 in each later book, with distinct fixed seeds. We used its unmerged output. The Latin words, character roles, deck history and token order were withheld from the solver. An independent random permutation was committed by digest. The reader saw only the 20 possible handles and the calibration emissions sorted as whole strings. It accepted exactly the global bijections that sent every observed token to a fallback-inclusive single emission. Two methods checked the result: symbol-domain search with a contrary-value query for each letter, and independent enumeration by complete compatible word assignments, multiplying by the factorial of the unused alphabet. Small cases were compared with exhaustive permutations. No search hit its cap. Allocation · [Author-source adapter and solver](../tools/naibbe_finite_key.py) · [Independent verifier](../tools/audit_naibbe_finite_key.py) · Latin edition and licence

| Calibration | Observed types / tokens | Observed glyphs | Forced / ambiguous glyphs | Feasible whole keys |
|---|---:|---:|---:|---:|
| First 12 emissions | 11/12 | 14 | 13/7 | 1,440 |
| Full calibration passage | 97/114 | 17 | 17/3 | 6 |
| Two emissions under a second local renaming | 98/114 | 17 | No fitting key | 0 |

In the 12-emission test, the only ambiguous *observed* handle, I, could stand for k or t. Each choice leaves six absent glyphs free, hence 2 × 6! keys. Both readings admit actual deck and plaintext-group witnesses from a fresh 78-card pack, even with the original ordering restored. For example, one reading gives *olkeedy* where another gives *olteedy*. The six keys after full calibration differ only on absent f, g and x. They all permit the true writing history. The wrong control preserved every token length, every boundary and every glyph's total count, but admitted zero global mappings. This is one altered message, so there is no estimated false-positive rate. All possible glyph values · Constructible short deck histories

The fit constraints, witness keys and output commitment were frozen in commit `729d35ba8b` before generating held messages or grading. A token gets one spelling only when all calibration-compatible keys agree on every character. Held words never narrow the keys. Counts below are occurrences, with exact spellings repeated when the author emitted them more than once.

| Fit | Held passage | Seen correct / seen offers | Unseen correct / unseen offers | Ambiguous | Wrong |
|---|---|---:|---:|---:|---:|
| 12 | II.1 | 3/5 | 31/61 | 32 | 0 |
| 12 | III.1 | 2/3 | 25/58 | 34 | 0 |
| 114 | II.1 | 22/22 | 43/44 | 1 | 0 |
| 114 | III.1 | 14/14 | 47/47 | 0 | 0 |

In distinct held types, full calibration recovered 55/56 in II and all 58 in III. For the short calibration the corresponding counts are 28/56 and 27/58. The one abstention under full calibration was *PFT*, actually *shg*. The unseen handle T could also have yielded *shf* or *shx* from the locked keys. Using this held spelling itself as a new codebook constraint would discard those alternatives, which is outside the prediction. The inconsistent control abstained on both complete held passages. This result concerns one source, two held passages and literal output signs with the encoder's emission boundaries supplied. The nine-singleton manuscript exclusion stands. Held calls and type counts · [Earlier singleton result](NAIBBE_GLOBAL_OUTPUT_RENAMING_COROLLARY.md)
