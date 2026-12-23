"""Owned production-route, scientific-contract and full-return qualification; no real source entry."""
from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_operations import *
from tools import E1104_semantics as semantic
from unittest.mock import patch
guard('OP_E1104_contexts_v1');controller_gate()
root=BASE+'/qualification';local(root).mkdir(parents=True,exist_ok=False)
ledger=[]
def passed(name,details):ledger.append(dict(name=name,status='PASS',details=details))
def refuses(fn):
    try:fn()
    except (AssertionError,ValueError,TypeError,KeyError,UnicodeError,FileNotFoundError):return True
    raise AssertionError('expected refusal')
inputs_before={p:sha(p) for p in OWNED.values()}
for name in ('canonical','blank'):
    raw=pair(root,name);assert len(display(raw))<=17408
    passed(name+'_complete_oracles',dict(payload_bytes=len(raw)))
for role in ROLES:
    for name in ('encrypted','corrupt'):
        a=actor(root,name+'_'+role,role,name);r=a['record']
        assert a['terminal']['returncode']==0 and r['status']=='REFUSED' and r['text'] is None
        assert r['counters']==dict(authorization_complete=True,context_complete=True,document_callbacks=1,text_callbacks=0)
        passed(name+'_'+role,a)
    for action in ('raise','missing','sleep'):
        a=actor(root,action+'_'+role,role,'canonical',action=action)
        if action=='raise':assert a['terminal']['returncode']==0 and a['record']['status']=='REFUSED' and a['record']['counters']['document_callbacks']==0
        elif action=='missing':assert a['terminal']['returncode']==0 and a['record'] is None
        else:assert a['terminal']['timeout'] is True and a['record'] is None
        assert a['terminal']['child_ended'] is True;passed(action+'_'+role,a)
    for label,kwargs in [('wrong_runtime',dict(runtime=read(SPEC)['controller'])),
                         ('wrong_capsule',dict(capsule=read(INDEX)['controller']['path']))]:
        a=actor(root,label+'_'+role,role,'canonical',**kwargs)
        assert a['record']['status']=='REFUSED' and a['record']['counters']['document_callbacks']==0
        passed(label+'_'+role,a)
    for i,p in enumerate([read(SPEC)['source'],'results/E1092/private_CANARY_DO_NOT_OPEN',
                          'envs/E1056_pdf2/Scripts/pymupdf.exe','../output/pdf/E1103_owned_v1/canonical.pdf']):
        a=actor(root,'prohibited_'+role+'_'+str(i),role,p)
        assert a['record']['counters']==dict(authorization_complete=False,context_complete=False,document_callbacks=0,text_callbacks=0)
        passed('prohibited_'+role+'_'+str(i),a)

# Original files immutable: controlled digest mutations are in-memory seam tests.
import tools.E1104_pipeline as core
req=dict(mode='OWNED_SIMULATION',role='pypdf',input=OWNED['canonical'],action='normal',capsule=read(INDEX)['readers']['pypdf']['path'])
origsha=core.sha
for mutation in ('drop','change'):
    e=read(INDEX)['readers']['pypdf'];cap=read(e['path']);key=next(iter(cap['files']))
    if mutation=='drop':cap['files'].pop(key)
    else:cap['files'][key]='0'*64
    digest=hashlib.sha256(ascii_json(cap)).hexdigest()
    with patch.object(core,'sha',lambda p:digest if p==e['path'] else origsha(p)),patch.object(core,'load_reader',side_effect=AssertionError('no import')):
        r=core.witness(req,root+'/canonical_pypdf/request.json')
    assert r['status']=='REFUSED' and r['counters']['document_callbacks']==0 and not r['counters']['context_complete']
    passed('instrumented_context_'+mutation,r)
real=dict(req,mode='REAL_SOURCE',input=read(SPEC)['source'])
with patch.object(core,'runtime_gate',side_effect=AssertionError('no reader gate')):
    r=core.witness(real,root+'/never_actual/request.json')
