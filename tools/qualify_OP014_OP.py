from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP014_io as io
from tools.OP014_contract import IDS,SIDES,owned,blank,controlled_entry
from tools.OP014_validator_A import pair as A
from tools.OP014_validator_B import pair as B
from tools.OP014_builder import build,source_metadata,FILES
assert io.verify(io.OWNED);root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);ledger=[]
def add(records,want,refuse=False,name='owned'):
    results=[]
    for fn in [A,B]:
        try:r=controlled_entry('OWNED_SIMULATION',lambda:fn(records));ok=True
        except Exception:r=None;ok=False
        results.append((ok,r))
    assert results[0]==results[1] and results[0][0] is (not refuse)
    if not refuse:assert results[0][1]['primary'] is want and results[0][1]['actual_human_reviewers']==results[0][1]['source_image_views']==0 and len(results[0][1]['case_rows'])==6
    ledger.append(dict(name=name,expected_primary=want,expected_refusal=refuse,validator_A=results[0],validator_B=results[1]))
base=[owned('A'),owned('B')];add(base,True,name='all_owned_certified');add([blank('A'),blank('B')],None,name='blanks_not_observations')
for field,value in [('identifiable_target','no'),('identifiable_target','uncertain'),('whole_form_support','incomplete'),('whole_form_support','uncertain'),('border_ownership','mixed'),('border_ownership','uncertain')]:
    z=copy.deepcopy(base);z[1]['responses'][2][field]=value;add(z,False,name='noncert_'+field+'_'+value)
z=copy.deepcopy(base);z[0]['responses'][5]['side_target_contact']['left']='uncertain';add(z,False,name='side_uncertain')
z=copy.deepcopy(base);row=z[0]['responses'][0];row.update(response_status='refused',identifiable_target=None,whole_form_support=None,border_ownership=None,side_target_contact={s:None for s in SIDES},notes='OWNED REFUSAL, NOT HUMAN');add(z,None,name='refused_required_case')
z=copy.deepcopy(base);z[0]['responses'][0]=blank('A')['responses'][0];add(z,None,name='unanswered_required_case')
for key,val in [('old_results_seen',True),('other_responses_seen',True),('independent_response_attestation',False),('independent_response_attestation',None),('prior_familiarity','other_or_uncertain'),('prior_familiarity','previous_results_seen')]:
    z=copy.deepcopy(base);z[0][key]=val;add(z,None,name='ineligible_'+key+'_'+str(val))
z=copy.deepcopy(base);z[0]['prior_familiarity']='source_known';add(z,True,name='familiarity_disclosed_not_claimed_blind')
mutations=[('missing_case',lambda z:z[0]['responses'].pop()),('extra_case',lambda z:z[0]['responses'].append(copy.deepcopy(z[0]['responses'][0]))),('reordered',lambda z:z[0]['responses'].reverse()),('duplicate_case',lambda z:z[0]['responses'][1].update(case_id=IDS[0])),('duplicate_code',lambda z:z[1].update(reviewer_code=z[0]['reviewer_code'])),('human_flag',lambda z:z[0].update(human_observation=True)),('real_kind',lambda z:z[0].update(record_kind='REAL_RESPONSE')),('real_status',lambda z:z[0].update(collection_status='OPEN_FOR_COLLECTION')),('count_bool',lambda z:z[0].update(reviewer_count=False)),('wrong_source',lambda z:z[0].update(source_SHA256='0'*64)),('extra_field',lambda z:z[0].update(language='UNADMITTED')),('case_extra',lambda z:z[0]['responses'][0].update(expected_answer='NO')),('missing_side',lambda z:z[0]['responses'][0]['side_target_contact'].pop('left')),('bool_flag_alias',lambda z:z[0].update(old_results_seen=0)),('bad_category',lambda z:z[0]['responses'][0].update(whole_form_support='PASS')),('long_notes',lambda z:z[0]['responses'][0].update(notes='x'*2049)),('surrogate_notes',lambda z:z[0]['responses'][0].update(notes='\ud800')),('nonUTC',lambda z:z[0].update(review_UTC='2026-10-23T00:00:00')),('wrong_slot',lambda z:z[0].update(slot='B'))]
for name,change in mutations:
    z=copy.deepcopy(base);change(z);add(z,None,True,name)
entries=[]
for mode in ['REAL_RESPONSE','REAL_COLLECTION',None,True]:
    try:controlled_entry(mode,lambda:entries.append(mode));ok=True
    except Exception:ok=False
    assert not ok and not entries
for path in ['research/independent_physical_review/v1/reviewer_packet/reference_page.png','results/E807/v1/render/pages/page-13.png','data/raw/OWNED_DO_NOT_OPEN.pdf']:
    try:io.permitted(path);ok=True
    except Exception:ok=False
    assert not ok
before=source_metadata();result=build(root+'/complete_draft');assert result['reviewer_count']==result['source_views']==0 and source_metadata()==before
for slot in ['A','B']:
    p=root+'/complete_draft/reviewer_'+slot+'_blank.json';assert io.read(p)==blank(slot)
add([io.read(root+'/complete_draft/reviewer_A_blank.json'),io.read(root+'/complete_draft/reviewer_B_blank.json')],None,name='saved_read_blank_pair')
io.write(root+'/complete_owned_case_ledger.json',dict(utc=io.now(),records_are_invented_only=True,real_reviewers=0,real_responses=0,source_image_accesses=0,all_cases=ledger,real_entry_refusal_cases=4,reference_string_preopen_refusals=3,controlled_callback_entries=0,full_draft_build_and_blank_reread=True))
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*OP014*.py')]+[io.OWNED,io.PROFILE,root+'/complete_owned_case_ledger.json']+[p.relative_to(R).as_posix() for p in io.local(root+'/complete_draft').iterdir()];io.write('data/metadata/OP014_qualification_v1.json',dict(utc=io.now(),status='PASS',paired_schema_gate_cases=len(ledger),real_entry_refusals=4,reference_string_preopen_refusals=3,full_local_draft_and_blank_roundtrip=True,actual_human_reviewers=0,source_image_accesses=0,source_views=0,bindings={p:io.sha(p) for p in sorted(paths)}));print('OP014 local draft/independent owned validators/full blank persistence PASS',len(ledger),'cases; real entry/source-image access refused; no human evidence.')
