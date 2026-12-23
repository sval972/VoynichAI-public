# LR002: Prior art for CTC blank behavior, reading quality and refusal

## Question and review scope

How much of E163–E164 is established CTC theory, and what evidence would support a trustworthy manuscript reader? This targeted review preserves six primary-source responses for five papers. It is not a systematic review or an assertion that the newest work has been exhausted. Queries concerned CTC blank/peaky behavior, handwritten recognition without ground truth and confidence/selective classification. General-purpose language-model hallucination material was excluded from this reading because its mechanism and evaluation do not directly certify image-to-character reading.

Source inventory records retrieval dates, exact URLs, hashes and response headers. Anchors bind extracted text to those bytes. The complete ten-page CTC paper was read; pages 3, 4 and 6 were rendered and visually inspected. The other four papers received abstract/metadata screening only. No new manuscript source, closed text, image annotation, training feature or empirical outcome was introduced by this review.

## Full-paper finding: direct mathematical overlap

Zeyer, Schlüter and Ney derive the single-target topology B* a+ B*: T(T+1)/2 admissible paths, with label occupancy t(T−t+1). Their Lemma 3.11 states blank dominance for T>=5. Their bias-model analysis links alignment counts to learning from uniform initialization. Theorem 4.12 treats a particular local two-feature model, uniform initialization and T>=16; its proof defines the reported failure through framewise argmax decoding. Later sections examine time/target length and prior-corrected objectives, including unstable prior estimation. [Primary full paper, version 2](https://arxiv.org/pdf/2105.14849v2).

**Our inference:** E164's contiguous singleton enumeration shares this established topology and must cite Lemma 3.11. No new CTC combinatorics is claimed. The theorem's greedy failure is not a theorem that every summed-sequence decoder fails. Prior correction is also a different objective from our coefficient-4 empty-target training. None of those results authorizes changing E172 after registration.

**Scope qualification:** target [a] at T=1 permits only the a path, so blanket statements that blank always dominates need topology/length conditions. This is a logical counterexample about a defined mathematical object, not an empirical experiment. We use the paper's explicit lemma conditions rather than extending its broad introductory wording.

## Abstract-level screening

| Source | What its abstract addresses | Our implication and boundary |
|---|---|---|
| Ströbel et al., 2022 | HTR evaluation/model selection without new ground truth; lexicons, language models and masked language models. | Language plausibility may be a diagnostic for a known language. For Voynich, choosing a language to score output could reward the assumption being tested. This is our methodological inference, not their Voynich conclusion. |
| Wick, Zöllner and Grüning, version 3, 2022 | CTC-prefix rescoring of sequence-to-sequence line recognition and skipped/repeated words. | Established hybrid decoding belongs in architecture alternatives. Its reported IAM results cannot rank our exposed Hebrew practice task: data, training, decoder and evaluation differ. |
| Luo et al., 2022 | Local calibration and differences between average and neighborhood reliability. | Average correctness is insufficient evidence for a particular unfamiliar glyph or source. We have not established a calibrated confidence score or validated this method for CTC. |
| Cattelan and Silva, 2024 | Post-hoc confidence ranking for selective image classification, including distribution shift. | Refusing uncertain answers deserves a separate evaluation. Applying classifier logit transformations directly to CTC would change path probabilities and requires a new protocol. |

The rows above paraphrase primary abstracts only: [Ströbel et al.](https://aclanthology.org/2022.lrec-1.467/), [Wick et al.](https://arxiv.org/abs/2110.05909v3), [Luo et al.](https://proceedings.mlr.press/v180/luo22a.html), [Cattelan and Silva](https://proceedings.mlr.press/v244/cattelan24a.html). Their complete methods, results, limitations and citations have not yet been reviewed here.

## Decisions for this project

These decisions are research strategy, distinguished from source claims:

1. Preserve E163–E164 as verified controls and explanatory reproduction, with explicit prior-art attribution. Do not title a paper as a new alignment-count discovery.
2. Complete E172 unchanged. Practice accuracy, deliberately wrong labels, generated blank controls and source transfer remain separate endpoints. Strong practice performance cannot close physical glyph or unseen-source gates.
3. Register E173 as a fixed-weight diagnosis of every E169 blank construction. Separate nonblank frame preferences from summed transcript mass; retain all models, decoders and failures. No confidence cutoff is selected from those already exposed cases.
4. Before claiming reliable refusal, specify a prospective evaluation containing natural writing-free paper and independently adjudicated unknown marks. Synthetic noise is useful engineering evidence but is not a calibrated estimate of real manuscript failure.
5. Before a new loss or decoder, state which mechanism it is intended to change, its predicted reading/refusal tradeoff and matched controls. Review the full relevant paper first; changing path scores without renormalization must not be reported as ordinary CTC probabilities.
6. Keep the internal methods paper unpublished. Novelty, independent source performance, glyph truth, rights and author review remain open. Its potential contribution is a well-documented control suite and failure analysis, conditional on broader prior-art review.

A later source-free reproduction could check the published count formulas and compare greedy decoding with exact complete-sequence probabilities under the same stipulated toy model. Such work must be registered before a grid is run and labeled reproduction. This review has not run that experiment.

## Plain-language explanation

We looked for earlier work that explains why a reader can appear cautious at each small piece of an image yet still output a letter. A previous paper already explains part of the counting behind this behavior. That means we should credit it and avoid presenting that mathematics as our discovery.

The practical question remains useful: can our reader read known writing and also leave empty pictures empty? Those are separate checks. A model can improve at practice reading while becoming more willing to invent a mark.

Other papers suggest ways to judge text quality and choose when to refuse an answer. But methods that favor familiar words could be misleading for Voynich because we do not know its language. Methods demonstrated on ordinary image classification also need testing before they can be trusted for character sequences.

We will finish the registered experiment, then diagnose its failures without changing its answers. The next broader step is independently checked writing and real empty-paper controls. This review provides a better research direction; it does not decipher a Voynich word.
