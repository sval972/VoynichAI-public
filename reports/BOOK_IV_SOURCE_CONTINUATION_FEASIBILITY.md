# Can a Book IV prefix identify a source and predict its next word?

**The historical development search abstained on all 166 offers.** Even with the correct work in the library, none of 72 passages yielded a unique address. This is a different failure from the fluent artificial passages accepted by E2372. Here the reader had too little identifying text left after setting aside a continuation.

## How much writing is available?

E2372 takes one letter from the second sign of each carrier word and treats an unreadable slot as an erasure. We located the saved split counts and the original mask-building function. The calibration archive retains fitted keys and summaries. We regenerated only boolean masks using that function in the original leaf, side and line order, checked the published counts, and archived the resulting 279 rows. No native second-sign values entered this check. [E2372 protocol](../experiments/E2372_SECOND_SIGN_CARRIER.md) · Mask rows, including every erasure

| Split | Leaves | Lines | Slots | Erasures | Lines with an erasure | Longest intact stretch |
|---|---:|---:|---:|---:|---:|---:|
| TRAIN | 18 | 127 | 760 | 64 | 49 | 10 |
| VAL | 15 | 152 | 930 | 65 | 53 | 10 |

The test takes the longest intact stretch within a line, earliest on ties. Its last three slots are reserved for verification, or the entire stretch if shorter. With this division, 23 validation lines can offer a five-letter prefix, 14 can offer six letters, and two can offer seven. Neither an erasure nor a line boundary is crossed. E2372 laid *known historical messages* across successive simulated rows. That construction does not establish continuous plaintext between native rows. A longer cross-line retrieval would introduce a new assumption.

## Library, reader and controls

The fixed library has 3,549 editorial units and 276,805 normalized letters. It includes 1,530 Genesis verses, 1,211 Exodus verses, 756 printed lines of Aeneid I and 26 Psalm 101 verses from each of BnF latin 774 and 765. We kept the E2372 folds, word boundaries for grading only, and the original E055 tokens from the 1914 Hetzenauer Clementine Vulgate and Project Gutenberg eBook 227. For the Psalms we used expanded TEI forms, excluding a verse with uncertain or edited lexical material under the recorded filter. The search includes every within-unit offset, including those too late to forecast a full continuation. The restricted library is favorable to uniqueness. Expanding it would introduce additional competing offsets. Thirty-one entire normalized units repeat beyond their first occurrence. [Latin edition and rights](../reports/E053_LANGUAGE_CORPUS_READINESS_REPORT.md) · [Virgil edition](https://www.gutenberg.org/ebooks/227) · [Stutzmann, Psalm 101 transcriptions v1](https://zenodo.org/records/6507973) · Source member, rights and checksums

We encoded the cases using the six actual transcribed Book IV columns and an opaque one-to-one letter renaming per offer. Column choices were hidden. At every candidate offset the matcher allowed every rendering of the three exceptional entries, retaining consistency of the single key within the prefix. It counted an offset only once even when several column choices explained it. A single witness and offset locks a source and the partial key. Multiple offsets within one editorial address can support only that shared address. Other ties, empty prefixes and empty search results cause abstention. The locked source text forecasts upcoming letters. Independent verification would also require a continuation sign to be interpretable from the prefix key, and every letter in a claimed whole word to pass. The simple baselines used the literal equality pattern and the unordered multiplicities of signs, each against the same offsets. A frequently repeated formula retains all its addresses. Printed table · [Search, source selection and grading code](../tools/book_iv_source_pilot.py)

Each offer used the actual slots and mask of a validation line. We included twelve lines with the longest stretches and twelve further lines chosen by deterministic hash. These are favorable opportunities reused across controls. Each source contributed distinct verse or line addresses within its set. Biblical query passages were restricted to chapter 17 onward, away from E2372’s old offsets. The artificial control used E2372’s same smoothed second-order Latin reference and began each short stream with the same two letters. The wrong carrier used the printed Book III second letter on authentic Exodus text. These are development cases from known sources. The software saved the three readers’ decisions before grading any continuations. Locked decisions · Case locations and withheld continuations

| Offer | Cases | Continuation letters / distinct letters | Complete source words within those slots | Printed-rule abstentions |
|---|---:|---:|---:|---:|
| In-library Genesis | 24 | 71 / 15 | 2 | 24 |
| In-library Aeneid | 24 | 71 / 15 | 0 | 24 |
| In-library BnF latin 774 | 24 | 71 / 17 | 2 | 24 |
| Same Psalm, Douai 182 absent as a witness | 22 | 65 / 17 | 2 | 22 |
| Natural Latin absent as a work, Leviticus | 24 | 71 / 16 | 1 | 24 |
| Artificial Latin | 24 | 71 / 18 | No supplied word divisions | 24 |
| Book III carrier | 24 | 71 / 17 | 1 | 24 |

All three methods gave zero correct addresses, zero false admissions and zero verified continuation letters or words. No mapping was issued, so wrong mappings were also zero. Fourteen offers had no prefix left and one wrong-carrier prefix had zero compatible offsets under the printed rule. The other 151 each admitted at least seven offsets and more than one address. Zero false admissions here provides no evidence of useful source recognition. All 22 Douai verses were represented at the verse level. Fifteen matched at least one reference witness over the full normalized verse, and seven differed from both. Genuine variant readings were retained without correcting them to a library answer. All results

**Why the ambiguity persists.** In a separate enumeration, only 57 of 255,511 seven-letter library offsets had a unique literal equality pattern. Allowing the printed exceptions cannot remove the ordinary match for an ordinary pattern. Reserving just one continuation letter allows a nine-letter prefix on two validation lines. Even at that length, only 2,033 of 248,413 library offsets had a unique ordinary pattern. These are exact library counts, not success probabilities for native text. The second enumeration used distances to the previous identical letter and agreed with the first on all shared prefix lengths. Complete length tradeoff · [Independent enumeration](../tools/book_iv_geometry_bound.py)

E707 already enumerated compatible injective keys and ambiguous placements on finite examples. E2330 supplied paired passage clues, E2331 supplied page clues, and E2332 queried recurrence across blocks of six lines. E2372 recovered a substitution on known reconstructions while accepting artificial text. None of these supplied an independent reason to concatenate native lines or choose a particular source library. [E707](E707_UNKNOWN_ASSOCIATION_CRIB_REPORT.md) · [E2330](E2330_PAIRED_PASSAGE_CLUES_REPORT.md) · E2331 · [E2332](E2332_ANONYMOUS_LINE_INCIDENCE_REPORT.md) · [E2372](E2372_SECOND_SIGN_CARRIER_DECISION.md)

**Decision.** Park this same-line source-identification procedure. A longer independently established contiguous channel or an independently justified narrower source and location would change the evidence available. A fresh historical test would still need to recover an address and verify its continuation on present, variant and absent sources. No historical confirmatory packet or native search was released.
