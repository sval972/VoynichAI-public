_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# From line-terminal prediction to mechanism checks: an auditable Voynich case study

Internal research draft v0.1 - 22 September 2026

Not peer reviewed or submitted. Author list and publication venue have not been set. This manuscript reports adaptive development research, not a decipherment or a claim of established publication novelty.

## Abstract

Line-position effects in Voynich transcriptions can support accurate prediction without identifying what the script represents. We present a source-preserving case study that separates positional observation, normalized word prediction, image localization, and causal claims about a published generator implementation. Two transcription witnesses supply 679 matched training loci each, covering 43 physical groups. A naturally terminating character baseline permits probability-preserving comparisons of r/m, l/m and iin/m spellings without supplying observed word length. All three line-conditioned alternatives improve mean development scores; the r/m gains are approximately 0.00575 and 0.00564 bits per character. A partner-free m-ending control also improves mean prediction, but fails a prespecified fold-consistency criterion. The small r/m advantage over that control is not jointly consistent across witnesses, and its ordering reverses under character-weighted aggregation. Separately, exact-output tracing of two fixed trajectories in an author-provided copying generator links about 95% of eligible line-final m words to an explicit terminal lookup. Disabling that lookup removes m endings from both tested trajectories; narrower same-length interventions sharply reduce their supply. These findings establish reproducible predictive and implementation behavior while leaving linguistic identity and manuscript mechanism unresolved. The contribution proposed here is the auditable chain of tests and retained failures, subject to independent review and a fuller novelty assessment.

## Plain-language explanation

A system can learn where a symbol tends to appear without knowing what it means. We followed one such pattern: the transcription symbol m often occurs near the ends of lines. We tested several possible partners for it, including r, l and the longer sequence iin. All helped prediction in some way, so one successful rule did not settle the reading.

We also examined a computer program that imitates Voynich text. It already contains rules that create m endings near a line boundary. Turning those rules off changed the generated text dramatically. That explains part of the program's behavior; it does not show how the manuscript was written.

The current result is a more careful way to compare explanations, not a translation. The study preserves counterexamples, uncertain image readings and failed tests. The next useful evidence must constrain meaning or writing practice independently of the same positional pattern.

## 1. Question and prior work

The existence of positional structure is established prior art. Bowern and Lindemann discuss both linguistic and typographic interpretations of line effects, including possible longer-ending correspondences for m and exceptions to them [1]. We use their September 2020 author preprint; we do not assume it is identical to the later journal version. The question here is narrower: which inferences survive when a positional pattern is subjected to competing probability models and an implementation-level alternative explanation?

Timm and Schinner's generator paper is relevant bibliographic context [2]. Its full text was not obtained in the bounded source-access review. Consequently, all technical claims about that implementation below are based on the separately acquired, pinned author repository [3], not on an unread paper. The audited Java artifact is also distinct from the calibrated Python port described in the versioned study by Rozanova and Temerev [4]. Their work already warns against assigning linguistic units or a unique mechanism from broad statistical fit. We do not claim to discover line effects, reversible transcription units, or copying-model rules.

The study distinguishes four questions. First, is an ending associated with line position? Second, does a specified density predict original spellings more efficiently? Third, can the selected transcription be provisionally localized in the image? Fourth, does a particular program rule cause features of a generated output? None alone establishes a sound value, a word meaning, or the manuscript's historical production mechanism.

## 2. Corpus, units and exposure

The project preserves ZL 3b and IT 2a source versions and their checksums, including uncertainty and provenance [5,6]. ZL uses Eva- and IT uses EvaT; they are not silently merged. Their readings concern the same manuscript, so agreement between them is not independent replication. The fixed main split contains 47 training, 28 validation and 26 test physical groups. All feature development and native statistics reported here use training material. Public papers and earlier image work may expose examples from reserved material; we do not claim that the reserved pages have never been encountered in public sources. No project main-holdout confirmation is reported.

The focal numerical cohort comprises strict, complete, witness-matched prose loci with at least three transcription tokens. Uncertain, short, linked or interrupted material excluded by that policy remains preserved but does not enter these results. Exclusion is not evidence of absence. The cohort spans 43 of the 47 training physical groups:

| Witness | Matched loci | Words | Characters | Physical groups |
|---|---:|---:|---:|---:|
| ZL | 679 | 5,647 | 29,522 | 43 |
| IT | 679 | 5,702 | 29,516 | 43 |

Table 1. Original-string word-density cohort. A token is a transcription unit, not an established linguistic word. Differences in word counts remain witness-specific.

