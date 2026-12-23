_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# When dictionary matches mislead

## Audited controls for anagram-substitution decipherment

VoynichAI internal methods draft v0.1. Prepared 2026-09-24. Not submitted, peer reviewed or published. No decipherment, language identification or algorithmic novelty is claimed. Human authorship and publication decisions remain unassigned.

## Abstract

A proposed decipherment can produce dictionary words while assigning the wrong letters or reconstructing the wrong plaintext. We study this distinction through a versioned sequence of known-answer controls in supplied Arabic, English, Hebrew and Latin orthographic views. Artificial bijections obscure letters; decoding uses unordered within-word letter bags. Separate fitting, key-estimation and evaluation passages expose both search failures and failures of an occurrence-weighted dictionary-hit objective. An exact Hebrew counterexample scores a wrong key above the true key; distinct-bag weighting reverses that preference and recovers selected exact keys in three views. Equally scoring mappings nevertheless remain, and unanimous singleton dictionary candidates can still be wrong. Expanded fitting vocabulary increases correct recovery while also increasing wrong guesses. A fixed contextual decoder gains more correct words in actual order than under every registered shuffled-order reference. These results support an auditable control methodology and bounded implementation capabilities. They establish neither a Voynich reading nor reliable rejection of wrong-language or nonlanguage inputs.

## Plain-language explanation

Imagine replacing every letter of a known text with a secret symbol, then allowing the letters inside each word to be rearranged. A computer can try alphabets until many symbol groups look like dictionary words. The danger is that different alphabets can create plausible words by accident, especially when the dictionary is incomplete.

We made puzzles whose answers we know so we could distinguish actual recovery from convincing mistakes. One wrong Hebrew alphabet earned more dictionary matches than the correct alphabet because a few repeated words dominated the score. Counting each different scrambled spelling once helped substantially: selected Arabic, Hebrew and Latin alphabets became completely correct in this test. English still had uncertainty among rare letters.

A correct alphabet was only part of the problem. Different words can contain the same letters, and some intended words were missing from the dictionary. Even a single available answer shared by every best-scoring alphabet could therefore be wrong. Enlarging the dictionary recovered more words but also created more opportunities for mistakes.

Finally, we let the decoder use neighboring words. Correct order helped more than deliberately shuffled order. This is useful evidence that the program can use context in these known texts. It does not show that Voynich follows this cipher system. The project now has better ways to expose false solutions, together with a working controlled decoder, but no translated manuscript passage.

## 1. Research question and prior art

The question is not whether optimization can output readable-looking words. It is which measurable conditions distinguish a recovered key, an available target word, a correct word choice and an unsupported reading. We deliberately keep those outcomes separate.

Hauer and Kondrak [R1] already separate language identification, substitution decipherment and anagram decoding. Their key solver combines character and word language models, while their final anagram decoder uses a trigram model and Viterbi search. They discuss vocabulary ceilings and report incoherent manuscript outputs. Our small dictionary-hit objective is a diagnostic baseline, not a reproduction of their combined scoring method. Its counterexample does not refute their algorithm.

Ravi and Knight [R2] distinguish errors remaining under exact key optimization from search failure and discuss uncertainty in keys and plaintexts. Their later work [R3] combines word and character information and handles homophony. Its type-based sampling concerns jointly updating symbol occurrences; our distinct-bag weighting changes the objective's contribution per bag and is a different operation. Neither probabilistic decipherment nor the distinction between optimization and modeling error is new here.

Reddy and Knight [R4] report weak word-order predictability alongside other manuscript structure. Our modern control-order experiment does not reproduce their corpus analysis. Chu, Valenti and Knight [R5] use a constrained candidate lattice and a neural language model for a historical dictionary code with known plaintext anchors, while retaining an oracle candidate ceiling. That setting illustrates a stronger evidence base than an unanchored manuscript reading; it supplies no Voynich key.

The possible contribution of this work is the concrete, independently checked error certificates, exposure chronology and linked control suite. A broader novelty and replication review is still required. We do not present a state-of-the-art decipherment comparison.

## 2. Data and exposure design

Four named views are used in the later hidden-key studies: AR_LETTERS, EN_LETTERS, HE_FINAL and LA_EXPANDED. They derive from the separately preserved modern Arabic, English, Hebrew and Latin Bible sources prepared in E055. Their normalization rules and checksums remain frozen. These are related translated books, not independent languages sampled from a representative population, and not diplomatic medieval witnesses.

