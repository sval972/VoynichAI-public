from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,sha,dump
P=Path('papers/component_cipher_controls/v0.2');assert (P/'claim_table.md').exists();assert not (P/'manuscript.md').exists()
reg=load('data/metadata/E275_preregistration.json');assert sha('papers/component_cipher_controls/v0.1/manuscript.md')==reg['inputs']['papers/component_cipher_controls/v0.1/manuscript.md']
manuscript=r'''# Auditing support, recovery, and generative explanation in manuscript decipherment controls

Internal methods draft, version 0.2, 2026-10-04. Unsubmitted and unpublished. This edition preserves [version 0.1](../v0.1/manuscript.md) and extends its selected completed controls with separately sealed results through E274. No Voynich translation, historical language, key, sound values or cipher family is established. Human authorship, novelty assessment, redistribution permissions and external replication remain unresolved.

## Abstract

High recovery accuracy under a supplied writing system does not establish that the same model explains observed writing or identifies an unknown manuscript. We assemble reproducible controls separating syntax support, search performance, path and whole-text probability, historical expansion recovery, surface prediction and semantic identification. A proper stopped component model resolves a supplied-length limitation but retains evidence-preserving relabeling and path/text mode disagreements. In an annotated Old Norse edition, a known-channel model recovers 492 of 500 expanded words without receiving target answers or lengths. One unsupported original preserves infinite full-set predictive loss. On the explicitly finite 499-word subset, canonical source/channel composition predicts written forms worse than a direct written-text model. An observed-neighbor model integrates previous-word ambiguity rather than receiving its true expansion, but recovers 491 words and worsens prediction. Spelling collisions impose answer-informed limits on any single fixed word map. These results qualify executable controls and identify inference failures; they provide neither a manuscript reading nor independent semantic evidence.

## 1. What a successful calculation establishes

The research goal is a consistent method for reading previously unseen Voynich passages. Computational checks address narrower questions. A grammar may support a string under every renamed key. A search may fail to reach a better known answer. A decoder may recover an expansion when given the right historical action inventory and language. A model may nevertheless assign the observed writing less probability than a simpler rival. None alone identifies a historical writing system or meaning.

We distinguish **observations** about preserved programs and data, **model-based inferences** conditional on specified assumptions, and **historical hypotheses** needing external evidence. Our contribution here is an internal, bounded synthesis of executable controls and retained failures. General language-model decipherment, beam search, alternating optimization and random restarts are established methods; novelty is not claimed. The earlier edition describes the component-table, cut-necessity and search controls in more detail. Every inherited numerical claim remains in this edition's ledger, with its original scope.

## 2. Data and the information supplied to each task

The artificial comparator is a source-defined Naibbe-style component system. Its original finite-deck rules and the idealized models studied here are distinct. Native evidence uses preserved ZL and IT TRAIN archives separately, with uncertain readings, retained line definitions and public documentary exclusions unchanged. Witness agreement is not physical ground truth. Validation/final roles remain closed to this synthesis; no new corpus parsing or protected aggregate enters.

The historical control uses the existing E013 aligned editorial Old Norse edition. Raw abbreviated forms, editorial canonical expansions and marked actions have separate roles. Training fits receive canonical answers and action annotations. Held target inference receives the raw form and the learned, known system, with its supplied source identity; target answers and lengths are inspected only after inference. Known actions and training expansions are substantial supervision unavailable for Voynich. Editorial expansions are assessment labels, not independent translations of semantic content.

All page folds derive from one globally studied development edition; repeated words and adaptive protocol development limit generalization. E272's fixed all-word sample has no overlap with the old pilot, but this does not make the source independent. Searches on shuffled artificial passages likewise reuse development works, true lengths and an already selected cipher family. Source licenses and provenance do not automatically grant redistribution permission.

## 3. Support, source generation and whole-text marginalization

For source text x, observed writing y and channel q, a proper composed surface probability is

\[
 p(y)=\sum_x p(x)q(y\mid x),\qquad
 p(x\mid y)=\frac{p(x)q(y\mid x)}{p(y)}\quad\text{when }p(y)>0.
\]

If several writing paths emit the same pair, q sums their masses. The most probable path need not emit the most probable whole source text. Supported strings, distinct source texts, path counts and posterior probabilities are different objects. Source stopping/end-of-sequence generates length; no target length should silently condition an unknown-length reading task.

E266 qualifies a proper stopped IID component control: 558 known-model/key cases and 93 unknown-model/key queries. Independent checks find 66 path/text mode disagreements, and renamed model/key mixtures have equal observation evidence. These are finite exact controls, not the original finite-deck Naibbe likelihood. Equal renamed evidence shows why normalized probability alone cannot attach historical language labels or sounds to arbitrary units.

## 4. Why fitting signs and recovering keys are separate

The prior fixed-book grammar failures remain. In E205, ZL v2 supports 5382 of 5682 retained tokens while 300 fail and 3443 supported tokens admit multiple source streams. IT retains 913 failures of 14251 tokens. Failures persist on E253's identical retained witness lines. E256 gap relaxation rescues some fixed-book failures and leaves others. E258 shows that needing a crossing somewhere does not identify one mandatory gap. None authorizes a transcription repair.

E259's shuffled control makes the distinction between score and truth concrete: 16 supplied-length hidden-key requests retain 3215 selected loss-condition edits among 3840 characters. The source-pairing report preserves individual recoveries, scores and known-key reading floors; this is not a pure causal test of word order. E260's balanced closed English/Latin comparison uses 72 new Latin and 72 reused English trials and selects exact English readings on both old adaptive natural failures. Equal budgets resolve that specific search comparison; they do not identify Voynich's language or establish a global optimum.

Native expansion rivals in E263 fail their joint predictive gate. Stronger direct RAW memory in E264 also fails its joint gate. The proposed f/p expansions remain attributed possibilities, with no adopted sign unit, sound, hand or language. An illustrative expert proposal and a small source-guided visual pilot are not blind physical verification.

## 5. Historical ambiguity and opportunity-conditioned fitting

The deterministic-alias design in E265 admits zero qualifying families under its frozen gate: 16 of 31 marked strings have multiple expansions. We preserve this failure rather than collapse each sign to its commonest expansion.

E267 retains 59158 eligible historical word occurrences, including 21275 changed forms. FULL supports 21148 changed words; one-expansion MODE supports 12358. FULL still leaves 127 originals unsupported. Conditional channel prediction receives the entire editorial answer; it is therefore not unknown-text decoding. Position helps under that supplied-answer task but does not establish a historical causal effect.

A channel estimator must count occasions on which alternatives were actually available. E271 fits action weights by opportunity-set conditional likelihood with a fixed ridge penalty. Unrelated literal words do not become opportunities for an action they cannot take. The opportunity-conditioned channel improves the old heuristic on the pilot but its joint density/recovery prediction still fails. The original audit's invalid exact-rounding assertion is preserved; the separately frozen v2 verifies the declared gradient stopping rule without changing primary outputs or outcome-selecting a new tolerance. Arithmetic qualification cannot establish that the chosen action or source model is historically adequate.

## 6. Recovery and surface explanation give different results

E269's open-vocabulary mixture recovers 95 of 100 adaptive changed-word pilot expansions. One incorrect original receives at least 99 percent model word posterior. All 67 genuinely changed permutations have positive support and 13 receive at least 99 percent. Permutations are perturbations, not independently labeled meaningless texts. These observations show model permissiveness; they cannot calibrate semantic refusal or posterior truth claims.

E272 keeps all 500 fixed selected originals: 181 changed and 319 unchanged. Opportunity mixture recovers 492/500, including 174/181 changed and 318/319 unchanged. Exactly 499 originals have positive evidence. The zero remains in every full-set denominator and makes full canonical and RAW losses infinite. The registered full-support density gate fails.

On the separately reported finite subset of 499, global canonical composition costs 14.712211948468562 bits per observed word, versus 14.034820060145824 for direct RAW. These are averaged negative log probabilities, with lower values better; they are not translation accuracy. Both fit from the declared training folds. The RAW and composed models are specified rivals, not equal-capacity representations. The contrast shows that high expansion recovery can coexist with worse surface prediction under supplied known-system assumptions. It does not show the historical material lacks meaning or that all abbreviation models fail.

## 7. Spelling collisions, lookup and context

E273's fixed training RAW lookup gives 409 exact answers out of 500, with 86 abstentions retained in that denominator. Productive decoding outperforms this lookup, but the opportunity mixture still has six wrong competing modes. One seen training true pair loses to an unseen selected pair, demonstrating an overgeneralized combination in this model.

Across the eligible edition, 38 raw spelling types correspond to multiple canonical labels. For counts n(r,x), the maximum correct count of any single deterministic map of raw r alone is sum_r max_x n(r,x). This answer-informed bound leaves at least 267 errors among 59158 occurrences. It is an oracle using answers, not a learned decoder or held-out accuracy estimate. Fold-dependent decoders are not automatically subject to one global-map bound. In the selected fold/raw sample, the analogous oracle reaches 499 of 500; it also uses target answers.

E274 tests a frozen neighbor-context model rather than reading a true predecessor. Inference integrates the complete posterior over previous canonical words given only their observed raw spelling. Conditional lexical rows back off to the global distribution, with the fixed open-source mixture retained. Of 500 target cases, 379 integrate context, 120 have no predecessor and one has zero previous support; the last two statuses use predeclared global fallback. Source-run barriers prevent invented adjacency.

Recovery decreases to 491/500. On the same finite 499 targets, conditional canonical loss is 15.139874956623332 bits, versus its 14.712211948468562 global baseline. Conditional RAW costs 14.520061179953718, versus global RAW 14.034820060145824. All three registered improvement predictions fail. These scores are conditional on an observed neighbor, not a joint two-word likelihood. Both context models worsen, so the failure cannot be assigned solely to uncertainty integration. Sparse counts and source variation are possible explanations, not tested causes. We close this simple neighbor/smoothing grid; richer linguistic context is not thereby ruled out.

## 8. Reproducibility, limitations and next evidence

Frozen protocols precede major experiment outcomes. This synthesis is retrospective and binds already sealed evidence before ledger and manuscript construction; its reconstruction gates are editorial, not new scientific predictions. [The claim table](claim_table.md) retains exact original values and denominators; [the full ledger](../../../results/E275/v1/claims.json) records JSON paths, operations and source hashes. Original negative results, failed versions and independent audit outputs remain immutable. Audit code reconstructs declared arithmetic but shares implementation ancestry with the project. This is not external replication, peer review, calibrated historical confidence or evidence that enormous check counts cure modeling assumptions.

Physical writing units, channel inventory, source identity and semantic anchors remain unknown for Voynich. The read primary paleography keynote supplies attributed methods, not our independent hand assignments. The original period glossary-editor article supplies historical context, but the sought juniper entry remains unread. Neither juniper name repetition nor Hebrew final-form resemblance currently fixes signs or meaning. New source evidence must retain date, taxon and manuscript-reading uncertainty.

The next research priorities are independently grounded physical/source evidence and unknown-system discrimination. A candidate must specify its supplied information, survive rival mechanisms and make frozen predictions beyond the examples that motivated it. A publishable contribution requires a narrower novelty assessment, fuller primary methods review, independent replication, human responsibility and source permissions. No publication or researcher contact is authorized by this internal draft.

## Plain-language explanation

**Question.** If our program recovers almost every practice word, are we close to reading Voynich?

**Approach.** We separated several jobs: checking possible spellings, searching for a key, expanding known historical abbreviations, predicting the written forms, and checking what happens when a spelling has two answers.

**Findings.** With a known historical system and annotated training examples, the model recovered 492 of 500 words. It still predicted the written text worse than a simpler model. One word had no support. Adding the observed previous word reduced recovery to 491 and worsened prediction. Some spellings have several possible expansions, so a word list cannot always choose the answer.

**Limitations.** We were given the practice language and writing actions. Voynich does not yet give us those facts. The successes check parts of our software and reasoning; they are not a decipherment or a measure of how many Voynich words we can read.

**Next step.** Seek independent evidence for the actual signs and historical names, and test whether a method can distinguish an unknown system from plausible alternatives before accepting its readings.

## Primary-method context and auditable sources

Greshko, Michael A. (2025), [*The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext*](https://doi.org/10.1080/01611194.2025.2566408). Comparator attribution does not imply historical adoption.

Ravi and Knight (2008), [*Attacking Decipherment Problems Optimally with Low-Order N-gram Models*](https://aclanthology.org/D08-1085/); Berg-Kirkpatrick and Klein (2011), [*Simple Effective Decipherment via Combinatorial Optimization*](https://aclanthology.org/D11-1029/); Nuhn, Schamper and Ney (2013), [*Beam Search for Solving Substitution Ciphers*](https://aclanthology.org/P13-1154/). The retained [LR015 primary review](../../../literature/notes/LR015_JOINT_DECIPHERMENT_REVIEW.md) records consulted scope and access limits; no replication of those papers is claimed.

Historical editorial source and extraction roles are preserved through E013/E267. Attributed primary-source consultation, including unread parts, is recorded in [LR018](../../../reports/LR018_PRIMARY_PALEOGRAPHY_METHODS_REVIEW.md) and [LR020](../../../reports/LR020_PERIOD_DRUG_NAME_PASSAGE_REVIEW.md). Completed experiments and seals are linked in [the synthesis report](../../../reports/E275_METHODS_EXTENSION_REPORT.md); inherited controls remain explained in version 0.1. This edition adds no fresh native corpus statistics.
'''
(P/'manuscript.md').write_text(manuscript,encoding='utf-8')
(P/'readiness.md').write_text('''# Internal readiness, version 0.2

Local, unsubmitted and unpublished. Preserves v0.1. Numerical ledger audit is pending until validation.json PASS. Original and new bindings are retrospective synthesis of sealed controls, not new scientific predictions. No Voynich translation, language/key/sound identification or external novelty claim.

Before external submission: narrower contribution and complete prior-art assessment; external replication; human authorship/responsibility and AI-use disclosure; source and asset permissions; narrative/formal model review; user publication authorization. The known historical control receives actions, training expansions and Old Norse source identity; one exposed edition is not fresh generalization. Audit checks declared arithmetic and document contracts, not historical correctness. Physical units and semantic anchors remain unresolved.

Next: independent source/physical evidence and unknown-system discrimination; no outcome-tuned neighbor/smoothing grid. Later results require a new preserved edition.
''',encoding='utf-8')
report=Path('reports/E275_METHODS_EXTENSION_REPORT.md');assert not report.exists()
report.write_text('''# E275 — Preserved internal methods paper extension

2026-10-04. Evidence synthesis, not a new corpus experiment. Internal manuscript v0.2, unpublished and unsubmitted; v0.1 preserved. Frozen exact binding reconstruction and narrative-contract audit pending until validation.json PASS.

The updated manuscript separates support, search, probability, known-system recovery, surface explanation and semantic identification. It includes historical ambiguity, opportunity-conditioned fitting, zero evidence and negative context/density results. Its principal known-system result is 492/500 expansions, with 499 supported observations; finite-subset losses cannot replace infinite full-set loss. Previous-word context gives 491/500 and worsens both canonical and direct RAW prediction. These are practice controls with supplied historical actions, annotated training expansions and source identity, not Voynich readings. See [manuscript](../papers/component_cipher_controls/v0.2/manuscript.md), [claim table](../papers/component_cipher_controls/v0.2/claim_table.md), [ledger](../results/E275/v1/claims.json) and [readiness](../papers/component_cipher_controls/v0.2/readiness.md).

No new corpus parsing, fitting, protected evaluation, downloads, units, source normalization or witness merging. Earlier reports and paper editions remain immutable. No new historical language, cipher family, key, sound or plant crib adopted. Independent audit is internal and shares project ancestry; external replication, historical correctness and novelty remain open. The pre-freeze wrong E273 JSON-key path and premature ledger invocation are preserved as software-operation failures; neither constructed a ledger or changed evidence.

## Plain-language explanation

**Question.** What do the latest practice successes actually tell us?

**Approach.** We brought the completed tests into a paper and connected each number to its original saved result.

**Findings.** Recovery can be strong when the writing system is supplied, while prediction of the written forms remains worse than a simpler rival. Some spellings have several answers; adding the previous observed word did not help this model.

**Limitations.** This does not read Voynich. Its real signs, language, writing rules and meanings remain unknown. A correct calculation can still use the wrong historical assumptions.

**Next step.** Continue independent physical/source research and tests of unknown-system discrimination. Publication needs separate review and authorization.

## Retained study evidence
'''+''.join(f'- [{p.parent.name} seal](../{p.as_posix()})\n' for p in map(Path,reg['inputs']) if p.name=='report_artifact_manifest.json'),encoding='utf-8')
dump(Path('results/E275/v1/draft_execution.json'),dict(status='pass',writer_sha256=sha(__file__),manuscript_sha256=sha(P/'manuscript.md'),old_edition_unchanged=True,new_corpus_analysis=False))
print(dict(status='draft_written',claims=len(reg['claims'])))
