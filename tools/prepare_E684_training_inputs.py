from pathlib import Path
from hashlib import sha256
import sys,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from src.statistics.answer_count_projection import project_string
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','training_code_freeze']:verify_bindings(load('data/metadata/E684_'+n+'.json')['bindings'])
check_guard('E684_EXACT_PRIOR_QUALIFICATION');cfg=load('data/metadata/E684_preregistration.json');alignment,=read('results/E674/v1/SOURCE/source_alignment.jsonl.gz');pairs=[p for p in alignment['candidate_pairs'] if p['pair_role']=='BODY_FORMAT_CORRESPONDENCE_CANDIDATE'];assert len(pairs)==1769;mask=[]
for i,p in enumerate(pairs):
    page=int(p['page_id']);assert 1<=page<=105;role='MODEL_TRAIN_EARLIER_ANSWER' if 1<=page<=73 else 'MODEL_PROBE_LATER_PAGES';mask.append(dict(row_index=i,parent_pair=p,page_id=page,model_role=role,whole_work_role='AUTHENTIC_CIPHER_CONTROL_DEVELOPMENT_ENTIRE_WORK',designer_exposed_not_blind=True))
train=[];skipped=0;total=0
with gzip.open('results/E675/v1/INPUT/all_body_pair_count_ledger.jsonl.gz','rb') as handle:
    for i,blob in enumerate(handle):
        assert i<len(mask);total+=1;mask[i]['target_row_blob_sha256']=sha256(blob).hexdigest()
        if mask[i]['model_role']=='MODEL_PROBE_LATER_PAGES':skipped+=1;mask[i]['target_parsed_by_training_stage']=False;continue
        record=json.loads(blob);assert record['row_index']==i and record['parent_pair']==pairs[i];text=record['answer_views'][cfg['answer_view']]['projected_text'];train.append(dict(row_index=i,parent_pair=pairs[i],page_id=int(pairs[i]['page_id']),projected_training_text=text,view=cfg['answer_view'],target_row_blob_sha256=sha256(blob).hexdigest()));mask[i]['target_parsed_by_training_stage']=True
assert total==1769 and len(train)+skipped==1769;key=load('results/E683/v1/SOURCE/supplied_code_relation.json');source_alphabet=sorted({c for values in key.values() for v in values if v['kind']=='LETTER_OR_CHUNK' for c in project_string(v['value'],cfg['answer_view'])});out=Path('results/E684/v1/TRAIN_INPUT');out.mkdir(exist_ok=False);dump(out/'all_source_row_roles.json',mask);savegz(out/'selected_training_rows.jsonl.gz',train);dump(out/'source_supplied_alphabet.json',source_alphabet);dump(out/'summary.json',dict(all_complete=True,body_rows=1769,parsed_training_rows=len(train),unparsed_probe_rows=skipped,training_page_ids=[1,73],probe_page_ids=[74,105],training_characters=sum(len(r['projected_training_text']) for r in train),source_candidate_alphabet=source_alphabet,probe_letters_not_used=True,not_blind_project_validation=True));print(load(out/'summary.json'))
