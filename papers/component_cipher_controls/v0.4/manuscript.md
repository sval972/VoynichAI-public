_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Exact whole-word inference and identifiability limits in unknown-script controls

Internal methods draft v0.4,2026-10-05. Unsubmitted and unpublished. Retrospective synthesis of independently audited development controls; not new scientific predictions. All 193 earlier bindings and [v0.3](../v0.3/manuscript.md) preserved. [Exact claim ledger](claim_table.md). No Voynich translation, language, key, sound values or cipher family is established. Novelty, human authorship/responsibility, source redistribution permissions and external replication remain unresolved.

## Abstract

Reading an unknown script requires more than fitting a probability model. We distinguish exact calculation, computational completion, source/key identification and semantic interpretation. For a proper stopped source and a normalized writing channel, complete word probabilities sum all labelled writing paths. Admissible bounds combining full output action templates and constrained source maxima preserve exact word modes on 692 controls and finish all four fixed historical queries at the unchanged search budget; earlier bounds finish one and two. An explicit reversible output view preserves exact source word calculations for 2768 nonidentity map controls. Blind two-letter experiments recover 12 of 12 observable source/key classes at 64 training outputs, while coherent source/key aliases remain indistinguishable. Frozen artificial heldout evaluation retains exact nonempty word label ambiguity and bounds any training-derived joint likelihood gain over its uniform four class prior by 2 bits. These results qualify methods and expose limits; they do not decipher Voynich.

## 1. Model, supplied information and exposure

The source is an order two Unicode word model with additive alpha 1/10, BOS context and proper EOS. Each source word w has probability pi(w), including its EOS stop. A writing action emits a literal, consumes 1..B letters while emitting a supplied background unit, or consumes a supplied spelling rule. Its denominator is 1+M*min(B,remaining)*epsilon plus ALL available spelling rule weights, including rules whose output does not match the observation. Literal/background/rule collisions remain distinct labelled paths. For output y, original lengths are bounded by B*len(y), because every action emits a nonempty unit; no true word length is supplied. Evidence Z(y)=sum_w pi(w)q(y|w), and q sums every complete writing path.

Historical controls supply language, literals, units and rule inventory; they reuse one globally exposed development edition. Repeated pages and adaptive method selection are not fresh independent confirmation. Native TRAIN/validation/final text exposure and documentary exclusions remain protected. No native or protected aggregate enters these studies. Earlier failures, support omissions/infinite full data loss and recovery negatives remain in the preserved ledger and previous paper. Model conditional probabilities are not calibrated translation confidence.

## 2. Exact word mode and computational bounds

The most probable word maximizes pi(w)*SUM_paths q(path,w,y). A maximum over individual labelled paths can select a different word. Search expands original source prefixes, uses exact rational word masses and cuts only bounds strictly below the incumbent, preserving plaintext lexical ties. Proper EOS continuation maxima provide an initial source bound; first matching action probabilities tighten it. Independent certificates reconstruct every source prefix tree branch, terminal word score, frontier, cut and tie. Incomplete work retains a lower/upper interval; it is not zero probability or a verified answer.

For the complete-output bound, enumerate every labelled writing action template emitting y. Literals/rules impose fixed source characters; backgroundactions impose wildcards. For a candidateprefix, take the exactsource continuation maximum under these constraints. Divide eachtemplate's numerator by a denominator LOWER bound including everyrule guaranteed by fixed slots, then sum its terms. Every actual word/path term is bounded by its corresponding template. Differenttemplates may maximize at different words, so thissum is ONLY an upperbound on one word's jointmass; it is neither evidence nor an actual word mass. Intersect with the qualifiedfirst action bound. Positive partial sum early exit is safe only after reaching that otherbound. The independent auditor sums ALL templates without the producer shortcut.

E317 checks 692 exact word modes,70048 original terms,8312 paths,1640 templates,415604 prefix inequalities,117774 guaranteed-rule checks and 680 source constraints. Fixedhistorical searchcompletion improves E 3131/4 -> E 3152/4 -> E 3184/4 at the same 500 expansion/time/memory caps; E318 rescues 2 and loses 0. These are fourfixed queries, not arbitrarycorpus or generalruntime guarantees. The original failed studies remain unchanged.

