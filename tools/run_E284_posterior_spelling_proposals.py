from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
from math import log
import sys,time,unittest,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E281_control_spec import CASES,WEIGHTS,WORDS,outputs
from src.statistics.latent_expansion_counts import ExpansionCounter
T=time.perf_counter();O=Path('results/E284/v1');reg=load('data/metadata/E284_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
qualification=readgz(O/'scientific_qualification.jsonl.gz');qualified=load(O/'qualification_validation.json')
assert qualified['status']=='pass' and qualified['qualified_before_historical_extraction'] and qualified['reference_sha256']==sha('tools/E284_independent_reference.py')
assert not (O/'observation_progress.jsonl').exists()
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');fits=readgz('results/E283/v1/fitted_models.jsonl.gz');observation_rows=[];totals=[];proposals=[];conservation=[];word_checks=0
try:
    with (O/'observation_progress.jsonl').open('x',encoding='utf-8') as progress:
        for lex,fit in zip(lexicons,fits):
            fold=lex['fold'];assert fit['fold']==fold;prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};counter=ExpansionCounter(lex['marker_units'],8,fit['fit']['theta']);aggregate=defaultdict(float)
            rows=[r for r in training if r['fold']==fold]
            for row,oldstats in zip(rows,fit['fit']['final_statistics']['records']):
                if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute producer phase cap')
                spelling_mass=defaultdict(float);z=0.
                for word in row['candidates']:
                    stats=counter.statistics(row['surface'],word);q=stats['probability'];assert q>0 and abs(oldstats['conditional_probabilities'][word]-q)<1e-10
                    mass=prior[word]*q;z+=mass;word_checks+=1
                    for key,n in stats['spelling_counts'].items():spelling_mass[key]+=mass*n
                assert z>0 and abs(oldstats['evidence']-z)<1e-10
                counts=[dict(unit=u,spelling=s,expected_occurrence_count=row['count']*n/z) for (u,s),n in sorted(spelling_mass.items()) if n!=0]
                for r in counts:aggregate[r['unit'],r['spelling']]+=r['expected_occurrence_count']
                record=dict(fold=fold,surface=row['surface'],count=row['count'],evidence=z,candidates=len(row['candidates']),spelling_counts=counts);observation_rows.append(record);progress.write(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n');progress.flush();dump(O/'progress.json',dict(fold=fold,observations=len(observation_rows),word_checks=word_checks,seconds=time.perf_counter()-T))
            by_feature=[sum(n for (u,s),n in aggregate.items() if u==unit and len(s)==length) for unit in lex['marker_units'] for length in range(1,9)]
            residual=max(abs(a-b) for a,b in zip(by_feature,fit['fit']['final_statistics']['chosen']));assert residual<1e-8
            conservation.append(dict(fold=fold,max_marker_length_residual=residual,expected_counts=by_feature))
            totals.append(dict(fold=fold,spelling_counts=[dict(unit=u,spelling=s,expected_occurrence_count=n) for (u,s),n in sorted(aggregate.items())]))
            for unit in lex['marker_units']:
                ranked=sorted([(s,n) for (u,s),n in aggregate.items() if u==unit],key=lambda r:(-r[1],r[0]));total=sum(n for s,n in ranked);proposed=bool(ranked) and total>=.1
                proposals.append(dict(fold=fold,unit=unit,status='PROPOSED' if proposed else 'ABSTAIN',spelling=ranked[0][0] if proposed else None,top_expected_count=ranked[0][1] if ranked else 0.,total_expected_count=total,top_share=ranked[0][1]/total if total else None,alternatives=[dict(spelling=s,expected_count=n) for s,n in ranked]))
            savegz(O/'fold_spelling_counts_progress.jsonl.gz',totals);savegz(O/'proposals_progress.jsonl.gz',proposals);dump(O/'conservation_progress.json',conservation);print(dict(fold_complete=fold,proposed=sum(r['fold']==fold and r['status']=='PROPOSED' for r in proposals),seconds=time.perf_counter()-T),flush=True)
except Exception as e:savegz(O/'incomplete_observations.jsonl.gz',observation_rows);dump(O/'incomplete.json',dict(reason=repr(e),observations=len(observation_rows),word_checks=word_checks,gates_not_scored=True,seconds=time.perf_counter()-T));raise
savegz(O/'observation_counts.jsonl.gz',observation_rows);savegz(O/'fold_spelling_counts.jsonl.gz',totals);savegz(O/'proposals.jsonl.gz',proposals);dump(O/'conservation.json',conservation)
assert len(observation_rows)==400 and word_checks==129788
dump(O/'proposals_frozen_before_annotation_assessment.json',dict(paths={p:sha(p) for p in [str(O/'proposals.jsonl.gz'),str(O/'fold_spelling_counts.jsonl.gz'),str(O/'observation_counts.jsonl.gz')]},seconds=time.perf_counter()-T,no_annotated_expansion_inventory_read_before_proposals=True))
# Annotated expansion spellings enter only after all proposal files are saved/hashed.
models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];assessment=[]
for proposal in proposals:
    actual=sorted({e[1] for e in models[proposal['fold']]['model']['markers'] if e[2]==proposal['unit']});assessment.append(dict(fold=proposal['fold'],unit=proposal['unit'],status=proposal['status'],proposed_spelling=proposal['spelling'],annotated_fitting_alternatives=actual,proposal_in_annotation_inventory=proposal['spelling'] in actual if proposal['status']=='PROPOSED' else None))
savegz(O/'annotation_assessment.jsonl.gz',assessment);selected=[r for r in assessment if r['status']=='PROPOSED'];matches=sum(r['proposal_in_annotation_inventory'] for r in selected);counts=[sum(r['fold']==fold for r in selected) for fold in range(5)]
pred=dict(complete_qualified_extraction_and_conservation_pending_audit=True,at_least5_proposals_every_fold=all(n>=5 for n in counts),at_least_half_proposals_match_annotated_inventory=bool(selected) and 2*matches>=len(selected))
dump(O/'summary.json',dict(scientific_word_output_cases=len(qualification),fixtures=12,training_observations=400,training_candidate_bindings=word_checks,marker_unit_records=len(proposals),proposed=len(selected),abstained=len(proposals)-len(selected),per_fold_proposal_counts=counts,proposals_in_annotation_inventory=matches,conservation=conservation,producer_predictions=pred,scientific_qualification_requires_independent_audit=True,no_refit_occurrence_answers_or_paths_in_extraction=True,known_annotated_dictionary_literal_marker_and_source_supervision=True,no_native_reading_or_verified_global_mapping=True,seconds=time.perf_counter()-T));print(dict(status='producer complete',proposals=len(selected),matches=matches,predictions=pred))
