from pathlib import Path
from itertools import product
from collections import defaultdict
import sys
sys.path.insert(0,str(Path.cwd()))
from src.statistics.nullable_copy_shapes import nullable_parameters
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','qualification_freeze','native_code_freeze']:verify_bindings(load('data/metadata/E689_'+n+'.json')['bindings'])
cfg=load('data/metadata/E689_preregistration.json');assert load('results/E689/v1/QUALIFICATION/summary.json')['status']=='COMPLETE';targets=load('results/E688/v1/INPUT/all_proper_power_targets.json');source=read('results/E660/v1/INPUT/source_type_powers.jsonl.gz');vocabs=sorted({s['vocabulary_view'] for s in source});groups=defaultdict(list)
for i,t in enumerate(targets):groups[t['cohort'],t['source_id'],t['representation']].append(i)
cells=[];words=[];roles=[]
for group,tids in sorted(groups.items()):
    for vocab in vocabs:
        for L in cfg['bounds']:
            cid=len(cells);wids=[]
            for tid in tids:
                t=targets[tid];p=t['power'];root=p['primitive_root'];distinct=sorted(set(root));wid=len(words);wids.append(wid);rids=[]
                for values in product(cfg['roles'],repeat=len(distinct)):
                    assignment=dict(zip(distinct,values,strict=True));params=nullable_parameters(root,p['maximal_exponent'],assignment,L);rid=len(roles);rids.append(rid);roles.append(dict(role_question_id=rid,word_question_id=wid,cell_id=cid,target_index=tid,vocabulary_view=vocab,parameters=params))
                words.append(dict(word_question_id=wid,cell_id=cid,target_index=tid,vocabulary_view=vocab,L=L,role_question_ids=rids))
            cells.append(dict(cell_id=cid,cohort=group[0],source_id=group[1],representation=group[2],vocabulary_view=vocab,L=L,word_question_ids=wids))
out=Path('results/E689/v1/INPUT');out.mkdir(exist_ok=False);savegz(out/'all_role_questions.jsonl.gz',roles);dump(out/'all_word_union_questions.json',words);dump(out/'all_family_cells.json',cells);dump(out/'all_targets_copy.json',targets);dump(out/'summary.json',dict(all_complete=True,proper_power_targets=len(targets),role_questions=len(roles),word_union_questions=len(words),family_cells=len(cells),source_resource_words=len(source),all_role_assignments_retained=True,no_global_roles_fitted=True));print(load(out/'summary.json'))