## 3. Nonidentity maps and blind identification

For injective single-codepoint literalmap sigma:A->G, construct a full permutation F of A union G suchthat F(sigma(a))=a, complete unused domains/ranges deterministically, and keep outside characters identity. Transform only observedoutputs and emittedunits/rules. Sourcecounts, original wordspellings, input rule spellings and plaintexttie order remain unchanged. The full permutation prevents collisions when source/output alphabets overlap; both raw and canonical views and inverseprovenance are preserved. E319 qualifies 2768 mappedcases/280192 original terms/33248 labelled paths exactly, including moments. This supports supplied candidate maps; it does not infer them.

E320 uses two artificial count profiles, their coherent a<->b relabellings and two glyph keys, yielding 8 labelled hypotheses/fourobservable classes. All shareB 2/unitsx,y/epsilon 1/5/no spelling rules. EVERYmodel and generator is explicitly conditioned on the same 15 outputs of length 0..3 with its own normalizer. This truncated-output design is not unconditioned corpus density. Twelve worlds use registered seeds and exact integer categorical sampling. The decoder freezes likelihoods/posteriors before answer reveal; reservedoutputs remain closed until E321's protocol. Correctobservable classrecovery is 8/12 at 1 output,8/12 at 8 and 12/12 at 64. Unique labelled keys remain 0:coherent source letter/key aliases have exactly equal outputlikelihoods. Suppliedfamily recovery is not general unknown language identification or semantic letter assignment.

## 4. Frozen heldout word mixtures and predictions


Every nonempty word has a distinct letter swapped counterpart with exactlyequal posterior; 504 checks retain these ties and maximum single word posterior<=1/2. Emptyoutput uniquely implies empty word under thischannel. Wordpair probability can be higher but does not assign source letter meanings. No original word targets exist in this experiment, so no word accuracy is reported.

Correct hierarchical heldout joint prediction sums candidate PRODUCT likelihoods weighted by the frozen train posterior. It differs from the separately labelled product of frozen single output mixtures. At n 1/8/64 it improves over uniform joint prediction in 10/9/12 of 12 worlds. Evaluationgates overall **PASS**; failed gates/caps remain in the sealed result. Because 4 paired alias classes have a uniformclass prior, the train informed joint prediction/uniform joint ratio is<=4 exactly, or at most 2 bits for the ENTIRE heldout dataset. Longer samples do not manufacture unlimitedevidence from reweighting thissame finite family. Binary 64 bits, ifdisplayed, are descriptive; exact ratio comparisons decidegates.

## 5. Limitations and research direction

Internal independent arithmetic is not external replication or peer review. No novelty claim is made for generic finite state sums, admissible search or source-relabel symmetry. Exactevidence, a verifiedword mode and likelihoodgain establish different facts from language, key and meaning. Actual Voynich glyph segmentation/ligatures/homophones/source/writing rules and semantic validation remain unresolved. E316 also shows a bestsinglemarker word can carry onlyabout 5.2%background/2.8%fixed-rule modelmass, using an exactnumerator and approximate evidence without a certified global rounding bound. No percentage deciphered is inferred.

Next research should expand unknown map controls and writing-family/source uncertainty with heldoutprediction/refusal tests, explicit nulls and externally justified constraints. Nativeapplication requires separateTRAIN only registration with documentary exclusions and preserved witnesses; no soundvalues from plant-name resemblance are adopted. Avoid reopening closed rate/restart/inventory tuninggrids. Publication requires authorship, source permissions, novelty assessment and external peer review; this internal draft remains unsubmitted.

## Plain-language explanation

**Question.** What separates a working decoding calculation from reading the manuscript?

**Approach.** Check all possible small words/writing paths exactly, compare computational improvements at the same budget, hide keys in artificial text and retain keys that cannot be distinguished.

**Findings.** Better bounds finish four historical searches that earlier methods could not. Hidden observable patterns are recovered in 12 tests, but equivalent letter labels and ambiguous words remain. Reserved-text predictions are evaluated without retuning.

**Limitations.** We supply small source/key families and writing rules. Exact calculations and strong fits do not establish Voynich letters, language or meanings; no original word accuracy is measured in the heldout study.

**Next step.** Broaden unknown key/source tests and use defensible independent constraints before a registered native test.
