from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E280_independent_support import recognizer,fixtures
T=time.perf_counter();O=Path('results/E290/v1');reg=load('data/metadata/E290_preregistration.json');audit=load('data/metadata/E290_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];old=load('results/E278/v1/fit_selection.json');selection=load(O/'fit_selection.json');lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');rows=readgz(O/'candidate_rows.jsonl.gz');coverage=readgz(O/'unit_coverage.jsonl.gz');resources=load(O/'fold_resources.json');fixture_checks=fixtures();assert fixture_checks==4584
assert rows==[json.loads(line) for line in (O/'candidate_progress.jsonl').read_text(encoding='utf-8').splitlines()] and selection==load(O/'fit_selection_progress.json') and resources==load(O/'fold_resources_progress.json')
wordchecks=0;bindings=0;occurrences=0;groups=0;expectedcoverage=[]
for model,previous,sel,lex,resource in zip(models,old,selection,lexicons,resources):
    fold=model['fold'];assert sel['fold']==previous['fold']==lex['fold']==resource['fold']==fold
    ranked=sorted(model['fitting_source_indices'],key=lambda i:(sha256(b'E278-unpaired-fit-v1\0'+source[i]['record_id'].encode('utf-8')).digest(),i));selected=ranked[:1000];assert selected==sel['source_indices'] and selected[:100]==previous['source_indices'] and not set(selected)&set(model['target_source_indices']) and sel['record_ids']==[source[i]['record_id'] for i in selected] and sel['prefix100_identical'] and sel['held_page_disjoint']
    wc=Counter(source[i]['dipl'] for i in model['fitting_source_indices']);units=tuple(sorted({e[2] for e in model['model']['markers']}));den=2*sum(wc.values())+len(wc);assert lex['word_counts']==[dict(word=w,count=n) for w,n in sorted(wc.items())] and lex['lexical_denominator']==den and lex['marker_units']==list(units)
    for unit in units:expectedcoverage.append(dict(fold=fold,unit=unit,old100_raw_substring_occurrences=sum(unit in source[i]['facs'] for i in selected[:100]),expanded1000_raw_substring_occurrences=sum(unit in source[i]['facs'] for i in selected)))
    expectedgroups=sorted(Counter(source[i]['facs'] for i in selected).items());actual=[r for r in rows if r['fold']==fold];assert [(r['surface'],r['count']) for r in actual]==expectedgroups
    for row in actual:
        accept=recognizer(row['surface'],units,8);words=[w for w in sorted(wc) if accept(w)];wordchecks+=len(wc);bindings+=len(words);groups+=1;occurrences+=row['count'];assert row['status']=='COMPLETE' and row['candidates']==words and F(*row['lexical_prior_mass'])==F(sum(2*wc[w]+1 for w in words),den) and 0<row['visited_states']<=150000 and len(words)<=100000
        dump(O/'audit_progress.json',dict(fold=fold,groups=groups,full_dictionary_membership_checks=wordchecks,candidate_prior_checks=bindings,seconds=time.perf_counter()-T))
        if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute audit cap')
    assert resource['occurrences']==1000 and resource['groups']==len(expectedgroups) and resource['lexicon_words']==len(wc) and resource['candidate_bindings']==sum(len(r['candidates']) for r in actual) and resource['trie_nodes']==len({w[:i] for w in wc for i in range(len(w)+1)})
    print(dict(verified_fold=fold,groups=groups,seconds=time.perf_counter()-T),flush=True)
assert coverage==expectedcoverage and len(coverage)==148 and occurrences==5000 and len(resources)==len(selection)==5
s=load(O/'summary.json');positive=[sum(r['fold']==fold and r['expanded1000_raw_substring_occurrences']>0 for r in coverage) for fold in range(5)];oldpositive=[sum(r['fold']==fold and r['old100_raw_substring_occurrences']>0 for r in coverage) for fold in range(5)];empty=sum(not r['candidates'] for r in rows)
pred=dict(complete_inverses_support_selection_and_held_page_separation=empty==0,positive_unit_entries_ge100=sum(positive)>=100,positive_units_ge15_every_fold=min(positive)>=15,resource_bindings_le3million_ram_lt1GiB_seconds_lt300=bindings<=3000000 and s['memory']['peak_working_set_bytes']<2**30 and s['seconds']<300)
for field,value in dict(groups=groups,training_occurrences=5000,total_candidate_bindings=bindings,max_candidates_per_observation=max(len(r['candidates']) for r in rows),max_visited_states=max(r['visited_states'] for r in rows),empty_support_groups=empty,old_positive_unit_counts=oldpositive,expanded_positive_unit_counts=positive,predictions=pred,joint_operational_pass=all(pred.values())).items():assert s[field]==value
assert s['seconds']>=sum(r['seconds'] for r in resources) and s['memory']['peak_working_set_bytes']>=max(r['memory']['peak_working_set_bytes'] for r in resources)
f=load(O/'fixtures.json');assert f['tests']==24 and f['pass_'] and not f['errors'] and not f['failures'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],source_selection_occurrences=occurrences,complete_candidate_sets=groups,full_lexicon_membership_checks=wordchecks,candidate_prior_checks=bindings,all_fold_unit_coverage_entries=148,independent_recognizer_fixture_checks=fixture_checks,fixtures=24,predictions=pred,joint_operational_pass=all(pred.values()),prior_unique_hash_checks=len(prior),no_producer_inverse_or_selection_kernel_in_reference=True,seconds=time.perf_counter()-T));print(dict(status='PASS',positive_unit_counts=positive,predictions=pred))
