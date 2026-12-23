from pathlib import Path
from math import log
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E288_control_spec import scenarios,WORDS
from tools.E288_exact_spelling_reference import enumerate_spellings
from src.statistics.sparse_rule_expansion_counts import SparseExpansionCounter
T=time.perf_counter();O=Path('results/E288/v1');reg=load('data/metadata/E288_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_sparse_rule_expansion_counts.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==12
rows=[];groups=[];paths=0
for si,scenario in enumerate(scenarios()):
    counter=SparseExpansionCounter(scenario['units'],2,scenario['rules'],[log(float(w)) for w in scenario['weights']],scenario['background']);totals=[];removal=True
    for word in WORDS:
        refs,n=enumerate_spellings(word,scenario['units'],2,scenario['rules'],scenario['background'],scenario['weights']);paths+=n;total=0.
        for raw in sorted(refs):
            stats=counter.statistics(raw,word);total+=stats['probability'];rows.append(encode(dict(scenario=si,word=word,raw=raw,statistics=stats)))
            for key,value in stats['spelling_counts'].items():assert abs(value-stats['rule_spelling_counts'].get(key,0)-stats['background_spelling_counts'].get(key,0))<1e-10
            if scenario['removed_unit'] is not None:removal&=all(u!=scenario['removed_unit'] for u,spell in stats['rule_spelling_counts'])
        totals.append(total);assert abs(total-1)<1e-10
    groups.append(dict(scenario=si,case=scenario['case'],removed_unit=scenario['removed_unit'],word_models=len(WORDS),max_normalization_error=max(abs(t-1) for t in totals),removed_unit_rule_mass_absent=removal));savegz(O/'word_statistics_progress.jsonl.gz',rows);dump(O/'groups_progress.json',groups);print(groups[-1],flush=True)
    if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute qualification cap')
savegz(O/'word_statistics.jsonl.gz',rows);dump(O/'groups.json',groups)
pred=dict(complete_exact_moment_agreement_pending_audit=True,normalized_models_and_count_conservation=True,removed_unit_rule_mass_absent=all(g['removed_unit_rule_mass_absent'] for g in groups))
dump(O/'summary.json',dict(scenarios=len(groups),word_models=len(groups)*len(WORDS),word_output_cases=len(rows),exact_paths=paths,fixtures=12,producer_predictions=pred,independent_agreement_requires_audit=True,actual_spelling_counts_not_shared_across_words=True,source_free_no_historical_or_native_reads=True,seconds=time.perf_counter()-T));print(dict(status='producer complete',cases=len(rows),paths=paths))
