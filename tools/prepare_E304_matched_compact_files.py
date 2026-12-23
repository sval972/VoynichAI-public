"""Prepare prospective matched workers; executes no probability/resource work."""
from pathlib import Path
import ast
p=Path('tools/run_E301_historical_open_resource.py').read_text(encoding='utf-8').replace("Path('results/E301/v1')","Path('results/E304/v1')").replace('data/metadata/E301_preregistration.json','data/metadata/E304_preregistration.json').replace('from src.statistics.shared_growth_reverse_evidence import SharedGrowthReverseEvidence','from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence as SharedGrowthReverseEvidence').replace('load,dump,sha,savegz','load,dump,sha,savegz,readgz')
p=p.replace('import sys,time,platform,gc','import sys,time,platform,gc\nfrom statistics import median')
needle="dump(O/'summary.json'"
addition="""old=readgz('results/E301/v1/case_records.jsonl.gz');common=[(n,o) for n,o in zip(records,old) if n['status']==o['status']=='COMPLETE']
assert all(n['analysis']==o['analysis'] for n,o in common)
rescued=sum(n['status']=='COMPLETE' and o['status']!='COMPLETE' for n,o in zip(records,old));lost=sum(n['status']!='COMPLETE' and o['status']=='COMPLETE' for n,o in zip(records,old))
old_empty=median(o['constructor_seconds'] for o in old if o['kind']=='EMPTY');new_empty=median(n['constructor_seconds'] for n in records if n['kind']=='EMPTY')
pred['all_four_old_complete_equal_zero_lost_and_empty_constructor_half']=len(common)==4 and lost==0 and new_empty<=old_empty/2
savegz(O/'old_new_constructor_records.jsonl.gz',[dict(case=n['index'],old_status=o['status'],new_status=n['status'],old_constructor_seconds=o['constructor_seconds'],new_constructor_seconds=n['constructor_seconds']) for n,o in zip(records,old)])
"""
assert p.count(needle)==1;p=p.replace(needle,addition+needle).replace('known_language_source_and_literal_supervision=True,','known_language_source_and_literal_supervision=True,common_complete_cases=len(common),rescued_cases=rescued,lost_complete_cases=lost,old_median_empty_constructor_seconds=old_empty,new_median_empty_constructor_seconds=new_empty,')
a=Path('tools/verify_E301_historical_open_resource.py').read_text(encoding='utf-8').replace("Path('results/E301/v1')","Path('results/E304/v1')").replace('data/metadata/E301_preregistration.json','data/metadata/E304_preregistration.json').replace('data/metadata/E301_audit_registration.json','data/metadata/E304_audit_registration.json')
a=a.replace('T=time.perf_counter();','from statistics import median\nT=time.perf_counter();',1)
needle="assert s['predictions']==pred"
addition="""old=readgz('results/E301/v1/case_records.jsonl.gz');common=[(n,o) for n,o in zip(records,old) if n['status']==o['status']=='COMPLETE'];assert all(n['analysis']==o['analysis'] for n,o in common)
rescued=sum(n['status']=='COMPLETE' and o['status']!='COMPLETE' for n,o in zip(records,old));lost=sum(n['status']!='COMPLETE' and o['status']=='COMPLETE' for n,o in zip(records,old))
old_empty=median(o['constructor_seconds'] for o in old if o['kind']=='EMPTY');new_empty=median(n['constructor_seconds'] for n in records if n['kind']=='EMPTY')
pred['all_four_old_complete_equal_zero_lost_and_empty_constructor_half']=len(common)==4 and lost==0 and new_empty<=old_empty/2
assert s['common_complete_cases']==len(common) and s['rescued_cases']==rescued and s['lost_complete_cases']==lost and s['old_median_empty_constructor_seconds']==old_empty and s['new_median_empty_constructor_seconds']==new_empty
assert readgz(O/'old_new_constructor_records.jsonl.gz')==[dict(case=n['index'],old_status=o['status'],new_status=n['status'],old_constructor_seconds=o['constructor_seconds'],new_constructor_seconds=n['constructor_seconds']) for n,o in zip(records,old)]
"""
assert a.count(needle)==1;a=a.replace(needle,addition+needle).replace("cases=12,reference_conditional_probability_checks=10540,","cases=12,common_complete_cases=len(common),rescued_cases=rescued,lost_complete_cases=lost,reference_conditional_probability_checks=10540,")
for name,code in [('tools/run_E304_matched_compact_historical_resource.py',p),('tools/verify_E304_matched_compact_historical_resource.py',a)]:
 ast.parse(code);path=Path(name);assert not path.exists();path.write_text(code,encoding='utf-8')
print('E304 candidate workers prepared; no resource execution')