Initial dictionaries use the first 5,000 eligible normalized tokens of Genesis and Exodus separately. Their combined fitting sample contains 10,000 tokens per view. E078 expands each book to its first 10,000 tokens, yielding 20,000 total, while retaining the original alphabet. No expanded fitting word falls outside that alphabet. The fitting change is fixed before the next evaluation interval is opened.

E071 uses Leviticus eligible positions 4000:7000 for key estimation. Numbers and Deuteronomy provide separate evaluation intervals, each contributing 1,000 tokens per view. E071 evaluates positions 4000:5000; E072 uses 5000:6000; E076 uses 6000:7000; E078 uses 7000:8000; E079 uses 8000:9000. Positions are zero-based slices after the frozen eligibility rule. Every stage checks source token IDs and overlap explicitly.

E066's earlier pooled search used its query material during optimization and is exploratory. E073-E075 and E077 diagnose already exposed results. E076, E078 and E079 freeze their keys, dictionaries or model states before opening their respective new intervals. These are prospective checks within an adaptively developed control program, not independent final confirmation of the entire research strategy. Different rows from different intervals must not be compared as if they were one test set.

No native Voynich text enters these experiments. The main native physical-group train/validation/test split remains unchanged and its holdouts remain closed. Published examples encountered during literature reading are documented separately as public exposure, not declared historically unseen.

## 3. Models and outcome definitions

Let b be a multiset of cipher letters, k a bijective letter key, and D a fitting lexicon indexed by plaintext letter multisets. A bag hit means D(k(b)) is nonempty. It does not mean the intended word is present. The occurrence objective weights each hit by the number of times b occurs; the type objective gives each distinct bag one vote. Anagrams with the same multiset are one bag type, even when they are different word spellings.


Key accuracy counts correctly mapped symbols; word accuracy compares an emitted word with the known target. Candidate coverage asks whether the target occurs among allowed dictionary words. A frequency decoder chooses the most frequent fitting word in a bag, with lexical tie resolution. Missing candidates produce an explicit unknown output and remain part of the denominator.

For uncertainty, retain all distinct maximum-score keys found in an arm. Consensus requires the same non-unknown frequency output under every retained key. Singleton agreement additionally requires exactly one identical candidate under every key. These finite pools are neither an exhaustive solution set nor a posterior. Observed agreement is not a confidence probability.

The contextual model uses the unchanged E064 formula: half-count unigram smoothing, bigram counts with 20 times the unigram distribution as backoff, exact rational dynamic programming and explicit optimal-path tie counting. Fitting and query transitions reset at book/verse and 500-token block boundaries. There is no end-of-sequence score. Candidate sets remain fixed by the key and dictionary; unknown positions are retained. Context cannot output a word absent from its candidates.

## 4. An exact misleading-score certificate

The occurrence-weighted Hebrew key selected in E072 wins on estimation dictionary hits while reconstructing fewer true words than the actual key. E073 accounts for every changed occurrence. Gained and lost hits produce the following exact balance; the evaluation rows are diagnostic checks on the already exposed intervals.

| Stage | True-key hits | Wrong-key hits | Wrong-key gain | Gained hits | Lost hits |
|---|---:|---:|---:|---:|---:|
| estimation | 1835 | 1878 | 43 | 77 | 34 |
| evaluation1 | 1418 | 1361 | -57 | 8 | 65 |
| evaluation2 | 1415 | 1362 | -53 | 8 | 61 |

Table 1. True and wrong key dictionary hits on the Hebrew estimation and two earlier evaluation intervals. Counts refer to hits, not correct plaintext words. The estimation interval contains 3,000 tokens; each evaluation interval contains 2,000.

The advantage comes from repeated targets absent from the fitting vocabulary mapping into listed alternatives. More search cannot guarantee a correction when the score itself prefers a wrong answer. E074's distinct-bag diagnostic reverses the selected wrong key's advantage, motivating a separately registered search. This does not establish that type weighting is universally superior: it changes score units, optimization dynamics and the relative influence of rare bags.

## 5. Key recovery and the final-form constraint

E076 reruns the fixed search under distinct-bag scoring. The table compares its selected unconstrained keys with the earlier E072 selected keys on the same fresh evaluation interval. Each view has 2,000 words.

