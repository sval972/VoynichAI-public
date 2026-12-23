# LR092 — Pinned source reveals distinct benchmark paths

## What was acquired and read

The paper-linked repository was pinned at commit `5d50101b57957bc7feaa002cec01d1ce5b2b11d9` through a public HEAD-reference request. Four explicitly listed text files—README and three Python modules—were saved as inert bytes, totaling 146,506 bytes. All requests returned HTTP 200; receipts, immutable URLs and SHA-256 checks agree. No repository was cloned, imported or run. The [pinned root listing](https://github.com/labyrinthinesecurity/currier-signatures/tree/5d50101b57957bc7feaa002cec01d1ce5b2b11d9) and live listing are preserved separately. This snapshot is not proven to be the exact code edition used for the preprint's tables.

All three modules were parsed with the standard-library AST parser. Selected metric, parsing, cache and acceptance functions were read with line/hash witnesses; this is not an exhaustive review of every generator path. The two metadata-page and four-file budgets are closed. No manuscript file, published result dump, figure or dependency was retrieved. A reuse-license grant is not established in the reviewed material.

## Confirmed source behavior

|Question|Static source observation|Implication for our project|
|---|---|---|
|Which units are accepted?|The greedy tokenizer consumes declared matches, then falls back to one raw codepoint when no match exists.|A supplied inventory is not a strict admission boundary; unknown tokens need explicit accounting before adoption.|
|What information is exported?|The reviewed metric wrapper returns total boundary MI, shuffled MI and retention, without class/conditional decomposition fields.|E709 clarifies a mathematical interpretation; these files do not establish a reproduction of the paper's decomposition result.|
|What shapes pass?|The joint shape check accepts both Zipfian and Intermediate for either non-plateau reference; a grille display separately gives qualitative shape labels.|A display label and a joint pass criterion must not be treated as the same decision rule.|
|Are the verifier paths equivalent?|The main profile uses an MI lower bound; the separate verifier also imposes an upper bound. Their bilateral checks use different aggregation inputs.|A pass under one path cannot automatically be reported as a pass under the other.|
|Is calibration source-bound?|The reviewed cache loader accepts a dictionary based on field presence, without comparing input/tokenizer hashes.|Our immutable source bindings must remain in place; do not adopt an unbound cache as reproducible evidence.|
|Is the snapshot self-contained?|The grille imports `signatures_v26`; the pinned root lists `signatures_v27` but not the older module.|Full CLI reproduction is NOT READY from the acquired snapshot. Availability elsewhere remains unverified.|

The [analysis module](https://github.com/labyrinthinesecurity/currier-signatures/blob/5d50101b57957bc7feaa002cec01d1ce5b2b11d9/signatures_v27.py), [separate verifier](https://github.com/labyrinthinesecurity/currier-signatures/blob/5d50101b57957bc7feaa002cec01d1ce5b2b11d9/verifier.py) and [grille module](https://github.com/labyrinthinesecurity/currier-signatures/blob/5d50101b57957bc7feaa002cec01d1ce5b2b11d9/grille.py) directly support these observations. The locally retained witness ledger identifies each function and exact line span.

The parser additionally removes several uncertainty/punctuation characters and drops one-character strings. This may be an intended view, but it cannot silently replace our lossless notation and uncertainty policies. The source's exact format assumptions and their effect on reported manuscript counts have not been reproduced. [Parsing and tokenizer source](https://github.com/labyrinthinesecurity/currier-signatures/blob/5d50101b57957bc7feaa002cec01d1ce5b2b11d9/signatures_v27.py).

## Interpretation and next decision

These are verified observations about a pinned source snapshot, not a demonstration that the paper's numerical findings are false. Some differences may be deliberate updates or distinct operational purposes. The unresolved code-to-paper edition link and missing dependency limit attribution. The README's example verdict is an author-provided transcript, not our experiment or a new decipherment result.

A useful next step is a separately registered, source-free qualification of a few isolated functions. Use synthetic references and artificial tagged text, block file/network access, avoid module imports and expose differences between decision paths. A test can establish actual behavior on known inputs while preserving the original source. It must not install missing dependencies, run the CLI, recalibrate on native text or silently repair upstream code.

Public README examples, reference constants and folio labels are recorded as PUBLIC_DOCUMENTARY_DISCOVERY_QUARANTINED. They do not enter our corpus, native feature calibration or protected evaluation. No local validation/test text is opened. Storage guards are clean. No GPU, Azure, publication, researcher contact or reset.

## Plain-language explanation

**Question.** Can we directly use this published benchmark as a reliable test of our own ideas?

**Approach.** I saved a fixed version of its source code and inspected how its measurements and pass/fail rules are defined, without running it.

**Findings.** Different paths can apply different rules. Unknown characters can enter through a fallback, and one required module is not supplied in the pinned listing.

**Limitations.** This does not prove the paper's results wrong or identify Voynich's language. We have not reproduced its pipeline.

**Next step.** Test the selected functions on small artificial inputs and decide exactly which, if any, behavior is suitable for our research.