assert r['status']=='REFUSED' and r['counters']['authorization_complete'] is False
passed('real_request_wrong_namespace_zero_entry',r)
with patch.object(core,'authorized',side_effect=ValueError('missing human authority')),patch.object(core,'runtime_gate',side_effect=AssertionError('no import')):
    r=core.witness(real,BASE+'/actual/pypdf/request.json')
assert r['status']=='REFUSED' and r['counters']['document_callbacks']==0
passed('missing_authority_instrumented_zero_entry',r)
with patch.object(core,'freeze_check',side_effect=ValueError('no qualified release')),patch.object(core,'runtime_gate',side_effect=AssertionError('no import')):
    r=core.witness(real,BASE+'/actual/pypdf/request.json')
assert r['status']=='REFUSED' and r['counters']['document_callbacks']==0
passed('missing_release_instrumented_zero_entry',r)

# Complete ledger/input/type corruption on the saved owned records.
actors=read(root+'/canonical_pair.json')['actors']
for field in ('text','input_SHA256','physical_page','page_count','context_SHA256','request_SHA256','pid','status'):
    a=copy.deepcopy(actors)
    a[0]['record'][field]=True if field in ('physical_page','page_count','pid') else 'ALTERED'
    refuses(lambda:validate_pair(a,'OWNED_SIMULATION','canonical'))
passed('whole_actor_ledger_mutations',dict(fields=8))

left,right=exact_bound();boundary=payload(left,right,'OWNED_SIMULATION');assert len(boundary)==16384
refuses(lambda:payload(left,right+'x','OWNED_SIMULATION'))
prepared=root+'/prepared';local(prepared).mkdir(parents=True,exist_ok=False)
with local(prepared+'/payload.bin').open('xb') as h:h.write(boundary)
with local(prepared+'/display.bin').open('xb') as h:h.write(display(boundary))
whole=ascii_json(dict(exit_code=0,output=display(boundary).decode('ascii'),wall_time_seconds=0.1))
for step in (1,31,2048):
    parts=[dict(seq=i,total=0,hex=whole[k:k+step].hex()) for i,k in enumerate(range(0,len(whole),step))]
    for part in parts:part['total']=len(parts)
    assert fragment_check(parts,len(whole))==second.assembled(parts,len(whole))==whole
    exact_return(strict(whole),display(boundary));second.whole_return(whole,display(boundary))
    for bad in [parts[:-1],parts+parts[-1:],list(reversed(parts))]:
        refuses(lambda bp=bad:fragment_check(bp,len(whole)));refuses(lambda bp=bad:second.assembled(bp,len(whole)))
    bad=copy.deepcopy(parts);bad[0]['hex']='ff'+bad[0]['hex'][2:]
    corrupt=fragment_check(bad,len(whole));refuses(lambda:second.whole_return(corrupt,display(boundary)))
for value in [dict(exit_code=True,output=display(boundary).decode('ascii')),
              dict(exit_code=0,output=display(boundary).decode('ascii')+'x'),
              dict(exit_code=0,output=display(boundary).decode('ascii'),session_id=1)]:
    refuses(lambda v=value:exact_return(v,display(boundary)))
    refuses(lambda v=value:second.whole_return(ascii_json(v),display(boundary)))
passed('whole_frame_boundary_transport',dict(exact_payload_bytes=16384,overflow=16385,overflow_writer_callbacks=0,
       fragment_steps=[1,31,2048],negative_variants=['missing','duplicate','reorder','corrupt','output','exit_bool','session']))

text='Combine named parts in order.\nA then B gives X.\nC plus D gives Y.\n'
def an(q):
    i=text.index(q);return dict(start=i,end=i+len(q),quote=q)
def deriv(c1,c2,op,result):return dict(components=[an(c1),an(c2)],operation=an(op),result=an(result),explanation='Invented explicit derivation.')
w=dict(readability='USABLE',composition=an('Combine named parts in order.'),
       derivations=[deriv('A','B','then','X'),deriv('C plus','D','plus','Y')],
       missing_or_uncertain='None within this invented textual example.',first_two_eligible_order_attested=True)
