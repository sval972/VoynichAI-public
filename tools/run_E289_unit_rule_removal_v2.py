from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E289_control_spec import propose,summarize
from tools.E282_process_memory import memory
from src.statistics.sparse_rule_expansion_counts import SparseExpansionCounter
T=time.perf_counter();O=Path('results/E289/v2');reg=load('data/metadata/E289_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert load('results/E288/v1/validation.json')['status']=='pass';assert not O.exists();O.mkdir(parents=True)
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');fits=readgz('results/E286/v1/fitted_models.jsonl.gz');old=readgz('results/E284/v1/proposals.jsonl.gz');records=[];proposals=[];totals=[];conservation=[];bindings=defaultdict(int)
with (O/'observation_progress.jsonl').open('x',encoding='utf-8') as progress:
    for lex,fit in zip(lexicons,fits):
        fold=lex['fold'];prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};rows=[r for r in training if r['fold']==fold];rules=tuple(tuple(r) for r in fit['rules']);theta=fit['fit']['theta'];full=SparseExpansionCounter(lex['marker_units'],8,rules,theta,F(1,1000));aggregate={v:defaultdict(float) for v in ['FULL','REMOVE_UNIT_RULES']};rule_counts=defaultdict(float);background_counts=defaultdict(float)
        def observation(counter,row,variant,unit=None):
            counts=defaultdict(float);rr=defaultdict(float);bb=defaultdict(float);z=0.
            for word in row['candidates']:
                stats=counter.statistics(row['surface'],word);q=stats['probability'];assert q>0;mass=prior[word]*q;z+=mass;bindings[variant]+=1
                for key,n in stats['spelling_counts'].items():
                    if unit is None or key[0]==unit:counts[key]+=mass*n
                if unit is None:
                    for key,n in stats['rule_spelling_counts'].items():rr[key]+=mass*n
                    for key,n in stats['background_spelling_counts'].items():bb[key]+=mass*n
                else:assert not any(u==unit for u,s in stats['rule_spelling_counts'])
            assert z>0
            out=dict(fold=fold,surface=row['surface'],count=row['count'],variant=variant,removed_unit=unit,evidence=z,candidates=len(row['candidates']),spelling_counts=[dict(unit=u,spelling=s,expected_occurrence_count=row['count']*n/z) for (u,s),n in sorted(counts.items()) if n])
            for r in out['spelling_counts']:aggregate[variant][r['unit'],r['spelling']]+=r['expected_occurrence_count']
            if unit is None:
                for key,n in rr.items():rule_counts[key]+=row['count']*n/z
                for key,n in bb.items():background_counts[key]+=row['count']*n/z
                out['rule_spelling_counts']=[dict(unit=u,spelling=s,expected_occurrence_count=row['count']*n/z) for (u,s),n in sorted(rr.items()) if n];out['background_spelling_counts']=[dict(unit=u,spelling=s,expected_occurrence_count=row['count']*n/z) for (u,s),n in sorted(bb.items()) if n]
            records.append(out);progress.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');progress.flush();dump(O/'progress.json',dict(fold=fold,variant=variant,removed_unit=unit,observations=len(records),bindings=dict(bindings),seconds=time.perf_counter()-T))
            if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute producer cap')
            return z
        for row,previous in zip(rows,fit['fit']['final_statistics']['records']):assert abs(observation(full,row,'FULL')-previous['evidence'])<1e-10
        expected=fit['fit']['final_statistics'];expected_background=[sum(row['count']*stats['chosen_background'][k] for row,stats in zip(rows,expected['records'])) for k in range(len(lex['marker_units'])*8)];actual_r=[rule_counts.get((unit,spelling),0.) for spelling,unit in rules];actual_b=[sum(n for (u,s),n in background_counts.items() if u==unit and len(s)==length) for unit in lex['marker_units'] for length in range(1,9)];residual=max([0.]+[abs(a-b) for a,b in zip(actual_r,expected['chosen_rules'])]+[abs(a-b) for a,b in zip(actual_b,expected_background)]);assert residual<1e-8
        conservation.append(dict(fold=fold,max_rule_background_length_residual=residual,rule_counts=actual_r,background_unit_length_counts=actual_b))
        for unit in lex['marker_units']:
            ids=[i for i,(spelling,u) in enumerate(rules) if u!=unit];counter=SparseExpansionCounter(lex['marker_units'],8,[rules[i] for i in ids],[theta[i] for i in ids],F(1,1000))
            for row in rows:
                if unit in row['surface']:observation(counter,row,'REMOVE_UNIT_RULES',unit)
        for variant,counts in aggregate.items():
            totals.append(dict(fold=fold,variant=variant,spelling_counts=[dict(unit=u,spelling=s,expected_occurrence_count=n) for (u,s),n in sorted(counts.items())]))
            proposals.extend(dict(variant=variant,**propose(fold,unit,counts)) for unit in lex['marker_units'])
        savegz(O/'proposals_progress.jsonl.gz',proposals);savegz(O/'fold_counts_progress.jsonl.gz',totals);dump(O/'conservation_progress.json',conservation);print(dict(fold_complete=fold,observations=len(records),seconds=time.perf_counter()-T),flush=True)
savegz(O/'observation_counts.jsonl.gz',records);savegz(O/'fold_counts.jsonl.gz',totals);savegz(O/'proposals.jsonl.gz',proposals);dump(O/'conservation.json',conservation);assert len(proposals)==296 and bindings['FULL']==129788
dump(O/'proposals_frozen_before_annotation_assessment.json',dict(paths={p:sha(p) for p in [str(O/'proposals.jsonl.gz'),str(O/'fold_counts.jsonl.gz'),str(O/'observation_counts.jsonl.gz')]},seconds=time.perf_counter()-T,no_annotation_inventory_read_before_proposals=True,no_refit_or_target_native_reads=True))
models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];assessment=[]
for proposal in proposals:
    actual=sorted({e[1] for e in models[proposal['fold']]['model']['markers'] if e[2]==proposal['unit']});assessment.append(dict(fold=proposal['fold'],unit=proposal['unit'],variant=proposal['variant'],status=proposal['status'],proposed_spelling=proposal['spelling'],annotated_fitting_alternatives=actual,proposal_in_annotation_inventory=proposal['spelling'] in actual if proposal['status']=='PROPOSED' else None))
savegz(O/'annotation_assessment.jsonl.gz',assessment);summary=summarize(assessment,proposals,old);summary.update(training_full_observations=400,training_occurrences=500,all_fold_unit_entries=148,candidate_bindings=dict(bindings),removal_observations=sum(r['variant']=='REMOVE_UNIT_RULES' for r in records),total_observation_records=len(records),conservation=conservation,no_parameter_refit=True,conditional_intervention_not_cross_fitting=True,known_dictionary_language_literal_marker_supervision=True,no_native_decoding_or_fresh_confirmation=True,seconds=time.perf_counter()-T,memory=memory());dump(O/'summary.json',summary);print(dict(status='producer complete',groups=summary['groups'],predictions=summary['predictions']))
