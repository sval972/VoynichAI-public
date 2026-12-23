# LR028: stochastic edit estimation and the current model boundary

Bounded primary-method review complete. No estimator, native feature or model parameter is changed. [Frozen scope](../literature/notes/LR028_stochastic_edit_estimator_scope.md); retention audit.

## Primary source and method summary

Eric Sven Ristad and Peter N. Yianilos, *Learning String Edit Distance*, technical-report preprint [cmp-lg/9610005v3](https://arxiv.org/abs/cmp-lg/9610005v3), revised1997. [Institutional record](https://www.cs.princeton.edu/research/techreps/232). Source methods below are 102words; no performance claims are transferred.

Ristad and Yianilos define a memoryless joint probability over string pairs, summing terminated substitution, deletion and insertion sequences. A positive termination probability normalizes the pair law. Their Viterbi distance selects one most likely sequence; stochastic distance aggregates all sequences. Forward and backward recurrences compute pair probabilities and expected edit-operation counts. Expectation-maximization updates parameters from these expectations; it can have multiple local optima. The reviewed discussion distinguishes an alternative single-path estimator. Appendix B instead conditions on both string lengths, using different boundary probabilities and expectation accounting. These are different statistical constructions; published algorithms and guarantees require their specified model, objective and boundary rules.

## Project assessment — inferences and current implementation

E336 conditions on an already observed previous surface word; it does not generate that input word or assign a probability to its identity. The interior/end action rows differ. COPY is explicit; STOP can ignore the unconsumed input tail. The fitting procedure forces complete input and target consumption under minimum Levenshtein cost, chooses a deterministic optimal alignment, counts its actions and adds fixed pseudocounts. It is a heuristic estimator. The subsequent density calculation independently sums every complete permitted labelled path, including COPY/substitution collisions and early stopping.

Correct scoring and appropriate fitting are separate questions. The E338 bounded sensitivity result does not turn this fitting heuristic into hidden-path maximum likelihood or physical writing evidence. A likelihood-based replacement would need expected action/emission counts for exactly our permitted paths, normalized conditional action rows and the complete stopped-word likelihood. A regularized objective must include its own prior terms; an unregularized likelihood monotonicity statement cannot silently justify pseudocount updates. Any mixture estimator also needs to account for its once-per-word component and the independently fitted ENDING baseline. This is a prospective design implication, not a proved implementation or a new experiment.

Do not change scoring into best-path probability or import a supplied target length to improve an apparent score. Keep empty input/output, deletion tails, early STOP, all current priors and source versions explicit. A future estimator comparison must be separately registered, qualified on exhaustive artificial paths, bounded in iterations/resources and evaluated on reserved mechanism/natural contrasts. Preserve its initial heuristic and failures; avoid a parameter/restart grid. Such an estimator still would not provide phonetic labels, semantic anchors or a decipherment.

No generic edit-channel or forward/backward novelty is claimed. LR024's finite-state and LR026's refusal-method reviews remain closed; this specific estimation review does not reopen their searches. The current E336/E337/E338/E339 probabilities, protocols and outcomes remain unchanged. Complete the pending fresh refusal audit, audited internal paper and narrow native predictive question before revising that study according to any future estimator result.

## Version, access and preservation

The delivered version has31PDFpages; the institutional catalogue lists32. Both records remain. The1998journal DOI route returned an error; its final text was not reviewed. The acquired version is the pinned primary preprint, not silently substituted journal text. Later HTTP Last-Modified metadata does not change its version date.

Original PDF281,997bytes/SHA256`4e495afc82ddbd0ec9b60fd3d64dc7992c87607ed2b3116312f7728a9d829f31` and all exact web returns, headers, page-text derivatives and extraction diagnostics are retained under raw LR028. Read title metadata, methods PDFpages3–9 and AppendixBpages27–31; no claim to full empirical-results or figure review. A second extraction reproduces every stored page with the same pypdf library; this verifies retention, not independent extraction software or algorithm replication. 37,095prior bindings intact. Download/retention guards closed without physical disk events.

Budget closed at1searchquery/4webretrievals/0finds/1ordinary public PDFrequest. No access-control bypass, source redistribution, package installation, protected/native text or image, GPU, Azure, publication, contact or reset. Source-derived method summary stays below the180word registered budget; further sections describe project code, inferences and provenance.

## Plain-language explanation

**Question.** Are we learning the edit model in the same way that established probability methods learn it?

**Approach.** Read the original methods and compare their assumptions with our already tested implementation.

**Findings.** Our calculation counts all possible ways to make a word, but its training counts come from one simple alignment. That training rule is a practical simplification and remains labelled as such.

**Limitations.** A better fitting method would need its own mathematical and reserved-data tests. Neither fitting method tells us what Voynich words mean.

**Next step.** Finish the current registered research; consider a separately controlled estimator study if the evidence warrants it.