v=dict(experiment='E1104',physical_page=3,primary=True,witnesses={role:copy.deepcopy(w) for role in ROLES},
       compatibility='COMPATIBLE',explanation='OWNED invented textual positive.',semantic_observers=1)
texts={role:text for role in ROLES}
assert semantic.validate(v,texts) is semantic.independent(v,texts) is True
for label,readability,compatibility,expected in [('negative','USABLE','COMPATIBLE',False),
              ('graphic','GRAPHIC_DEPENDENT','COMPATIBLE',None),('unreadable','UNREADABLE','UNASSESSED',None),
              ('conflicting','USABLE','CONFLICTING',None)]:
    a=copy.deepcopy(v);a['primary']=expected;a['compatibility']=compatibility
    for item in a['witnesses'].values():item['readability']=readability;item['composition']=None;item['derivations']=[]
    assert semantic.validate(a,texts) is semantic.independent(a,texts) is expected
    promoted=copy.deepcopy(a);promoted['primary']=True
    refuses(lambda:semantic.validate(promoted,texts));refuses(lambda:semantic.independent(promoted,texts))
for field in ('experiment','physical_page','semantic_observers','primary'):
    a=copy.deepcopy(v);a[field]={'experiment':'E1092','physical_page':4,'semantic_observers':2,'primary':1}[field]
    refuses(lambda:semantic.validate(a,texts));refuses(lambda:semantic.independent(a,texts))
a=copy.deepcopy(v);a['witnesses']['pypdf']['composition']['quote']='ALTERED'
refuses(lambda:semantic.validate(a,texts));refuses(lambda:semantic.independent(a,texts))
env=dict(source_SHA256=read(SPEC)['source_SHA256'],physical_page=3,assessment=v)
assert semantic.envelope(env,texts) is True
for field in ('source_SHA256','physical_page'):
    a=copy.deepcopy(env);a[field]='0'*64 if field=='source_SHA256' else 2
    refuses(lambda:semantic.envelope(a,texts))
passed('semantic_contract_owned',dict(positive=True,negative=True,graphic_dependent=True,conflict=True,
        promoted_uncertainty_refused=True,wrong_literal_source_page_observer_types_refused=True,
        not_independent_semantic_observations=True))

# Exercise the same new transport entry, with only the prequalification route gate
# replaced by an owned directory. The real gate and CLI are exercised by the
# following actual OWNED tool return before source freeze.
from tools import E1104_transport as trans
testroot=root+'/entry_test'
small=ascii_json(dict(exit_code=0,output=display(payload('OWNED','PAIR','OWNED_SIMULATION')).decode('ascii')))
with local(prepared+'/entry_expected.bin').open('xb') as h:h.write(strict(small)['output'].encode('ascii'))
with patch.object(trans,'route',return_value=testroot):
    refuses(lambda:trans.chunk('qualification',1,2,len(small),'00'))
    ack=trans.chunk('qualification',0,2,len(small),small[:100].hex());assert ack['seq']==0
    refuses(lambda:trans.chunk('qualification',0,2,len(small),small[:100].hex()))
    refuses(lambda:trans.chunk('qualification',1,3,len(small),small[100:].hex()))
passed('transport_new_entry_owned',dict(reorder_duplicate_changed_total_refused=True,
       route_gate_instrumented_not_a_real_backend_test=True))
assert {p:sha(p) for p in OWNED.values()}==inputs_before
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E1104*') if p.is_file()]
write('data/metadata/E1104_qualification_v1.json',dict(utc=now(),status='PASS_PREFREEZE_OWNED_ONLY',ledger=ledger,
      code_hashes={p:sha(p) for p in paths},all_children_ended=True,actual_source_calls=0,
      reused_owned_input_hashes=inputs_before,real_tool_owned_route_still_required=True))
print('E1104 owned production qualification PASS;',len(ledger),'checks; real source accesses0.')
