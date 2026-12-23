"""Prepare new immutable-worker candidates; performs no scientific execution."""
from pathlib import Path
import ast
producer=Path('tools/run_E295_reverse_open_qualification.py').read_text(encoding='utf-8')
producer=producer.replace("Path('results/E295/v1')","Path('results/E297/v1')").replace("data/metadata/E295_preregistration.json","data/metadata/E297_preregistration.json")
producer=producer.replace('from src.statistics.reverse_open_spelling_evidence import ReverseOpenSpellingEvidence','from src.statistics.shared_growth_reverse_evidence import SharedGrowthReverseEvidence as ReverseOpenSpellingEvidence')
producer=producer.replace('test_reverse_open_spelling_evidence.py','test_shared_growth_reverse_evidence.py').replace('f.testsRun==16','f.testsRun==20')
producer=producer.replace('load,dump,sha,savegz','load,dump,sha,savegz,readgz')
producer=producer.replace('records = []; boundaries = []',"records = []; boundaries = []; old_records=readgz('results/E295/v1/observation_records.jsonl.gz'); savings=[]")
needle='    if (index+1)%25==0:'
addition="""    old=old_records[index]['analysis'];encoded=encode(a)
    scientific_keys=('evidence','supported','length_posterior','action_states','chosen_rules','chosen_background','chosen_literals','context_counts','complete','observation_derived_maximum_length','no_word_mode','supplied_source_and_literal_identities')
    assert all(encoded[key]==old[key] for key in scientific_keys)
    assert a['growth_states']<=old['growth_states']
    savings.append(dict(index=index,old_growth_states=old['growth_states'],new_growth_states=a['growth_states']))
"""
assert producer.count(needle)==1;producer=producer.replace(needle,addition+needle)
producer=producer.replace("savegz(O/'score_records.jsonl.gz',encode(scores))","savegz(O/'score_records.jsonl.gz',encode(scores))\nsavegz(O/'old_new_growth_records.jsonl.gz',savings)")
producer=producer.replace("mem['peak_working_set_bytes']<2**30)","mem['peak_working_set_bytes']<2**30 and any(r['new_growth_states']<r['old_growth_states'] for r in savings))")
producer=producer.replace('no_corpus_or_word_mode=True,python=',"strict_growth_savings=sum(r['new_growth_states']<r['old_growth_states'] for r in savings),old_total_growth_states=sum(r['old_growth_states'] for r in savings),new_total_growth_states=sum(r['new_growth_states'] for r in savings),no_corpus_or_word_mode=True,python=")
audit=Path('tools/verify_E295_reverse_open_qualification.py').read_text(encoding='utf-8')
audit=audit.replace("Path('results/E295/v1')","Path('results/E297/v1')").replace('data/metadata/E295_preregistration.json','data/metadata/E297_preregistration.json').replace('data/metadata/E295_audit_registration.json','data/metadata/E297_audit_registration.json').replace('dict(tests=16,','dict(tests=20,').replace('scientific_fixtures=16,','scientific_fixtures=20,')
needle="s=load(O/'summary.json')"
addition="""old_records=readgz('results/E295/v1/observation_records.jsonl.gz');savings=readgz(O/'old_new_growth_records.jsonl.gz')
assert len(savings)==len(old_records)==len(records)==692
for i,(new,old,r) in enumerate(zip(records,old_records,savings)):
    keys=('evidence','supported','length_posterior','action_states','chosen_rules','chosen_background','chosen_literals','context_counts','complete','observation_derived_maximum_length','no_word_mode','supplied_source_and_literal_identities')
    assert all(new['analysis'][k]==old['analysis'][k] for k in keys)
    assert r==dict(index=i,old_growth_states=old['analysis']['growth_states'],new_growth_states=new['analysis']['growth_states'])
    assert r['new_growth_states']<=r['old_growth_states']
assert any(r['new_growth_states']<r['old_growth_states'] for r in savings)
"""
assert audit.count(needle)==1;audit=audit.replace(needle,addition+needle)
audit=audit.replace("s['memory']['peak_working_set_bytes']<2**30)","s['memory']['peak_working_set_bytes']<2**30 and any(r['new_growth_states']<r['old_growth_states'] for r in savings))")
audit=audit.replace("prior=prior_checks()","assert s['strict_growth_savings']==sum(r['new_growth_states']<r['old_growth_states'] for r in savings)\nassert s['old_total_growth_states']==sum(r['old_growth_states'] for r in savings) and s['new_total_growth_states']==sum(r['new_growth_states'] for r in savings)\nprior=prior_checks()")
audit=audit.replace("no_reverse_producer_automaton_probability_source_potential_imports=True,","old_new_scientific_records_equal=692,strict_growth_savings=s['strict_growth_savings'],old_total_growth_states=s['old_total_growth_states'],new_total_growth_states=s['new_total_growth_states'],no_reverse_producer_automaton_probability_source_potential_imports=True,")
for name,code in [('tools/run_E297_shared_growth_qualification.py',producer),('tools/verify_E297_shared_growth_qualification.py',audit)]:
 ast.parse(code);p=Path(name);assert not p.exists();p.write_text(code,encoding='utf-8')
print(dict(status='new worker and auditor prepared; no experiment executed'))
