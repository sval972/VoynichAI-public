from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for path in ['data/metadata/E570_preregistration.json','data/metadata/E570_solver_input_freeze.json','data/metadata/E570_output_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings);check_guard('E570_UNUSED_WORD_INVERSE_MATRIX');check_guard('E570_INDEPENDENT_UNUSED_WORD_AUDIT');a=load('results/E570/v1/independent_unused_word_audit.json');assert a['status']=='pass_complete_finite_unused_word_inverse_model' and all(a[x] for x in ['P1','P2','P3','P4','P5']);report='reports/E570_UNUSED_WORD_INVERSE_MODEL_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E570 — Unused words remain allowed; apparent certainty decreases

The finite unused-word inverse model passes all 1,536 source-free cases against independent enumeration of all 120 possible full keys. The audit checks 50,768 key profiles and every one of 6,144 single-word dictionary-addition edges. Adding a lexical candidate never removes a previously feasible key while the observed data, unit inventory and codeword domain remain fixed. This is a correctness property of the defined model, not a statistical result about Voynich.

The fixed counterexample exposes the assumption clearly. E569's complete-word-type model has one key for `[a,b,c,ac]`. If we add unused `aaa` but falsely keep the assumption that every dictionary word occurs, it returns complete zero: three nonempty codewords cannot fit any of the observed strings of length at most two. The unused-word model retains the same nine keys before and after addition, including the constructed actual key. E569's closed adapter is correct for its declared assumption; this is not a bug or regrade.

For the actual key, `01` still has readings `b` and `ac`. Two observed occurrences independently have those choices under this model, yielding four conditional reading vectors. No grammar, frequency or requirement that every dictionary type occur narrows them. This count belongs to one complete key; counts across different keys cannot simply be added as distinct messages.

| Matrix outcome | Cases |
|---|---:|
| Complete zero | 468 |
| Complete unique full key | 0 |
| Complete multiple full keys | 1,068 |
| Censored | 0 |

These totals describe only the registered artificial matrix. They are not likelihoods of languages or encodings. With empty observations, all 120 prior full keys remain, including an empty reading vector under each; that is no textual evidence. Some full keys vary in unused unit entries. Those variations are not independent readings, and extensions can also introduce additional word readings. We have not discarded them as equivalent.

## Method and limits

The model supplies three plaintext units, two observed atoms and codewords of length one or two. Every observed word must be the encoding of at least one candidate plaintext word. Dictionary words may be unused. A full-key search uses the unchanged qualified necessary partial-expansion predicate, with exact image/domain checks at completed keys. Relaxed positives are not solutions. All keys and occurrence domains are retained; conservative caps never certify complete zero or uniqueness. Original occurrences and their type mapping remain visible.

Twenty-seven fixtures pass, including repeated-unit/injectivity failures, opaque-ID relabeling, unused vocabulary, empty evidence and node/key/gate censoring. The matrix includes every subset of eight exact plaintext word types crossed with six observed-word templates. Inputs were bound before solving and outcomes before audit. The independent verifier imports neither production search nor partial predicate; it enumerates full code assignments and literal lexical images, checks every domain/product, every addition edge and the fixed growth counterexample. Maximum search nodes are 157, matching the finite partial-assignment bound. Producer and audit guards closed cleanly in about seven and three seconds. No native or natural corpus, image, GPU, Azure, language prior, contact, publication or reset.

The finite full inventory and codeword domain are supplied assumptions. Missing true vocabulary can still rule out a key within this model; a zero is not a language rejection. Adding words that change the inventory/domain is outside the fixed-parameter monotonicity statement. The present complete-key enumeration is not scalable to a large alphabet. A compact representation must preserve every compatible completion and reading uncertainty, rather than selecting a convenient representative.

## Plain-language explanation

**Question.** Can a decoding method use a dictionary without demanding that every dictionary word appear in the book?

**Approach.** We tested a small model that allows unused words and checked every answer by a separate exhaustive method.

**Findings.** It behaves correctly when extra words are added. The realistic assumption also exposes more uncertainty: a toy answer that looked unique becomes nine possible rules.

**Limitations.** These are artificial examples with supplied alphabets, not Voynich readings. Some rules differ in entries the observations do not determine, and knowing a rule can still leave two readings of a word.

**Next step.** Represent groups of compatible rules compactly, verify that none are lost or invented, then test hidden writing-unit boundaries on known training material. No manuscript language or meaning has been established.
''',encoding='utf8');dump(Path('results/E570/retention_validation.json'),dict(status='pass_sourcefree_unused_word_inverse_model',P1=True,P2=True,P3=True,P4=True,P5=True,cases=1536,dictionary_cover_edges=6144,key_profiles_checked=50768,counterexample_open_keys=9,full_key_enumeration_not_scalable=True,no_native_or_natural_corpus_adoption=True));extras=['src/statistics/unused_word_inverse_codes.py','tests/test_unused_word_inverse_codes.py'];print(dict(sealed=seal('E570',report,'E570 unused-word model agrees with all1,536finite oracle cases/50,768profiles and6,144dictionary edges. Closed toy uniqueness becomes9feasible full keys; unused aaa preserves them, closed misuse gives zero. No native reading; compact family qualification next.',extras,'Finite source-free unused-word inverse-code model and vocabulary monotonicity, not native language or meaning',bindings)))
