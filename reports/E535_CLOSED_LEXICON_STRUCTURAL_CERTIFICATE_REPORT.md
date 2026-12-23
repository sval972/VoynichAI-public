# E535 — Word/unit structure explains the two-key result

With the exact supplied word set, incidence refinement forces 217 of 219 unit correspondences and leaves one class of two. Both remaining permutations pass exact whole-word-set equality, reproducing E534's two complete keys in every label presentation. Both registered predictions hold. This explains the residual interchangeability without choosing intended grammar or meaning.

## Method and conditional proof

Represent each distinct query word and dictionary word as an ordered sequence of opaque units. Start word classes by length. Repeatedly refine each word by its old class and ordered unit classes, then refine each unit by its old class and the multiset of word-class/position incidences. Use one shared palette across both structures. Existing classes can split but never merge. Every valid unit bijection preserves these signatures inductively; a class-count mismatch therefore disproves an isomorphism in this domain. Equal signatures alone are not sufficient. We enumerate every remaining within-class permutation up to a fixed cap, and accept only exact equality of transformed word sets.

The complete closed set is crucial. Distinct unit sequences remain distinct under a unit bijection. Thus equal word-type counts and dictionary membership force a word-set bijection. A dictionary containing additional unobserved words does not meet that assumption: global incidence counts would change and could wrongly eliminate a valid reading. The implementation explicitly refuses unequal word-type counts. Its proof does not apply to an arbitrary language dictionary, noisy transcription, extra/missing words, unknown units, noninjective writing or contextual encodings. The original occurrence multiplicities are preserved elsewhere but not compared to nonexistent dictionary frequencies.

## Verification and outcomes

Twelve scientific fixtures pass, including empty sets, invalid inputs, unequal-domain refusal, symmetry, repeated occurrences, arbitrary shared labels, and capped factorial search. All 15,332 declared finite cases are retained: 9,402 in-domain cases agree with direct brute-force enumeration of 16,342 unit bijections, and 5,930 outside-domain cases refuse. The two finite families overlap; they are correctness cases, not independent observations or a statistical rate. Complete key occurrences total 338. The independent checker imports no production refinement routine and checks forced-pair agreement and monotone traces.

Each full known-source presentation stabilizes in three rounds, with 217 singleton unit pairs and one pair, leaving factorial bound two. Exact enumeration recovers the independently audited E534 set. Full certificates take roughly 0.03–0.04 seconds apiece in this run. This is descriptive timing, not a controlled fair speed comparison to E534's different search implementation or a general complexity guarantee. Large symmetric graphs can still require factorial enumeration; a cap yields CENSORED, never a unique key claim. Complete source sets are checked against E534's independent relation join, not independently rediscovered by a third audit algorithm.

The two remaining units have literal known values `ड`/`डं`; their interchange changes the three previously documented word positions. Knowing a language model likes one form is a different kind of evidence, and the hard E522 ranking failure remains. No corpus tuning, new native/protected text, source acquisition, native pixel view, GPU/Azure, phonetic assignment or translation occurred. Both physical storage guards close cleanly.

## Next step

Test the known-family result with a separately frozen larger word list from already exposed external TRAIN data. The actual vocabulary would deliberately remain supplied in an initial robustness diagnostic; that oracle coverage must be explicit. This will show whether the strong exact-word-set scaffold is doing most of the work, before any attempt to treat structural recovery as realistic decipherment. In parallel, the separately notified raw-image acquisition continues toward independent physical-unit evidence.

## Plain-language explanation

**Question.** Why did the last test recover almost everything, yet leave two answers?

**Approach.** We compared patterns of which units appear in which word positions, keeping units with the same pattern grouped until more structure separated them.

**Findings.** The exact word list singles out 217 unit matches. Two remain interchangeable, and either choice fits every listed word.

**Limitations.** This works with an unusually helpful complete list of the words used in the test. A normal language dictionary contains many other words, so the same counting argument would not be valid.

**Next step.** Add unrelated words in a controlled test and see whether the result survives, while continuing to prepare actual manuscript-image evidence.
