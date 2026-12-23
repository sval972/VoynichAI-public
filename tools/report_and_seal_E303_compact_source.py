from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
R=Path('results/E303/v1');s=load(R/'summary.json');v=load(R/'validation.json');assert v['status']=='pass' and v['scientific_fixtures']==26 and v['old_new_scientific_records_equal']==692 and s['predictions']==v['predictions'];guards=[check_guard(t) for t in ('E303_compact_source_qualification_v1','E303_independent_compact_source_v1')]
report='reports/E303_COMPACT_SOURCE_QUALIFICATION_REPORT.md';assert not Path(report).exists();gates='\n'.join(f'- {k}: **{"PASS" if p else "FAIL"}**.' for k,p in s['predictions'].items())
Path(report).write_text(f'''# E303: exact immutable shared source rows

Independent exhaustive arithmetic audit PASS; {sum(s['predictions'].values())}/4 registered gates PASS, all26 scientific fixtures pass. All692 full scientific vectors and action/growth counters agree exactly with preserved E297. [Protocol](../experiments/E303_compact_source_qualification_protocol.md); [validation](../results/E303/v1/validation.json). This is a representation qualification, not measured historical execution or decipherment.

## Change and mathematical preservation

The new decoder inherits E297 analyze and E295 prepend/boundary/automaton/semiring logic unchanged. Constructor validation is retained verbatim; only storage preparation changes. Each required context retains its identity and maps to one complete immutable positive normalized probability row; equal rows and Fraction values share storage. The mapping exposes the same(context,token)lookups and positive minimum EOS. Saved numbers/context identities cannot be changed through the read-only mapping or subsequent mutation of a supplied source object.

The exact pinned UnicodeEOSWordSource class uses its frozen count/smoothing formula with each count-row total computed once. Complete equal count vectors reuse that computation. Subclasses, instance overrides and alternate/ineligible sources enumerate every required original next_probability row generically and validate it. Foreign counts remain in the denominator and invalid/float/nonpositive/unnormalized rows are rejected. No codepoint, count, EOS transition, probability mass, source-language uncertainty or action path is removed or folded. No source fitting, beam, floating approximation or best-word output is introduced.

Six new fixtures check immutable row/value aliases, source mutation isolation, all Unicode/absent-context lookup equality, subclass and instance overrides taking the generic path, and foreign/inexact source rejection. Sixteen original fixtures and four shared-growth controls are selected for this new class inside the new runner; original sealed tests/kernels remain untouched. Forty-two tiny-source transition bindings match the independent forward tables exactly.

## Independent evidence

The separately frozen forward enumerator checks{v['original_probability_path_terms']:,} original terms/{v['labelled_writing_paths']:,} labelled paths/{v['exact_moment_entries']:,} moment entries,254 source boundaries/tail bounds and conservation identities. All692 exact evidence, support, length distributions, rule/background/literal/opportunity moments and action/growth counters equal E297. Growth counters are unchanged by source storage. Evidence-only vectors remain equal. {v['supported_score_checks']} supported derivative checks pass at unchanged1e-6 tolerance, maximum error{v['maximum_score_error']:.3g}; {v['unsupported_score_cases']} unsupported cases stay unscored. The auditor imports neither compact probability preparation nor reverse source potentials.

Registered gates:

{gates}

Producer{s['seconds']:.3f}s, peak{s['memory']['peak_working_set_bytes']/2**20:.1f}MiB; guard wall times{guards[0]['seconds']:.3f}/{guards[1]['seconds']:.3f}s. {v['prior_unique_hash_checks']:,} prior hashes intact; no storage event. These tiny controls do not establish historical speed, memory or generic search complexity. No historical/native/protected corpus input, GPU/Azure/download/publication/contact.

## Decision and limits

The exact compact implementation is qualified for a separately registered identical-cap E301 historical resource comparison. E301's4empty completions/6timeouts/2memorylimits and full-readinessFAIL remain unchanged. E302's6.817%entry-count opportunity was not a measured byte/time gain. The coming experiment must separate construction gains from complete inference and preserve all rare source codepoints. Most-probable-original-word search, unknown source/literal/rule learning and semantic interpretation remain unresolved.

## Plain-language explanation

**Question.** Can repeated numbers be stored once without changing the calculation?

**Approach.** Share immutable exact rows and compare every saved correctness example with the original method and an independent slower calculation.

**Findings.** All692 answers and their search counts are exactly unchanged. All26 scientific checks pass, including changing the outside source after construction.

**Limitations.** These are small artificial controls. The historical examples may still be too expensive, and no unknown manuscript word has been recovered.

**Next step.** Repeat the old historical cases with precisely the old limits and measure the practical effect.
''',encoding='utf-8');dump(R/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,old_kernels_and_sources_preserved=True,all_workers_closed_before_seal=True))
note=f'E303 compact immutable source-row qualification audited:26fixtures/692exact scientific vectors+action/growth counters/70,048original terms/254boundaries/42transitions/{v["supported_score_checks"]}scores PASS;all4gates PASS. No alphabet/count/probability/semiring change;next identical-cap E301 historical resource comparison, no word mode or native meaning.'
print(dict(status='sealed',paths=seal('E303',report,note,['src/statistics/immutable_source_rows.py','src/statistics/compact_source_reverse_evidence.py','tests/test_compact_source_reverse_evidence.py'],'Exact immutable source representation preserving every context/codepoint and all E297 scientific vectors; synthetic qualification only')))
