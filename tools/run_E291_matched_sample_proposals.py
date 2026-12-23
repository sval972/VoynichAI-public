from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,time,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E291_control_spec import proposals_and_rules,summarize
from tools.E282_process_memory import memory
from src.statistics.sparse_rule_expansion_counts import SparseExpansionCounter
T=time.perf_counter();O=Path('results/E291/v1');reg=load('data/metadata/E291_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_E291_rule_inventory.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==8
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');inputs={v:readgz(p) for v,p in [('OLD100','results/E280/v1/candidate_rows.jsonl.gz'),('EXPANDED1000','results/E290/v1/candidate_rows.jsonl.gz')]};records=[];totals=[];proposals=[];inventories=[];bindings=defaultdict(int);post_residual=0.
with (O/'observation_progress.jsonl').open('x',encoding='utf-8') as progress:
    for lex in lexicons:
        fold=lex['fold'];prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};counter=SparseExpansionCounter(lex['marker_units'],8,(),[],F(1,1000))
        for variant,rows in inputs.items():
            aggregate=defaultdict(float)
            for row in [r for r in rows if r['fold']==fold]:
                counts=defaultdict(float);z=0.;joint=[]
                for word in row['candidates']:
                    stats=counter.statistics(row['surface'],word);q=stats['probability'];assert q>0 and not stats['rule_spelling_counts'] and stats['spelling_counts']==stats['background_spelling_counts'];mass=prior[word]*q;z+=mass;joint.append(mass);bindings[variant]+=1
                    for key,n in stats['spelling_counts'].items():counts[key]+=mass*n
                assert z>0;residual=abs(sum(m/z for m in joint)-1);assert residual<1e-10;post_residual=max(post_residual,residual)
                record=dict(fold=fold,variant=variant,surface=row['surface'],count=row['count'],evidence=z,candidates=len(row['candidates']),spelling_counts=[dict(unit=u,spelling=s,expected_occurrence_count=row['count']*n/z) for (u,s),n in sorted(counts.items()) if n]);records.append(record)
                for r in record['spelling_counts']:aggregate[r['unit'],r['spelling']]+=r['expected_occurrence_count']
                progress.write(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n');progress.flush();dump(O/'progress.json',dict(fold=fold,variant=variant,observations=len(records),candidate_bindings=dict(bindings),seconds=time.perf_counter()-T))
                if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute producer cap')
            totals.append(dict(fold=fold,variant=variant,spelling_counts=[dict(unit=u,spelling=s,expected_occurrence_count=n) for (u,s),n in sorted(aggregate.items())]));p,r=proposals_and_rules(fold,variant,lex['marker_units'],aggregate);proposals.extend(p);inventories.extend(r)
            savegz(O/'proposals_progress.jsonl.gz',proposals);savegz(O/'rule_inventories_progress.jsonl.gz',inventories);savegz(O/'fold_counts_progress.jsonl.gz',totals);print(dict(fold=fold,variant=variant,observations=len(records),seconds=time.perf_counter()-T),flush=True)
savegz(O/'observation_counts.jsonl.gz',records);savegz(O/'fold_counts.jsonl.gz',totals);savegz(O/'proposals.jsonl.gz',proposals);savegz(O/'rule_inventories.jsonl.gz',inventories);assert len(proposals)==296 and len(inventories)==20 and dict(bindings)==dict(OLD100=129788,EXPANDED1000=245028)
dump(O/'proposals_frozen_before_annotation_assessment.json',dict(paths={p:sha(p) for p in [str(O/'proposals.jsonl.gz'),str(O/'rule_inventories.jsonl.gz'),str(O/'fold_counts.jsonl.gz'),str(O/'observation_counts.jsonl.gz')]},seconds=time.perf_counter()-T,no_annotation_inventory_read_before_proposals=True,no_parameter_fit_or_target_native_reads=True))
models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];known={m['fold']:{(e[2],e[1]) for e in m['model']['markers']} for m in models};assessment=[];rule_assessment=[]
for p in proposals:assessment.append(dict(fold=p['fold'],variant=p['variant'],unit=p['unit'],status=p['status'],proposed_spelling=p['spelling'],annotated_fitting_alternatives=sorted(s for u,s in known[p['fold']] if u==p['unit']),proposal_in_annotation_inventory=(p['unit'],p['spelling']) in known[p['fold']] if p['status']=='PROPOSED' else None))
for inventory in inventories:rule_assessment.append(dict(fold=inventory['fold'],variant=inventory['variant'],inventory=inventory['inventory'],rule_count=len(inventory['rules']),matching_rules=sum((r['unit'],r['spelling']) in known[inventory['fold']] for r in inventory['rules']),rules=[dict(**r,in_annotation_inventory=(r['unit'],r['spelling']) in known[inventory['fold']]) for r in inventory['rules']]))
savegz(O/'annotation_assessment.jsonl.gz',assessment);savegz(O/'rule_annotation_assessment.jsonl.gz',rule_assessment);s=summarize(assessment,rule_assessment,proposals);s.update(candidate_bindings=dict(bindings),observation_groups=len(records),training_occurrences=dict(OLD100=500,EXPANDED1000=5000),max_source_posterior_sum_residual=post_residual,matched_source_prior_and_fixed_background=True,no_parameter_fitting=True,no_native_decoding_or_fresh_confirmation=True,known_dictionary_language_literal_marker_supervision=True,seconds=time.perf_counter()-T,memory=memory());dump(O/'summary.json',s);print(dict(status='producer complete',groups=s['groups'],predictions=s['predictions']))
