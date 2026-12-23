from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1009_io as io
from tools.E1009_metadata_A import project as A
from tools.E1009_metadata_B import project as B
from tools.E1009_owned_inputs import bind,default_keys,source_rows
root=io.BASE+'/qualification/selection_v2';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def check(name,keys=None,records=None,expected=True):
 ds,profile=bind(root+'/'+name,keys,records);a,ar=A(ds['A'],profile);b,br=B(ds['B'],profile);assert a==b and ar==br and a['prediction_pass']is expected,name
 if expected:assert len(ar)==8 and a['selected_pair_count']==8 and a['payload_read_permission']=='CLOSED'and all(r['role']=='EXTERNAL_CONTROL_DEVELOPMENT_PILOT'and r['payload_read_permission']=='CLOSED'for r in ar)
 else:assert ar==[]and a['selected_pair_count']is None and a['role']is None
 cases.append(name);return a,ar
base,selected=check('positive')
_,again=check('extra_later_group_stems',default_keys()+[('Latin','character99','sample00'),('Latin','character99','sample01'),('Latin','character00','sample99')]);assert [{k:v for k,v in row.items()if k!='pair_record_index'}for row in again]==[{k:v for k,v in row.items()if k!='pair_record_index'}for row in selected]
check('empty',[],expected=False);check('absent_Latin',[('Other','character00','s0')],expected=False);check('Latin_case_not_repaired',[('latin',c,s)for a,c,s in default_keys()],expected=False)
check('three_groups',[k for k in default_keys()if k[1]!='character03'],expected=False)
check('insufficient_chosen_no_later_rescue',[k for k in default_keys()if k!=('Latin','character00','sample01')]+[('Latin','character99','sample00'),('Latin','character99','sample01')],expected=False)
r=source_rows(default_keys());dup=copy.deepcopy(r[0]);dup['member']['index']=8;r.insert(8,dup);check('nonunique_chosen_no_stem_rescue',records=r,expected=False)
keys=[('Latin',g,s)for g in ['a','b','e\u0301','é','z']for s in ['s1','s10','s2']];_,chosen=check('UTF8_lexical_no_normalization_or_numeric_sort',keys);assert [r['key'][1]for r in chosen[::2]]==['a','b','e\u0301','z']and [r['key'][2]for r in chosen[:2]]==['s1','s10']
paths=['tools/E1009_frame_A.py','tools/E1009_frame_B.py','tools/E1009_certificate_A.py','tools/E1009_certificate_B.py','tools/E1009_selector_A.py','tools/E1009_selector_B.py','tools/E1009_metadata_A.py','tools/E1009_metadata_B.py','tools/E1009_owned_inputs.py','tools/qualify_E1009_selection_OP_v2.py']
io.write(io.BASE+'/selection_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,no_actual_candidate_keys_or_payload_read=True,bindings={p:io.sha(p)for p in paths}));print('E1009 independent full certificates/fixed selection/closed-role checks PASS',len(cases))
