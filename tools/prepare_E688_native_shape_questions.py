from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path.cwd()))
from src.statistics.carry_copy_shapes import shape_parameters
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','qualification_freeze','native_code_freeze']:verify_bindings(load('data/metadata/E688_'+n+'.json')['bindings'])
assert load('results/E688/v1/QUALIFICATION/summary.json')['status']=='COMPLETE';native=read('results/E671/v1/INPUT/native_types.jsonl.gz');inventories=load('results/E687/v1/NATIVE/initial_unit_inventories.json');source=read('results/E660/v1/INPUT/source_type_powers.jsonl.gz');vocabularies=sorted({r['vocabulary_view'] for r in source});assert len(vocabularies)==6;groups=defaultdict(list);proper=[]
for i,r in enumerate(native):
    for rep in ['EVA_CODEPOINT','STA_FORMAL']:
        if r[rep+'_power']['maximal_exponent']>1:
            t=dict(parent_E671_row=i,E670_type_index=r['E670_type_index'],word=r['word'],cohort=r['cohort'],source_id=r['source_id'],representation=rep,power=r[rep+'_power'],occurrences=r['occurrences'],references=r['references']);groups[r['cohort'],r['source_id'],rep].append(t);proper.append(t)
questions=[];cells=[]
for inventory in inventories:
    cohort,sid,rep=(inventory[x] for x in ['cohort','source_id','representation']);members=groups[cohort,sid,rep];assert members
    for operator in [None]+[r['unit'] for r in inventory['inventory']['units']]:
        for vocab in vocabularies:
            for L in [1,2,4]:
                cellid=len(cells);ids=[]
                for t in members:
                    qid=len(questions);ids.append(qid);p=t['power'];params=shape_parameters(p['primitive_root'],p['maximal_exponent'],operator,L);questions.append(dict(question_id=qid,cell_id=cellid,target=t,vocabulary_view=vocab,parameters=params))
                cells.append(dict(cell_id=cellid,cohort=cohort,source_id=sid,representation=rep,operator=operator,vocabulary_view=vocab,L=L,question_ids=ids))
out=Path('results/E688/v1/INPUT');out.mkdir(exist_ok=False);savegz(out/'all_native_shape_questions.jsonl.gz',questions);dump(out/'all_operator_cells.json',cells);dump(out/'all_proper_power_targets.json',proper);dump(out/'summary.json',dict(all_complete=True,proper_power_type_representation_rows=len(proper),operator_cells=len(cells),shape_questions=len(questions),vocabularies=vocabularies,no_native_operator_or_word_selected=True,source_words=len(source)));print(load(out/'summary.json'))
