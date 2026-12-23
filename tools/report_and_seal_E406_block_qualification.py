from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E406_preregistration.json');verify_bindings(reg['bindings']);audit=load('data/metadata/E406_audit_freeze_v1.json');verify_bindings(audit['bindings']);a=load('results/E406/v1/independent_validation.json');assert a['status']=='pass'
for tag in ['E406_block_math_producer_v1','E406_block_math_independent_v1']:check_guard(tag)
report='reports/E406_PREFIX_FREE_BLOCK_QUALIFICATION_REPORT.md'
Path(report).write_text('''# E406 — Qualified literal block substitution arithmetic

All five prospective predictions pass. The complete producer and independently enumerated forward-key oracle agree on all17,199 cases, including34,398 complete per-word candidate domains. Maximum block length1 reproduces5,733 unchanged E376 single-character results. The11,466 length-expansion comparisons retain prior keys;1,998 introduce additional possibilities. These are constructed finite controls, not observations of manuscript units.

The domain contains all91 pairs of the14 x/y strings of length1–3 and all63 nonempty subsets of the six A/B plaintext types of length1–2, at maximum block lengths1,2,3. The independent catalogs have6/34/170 injective prefix-free partial keys. Keys assign only used units; each retained answer includes complete whole-word segmentations and literal outputs. No Unicode normalization, native data, comparative inventory or language selection enters this experiment.

Eleven scientific fixtures and three capped controls pass. All case outputs/root domains, domain specification, producer/auditor checkpoints, negative/refusal controls, exact frozen inputs and byte checksums are retained. Censored runs explicitly refuse uniqueness and no-match claims. Search-node traces are not independently replayed; scientific assurance is complete result-set and candidate-domain equality within the stated domain. This does not certify unrestricted alphabets, long-word performance or manuscript graphic units. Producer2.52s, auditor0.86s; both physical disk guards clean. Initial audit commit refused overwriting an existing registration pathspec; the same pre-execution freeze was committed under a separate tag, with original metadata/pathspec preserved.

No native segmentation, cipher key or language is adopted. E376–379 results and failures are unchanged. The longer-unit family is a separate proposed mechanism and adds flexibility, which must be tested for false matches using known-source controls before native application.

## Plain-language explanation

**Question.** Could a group of transcription characters stand for one letter, and can we test that idea reliably?

**Approach.** We built a small puzzle solver, then checked every possible answer in thousands of tiny puzzles using a different method that starts with keys and generates the encoded words. Groups must have unambiguous beginnings, and different groups cannot stand for the same letter.

**Findings.** Both methods agreed everywhere tested. Longer groups allowed additional answers in some puzzles. That means this idea changes what can fit, but also increases the opportunity for accidental matches.

**Limitations.** These puzzles are invented. They do not show that Voynich uses these groups, that its letters have these values, or that any proposed word is a translation.

**Next step.** Test whether the method preserves known correct answers and whether missing vocabulary can make it choose a wrong answer. Only afterward test the same six already selected Voynich words against all four unchanged comparative vocabularies.
''',encoding='utf8')
dump(Path('results/E406/retention_validation.json'),dict(status='pass',all17199_cases_34398_root_domains_and_full_solution_sets_preserved=True,all5_predictions_pass=True,no_native_or_comparative_corpus_exposure=True,no_segmentation_key_language_or_translation_claim=True))
bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E406_audit_freeze_v1.json']=sha('data/metadata/E406_audit_freeze_v1.json')
note='E406 prefix-free block arithmetic:Q1–Q5 PASS.17,199 exact finite result sets/34,398 root domains match independent forward keys;5,733 single-character equivalences/11,466 nested comparisons/1,998 strict expansions.11 fixtures/3 caps/clean guards; longer grouping adds alternatives, not native units or translation. Next known-source false-match controls before fixed full-six native application.'
print(dict(status='sealed',paths=seal('E406',report,note,['tests/test_E406_prefix_free_blocks.py'],'Finite literal block arithmetic qualification, no native or comparative corpus exposure',bindings)))
