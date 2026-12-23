# Syntax support, key-search recovery, and reading identification in an ambiguous component-cipher benchmark

Internal methods draft, version0.1, 2026-10-04. Unsubmitted and unpublished. Human authorship, external replication and novelty assessment remain unresolved. This draft reports completed sealed controls throughE258; it excludes all outcomes of the activeE259/E260studies. It proposes no Voynich translation, historical key or identified language.

## Abstract

An artificial cipher designed to resemble Voynich provides known-answer controls, but resemblance can be mistaken for identification. We separate isolated code-table recovery, literal transcription compatibility, exact parsing, key-search performance and reading identification. Exhaustive table checks expose ambiguity in an original version while qualifying a stricter ordinary-token variant. Training-only manuscript inventories retain unsupported and multiply interpretable tokens; failures persist on identical retained witness lines. Permitting components to cross stored word gaps changes support substantially but leaves residual failures. Exact cut-specific counts show that a required crossing somewhere need not make any particular gap mandatory. Artificial posterior controls distinguish a best path from a most probable whole text and preserve model/key symmetries. On supplied-length practice passages, fully reparsed single-swap traps are escaped by prospectively frozen additional starts, while a stronger safe bound prunes few candidates. These bounded results support an auditable diagnostic framework, not identification of the manuscript's writing system. Independent physical units, source-faithful probabilities and external semantic predictions remain necessary.

## 1. Research question and contribution

The operational goal is a method that reads previously unseen manuscript passages consistently. A decoder can nevertheless produce a plausible answer for the wrong reason. Its graph may admit a passage without identifying any letter values; its best score may favor the wrong text; a key search may miss an available better answer; or its assumed writing system may exclude the physical text entirely. These possibilities require different experiments.

This draft's contribution is a **bounded record of executable controls and exact failure diagnoses**. General language-model decipherment, alternating optimization, random starts and partial-key search are established approaches. We do not claim to invent them or to offer a novel historical alphabet. A wider literature assessment and external replication would be needed before claiming a publishable methodological advance.

Three classes of evidence remain separate throughout:

- **Observation:** a specified program or literal inventory produced a recorded result on preserved inputs.
- **Model-based inference:** a result constrains an explicitly fixed score, representation, table or search rule.
- **Historical hypothesis:** the manuscript might use a related mechanism; that requires additional physical and semantic evidence.

Only the first two receive new results here. The artificial table's plaintext labels have no established manuscript sound or meaning.

## 2. Data, roles and preserved versions

The modern comparator is Greshko's Naibbe work, read as a source-defined artificial cipher, with original and stricter decoder variants kept separately. Source tables and version-specific admission rules were preserved. Table qualification enumerates the canonical source alphabet and code choices; prototype fallback behavior is not silently repaired. Results are local research material with attribution and source/license provenance, not a blanket permission to redistribute third-party assets.

Native material is limited to existing strict development archives. ZL and IT are distinct transcription witnesses, with their original policies, literal spellings, stored word boundaries and reference dictionaries. Witness agreement means identical complete **retained** line sequences; it does not certify a complete physical line or independent correctness. Public examples encountered during literature review are documentary discovery and cannot become fresh reading anchors. Reserved validation/final roles remain unchanged; no new evaluation of them enters this synthesis.

Practice texts come from previously exposed development source works with source-role separation. Multiple groups within one work are not independent historical sources. Key replicas, loss conditions and restarts reuse texts. Supplied cipher family, alphabet, loss rate, original book shape and sometimes true message length are extra information. Relabeling a public book does not provide template secrecy: its structure could reveal the key to a different algorithm. Our searches did not perform that matching.

Completed protocols, source hashes, immutable outputs, tests and independent audits precede this synthesis. Negative results and failed audit versions remain preserved. Resource or software amendments are separately documented; they do not justify changing original scientific outputs. Exact arithmetic protects the declared calculation from rounding error but cannot remove model misspecification or dependence between samples.

## 3. Exact parsing is a conditional calculation

Let an observed literal string or token sequence define a finite directed acyclic graph. Edges join permitted component strings and carry candidate source labels. An augmented state retains source context and, when supplied, the source-length count. Let Π(y,k) denote the admitted paths for observationy under keyk, and wθ(π,k)>0 their declared weights. Two distinct quantities are

\[
Z_\theta(y,k)=\sum_{\pi\in\Pi(y,k)}w_\theta(\pi,k),\qquad
V_\theta(y,k)=\max_{\pi\in\Pi(y,k)}w_\theta(\pi,k).
\]

For a whole source stringx, its aggregated weight is

\[
M_\theta(x;y,k)=\sum_{\pi:\,\mathrm{text}(\pi)=x}w_\theta(\pi,k).
\]

