from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E932_io as io
from tools.E932_owned_fixtures import jpeg,segment,make
from tools.E932_producer import header as HA,probe as PA,evaluate as A
from tools.E932_reference import header as HB,probe as PB,evaluate as B
from tools.E932_audit import assess
from tools.E932_outer import drive
from tools.E918_controller import pack
io.guard('OP_E932_registration_v1');root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False)
for p in (R/'tools').glob('*E932*.py'):ast.parse(p.read_text(encoding='utf8'))
headers=[]
def headcase(name,b,ok):
 values=[]
 for fn in [HA,HB]:
  try:v=fn(b)
  except ValueError:v=None
  assert(v is not None)is ok,name;values.append(v)
 assert values[0]==values[1],name;headers.append(dict(name=name,accepted=ok))
base=jpeg();headcase('baseline_color',base,True);headcase('progressive_color',jpeg(kind=0xc2),True);headcase('grayscale',jpeg(channels=1),True)
headcase('APP_before_frame',base[:2]+segment(0xe0,b'owned')+base[2:],True);headcase('marker_fill',base[:2]+b'\xff'+base[2:],True)
for name,b in [('empty',b''),('SOI_only',b'\xff\xd8'),('bad_start',b'xx'+base[2:]),('EOI_before_SOS',b'\xff\xd8\xff\xd9'),('no_marker',base[:2]+b'x'+base[2:]),('truncated_length',b'\xff\xd8\xff\xe0\x00'),('short_length',b'\xff\xd8\xff\xe0\x00\x01'),('segment_overrun',b'\xff\xd8\xff\xe0\x01\x00abc'),('missing_SOS',base[:21]),('duplicate_SOF',base[:21]+base[2:]),('unsupported_SOF',jpeg(kind=0xc1)),('zero_width',jpeg(w=0)),('oversize_width',jpeg(w=10001)),('bad_components',jpeg(channels=2)),('scan_before_frame',b'\xff\xd8'+segment(0xda,b'\x01\x01\x00\x00\x3f\x00')),('header_cap',b'\xff\xd8'+segment(0xe0,b'x'*65531)+base[2:]),('stuffed_marker_before_scan',b'\xff\xd8\xff\x00'+base[2:]),('restart_before_scan',b'\xff\xd8\xff\xd0'+base[2:]),('truncated_marker',b'\xff\xd8\xff')]:headcase(name,b,False)
models=[];fresh=[]
def entry(name,mut=None,raw=None,absent=False,probe='',want=True,fault_role='',fault_kind=''):
 source,case,data=make(root,name,mut,raw,absent,probe);out=root+'/'+name+'/run';dest=root+'/'+name+'/final.json'
 if not probe and not fault_role:
  ea=PA(io.local(case['entity_path']));eb=PB(io.local(case['entity_path']));assert ea==eb
  a=A(data,case,case['metadata_SHA256'],ea);b=B(data,case,case['metadata_SHA256'],eb);assert a==b and a['prediction_pass']is want,name
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E932_final_driver.py',source,out,dest,'qualification',fault_role,fault_kind]
 t=drive(command,root+'/'+name+'/controller',60);assert t['returncode']==0 and t['child_ended']and not t['timeout'],name
 result=io.read(dest);assert result['all_owned_children_ended'];fresh.append(dict(name=name,path=dest,P0=result['P0'],P1=result['P1'],prediction=result['prediction_pass']))
 if probe:assert result['P0']=='NOT_READY_TECHNICAL_GATE'and result['P1']=='POST_HOOK_DENIAL'and result['prediction_pass']is None
 elif fault_role:assert result['P0']=='PARTIAL_REQUIRED_SOURCE_ACTOR'and result['prediction_pass']is None and len(result['actors'])==(1 if fault_role=='A'else 2)
 else:assert result['P0']=='PASS_SCOPED_PROVENANCE'and result['prediction_pass']is want;models.append(name)
 return result,case