| View | Earlier correct key symbols | Type-weighted correct key symbols | Earlier correct words | Type-weighted correct words |
|---|---:|---:|---:|---:|
| Arabic | 6/37 | 37/37 | 18 | 1179 |
| English | 26/26 | 23/26 | 1661 | 1657 |
| Hebrew | 23/27 | 27/27 | 1154 | 1203 |
| Latin | 23/23 | 23/23 | 1367 | 1367 |

Table 2. E076 common-interval key and frequency-decoded word recovery. Earlier and revised keys are both evaluated on the new interval; neither column is copied from an older passage's accuracy.


Figure 1. Letter-key accuracy and exact-word recovery measure different things. A complete alphabet still leaves missing vocabulary and anagram choice unresolved.

Hebrew final forms supply a separate necessary constraint in these known controls: each source word contains at most one final-form occurrence. Anagramming preserves this count property even when terminal position is lost. E075 finds four estimation-feasible cipher subsets. E076 tries all four instead of choosing the true subset from its diagnostic evaluation. The highest-scoring branch recovers the true subset and selected key, but the unconstrained Hebrew arm already recovers that key. The constrained arm has four times as many starts, so this is not an equal-compute advantage claim.

This known-script constraint neither identifies Hebrew in Voynich nor establishes a manuscript inventory of final forms. Other scripts and writing mechanisms require their own controls. The botanical juniper proposal remains unconfirmed and is not used as a plaintext anchor.

## 6. Ties and false certainty

E077 audits all found maximum-score keys. Arabic and Latin have one distinct key each, English four and Hebrew two. The true key is present in every finite pool, but this favorable property would be unknown on a real undeciphered document.

| View | Tied keys | Primary correct / emitted | Singleton correct / emitted | Wrong singleton words |
|---|---:|---:|---:|---:|
| Arabic | 1 | 1179/1265 | 1076/1111 | 35 |
| English | 4 | 1657/1684 | 1549/1563 | 14 |
| Hebrew | 2 | 1203/1407 | 857/932 | 75 |
| Latin | 1 | 1367/1408 | 1154/1167 | 13 |

Table 3. E077 output on the E076 interval. Primary and singleton columns give correct words divided by emitted words, not total accuracy; each view still contains 2,000 targets. All wrong singleton outputs have targets absent from the fitting vocabulary.

The singleton rule prevents some guesses, but a false unique match remains possible when the intended word is absent and another word has the same letters. Agreement also need not improve precision: the Hebrew consensus filter discards more correct outputs than errors. This failure arises even with the true key among the candidates, and should not be described merely as a search problem.

## 7. Vocabulary expansion

E078 doubles fitting text while holding primary keys and tied pools fixed. The following comparison uses another fresh interval, not the E076/E077 words.

| View | Target coverage old / expanded | Primary correct old / expanded | Primary wrong old / expanded |
|---|---:|---:|---:|
| Arabic | 1227/1458 | 1185/1398 | 82/94 |
| English | 1637/1762 | 1617/1717 | 31/32 |
| Hebrew | 1291/1496 | 1170/1338 | 231/264 |
| Latin | 1339/1524 | 1303/1485 | 48/52 |

Table 4. Old and expanded dictionaries on the same E078 interval, 2,000 words per view. Target coverage is an upper limit for dictionary-constrained word recovery; it is not a decoder output.

Nested vocabulary guarantees nondecreasing target coverage. It does not guarantee better frequency rankings or fewer wrong emitted words. In this fixed comparison, correct recovery and wrong guesses both rise in every view because the decoder abstains less. False singleton counts decline in English and Hebrew but rise in Arabic and Latin. The complete correct/wrong/abstained transition tables are preserved; one headline accuracy would hide these different effects.

## 8. Context and destructive-order references

E079 fits the fixed contextual formula to the expanded fitting selection, freezes the models, and opens another reserved interval. Nine registered permutations rearrange whole token records inside each verse/block segment. Each target travels with its candidate bag, keeping vocabulary coverage and token-level frequency predictions unchanged. The manipulation damages local order and alters the word after the segment boundary.

| View | Frequency correct | Context correct | Gains / regressions | Shuffled gain min / median / max |
|---|---:|---:|---:|---:|
| Arabic | 1360 | 1379 | 22/3 | -3/2/6 | 
| English | 1814 | 1818 | 11/7 | -12/-7/2 | 
| Hebrew | 1280 | 1330 | 62/12 | -18/-3/5 | 
| Latin | 1505 | 1518 | 14/1 | -28/-19/-11 | 

