from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E504_preregistration.json');f=load('data/metadata/E504_output_binding_v1.json');bindings={**p['bindings'],**f['bindings'],**f['additional_reused_regression_bounds']};verify_bindings(bindings);s=load('results/E504/v1/summary.json');a=load('results/E504/v1/independent_seeded_replay_audit.json');assert a['status']=='pass';check_guard('E504_SEEDED_FORWARD_QUALIFICATION');check_guard('E504_SEEDED_FORWARD_AUDIT');report='reports/E504_SEEDED_FORWARD_QUALIFICATION_REPORT.md'
Path(report).write_text(f'''# E504 — Partial keys can seed a qualified consistent dictionary search

Twelve seed-specific fixtures pass. {s['finite_cases']} source-free complete cases agree with exhaustive sets from {s['complete_codebooks']:,} whole injective codebooks. Four deliberately capped seeded cases remain CENSORED. All fourteen E497 v2 empty-seed regression outputs are unchanged, including exact counters and caps; the historical erroneous v1 fixture remains preserved. Independent recursive seeded control flow exactly replays {a['seeded_cases']} seeded cases and fourteen original empty-seed cases, checking {a['returned_keys_checked']:,} returned keys. The prior relaxation predicate is shared; this is not independent evidence for a manuscript language.

Separately preserved solver derivative accepts an explicit injective nonempty literal initial key, validates its units belong to the input, and initializes the unchanged forward search with a copy. Generator ancestry and source hashes retained; original forward solver/auditor unchanged. An empty seed searches the original domain, a nonempty seed searches only its exact compatible completions. A complete zero result rejects extension of that seed, not the unseeded model. Unknown assignments still must obey injectivity and repeated-unit consistency. Partial-key feasibility alone remains weaker.

No native/reference language corpus, source changes, normalization, images, model training or cloud used. Producer/audit guards clean. The reused E497 regression-bound file was not a top-level preregistration binding; its additional checksum is preserved at output freeze and verified at sealing. The original fourteen frozen outputs were the preregistered exact regression target. This scope limitation is disclosed, not silently revised.

Next separately register exhaustive coverage of the native partial keys surviving E503. Use identical E501 words/routes/directions/vocabularies and model bounds. This can resolve a censored search by a different decomposition without changing the earlier result or adopting any string as a meaning.

## Plain-language explanation

**Question.** Can we keep a promising partial key fixed while checking whether the rest of the words can use one consistent key?

**Approach.** We added that option to the tested search and checked it on small examples where every possible key can be listed.

**Findings.** The results match the complete lists. Wrong partial keys are rejected, and unfinished searches remain clearly marked.

**Limitations.** This is a correctness test on artificial examples. It does not show that any Voynich key is correct or even that this encoding model applies.

**Next step.** Try every remaining native partial key under the same fixed assumptions, then independently replay the results.
''',encoding='utf8')
dump(Path('results/E504/retention_validation.json'),dict(status='pass_seeded_forward_qualification',finite_cases=s['finite_cases'],complete_codebooks=s['complete_codebooks'],cap_cases=4,empty_seed_regressions=14,no_native_translation=True))
print(dict(sealed=seal('E504',report,f"E504 seed-aware forward solver passes {s['finite_cases']} finite cases/{s['complete_codebooks']} complete codebooks, four cap controls/fourteen unchanged empty-seed regressions; independent replay agrees. No native input.",['src/statistics/unit_expansion_dictionary_seeded.py','tests/test_unit_expansion_dictionary_seeded.py'],'Finite qualification of a seed-aware preserved solver derivative, not language evidence',bindings)))