Development folds are the existing five assignments of whole physical groups, keeping recto/verso and linked foldout material together. They are reused development folds after substantial prior exploration. Each fit excludes the evaluated physical group, but this does not undo adaptive feature and hypothesis selection.

Literal r/m, l/m and iin/m denote alternative suffix strings after an unchanged nonempty prefix, called a base. A base is not assumed to be a linguistic stem. ALL_EVA analyses retain literal codepoints. STA_BOUNDARY sensitivities use the pinned source-specific reversible mapping and require a canonical cut at the base/tail boundary in both hypothetical spellings [7]. The mapping is a representation convention, not a discovered phonetic alphabet. First-position words are excluded from tail modification while remaining in the word-model fit and score.

## 3. From positional observation to competing cases

Earlier registered project stages established a strong positional difference between m and r and sparse within-base, within-folio contrasting examples. A fixed pooled line predictor transferred to previously unseen bases, while a smaller base-specific refinement also helped. A restricted conditional reference preserving base/folio margins did not recreate the observed excess of final m. These are adaptive structural findings; the conditional-reference tails are not confirmatory language-identification probabilities. The full earlier protocols, including a failed paragraph-marker support gate and negative folios, remain in the evidence package.

To avoid treating r/m as a unique interpretation, E044 froze six literal relationships: r/m, l/m, iin/m, iin/im, iiin/im and y/g. The review-motivated iin/m relation is different from the generator's iin-to-im replacement. Within each witness, a contrasting base/folio group required both endpoint spellings and both interior and final positions; it did not require every cell to be positive. An image-case feasibility gate was fixed before counts and was kept separate from the earlier model-readiness gate.

Only r/m, l/m and iin/m passed that case gate in both witnesses and canonical panels. The other multi-i alternatives were sparse, while y/g had no eligible same-base/folio pair in this restricted cohort. These failures were retained rather than replaced by more favorable tokenization. Some m occurrences had several observed counterparts, making a unique partner assumption unwarranted.

E045 then selected twelve image slots by a fixed hash rule, independent of image availability and prediction gains. Eleven were provisionally localized; one approved crosswalk was missing and no replacement was made. The ambiguity bundle included qokam with qokar, qokal and qokaiin on the same physical folio. The reverse-position pair included interior otam followed by aiin and a line-final otaiin. No clear separate raised addition was apparent in these selected m cases, but sloping baselines and an informed AI reviewer preclude a prevalence or paleographic identity claim. Exact source-pixel crops were preserved and verified separately from lossy display aids. No Yale manuscript scan is reproduced in this draft [8].

## 4. Normalized word-density methods

### 4.1 A baseline that predicts termination

Earlier character experiments supplied observed word lengths and therefore could not fairly compare alternatives of different lengths. E046 instead defines Q over all nonempty finite strings in the fixed 25-codepoint alphabet. A two-character Markov model emits either a character or EOS. Pooled emissions use additive 0.5 smoothing; one- and two-character conditional rows use backoff strength 20. No parameter is tuned to the outcomes. At the first emission only, EOS is excluded and the character probabilities are renormalized. Subsequent EOS probabilities remain positive.

Because the context state space is finite and each recurrent state's EOS probability is positive, survival probability tends to zero. Q is therefore a normalized naturally terminating word density. Each observed word is scored with its terminal EOS event. Line/token roles and the number of words remain supplied externally: Q and its extensions are not complete layout generators. The same Q fit is used across all candidate families and representation panels within each source/fold.

### 4.2 Pair-mass redistribution

For one relation with tails A and B and a nonempty base b, define the two-string class C_b = {b+A, b+B}. The two tails are suffix-disjoint within each registered family, so the classes do not overlap within that model. For eligible nonfirst words:

`P(b+A | role) = [Q(b+A) + Q(b+B)] * (1 - pi_B(role))`

`P(b+B | role) = [Q(b+A) + Q(b+B)] * pi_B(role)`

Both probabilities sum to the original class mass, even for unequal tail lengths. All other strings retain Q. Canonical filtering applies symmetrically to the two hypothetical members; it does not require either member to have been observed. The three families are separate probability models and are never applied as a transitive merger of m with several alternatives.

GLOBAL estimates the B share from eligible fitting tokens with additive 0.5 smoothing. LINE uses interior/final counts with strength-20 backoff to that global share. It has three nominal probability rows including the global backoff, versus one for GLOBAL. The choice model has no base-specific fitted probability. All count tables, hypothetical strings, original-word scores and unseen-base flags are preserved. Probability is summed before taking logarithms; averaging length-normalized scores would be a different and invalid class-mass calculation.

### 4.3 A partner-free control

