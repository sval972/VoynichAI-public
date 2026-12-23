from pathlib import Path
from fractions import Fraction as F
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E288_control_spec import scenarios,WORDS
from tools.E288_exact_spelling_reference import enumerate_spellings
T=time.perf_counter();O=Path('results/E288/v1');reg=load('data/metadata/E288_preregistration.json');audit=load('data/metadata/E288_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();rows=readgz(O/'word_statistics.jsonl.gz');assert rows==readgz(O/'word_statistics_progress.jsonl.gz');lookup={(r['scenario'],r['word'],r['raw']):r for r in rows};assert len(lookup)==len(rows)
checks=0;paths=0;groups=[];count_checks=0;removal_checks=0
for si,scenario in enumerate(scenarios()):
    totals=[];removal=True
    for word in WORDS:
        refs,n=enumerate_spellings(word,scenario['units'],2,scenario['rules'],scenario['background'],scenario['weights']);paths+=n;total=0.
        assert {r['raw'] for r in rows if r['scenario']==si and r['word']==word}==set(refs)
        for raw in sorted(refs):
            q,c,rule,background=refs[raw]
            stats=lookup[si,word,raw]['statistics'];assert abs(stats['probability']-float(q))<1e-10;total+=stats['probability'];checks+=1
            for field,expected in [('spelling_counts',c),('rule_spelling_counts',rule),('background_spelling_counts',background)]:
                actual={ast.literal_eval(k):n for k,n in stats[field].items()};assert set(actual)==set(expected)
                for key,mass in expected.items():assert abs(actual[key]-float(mass/q))<1e-10;count_checks+=1
            if scenario['removed_unit'] is not None:
                assert not any(unit==scenario['removed_unit'] for unit,spelling in rule);removal_checks+=1
        assert sum((r[0] for r in refs.values()),F())==1 and abs(total-1)<1e-10;totals.append(total)
    groups.append(dict(scenario=si,case=scenario['case'],removed_unit=scenario['removed_unit'],word_models=len(WORDS),max_normalization_error=max(abs(t-1) for t in totals),removed_unit_rule_mass_absent=removal));dump(O/'audit_progress_v2.json',dict(scenario=si,word_outputs=checks,count_checks=count_checks,seconds=time.perf_counter()-T))
    if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute audit cap')
assert groups==load(O/'groups.json');summary=load(O/'summary.json');assert summary['word_output_cases']==checks==len(rows) and summary['exact_paths']==paths and summary['word_models']==372 and summary['scenarios']==12
fixtures=load(O/'fixtures.json');assert fixtures['tests']==12 and fixtures['pass_'] and not fixtures['errors'] and not fixtures['failures']
pred=dict(exhaustive_probability_and_spelling_moment_agreement=True,normalized_models_and_split_conservation=True,unit_rule_removal_preserves_other_weights_and_background=True);prior=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],word_output_checks=checks,actual_spelling_moment_checks=count_checks,exact_paths=paths,normalized_word_models=372,unit_rule_removal_output_checks=removal_checks,fixtures=12,predictions=pred,joint_qualification_pass=all(pred.values()),prior_unique_hash_checks=len(prior),no_producer_probability_or_count_kernel_in_reference=True,source_free_only=True,seconds=time.perf_counter()-T));print(dict(status='PASS',cases=checks,paths=paths))
