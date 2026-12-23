from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E469_preregistration.json');f=load('data/metadata/E469_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E469_LABEL_CAPACITY');o=Path('results/E469/v1');assert not (o/'independent_capacity_audit.json').exists();rows=load(p['source_ledger']);r=load(o/'capacity_inventory.json');split=load('data/metadata/folio_split.json');assert len(rows)==194 and all(split[v['physical_group']]['split']=='train' and v['physical_group'] in ['f71','f72'] for v in rows);qualified=[];rejected=[];loci=[]
for index,v in enumerate(rows):
    assert v['locus_id'] not in loci;loci.append(v['locus_id']);both=v['ZL_readiness']['plain'] and v['IT_readiness']['plain'];equal=v['ZL_literal']==v['IT_literal'];assert both==v['both_plain'] and equal==v['literal_equal'] and v['plain_equal']==(both and equal)
    if both and equal:qualified.append(dict(source_index=index,locus_id=v['locus_id'],page=v['page'],physical_group=v['physical_group'],literal_label=v['ZL_literal']))
    else:rejected.append(index)
assert len(qualified)==99 and r['qualified_ledger']==qualified and r['rejected_source_indices']==rejected and r['full_source_loci']==194 and r['qualified_loci']==99
def independent_capacity(strings,limit):
    distinct=[]
    for value in strings:
        if value not in distinct:distinct.append(value)
    status='UNKNOWN_NO_QUALIFIED_LABELS' if not strings else 'REFUTED_FIXED_LITERAL_CAPACITY' if len(distinct)>limit else 'NOT_REFUTED_NOT_CONFIRMED'
    return dict(limit=limit,observed_labels=len(strings),distinct_lower_bound=len(distinct),distinct_literal_strings=sorted(distinct),status=status)
pages=sorted({v['page'] for v in rows});perpage={v:independent_capacity([r['literal_label'] for r in qualified if r['page']==v],1) for v in pages};pooled={str(n):independent_capacity([r['literal_label'] for r in qualified],n) for n in [12,13,30,31]};assert r['panel_constant']==perpage and r['pooled_capacity']==pooled;s=load(o/'summary.json');P2=all(v['distinct_lower_bound']>=2 for v in perpage.values());P3=pooled['31']['distinct_lower_bound']>31;assert s['P2']==('SUPPORTED_PANEL_CONSTANT_MODELS_REFUTED' if P2 else 'FAIL_OR_UNKNOWN') and s['P3']==('SUPPORTED_FIXED12_13_30_31_CAPACITIES_REFUTED' if P3 else 'FAIL_OR_UNKNOWN');assert s['panel_distinct_lower_bounds']=={k:v['distinct_lower_bound'] for k,v in perpage.items()} and s['pooled_distinct_lower_bound']==pooled['31']['distinct_lower_bound'];assert 'Ran 6 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);dump(o/'independent_capacity_audit.json',dict(status='pass',all_source_loci=194,qualified=99,rejected=95,panels=8,physical_groups=2,distinct_lower_bound=s['pooled_distinct_lower_bound'],all_complete_strings_source_predicates_and_capacities_verified=True,no_semantic_assignments_images_or_protected_values=True));print(load(o/'independent_capacity_audit.json'))