Table 5. E079 primary-key recovery on 2,000 words per view. Gains and regressions count corrected and newly wrong words. Reference values are net changes from the same frequency baseline after shuffling.


Figure 2. Every actual-order net gain exceeds the nine registered shuffled gains in its view. The gray points are dependent rearrangements of one passage, not independent source replicates or confidence intervals.

Actual order supports a narrow contextual-information claim in these controls. It is not a test of Voynich syntax. Context leaves substantial missing-word and wrong-choice errors. English's true-key diagnostic retains an advantage over its selected key because contextual choice cannot repair candidate options excluded by a rare-letter mismatch.

## 9. Verification, reproducibility and limits

Each major study was registered before its relevant computation; later diagnostic changes are labeled adaptive. Original source bytes, normalized views, requests, result files, failed outcomes and code versions remain separate. Search replay reconstructs random proposals, incremental scores and accepted states. Count-vector implementations independently check bag predictions; exact full-path dynamic programming independently checks contextual paths and ties. Numeric tables and figures in this draft link to 147 saved selectors with source hashes. These audits establish implementation and provenance consistency, not historical truth.

Several boundaries remain. The source language and alphabet are supplied. Word boundaries are fixed. Keys are bijections. The analysis discards letter order within words. Modern related translations do not test broad genre transfer, historical orthography or uncertain glyph segmentation. The score pool is incomplete. Search schedules are limited and not equal across every arm. Fresh intervals are drawn from the same source family used to guide development. Reported raw counts and reference ranges are descriptive; no posterior probability of a language or translation is inferred.

Our results do not justify replacing the native script with Hebrew letters, selecting a preferred reading direction, merging signs, inserting missing vowels, or using semantic plausibility to revise a candidate translation. Each would change the hypothesis and require an explicit model and new tests. More fluent output from a larger language model could still be unsupported when the candidate mechanism is wrong.

## 10. Next research gate and publication readiness

Further local tuning of weights, dictionary sizes and context parameters is paused. Before a native decoder is meaningful, it must face inputs where its assumed explanation is false. The next methodological gate is a registered rejection challenge using meaningful and deliberately nonmeaningful controls with matched superficial properties and equal optimization budgets. A separate native structural question is whether apparent interword information survives controls for spelling, page and line position; existing baseline results must be audited before adding another statistic.

Historical source suitability, glyph units and botanical anchors remain separate research lanes. Main native holdouts should be used only after a fixed mechanism can state falsifiable predictions and explicit abstentions. Independent replication, broader genre controls, an external subject-matter review, a novelty audit, data-rights packaging and accountable human authorship are required before submission. This internal draft is a research checkpoint, not a publication-ready claim.

This work was conducted with AI-assisted analysis and software development. Human review, responsibility for claims and author attribution must be established before any external release. No submission, public upload or researcher contact has occurred.

## References

[R1] Hauer, B., and Kondrak, G. (2016). Decoding Anagrammed Texts Written in an Unknown Language and Script. Transactions of the Association for Computational Linguistics 4:75-86. Relevant sections 4.1-4.4 and 5.4. https://aclanthology.org/Q16-1006/

[R2] Ravi, S., and Knight, K. (2008). Attacking Decipherment Problems Optimally with Low-Order N-gram Models. EMNLP, 812-819. Relevant sections 4-5. https://aclanthology.org/D08-1085/

[R3] Ravi, S., and Knight, K. (2011). Bayesian Inference for Zodiac and Other Homophonic Ciphers. ACL-HLT, 239-247. Relevant sections 3.1-4. https://aclanthology.org/P11-1025/

[R4] Reddy, S., and Knight, K. (2011). What We Know About The Voynich Manuscript. LaTeCH, 78-86. Relevant section 5. https://aclanthology.org/W11-1511/

[R5] Chu, C., Valenti, R., and Knight, K. (2020). Solving Historical Dictionary Codes with a Neural Language Model. EMNLP, 5845-5854. Relevant sections 5-8. https://aclanthology.org/2020.emnlp-main.471/

Internal evidence: VoynichAI experiments E063-E079, frozen protocols, source manifests, evaluation results and independent validation records. Exact result selectors: results/E080/v1/numeric_evidence.json. Table text: results/E080/v1/tables.json. Documentary provenance: data/metadata/E080_source_manifest.json and E080_source_derivatives.json.