A string emitted by a maximum-weight path need not maximizeM. Distinct graph paths can share a whole string. Path counts are therefore neither counts of different readings nor probabilities. A conditional ratioM/Z depends on the declared model and admissible graph; it is not an empirically calibrated probability that a proposed Voynich reading is true.

The implemented component/spacing scores are idealized. They omit the original finite-deck code-selection probabilities, retry behavior and a complete source-faithful stopping process. Character normalization alone does not supply those missing terms. The key search maximizes a best-path objective over multiple messages; it is not an exact posterior over languages, keys and whole texts. These limitations remain even when every graph calculation is independently correct.

E247 supplies a separately finite, completely specified artificial posterior control. Its renamed-model/key symmetry preserves observation evidence while changing source-text interpretation. There are38joint path-mode versus text-mode disagreement packets and114disagreements with the source model and key supplied. These counts demonstrate the distinction in that finite setting, not its prevalence or confidence implications for the historical manuscript.

## 4. Table recovery and manuscript compatibility

E201's original canonical version accepts18913two-letter code choices;18711decode exactly in isolation. The stricter variant admits18711safe choices and retains an inventory for all529ordered canonical pairs. The stricter isolated-token property does not imply whole-message recovery after ciphertext separators are removed, or recovery of original spelling and source word boundaries.

E205 asks a more permissive question: can unchanged native transcription tokens be concatenations of fixed codebook components? For ZLstrictv2,5382of5682retained tokens have support;300do not. Of supported tokens,3443admit multiple whole source streams under the artificial labels. ITstrictv2has913unsupported tokens among14251retained occurrences. Reversing every artificial source-letter label preserves support and ambiguity. Syntax compatibility therefore cannot choose a key or certify any source sound.

The original all-token fixed-table gates fail. The inventory is already a generous overapproximation because arbitrary concatenations need not obey the actual deck process. The tables were designed using manuscript-like properties, so high overlap is development resemblance, not fresh historical confirmation. Failure constrains these exact books and literal representations; it does not reject all verbose, homophonic, shorthand or nonsemantic systems.

E253retains423complete identical witness lines with3344paired positions counted once. They still contain116original-book and156stricter-book known-character syntax failures. Observable witness disagreement cannot explain all those fixed-table failures. Shared transcription errors, omitted uncertain material, wrong physical units or a wrong grammar remain alternatives. E255's small source-guided image pilot leaves exact minim counts and one standalone mark unresolved; its visual judgments are not independent reading ground truth.

## 5. Word-gap counterfactual and cut necessity

E256keeps every original token/reference unchanged and compares two explicit component rules. Boundary-respecting paths cannot cross recorded word cuts; their count equals the product of individual-word counts. Gap-spanning paths concatenate the same literal strings while permitting such edges. This is a derived mathematical view, not an adopted transcription repair.

| Strict witness and v2 book | Supported only by spanning stored gaps | Still unsupported after relaxation |
|---|---:|---:|
| ZL | 126 | 109 |
| IT | 305 | 359 |

These are line counts, not token error rates, and the witnesses are not independent samples. The relaxation explains some failures under the model while leaving many others. It cannot establish that the writer distributed an actual component across a visible space.

For a positive-path monotone graph, a path either passes a recorded cutc as a vertex or crosses it with one edge. With forward and backward path countsFandB, the avoiding count isF(c)B(c); crossed count isN−F(c)B(c), whereNis the total. Mandatory crossing requiresN>0and avoiding countzero. Zero-path cases receive an explicit unsupported role, avoiding vacuous necessity. A histogram by total cuts crossed supplies the minimum crossing count, while individual roles require separate counting.

E258independently enumerates171990small book/string/cut-set cases and1175706barrier-subset checks. Among them,1772require a positive crossing count without any individually mandatory gap. The simple alternativesab+c anda+bc illustrate the distinction. The same phenomenon occurs in the unchanged source-guided pilot inventory: some fixed line/book cases need a crossing somewhere but have no single mandatory gap. One minimum partition's selected gap must not be promoted into a physical requirement.

## 6. Search failure and practice recovery

E249's broader supplied-length natural batch gives14exact requests out of16under its fixed small start budget. Its pooled loss-condition selections retain411edits among3840characters. These are coupled key/rate requests from old development passages, with true lengths supplied; there is no matched fresh-source generalization claim.

E254examines the matching-English endpoints for the failed pair. Both have zero improving fully reparsed single swaps in the complete single-swap neighborhood, while a better known true-key score exists. They are certified suboptimal local traps for that objective and neighborhood, not global optima. A stopping rule that fixes the current reading supplies an even weaker certificate; conditional stopping and fully reparsed stopping must not be conflated.

