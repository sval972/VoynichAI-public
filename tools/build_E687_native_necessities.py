from pathlib import Path
from collections import defaultdict,Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from src.statistics.reset_copy_reader import initial_unit_inventory
from tools.E660_independent_powers import verify_feature_coverage
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','qualification_freeze','native_code_freeze']:verify_bindings(load('data/metadata/E687_'+n+'.json')['bindings'])
assert load('results/E687/v1/QUALIFICATION/summary.json')['status']=='COMPLETE';native=read('results/E671/v1/INPUT/native_types.jsonl.gz');split=load('data/metadata/folio_split.json');groups=defaultdict(list);source_rows=[]
for i,r in enumerate(native):
    for ref in r['references']:assert split[ref['folio_group']]['split']=='train'
    for rep in ['EVA_CODEPOINT','STA_FORMAL']:
        units=list(r['word']) if rep=='EVA_CODEPOINT' else r['formal_units'];row=dict(parent_E671_row=i,type_index=r['E670_type_index'],word=r['word'],units=units,occurrences=r['occurrences'],references=r['references'],cohort=r['cohort'],source_id=r['source_id'],representation=rep);groups[r['cohort'],r['source_id'],rep].append(row);source_rows.append(row)
inventories=[]
for (cohort,source,rep),rows in sorted(groups.items()):
    result=initial_unit_inventory(rows);inventories.append(dict(cohort=cohort,source_id=source,representation=rep,inventory=result,required_observed_COPY0_not_excluded_by_initial_position=bool(result['not_initially_observed_units']),no_operator_or_language_selected=True))
questions=load('results/E671/v1/INPUT/questions.json');analysis=load('results/E671/v1/ANALYSIS/summary.json');selected=[q for q in questions if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS'];assert len(selected)==144;transfers=[];counts=defaultdict(Counter)
for q in selected:
    path='results/E671/v1/ANALYSIS/questions/'+q['question_id']+'.json';old=load(path);assert old['question']==q;th={tuple(x['feature']):x['types'] for x in q['target_feature_counts']};sh={tuple(x['feature']):x['types'] for x in q['source_feature_counts']};verify_feature_coverage(th,sh,q['L'],old['result']);status='COPY0_NECESSARY_FEATURE_EXCLUDED' if old['result']['status']=='FEATURE_COVERAGE_EXCLUDED' else 'COPY0_WEAK_FEATURE_PASS';counts[q['cohort']][status]+=1;transfers.append(dict(parent_question=q['question_id'],parent_path=path,parent_sha256=sha(path),question=q,old_result=old['result'],COPY0_status=status,unsupported_word_types=old['no_feature_neighbor_word_types'],proof_condition='Fresh undefined memory per word; fixed nonempty literal chunks1..L or immediate eligible-copy; output is one resource whole word',no_UD_or_full_key_feasibility_inference=True))
out=Path('results/E687/v1/NATIVE');out.mkdir(exist_ok=False);savegz(out/'all_type_unit_references.jsonl.gz',source_rows);dump(out/'initial_unit_inventories.json',inventories);dump(out/'all_144_collision_coverage_transfers.json',transfers);dump(out/'summary.json',dict(all_complete=True,source_E671_rows=len(native),type_representation_rows=len(source_rows),group_inventories=len(inventories),coverage_cells=len(transfers),counts_by_cohort={k:dict(v) for k,v in counts.items()},operator_position_candidates=[dict(cohort=x['cohort'],source_id=x['source_id'],representation=x['representation'],units=x['inventory']['not_initially_observed_units']) for x in inventories],source_only_position_constraints=True,no_native_key_or_operator_chosen=True,no_UD_matching_transferred=True));print(load(out/'summary.json'))
