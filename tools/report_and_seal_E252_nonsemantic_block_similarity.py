from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E252/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E252_nonsemantic_block_similarity.py') and v['fixtures']==15 and v['independent_labelled_permutations']==40320 and s['joint_prediction_pass'];g=[check_guard(t) for t in ('E252_nonsemantic_block_similarity_v1','E252_independent_nonsemantic_block_similarity_v1')]
p=Path('reports/E252_NONSEMANTIC_BLOCK_SIMILARITY_REPORT.md');assert not p.exists();p.write_text(f'''# E252 — A nonsemantic template control produces adjacency and an abrupt boundary

2026-10-04. All three registered predictions pass. Eight constructed documents without assigned meanings yield ordered mean similarity6/7, shuffled-order mean3/7, and exact inclusive upper-tail probability **1/35≈0.02857**. Every tested rank2/full weighting has cosine1within each template and0across the sole template boundary. This is a measurement counterexample, not a Voynich result or a replication of LR016's paper.

## Fixed construction and measurement

Documents0..3 repeat opaque terms[a,a,a,a,b,b,c]; documents4..7repeat[d,d,d,e,e,f]. This rule supplies a deliberate abrupt template switch, without asserting a historically plausible generator. Terms have no assigned semantic referents. Token order reversed within each document and vocabulary columns reversed are separate preserved controls.

TF uses raw counts, TFIDF uses count*ln(8/documentfrequency), and LE uses ln(1+count) times the normalized entropy weight. SVD ranks1,2,6, relative zero-norm cutoff1e-12 and comparison tolerance1e-10 were fixed before outputs. No stopword selection, rank tuning, native input or external corpus entered.

All terms occur in four documents, so TFIDF is a common positive rescaling. Each term's probability is equally distributed across its four documents, giving LE entropy weight1/3. Within a template the vectors coincide; between templates their nonzero coordinates are disjoint. Rank2 preserves the full nonzero span, so the pairwise cosines are mathematically1and0. Full rank6agrees. Vocabulary renaming and within-document token reversal leave these measurements unchanged.

Rank1retains the stronger first template and discards the second. Its zero-vector cosines are explicitly unavailable:432unavailable pair fields across the three weightings/three versions were audited. They are not imputed as low similarities or used in the permutation test. Rank dependence and unavailable comparisons must remain visible in any later analysis.

## Exact whole-document null

There are70equally weighted template orders with fourA/fourB, each corresponding to576labelled document permutations. All40320labelled orders were independently enumerated. The fixed statistic is equal adjacent template pairs divided by7; ordered documents give6/7and the null mean3/7. Only the two fully contiguous group orders reach6/7, giving2/70=1/35.

This tail probability tests this exact shuffled-order null. It is not a confidence that a text has meanings, a frequency of false discoveries across arbitrary nonsemantic processes, or an estimate for Voynich. We deliberately supplied local repetition and an abrupt section switch. These suffice to create both features simultaneously. The documents are not eight independent semantic texts.

## Audit and research decision

All15source-free tests pass. The auditor reconstructs literal weighting formulas, independently enumerates40320labelled orders, checks384direct full cosine values and all nine Gram eigendecompositions/projections/spectra without importing the production module for expected values. Every packet, count, reversal/renaming matrix and null record matches. Guarded primary{g[0]['seconds']:.2f}s/audit{g[1]['seconds']:.2f}s, all prior seals exact, no physical storage events.

E224already concerned population drift under fixed rules. E252adds a measurement-specific control for adjacency and abrupt similarity boundaries together. It does not implement the authors' rank75, preprocessing, windows, generator or native statistics, and does not refute their measurements. It limits the implication that these features alone distinguish meaning from an unrestricted structured process.

Keep similarity as an exploratory locator. Before native confirmation, require independently specified controls and a prediction that semantic and nonsemantic alternatives disagree on. A decipherment still requires external grounding, historical writing-unit/encoding evidence and consistent readings of unused passages. No language, sounds, key, native confidence or translation follows here.

## Plain-language explanation

**Question.** Could a similarity test find apparent coherence and a section boundary in deliberately meaningless material?

**Approach.** We repeated one arbitrary symbol template four times, then another four times. We checked similarity and every possible ordering of those blocks; a separate calculation checked the result.

**Findings.** The blocks looked locally coherent, and the switch looked sharp. A shuffled-order test called the pattern unusual, even though our symbols had no assigned meanings.

**Limitations.** This does not say Voynich is meaningless. It shows this particular kind of evidence is insufficient by itself. Our control is small and deliberately constructed.

**Next step.** Seek a test with predictions that competing explanations cannot both satisfy, and continue checking manuscript writing rules against the preserved evidence.

[Protocol](../experiments/E252_nonsemantic_block_similarity_protocol_v1.md), [null](../results/E252/v1/permutation_null.json), [spaces](../results/E252/v1/spaces.json), [audit](../results/E252/v1/validation.json), [LR016review](LR016_LATENT_SEMANTIC_ANALYSIS_REVIEW.md).
''',encoding='utf-8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,no_native_or_paper_replication_or_no_meaning_claim=True));n=seal('E252',p.as_posix(),'E252 source-free nonsemantic adjacency/abrupt-boundary controlPASS:ordered6/7vsnull3/7,exacttail1/35;all3rank2/fullweightings agree,rank1zerosrefused.15fixtures/40320independentorders/9Gramspaces exact. Measurement counterexample,notnative or paperreplication.', ['src/statistics/block_similarity_controls.py','tests/test_block_similarity_controls.py'],'nonsemantic measurement counterexample with exact whole-document null; no native or semantic inference');print(dict(status='sealed',paths=n))
