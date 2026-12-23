from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for path in ['data/metadata/E569_preregistration.json','data/metadata/E569_solver_input_freeze.json','data/metadata/E569_output_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings);check_guard('E569_SOURCE_FREE_INVERSE_CODEWORD_CONTROLS');check_guard('E569_INDEPENDENT_CODEWORD_AND_INVERSE_AUDIT');a=load('results/E569/v1/independent_codeword_and_inverse_audit.json');assert a['status']=='pass_complete_sourcefree_codeword_qualification' and a['P5'];report='reports/E569_INVERSE_CODEWORD_AND_DECODABILITY_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E569 — Hidden codeword boundaries can be tested without confusing a recovered key with a reading

All registered source-free checks pass. Two different finite procedures agree on every one of 16,383 small binary codebooks: 1,033 are uniquely decodable and 15,350 are not. Each negative has two explicit concatenations of the same string; each positive has a checked closed remainder certificate. The largest observed product search used 28 states, below the proven 98-state bound; the longest found collision witness has eight atoms. These are exhaustive counts in a small artificial universe, **not probabilities or evidence about the manuscript**.

The three constructed cases each recover exactly one encoding key under both integer-label presentations, and the independently enumerated 120-assignment oracle agrees. There are only two distinct actual codebooks; two cases share one codebook with different word sets. Six presentations are not six independent trials. One case omits isolated plaintext units, so its result is not solely a lookup of one-unit words. All are deliberately tiny deterministic controls, not unknown-script recovery.

The important ambiguity remains even with one recovered key. In the first case, `a → 0`, `b → 01`, `c → 1`. Therefore `01` has both readings `b` and `ac`, and both are in the supplied vocabulary. In the other codebook, `a → 0`, `b → 01`, `c → 11`, every finite codeword concatenation has one segmentation despite prefix overlap. Key recovery, segmentation uniqueness and intended linguistic reading are different questions. No language score chose a winner.

## What changed in the method

The existing exact forward-expansion engine is reused with its mathematical roles reversed: plaintext-unit sequences are queries, observed atom strings are the output dictionary. Codeword boundaries are hidden, but the artificial atom stream and plaintext-unit inventory are supplied. The adapter explicitly requires a complete plaintext word-type list and checks exact generated word-type image equality, retaining rejected membership-only keys separately. It does not infer word order, frequencies, allocation of readings to repeated occurrences, or an open vocabulary. The actual key and aligned source were not given to the inference function.

Under the supplied raw-atom view, all three true encoders fall outside the earlier nonempty atom-to-plaintext-string decoder: some two-atom observations must yield one plaintext unit. The unchanged crib solver returns complete zero on the true aligned pairs, independently certified by the minimum output-length contradiction. This does not reopen E505, reject a language, or prove that the real manuscript uses this encoder. With correct codeword grouping supplied, a different fixed-unit decoder could work; the grouping itself is the uncertainty being modeled.

The existing E534–537 results with supplied correct BASE_MARK units remain unchanged. E540's language-prior failure also remains. The new control permits a precise next question without waiting for definitive physical segmentation, but it does not supply a native atomization, cipher family, pronunciation or translation.

## Checks and limits

Thirty-seven fixtures pass. Solver inputs, including separate audit-only constructed truth, were frozen before inference; complete outputs before audit. The audit checks all classification witnesses/closures, six full key sets, relabel invariance, 38 exact word-parse sets, actual-key inclusion and old-family length contradictions. It imports no production remainder, adapter, forward solver or parse enumerator. It replays the separately written paired-prefix oracle; that shared oracle replay is disclosed. Brute-force keys and source-unit sequences are independent. The proof note explains both finite state constructions and their limits.

The [textbook authors' exercise](https://algs4.cs.princeton.edu/55compression/index.php) and a [published criterion-proof paper](https://www.sciencedirect.com/science/article/pii/S001999586380011X) appeared in saved primary search representations. Full page opens failed, as did a lecture-PDF attempt. We do not claim to have reviewed their original full proofs or to have invented the standard distinction. Our explicit algorithm argument and finite certificates are preserved separately. No secondary search result was adopted as a manuscript claim.

Producer and audit guards closed cleanly in roughly five and three seconds. No manuscript image/text, natural reference corpus, protected data, GPU, Azure, model training, contact, publication or reset. All old optical results, failures and closed view budgets remain unchanged.

## Plain-language explanation

**Question.** Can we learn how several small marks might combine to represent one writing unit, while keeping uncertain readings visible?

**Approach.** We used tiny artificial codes with known answers, kept every valid rule and checked them by a different exhaustive method.

**Findings.** The method recovered the constructed rules. But knowing a rule can still leave two readings: if `a` is `0`, `b` is `01`, and `c` is `1`, the marks `01` could mean `b` or `ac`.

**Limitations.** These are small artificial examples with supplied word lists and atom identities. They do not identify Voynich characters or words.

**Next step.** Replace the complete-word-list assumption with a model that allows unused dictionary words. Test that change on small controls before moving to known training text with hidden boundaries.
''',encoding='utf8');dump(Path('results/E569/retention_validation.json'),dict(status='pass_sourcefree_inverse_codeword_and_decodability_qualification',P1=True,P2=True,P3=True,P4=True,P5=True,codebooks=16383,inverse_presentations=6,actual_codebooks=2,constructed_cases=3,closed_wordtype_scope_only=True,no_native_or_natural_corpus_adoption=True));extras=['src/statistics/codeword_decodability.py','src/statistics/inverse_closed_wordtype_adapter.py','tests/test_codeword_decodability.py','tests/test_inverse_closed_wordtype_adapter.py','research/notes/E569_FINITE_DECODABILITY_PROOF_NOTE.md'];print(dict(sealed=seal('E569',report,'E569 source-free controls pass:16,383codebook classifications/certificates agree; three constructed cases recover one key under two ID presentations, but the ambiguous code still has two lexical parses. Closed word-type assumption explicit; no native reading.',extras,'Source-free inverse word-type-image and finite decodability controls, not native-unit recovery or language evidence',bindings)))