E047 defines category M as every word of length at least two ending in m, and O as its complement. The single-character word m belongs to O. Let z = Q(M). For nonfirst words:

`P(w | role) = Q(w) * pi_M(role) / z, if w belongs to M`

`P(w | role) = Q(w) * (1 - pi_M(role)) / (1 - z), otherwise`

This construction does not select a partner for m. Category probabilities use the same 0.5/20 smoothing and one/three nominal rows as the pair models. However, their fitting denominators and affected-word scopes differ: all nonfirst words can change, whereas a pair model changes only its endpoints. Equal nominal capacity is not identical inductive behavior.

The infinite category mass z is computed from the frozen Q by an absorbing system on 625 two-character states. Character transitions form T; the absorbing target vector contains EOS probability only when the final context character is m. Solving `(I - T) h = d` gives eventual target probability from each internal state. Initial and one-character steps are handled separately to exclude the one-character m. An independent forward recurrence accumulates target absorption until remaining probability is at most 1e-13. Its survival mass bounds the uncounted probability; this is a numerical error interval, not statistical uncertainty.

### 4.4 Scoring and registered decisions

Loss is negative log probability in bits. EOS contributes to loss, but the denominator counts original transcription characters only. The primary statistic averages bits per character equally across physical folios. Character-weighted pooled scores and bits per token are secondary. Every fold and negative folio remains visible. No bootstrap intervals or p-values are used for these model comparisons, and their scores are not directly comparable to older length-conditioned scores.

For each E046 family, success requires positive Q-to-LINE and GLOBAL-to-LINE mean gains in both witnesses, with at least four positive layout folds in each. E047 separately requires that a proposed pair advantage over the unpaired model be positive in both means and at least four folds per witness. The generic model must beat every pair under the analogous criterion to establish generic dominance within this restricted comparison. Neither failure is relabeled equivalence.

## 5. Auditing an explicit alternative implementation

The generator audit pins the author repository at commit `a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7` [3]. Restricted local initialization and removal of a full-manuscript diagnostic are documented separately from the algorithm. No optional dictionary mode is silently substituted. Two previously frozen trajectories, seeds 19 and 55, each generate 1,199 new lines after the externally selected source line, which is excluded from the counts below. The setup is manuscript-informed and is not an independent historical model identification.

Static inspection shows a terminal lookup reached when the line budget is exhausted, including exact fit. Its explicit routes include internal-token or/ar to om/am and ol/al to om/am, as well as compressing multi-i replacements and other terminal edits. These particular routes are not a universal rule for every r-ending word. Proposals can subsequently be trimmed or rejected; a source-code lookup alone does not establish how many emitted words it supplies.

Observation-only instrumentation therefore assigns candidate and line identifiers and records lookup, trimming, acceptance and output position. Removing the inserted observation statements recovers the original source; byte-identical output replays and identical repeated traces verify that the observed trajectories are unchanged. Direct event linkage is not a reconstruction of earlier copied ancestry.

Two interventions then address whole-program dependence. IDENTITY replaces every terminal lookup result with the original token. BLOCK_LR disables only the four same-length ol/or/al/ar routes while leaving the other entries intact. This narrower intervention reduces the immediate confounding from removing compression rules. Both interventions can change later material available for copying and subsequent control flow. Fixed seeds therefore do not align individual later words as matched counterfactuals.

## 6. Results

### 6.1 The generator's fitted feature has an explicit source

On emitted lines with at least three words, direct surviving terminal edits account for 359/379 final m words in seed 19 and 420/439 in seed 55, approximately 95% in each. None of the corresponding 327/323 nonfinal m words has such an immediate lookup event in these traces. This does not exclude copied ancestry from an earlier edit. Counts concern the two fixed outputs, not a universal execution invariant.

Whole-output intervention counts, which use a different denominator from the line-filtered trace, are:

| Lookup condition | Seed | m-ending words / all words | Rate |
|---|---:|---:|---:|
| BASE | 19 | 709 / 10,823 | 6.551% |
| BASE | 55 | 764 / 10,468 | 7.298% |
| IDENTITY | 19 | 0 / 10,782 | 0.000% |
| IDENTITY | 55 | 0 / 10,858 | 0.000% |
| BLOCK_LR | 19 | 134 / 11,180 | 1.199% |
| BLOCK_LR | 55 | 71 / 10,718 | 0.662% |

Table 2. All newly generated words after excluding the source line. IDENTITY disables the complete lookup; BLOCK_LR disables only four same-length m-producing routes. These are whole altered trajectories, not paired-word treatment effects.


