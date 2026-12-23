from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E374_template_shapes import normalize,replicate,scores,decide
from tools.E385_all_owned_shapes import extract_templates,source_ledger
reg=load('data/metadata/E385_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter()
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_E374_template_shapes','tests.test_E385_all_owned_shapes')]);res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==reg['scientific_fixtures']
R=Path('results/E385/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=res.testsRun,failures=0,errors=0))
dump(R/'source_pixel_ledgers.json',{str(t):source_ledger(load(f'results/E358/v1/ownership_t{t}_c8.json'),reg['cells']) for t in (130,100,160)})
raw={t:extract_templates(load(f'results/E358/v1/ownership_t{t}_c8.json'),reg['cells']) for t in [130,100,160]};labels=list(raw[130]);all_records=[];all_representations={};invariants=[]
for grid in [reg['primary_grid'],reg['sensitivity_grid']]:
    representations={t:{label:normalize(points,grid) for label,points in original.items()} for t,original in raw.items()};templates=representations[130]
    all_representations[str(grid)]={str(t):{label:sorted(mask) for label,mask in d.items()} for t,d in representations.items()}
    for label,p in raw[130].items():
        for factor in reg['replication_factors']:
            transformed=normalize(replicate(p,factor,reg['replication_offset']),grid);invariants.append(dict(grid=grid,label=label,factor=factor,exact_same_representation=transformed==templates[label]))
    for t in reg['evaluation_thresholds']:
        for label,query in representations[t].items():
            scored=scores(query,templates);d=decide(scored,bool(query));all_records.append(dict(stage='threshold_transfer',grid=grid,threshold=t,true_supplied_identity=label,scores={k:[v.numerator,v.denominator] for k,v in scored.items()},decision=d,accepted_correct=d['accepted_label']==label,accepted_wrong=d['accepted_label'] is not None and d['accepted_label']!=label,forced_unique_correct=d['top_labels']==[label]))
            shifted={labels[(labels.index(k)+1)%23]:v for k,v in scored.items()};dd=decide(shifted,bool(query));all_records.append(dict(stage='wrong_key',grid=grid,threshold=t,true_supplied_identity=label,scores={k:[v.numerator,v.denominator] for k,v in shifted.items()},decision=dd,accepted_original_correct=dd['accepted_label']==label,accepted_wrong_for_original=dd['accepted_label'] is not None and dd['accepted_label']!=label))
        dump(R/f'checkpoint_g{grid}_t{t}.json',dict(grid=grid,threshold=t,records=len(all_records),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['math_seconds_cap']
    for label,query in templates.items():
        aliased=dict(templates);aliased['ALIAS_'+label]=query;scored=scores(query,aliased);all_records.append(dict(stage='alias',grid=grid,true_supplied_identity=label,scores={k:[v.numerator,v.denominator] for k,v in scored.items()},decision=decide(scored,True)))
    query=frozenset();scored=scores(query,templates);all_records.append(dict(stage='blank',grid=grid,scores={k:[v.numerator,v.denominator] for k,v in scored.items()},decision=decide(scored,False)))
dump(R/'normalized_representations.json',all_representations);dump(R/'invariance_records.json',invariants);dump(R/'all_score_records.json',all_records)
summary=[]
for grid in (32,16):
    for t in (100,160):
        es=[r for r in all_records if r['stage']=='threshold_transfer' and r['grid']==grid and r['threshold']==t]
        summary.append(dict(grid=grid,threshold=t,cases=len(es),accepted_correct=sum(r['accepted_correct'] for r in es),accepted_wrong=sum(r['accepted_wrong'] for r in es),refused=sum(r['decision']['refused'] for r in es),forced_unique_correct=sum(r['forced_unique_correct'] for r in es),ties=sum(len(r['decision']['top_labels'])>1 for r in es)))
primary=[s for s in summary if s['grid']==32];templates=all_representations['32']['130'];distinct=len({tuple(v) for v in templates.values()})
pred=dict(G1='PENDING_INDEPENDENT',G2='PASS' if distinct==23 else 'FAIL',G3='PASS' if all(r['exact_same_representation'] for r in invariants) else 'FAIL',G4='PASS' if all(s['accepted_correct']>=21 and s['accepted_wrong']==0 for s in primary) else 'FAIL',G5='PASS' if all(r['decision']['refused'] for r in all_records if r['stage'] in ('alias','blank')) else 'FAIL',G6='PASS' if not any(r['accepted_original_correct'] for r in all_records if r['stage']=='wrong_key') else 'FAIL')
dump(R/'summary.json',dict(transfer=summary,primary_reference_distinct=distinct,score_records=len(all_records),invariance_records=len(invariants),seconds=time.perf_counter()-start));dump(R/'predictions.json',pred)
assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['new_artifact_cap_bytes'];print(dict(summary=summary,predictions=pred,seconds=time.perf_counter()-start))
