# LR024: finite-state evidence, composition and best-path limits

Bounded primary-method review, 2026-10-04. Four search queries and six source retrievals are exhausted and closed. Four complete ordered tool returns are retained under raw LR024. No solver is installed or replicated; E294 continues unchanged. This is methodological context, not a novelty certificate or manuscript reading.

## Read primary material and access limits

The official [OpenFst quick tour](https://github.com/google-research/openfst/blob/main/docs/quick_tour.md) distinguishes summing alternative probability paths from selecting minimum-cost paths. Real weights sum alternatives and multiply along paths; log weights provide the equivalent negative-log calculation, while tropical weights use a minimum. Its default arc type uses tropical weights. Delayed composition generates states when needed. The operation table includes reversal, composition, projection, shortest distance and shortest path. We read the returned text through its weight section; no library run or figure inspection is claimed. The separate shortest-path documentation open returned an internal error, retained as an access limit.

Mohri, Pereira and Riley's [*Weighted finite-state transducers in speech recognition*](https://cs.nyu.edu/~mohri/pub/csl01.pdf) has a [Google Research publication record](https://research.google/pubs/weighted-finite-state-transducers-in-speech-recognition-3/) identifying the 2002 journal article. The returned author-paper composition excerpt pairs states and matches one component's output labels to another's input labels; matching weights are combined under the chosen weight algebra. It describes on-demand composition and special treatment of empty labels. We read that excerpt and publication/abstract metadata, not the entire26-page submitted-paper copy, proof sections or visual figures. The hosting crawl dates are not publication dates. No published speed or speech accuracy is transferred into our benchmark.

Mohri's primary [shortest-distance methods page](https://cs.nyu.edu/~mohri/distance.html), returned in search, distinguishes the best distinct strings of a weighted automaton from its best paths and points to separate algorithms. We read that returned description only; the linked algorithm papers remain unread in this review.

## Project implications — our inferences

Summation over hidden paths, product-state composition, delayed construction and alternative weight algebras are established ideas. Generic use of these ideas is not a novel contribution. These sources motivate careful implementation choices; they do not verify the proposed reverse spelling-availability channel or identify Voynich's writing system.

The proposed model's denominator depends on all spelling rules available in the complete remaining canonical suffix, including rules that would emit a nonmatching observed unit. Simply assigning one fixed weight to each observed matching rule would change that model. Its observation-derived length and reverse pattern/head states must therefore be qualified against exhaustive original-and-labelled-path enumeration. This is our model-specific inference, not a result claimed from the cited speech-recognition paper.

Changing sums into maxima would change the research question. A single word can receive probability from several writing paths. The best path need not identify the best word; earlier E247/E266 project controls already demonstrate path/text disagreements. The proposed open-evidence implementation deliberately returns no word mode. Dictionary probabilities and outside-dictionary mass may later be assessed separately, after exact evidence is qualified.

Reversing a graph or an accepted string is also distinct from replacing the supplied forward language prior with a newly normalized reverse language model. The prospective proof note preserves the original forward transition product and EOS boundaries. A library operation list does not establish that this local construction has those properties. Verify empty, one-character and two-character boundaries, overlapping rule outputs and literal/rule/background collisions explicitly.

No external complexity bound or library throughput is used to predict the current implementation's resource use. Exact rational calculations on tiny controls and future floating calculations with a realistic alphabet are separate stages. State caps must remain incomplete results, not zero support. Unknown literals, source language, physical units and meanings remain unresolved; efficient arithmetic does not supply them.

## Preservation, exposure and next step

The registered scope predates every query. Tool returns, requests, source URLs, accessible text ranges and checksums are retained; source versions are not replaced. No new corpus statistics, fitting, native scans, CAL/FINAL text, public Voynich examples, GPU/Azure resources, downloads, resets, publication or researcher contact enter this review. Search leads whose papers were not read remain unexamined. Existing LR015/LR021/LR023 budgets remain closed.

Finish E294 and its frozen audit, then select and register the next intervention. If open-source qualification is selected, the proposed E295 test compares exact evidence and moments against explicit short-original/path enumeration before any historical resource pilot. No new model is adopted by this documentary review. Readiness is methodological context only; full algorithm-paper review, novelty and external replication remain incomplete.

## Plain-language explanation

**Question.** Are there established ways to combine many possible readings without choosing one too early?

**Approach.** I checked primary papers and official documentation about calculations over possible paths through a writing model.

**Findings.** These methods distinguish adding the probabilities of all possibilities from choosing the strongest individual path. That distinction matters because a word can be produced in several ways.

**Limitations.** We have not reproduced those published systems or verified the entire papers. They do not identify Voynich letters or meanings, and our proposed model still needs its own tests.

**Next step.** Finish the current comparison, then check the proposed open-vocabulary calculation on small examples where every possibility can be listed and verified.