Figure 1. Removing the complete terminal lookup eliminates m-ending words in both tested trajectories. Removing only four r/l routes sharply reduces supply while leaving some m endings. Explicitly programmed agreement with a target feature cannot alone identify the manuscript's mechanism.

### 6.2 Several complete-word densities benefit from line position

The mean-folio losses are:

| Model | ZL mean bits/character | IT mean bits/character |
|---|---:|---:|
| Q | 2.393001 | 2.396931 |
| RM_GLOBAL | 2.392785 | 2.397078 |
| RM_LINE | 2.387250 | 2.391290 |
| LM_GLOBAL | 2.393817 | 2.397883 |
| LM_LINE | 2.389125 | 2.392895 |
| IIN_M_GLOBAL | 2.394914 | 2.398807 |
| IIN_M_LINE | 2.392654 | 2.396313 |
| M_GLOBAL | 2.393069 | 2.397018 |
| M_LINE | 2.388976 | 2.392776 |

Table 3. Lower is better. Q includes word termination. RM, LM and IIN_M denote separate pair-mass models; M denotes the partner-free category control. All values use the identical original-word cohort and the same frozen Q within each source/fold.

The r/m LINE gain over Q is 0.005751 bits per character for ZL and 0.005641 for IT, about 0.24% of the baseline cost. l/m also improves, while iin/m's net gain over Q is much smaller. All three families pass their E046 development criterion. Canonical-boundary sensitivity preserves positive mean gains and the same five/five/four layout-fold pattern. Previously unseen bases contribute positive saved bits, indicating some transfer beyond memorized base identities. This is still predictive structure rather than evidence of shared meaning.


Figure 2. Q-to-LINE gains under the primary equal-folio weighting, in thousandths of a bit per original character. Both witnesses are shown as correlated readings, not independent replications. No inferential error bars are implied.

### 6.3 Specificity is not robust under the registered control

| Registered criterion | ZL fold result | IT fold result | Joint decision |
|---|---:|---:|---|
| E046 r/m LINE over GLOBAL | 5/5 | 5/5 | Pass |
| E046 l/m LINE over GLOBAL | 5/5 | 5/5 | Pass |
| E046 iin/m LINE over GLOBAL | 4/5 | 4/5 | Pass |
| E047 unpaired LINE over GLOBAL | 3/5 | 3/5 | Fail |
| E047 r/m LINE over unpaired LINE | 4/5 | 3/5 | Fail |

Table 4. Fold counts accompany additional positive-mean requirements. E046 families pass their own criteria; the unpaired layout criterion and the cross-witness r/m-specific criterion fail. The unpaired model also fails generic dominance over every pair. Thresholds remain as registered.

The unpaired LINE model improves both primary means, but only three of five folds improve over unpaired GLOBAL. Its negative layout folds are 1 and 2 in both witnesses. r/m LINE has a small equal-folio advantage over unpaired LINE, but only three IT folds favor r/m, missing the four-fold requirement. The corresponding l/m and iin/m pair-specific mean advantages are absent. All registered failures remain in the evidence package.

Aggregation adds a second limitation. The equal-folio comparison favors r/m; the character-weighted comparison favors the unpaired model in both witnesses. The primary endpoint is not changed after this reversal. It shows that lightly and heavily represented folios support different tradeoffs. On m-category words the unpaired model saves bits relative to r/m; on the complement it loses bits. The pooled total favors the unpaired model even though the equal-folio mean does not.


Figure 3. Positive RM_LINE-to-M_LINE gain favors the partner-free model; negative favors r/m. The left pair is the registered primary weighting, the right pair the registered secondary weighting. This is a denominator sensitivity, not a new fitting run or a license to select the more attractive endpoint.

## 7. Interpretation and limits

The evidence supports a hierarchy of increasingly narrow statements. The transcription has positional regularity. Several specified models exploit it on excluded development folios. Selected source images are provisionally consistent with the tokens and positions. A particular generator's similar behavior depends strongly on explicit terminal rules in two tested trajectories. None of these statements supplies a unique historical explanation, let alone a translation.

The trace and intervention results concern the program, not the manuscript. They show why an apparent imitation success must be inspected for target-specific rules. They do not refute all copying accounts, all nonsemantic generation, or all linguistic models. The two seeds and one source setup limit extrapolation. The code is primary evidence for implementation behavior; the inaccessible journal article limits our account of the authors' broader argument and publication novelty.

Likewise, the word-density study does not establish that r and m share a value. Other tails also benefit, the unpaired comparison fails both broad specificity conclusions, and aggregation reverses a small model preference. A superior density can compensate for baseline misspecification or pool sparse probabilities effectively without matching a historical writing operation. The class-mass formulas are mathematically normalized, but normalization is not a proof that the classes are linguistically real.

