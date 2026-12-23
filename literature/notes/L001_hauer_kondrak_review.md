# L001 — Hauer–Kondrak Hebrew proposal: documentary review

Reviewed 2026-09-20. No experiment, corpus acquisition, model execution or new native-text calculation. This note distinguishes reported results from our interpretation and prospective checks.

## Plain-language explanation

This is the research behind the widely reported claim that a computer identified Voynich as Hebrew. The researchers built useful tools for deliberately scrambled texts whose answers were already known. When applied to Voynich, one kind of repeated-letter pattern looked especially close to their Hebrew sample. That makes Hebrew worth testing, but it does not mean that the text was translated. Their attempted readings did not produce coherent sentences. Searching a large vocabulary while rearranging letters can produce real words even when the proposed explanation is wrong. Our next step should therefore test this clue against equally flexible alternatives and known-answer controls, with the reading rules fixed beforehand.

## Sources and identity

- Bradley Hauer and Grzegorz Kondrak (2016), *Decoding Anagrammed Texts Written in an Unknown Language and Script*, TACL 4:75–86, DOI 10.1162/tacl_a_00084. [Official record](https://aclanthology.org/Q16-1006/), [full PDF](https://aclanthology.org/Q16-1006.pdf). Printed page numbers below differ from PDF indices by 74. Publication April 2016; this is not a 2018 paper.
- Jennifer Pascoe, 25 January 2018, [University of Alberta first-party explanation](https://www.ualberta.ca/en/science/news/2018/january/ai-used-to-decipher-ancient-manuscript.html). Its reported dictionary-hit rate is above 80%; it also reports that the resulting words were not known to make sense together. Its approximate 400 languages should not replace the paper's actual 380-language benchmark.
- Author-declared [software repository](https://github.com/bmhauer/hk-langid), pinned commit[e86ef47f79fef9a68438260436050a37e29d4c45](https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45),10 February 2016. Original code is CC BY-SA 4.0. README explicitly excludes experiment data for licensing/space reasons. No code was executed.
- Source/derivative manifest. Local raw prefix `data/raw/L001_sources/HK_`; 20 downloaded assets, 548,673 bytes, 16 Git blobs verified. PDF SHA256 `1f172d0af13cd1b2be3b261201d9a6ab03342f7c8fb4829d168c7d50e87818a6`. PDF rendered pp83–85; pp84–85 inspected visually. Failed access/render attempts are documented; no certificate-verification bypass.

## What the numerical claims measure

| Published quantity | Actual task and limitation |
|---|---|
|97.1% test accuracy | Table 1, p79: top-ranked language among 380 UDHR languages after ordinary monoalphabetic substitution. Training/development/test split 66/17/17 within each modern document. This is NOT 97.1% probability that Voynich is Hebrew. |
|85.5% test accuracy | Same table: the decomposition-pattern classifier, which ignores letter order and therefore tolerates anagrams. It is this invariant method that gives the prominent Hebrew result. |
|93.8% word recovery; 73.1% with vowels removed | Tables 2–3, pp81–82:50 synthetic 500-character texts in five European languages; later stages evaluated assuming the correct language. Hebrew is not among these five recovery-benchmark languages. |
|0.020 Hebrew; 0.048 Malay in Arabic script | §5.2,p82: decomposition-pattern distances to selected Voynich material. Next ranked are Standard Arabic and Amharic. These distances are not posterior probabilities. |
|0.996 average ordering distance | §5.3,p83: a fitted approximate alphabet order on 10,000 sampled Voynich word tokens. Distance is not zero: observations are not literally all perfectly sorted. |

The native source is43 VMS-B pages received from Reddy/Knight, 17,597 words, 95,465 characters and 35 Currier-transcription symbols (§5.1,p82), not our EVA/STA training views. The paper's three language-identification methods do not agree: sorted character frequencies favor Mazatec; trial-decipherment ranks vary with settings, with Hebrew and Esperanto repeatedly near the top (§5.2,pp82–83). These are reasons to preserve representation and parameter sensitivity, not to silently choose the method yielding Hebrew.

## What their attempted readings establish

In §5.4(pp84–85), each of the first ten VMS-Bpages is decoded using each of five candidate-language models; total 3,726 word tokens. The Hebrew training corpus is the Tanach, 309,934 word tokens (Table 4, p82); the paper does not document a 72,000-entry Hebrew lexicon. Do not conflate corpus tokens, vocabulary types or the separate 72-word herbal example.

Figure 6 (p85) compares vocabulary-hit percentages in decoded Voynich. Ordinary English/Italian/Latin/Arabic are lower than Hebrew; vowel-deleted English/Italian/Latin are much closer. The Latin-abjad bar is visually slightly above Hebrew. The plotted bars have no exact numeric labels, so this note does not manufacture precise percentages. The first-party2018article supplies only the above 80%Hebrew statement. Crucially, these are separately fitted candidate-language decipherments of the same Voynich pages, not tests of non-Hebrew plaintext passed through the same Hebrew-decoding search. They do not supply a false-positive rate for claiming Hebrew.

The authors say the outputs fail coherent syntax/semantics. The first manuscript line is shown in Currier transcription; its proposed Hebrew was judged incoherent by a native speaker, then spelling edits preceded a Google Translate rendering (§5.4,p84). That translation is a postprocessed illustrative output, not an independently verified decipherment. Their other illustrative run uses the first 72 herbal words / 241 characters and a unigram word model, with selected broadly botanical-compatible glosses. The authors explicitly retain the possibility that the apparent clues arise from anagram combinatorics and language models (pp84–85).

## Anagrams, sorted alphagrams and the ABAB clue

The general solver allows arbitrary rearrangement *within* each word (§4,p79). It uses sorted alphagrams as an internal canonical representation (§4.1–4.2,p80); this does not require observed Voynich words already to be sorted. The fitted ordering study is a separate observation, and the conclusion suggests fixed-order rearrangement (p85). Keep these distinct hypotheses:

1. Exact global sorting plus one-to-one substitution.
2. A noisy or partial ordering process with explicit exception costs.
3. Arbitrary within-word anagrams plus substitution.

**Our mathematical inference:** with two distinct symbols, an exact four-unit ABAB word cannot be sorted under any fixed total order; either AABB or BBAA would be sorted. Reversing ABAB gives BABA and does not fix this. Thus a securely read ABAB example challenges hypothesis 1, but not hypothesis 3. It is not a refutation of the entire Hauer–Kondrak method. Their observed nonzero ordering distance already leaves room for exceptions; an exception-tolerant model needs a fixed noise mechanism rather than ad hoc repairs.

The decomposition statistic maps ABAB, AABB and ABBA to the same count partition (2,2), discarding the distinguishing alternation. A juniper repetition clue and an aggregate repeated-letter clue therefore cannot automatically be treated as independent evidence for Hebrew. This is an inference about shared information, not a newly computed correlation.

## Preprocessing, direction and final forms: resolved versus unresolved

The paper requires word boundaries for its pattern method (§3.2,p78); ordinary substitution preserves them. It treats vowel-deleted scripts separately (§4.3,p81). It acknowledges possible transcription/orthographic noise in explaining unsuccessful Voynich readings (§5.4,p84), but does not implement a fully specified noise model there. Anagram decoding uses exact compatible letter bags, vocabulary restrictions and probabilistic word-sequence scoring; softening emissions is proposed as future work(p85).

Available source `langid_probdist.pl`lines 60–63 and 97–114 selects punctuation/digit removal and calls `ProbDist::wordpattern`. `ProbDist.pm`lines 140–166 reads UTF8, conditionally lowercases/removes those characters, splits whitespace, excludes words longer than 50 characters and counts patterns; lines 199–207 count literal characters then sort multiplicities. `Alphagram.pm`lines 17–20 sorts characters. These inspected paths do not fold Hebrew final forms into their medial partners. **This does not establish what was done to the unpublished input files beforehand.** Actual Hebrew final-form folding, pointing removal and complete source preprocessing remain unresolved; do not claim the paper proved a final-letter correspondence.

Character-count and decomposition statistics are invariant to within-word reversal, so their Hebrew match does not establish writing direction. The paper notes Hebrew's right-to-left display but does not document a controlled orientation comparison. An executable reading proposal must specify character order, word order, final-form realization before/after any scrambling, and whether displayed spaces correspond to plaintext words.

## Prospective checks, not run

- Reproduce the published preprocessing only after exact inputs/normalization are known, or label a replacement as a new robustness study. Preserve Currier/EVA/STA distinctions and spacing uncertainty.
- Specify an open-set decision: the correct language/mechanism may be absent. A closest candidate always exists; accepting Hebrew requires calibrated rejection controls.
- Use independent historical Hebrew sources and non-Hebrew/other abjad comparators; equalize budget, relevant genre/date and orthographic variants where possible. Keep final letters separate and folded as preregistered alternatives, not winner-selected normalization.
- Separate word length from repetition counts by testing repeated-symbol structure conditional on length. Evaluate fixed mappings on unused training groups before any main-holdout confirmation; account for searching languages, alphabets, mappings and anagrams.
- Run the entire same optimization on matched non-Hebrew texts, generated pseudo-text and randomized controls before interpreting dictionary hits. Include word-order shuffles: readable vocabulary without contextual success cannot establish meaning.
- Require one frozen mapping/mechanism to predict additional words and passages, including failures and ambiguity; no spelling correction or flexible gloss after observing the answer. Expert historical-language assessment is a later independent gate, not authorized contact now.
- Keep the user's juniper and final-form clues as distinct, falsifiable subhypotheses; do not multiply their apparent support without checking dependence and mutual compatibility.

## Exposure record

Public paper content was read, including its first-manuscript-line example (p84), first 72 herbal-word result discussion. The paper also contains a sample-script figure on p76, which was not visually reviewed. This is public literature exposure, not a newly opened native corpus. The paper gives no folio identifier for its sample figure, first-ten-VMS-B list or first 72-word example; do not invent those identities. The first manuscript line is identifiable as the conventional beginning of f1r, but its association here is bibliographic inference, not a fresh image/transcription check. No Yale image, native folio text or reserved validation/test corpus was opened by this review. Existing external-literature exposure may overlap reserved folios and must remain logged separately.