E257freezes additional source-free starts before the new searches. Among the new matching-English trials,10of32loss-condition starts and11of32zero-condition starts recover all four messages exactly. Score-based selection gives0edits in both480-character requests. The old failed results stay failed; additional starts answer a new prospective diagnostic question.

This establishes reachable better basins under the supplied matching model and true length, without introducing larger moves or a new score. It does not guarantee that maximum score selects truth on other texts or under other source models. No new full-neighborhood or global certificate is asserted for the selected endpoints. Observed-key accuracy and accuracy over all labels possible in alternative readings remain distinct. Active further controls are excluded from this edition.

## 7. Safe bounds need practical evidence

E250compares two safe bounds at fixed legacy-score endpoints. The old bound prunes1of7590candidates; the stronger bound prunes10. Independent completion checks support safety and unchanged winning decisions, but the prospective practical pruning target fails. The timing comparison is a single local run, and no end-to-end solver speedup was measured.

An upper bound can be mathematically tighter while saving too few parses to repay its cost. Bounds assembled from locally compatible factors need not be jointly attainable. Small exhaustive qualification and endpoint timing are prerequisites to a scaling claim; they are not proof that a large manuscript key search will become tractable. No GPU acceleration or Azure expenditure is implied by this result.

## 8. Limitations and decisive next evidence

The main limitation is historical identification. Neither label-invariant support, artificial recovery, a local trap diagnosis nor a posterior calculation identifies the manuscript's encoding. The decoder receives assumptions unknown for the manuscript; physical units and source-language priors are not independently grounded. Native high support and residual failure can coexist because a permissive comparator recognizes some shape conventions without representing the complete writing process.

Independent physical reading requires a defensible sampling rule, explicit uncertainty and evidence for sign construction beyond typed codepoints. Literature access remains incomplete: the original full paleographic study and keynote were unavailable through the boundedLR017routes. An author's accessible account informs a question; it does not replicate the diagnostic assignments. Attributed hands, current page order and semantic interpretations of correction require separate evidential treatment.

A promising historical proposal must make external, frozen predictions: a mapping that extends to unseen passages, consistent readings of independent labels or parallel material, or specific physical constructions confirmed beyond selected favorable examples. Source-aware refusal controls must distinguish grammatical evidence from flexible fits, key symmetry and search effects. No acceptance threshold can be transferred from the finite artificial posterior to Voynich without justification.

The present controls narrow what future work may claim. They are suitable for an internal reproducibility draft while external grounding, a complete novelty assessment, authorship, asset permissions and independent replication remain open. Publication or contact with researchers requires separate user authorization.

## Plain-language explanation

**Question.** When our software finds a good-looking reading, what has it actually shown?

**Approach.** We checked the practice cipher's tables, tested every legal reading in small examples, compared unchanged manuscript transcriptions, and gave failed practice searches additional starting keys chosen before their results.

**Findings.** Most training tokens fit the practice tables, but some do not, and many allow several answers. Ignoring spaces helps some lines but leaves failures. Needing to cross a space somewhere does not always identify which space. Extra starts solved the two practice search traps under supplied English and length assumptions.

**Limitations.** Practice success is useful for checking the software. It does not show that the manuscript uses that cipher, speaks English or Latin, or has been translated. Exact calculations can still answer a question built on the wrong assumptions.

**Next step.** Test those assumptions separately, preserve failures, and obtain independent evidence for the physical signs and their meaning before claiming a decipherment.

## References and auditable evidence

Greshko, Michael A.(2025). *The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext*. [Primary publication](https://doi.org/10.1080/01611194.2025.2566408). Version-specific table/decoder qualification is our E201control, not historical adoption.

Ravi and Knight(2008), [*Attacking Decipherment Problems Optimally with Low-Order N-gram Models*](https://aclanthology.org/D08-1085/); Berg-Kirkpatrick and Klein(2011), [*Simple Effective Decipherment via Combinatorial Optimization*](https://aclanthology.org/D11-1029/); Nuhn, Schamper and Ney(2013), [*Beam Search for Solving Substitution Ciphers*](https://aclanthology.org/P13-1154/). Reviewed primary-method excerpts and access limits are in [LR015](../../../literature/notes/LR015_JOINT_DECIPHERMENT_REVIEW.md); no replication of their experiments is claimed.

Every numerical headline in the frozen scope has an exact binding in [claim_table.md](claim_table.md), including its JSONpath/operation/sourcehash in claims.json. Study protocols, report manifests and verification outputs are linked through the [synthesis report](../../../reports/E261_COMPONENT_METHODS_SYNTHESIS_REPORT.md). No active-study outcome appears here.