positive,case=entry('valid_complete_fresh_import_path')
entry('progressive',raw=jpeg(kind=0xc2));entry('gray',raw=jpeg(channels=1))
changes=[
 ('protected_owner',lambda d,e:d['split'][e['group']].update(split='test')),
 ('duplicate_owner',lambda d,e:d['split'].update(other=dict(split='train',pages=[e['page']]))),
 ('duplicate_page',lambda d,e:d['split'][e['group']]['pages'].append(e['page'])),
 ('missing_owner',lambda d,e:d['split'][e['group']].update(pages=[])),
 ('duplicate_canvas',lambda d,e:d['canvases']['canvases'].append(copy.deepcopy(d['canvases']['canvases'][0]))),
 ('missing_canvas',lambda d,e:d['canvases'].update(canvases=[])),
 ('wrong_label',lambda d,e:d['canvases']['canvases'][0].update(label={'none':['wrong']})),
 ('wrong_frame',lambda d,e:d['canvases']['canvases'][0].update(canvas_id='wrong')),
 ('wrong_image_URL',lambda d,e:d['canvases']['canvases'][0]['images'][0].update(id='wrong')),
 ('wrong_dimensions',lambda d,e:d['canvases']['canvases'][0].update(width=9)),
 ('float_dimensions',lambda d,e:d['canvases']['canvases'][0].update(width=8.0)),
 ('duplicate_acquisition',lambda d,e:d['acquisition']['images'].append(copy.deepcopy(d['acquisition']['images'][0]))),
 ('wrong_acquisition_hash',lambda d,e:d['acquisition']['images'][0].update(sha256='a'*64)),
 ('wrong_acquisition_size',lambda d,e:d['acquisition']['images'][0].update(bytes=1)),
 ('wrong_attempt_URL',lambda d,e:d['acquisition']['images'][0]['attempts'][0].update(resolved_url='other')),
 ('wrong_attempt_status',lambda d,e:d['acquisition']['images'][0]['attempts'][0].update(status=404)),
 ('invented_rights',lambda d,e:d['canvases'].update(rights='invented')),
 ('missing_priming',lambda d,e:d['exposure'].update(viewed_main_pages=[])),
 ('not_all_old_TRAIN',lambda d,e:d['exposure'].update(all_selected_main_pages_training=False)),
 ('different_old_mask',lambda d,e:d['exposure']['viewing_envelopes'].update({e['page']:[0,0,2,2]})),
 ('ineligible_group',lambda d,e:d['eligibility'][0].update(eligible_train=False)),
 ('documentary_excluded',lambda d,e:d['eligibility'][0].update(documentary_excluded=True,exclusion_reasons=['owned'])),
 ('promoted_old_fivefold',lambda d,e:d['summary'].update(joint_readiness_pass=True)),
 ('bool_fold_count',lambda d,e:d['summary']['eligible_fold_support'].update({'0':False})),
 ('changed_original_support',lambda d,e:d['summary'].update(eligible_train_groups=['fixture'])),
 ('unknown_exposure_erased',lambda d,e:d['notice'].update(unlocated_examples_remain_unreconciled=False)),
 ('known_reserved_target',lambda d,e:d['notice']['conditional_reserved_groups'].append(dict(group=e['group']))),
 ('expected_checksum_wrong',lambda d,e:(e.update(SHA256='0'*64),d['acquisition']['images'][0].update(sha256='0'*64))),
 ('bool_mask',lambda d,e:e['mask'].__setitem__(0,True))]
for name,mut in changes:entry(name,mut=mut,want=False)
entry('absent_entity',absent=True,want=False);entry('LFS_pointer_not_entity',raw=b'version https://git-lfs.github.com/spec/v1\noid sha256:owned\nsize 1\n',want=False);entry('bad_header',raw=b'owned not JPEG',want=False)
audit_controls=[]
for probe in ['foreign_read','foreign_write','cache','listing','network','process']:
 a,c=entry('audit_'+probe,probe=probe);assert all(io.read(x['result'])['post_hook_denials']for x in a['actors']);audit_controls.append(probe)
partial=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  a,c=entry('partial_'+role+'_'+kind,fault_role=role,fault_kind=kind);assert not io.local(a['actors'][-1]['result']).exists();partial.append(role+'_'+kind)
corrupt=[];actors=[io.read(x['result'])for x in positive['actors']]
for name,mut in [('physical_promotion',lambda x:x[0]['result'].update(leaf_boundary='VERIFIED')),('erased_read_trace',lambda x:x[0].update(admitted_project_reads=[])),('wrong_impl_hash',lambda x:x[0].update(implementation_SHA256='0'*64)),('wrong_role',lambda x:x[0].update(role='B')),('changed_check',lambda x:x[0]['result']['checks'].update(entity_available=False))]:
 x=copy.deepcopy(actors);mut(x)
 try:r=assess(case,x)
 except(ValueError,KeyError,TypeError):corrupt.append(name)
 else:assert r['P0']=='NOT_READY_TECHNICAL_GATE'and r['prediction_pass']is None;corrupt.append(name)
strict=[]
for name,b in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('utf8',bytes([255]))]:
 try:io.decode(b)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
try:pack([('analysis',{}),('analysis',{})])
except ValueError:strict.append('duplicate_final_key')
else:raise AssertionError('outer key')
# Outer boundary controls are real owned children; no source or target inputs.
outer=[]
for kind in ['failure','missing','deadline']:
 t=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E932_control_worker.py',kind],root+'/outer_'+kind,.1 if kind=='deadline'else 60);assert t['child_ended']and(t['returncode']==7 if kind=='failure'else t['returncode']==0 if kind=='missing'else t['timeout']);outer.append(kind)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',owned_marker_fixtures_not_entropy_decoder_truth=True,header_cases=headers,known_metadata_cases=models,fresh_full_final_entries=fresh,audit_negative_controls=audit_controls,real_actor_partial_controls=partial,outer_controls=outer,auditor_corruption_controls=corrupt,strict_refusals=strict,both_full_fresh_post_hook_import_paths_qualified=True,all_owned_children_ended=True,no_actual_image_entity_or_source_metadata_semantics=True))
print('E932 source-free complete fresh import/metadata/header/fullfinal/denial/partial qualification PASS; actual f80r unopened.')