Selection, representation and evidence dependence remain substantial. The strict cohort omits difficult material; full-locus witness agreement further restricts image cases. Glyphs and spaces remain interpretation-dependent. Canonical mapping is externally manuscript-informed. Development folds have been reused adaptively, and no main validation/test endpoint has been frozen and evaluated. A threshold of four positive folds is a registered descriptive criterion, not a calibrated significance level. Independent verification code checks computations; it does not provide independent human paleography, historical review or semantic validation.

The study therefore closes this bounded sequence of terminal predictor variants. Further smoothing, tail or weighting searches on the same development material would not resolve the present inferential gap. Promising next work includes fidelity-checked historical writing controls, independent image adjudication with frozen cases, or an encoding/language test calibrated on known positive and negative examples. Such work must contribute evidence beyond re-expressing the same line-final preference.

## 8. Reproducibility and research status

The internal evidence package includes frozen protocols, split/exposure records, source checksums, original spellings, fitting counts, every evaluation score, exact traces, generated outputs, preserved failures and separate verifiers. E046 independently reconstructs 22,698 score records with 455,269 numerical checks and 22 scientific tests. E047 reconstructs 11,349 Q vectors and new scores with 413,860 checks and 24 tests. Its ten normalizers are bounded by forward propagation to less than 1e-13 remaining mass. These verification counts describe checks performed, not statistical power or independent research replications.

The manuscript's figures and tables are exported from a frozen list of 212 evidence selectors. No new corpus aggregate or fit is introduced by this synthesis. The local publication package contains original numerical figures rather than third-party manuscript scans. Raw source availability and repository code licensing do not automatically grant permission to redistribute all transcriptions, mapping tables or images. Release permissions and a safe fresh-output reproduction entry point remain to be audited.

This work was conducted with AI-assisted coding, analysis and drafting under the user's research direction. Independent scholarly responsibility, author contributions and authorship have not been assigned. No researcher was contacted and nothing was submitted or published. Before submission, the project needs a fuller closest-work review, independent scientific and paleographic review, a resolved release/rights plan, and a clearly chosen development-only or genuinely frozen confirmation scope. This draft deliberately does not claim a decipherment, a language, or a percentage of the script solved.

## References

[1] Bowern, Claire L., and Luke Lindemann. 2020. The Linguistics of the Voynich Manuscript. Author preprint dated 8 September 2020, especially section 4.1 and Table 3. https://lukelindemann.com/docs/annual_review_2020.pdf . This exact preprint, not the later published version, was read.

[2] Timm, Torsten, and Andreas Schinner. 2020. A possible generating algorithm of the Voynich manuscript. Cryptologia 44(1):1-19. Online publication 25 May 2019. https://doi.org/10.1080/01611194.2019.1596999 . Bibliographic context only; full article not obtained in this project.

[3] Timm, Torsten. SelfCitationTextgenerator. Author source repository, commit a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7 (29 November 2019), MIT license. https://github.com/TorstenTimm/SelfCitationTextgenerator/tree/a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7 . Pinned source code is the technical basis for the implementation audit.

[4] Rozanova, Liudmila, and Alexander Temerev. 2026. A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space: What the Units of Voynichese Are Not. arXiv:2608.17096v1. https://arxiv.org/html/2608.17096v1 . Selected methods, control and limitation sections read; their calibrated port and reported numerical results are not replicated here.

[5] Zandbergen, Rene, with collaborative ancestry from Gabriel Landini. ZL transliteration version 3b, IVTFF 2.0, source header dated 13 May 2025. https://voynich.nu/data/ZL3b-n.txt . Pinned project copy and acquisition checksum, accessed 19 September 2026.

[6] Takahashi, Takeshi; interlinear compilation by Jorge Stolfi; IVTFF conversion by Rene Zandbergen. IT extract version 2a, IVTFF 2.0, source header dated 2 February 2023. https://voynich.nu/data/IT2a-n.txt . Pinned project copy and acquisition checksum, accessed 19 September 2026.

[7] Zandbergen, Rene. STA transcription description and bitrans software/rule tables. https://www.voynich.nu/extra/sta.html and https://www.voynich.nu/software/bitrans/ . The project uses pinned detailed STA1 Eva-/EvaT tables and a checked lowercase context-free implementation; no claim of new unit discovery.

[8] Yale University Library. Cipher manuscript, Beinecke MS 408. Collection catalog and source images. https://collections.library.yale.edu/catalog/2002046 . Images used only for bounded local source review; none reproduced in this draft.
