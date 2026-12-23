from pathlib import Path
import sys,copy,hashlib,shutil
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
from tools.E960_identity_A import resolve as A,analyze as X
from tools.E960_identity_B import resolve as B,analyze as Y
from tools.E960_qualification_helpers import fixtures,fresh,OLD,NEW
from tools.E960_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);mapping=('old_commit,new_commit\n'+OLD+','+NEW+'\n').encode();mapcases=[]
def trial(name,raw,prefix='4205e51',refused=False,matches=1):
 vals=[]
 for fn in [A,B]:
  try:v=fn(raw,prefix)
  except(ValueError,UnicodeError,TypeError):v='REFUSED'
  vals.append(v)
 assert vals[0]==vals[1],name
 if refused:assert vals[0]=='REFUSED',name
 else:assert vals[0]!='REFUSED'and vals[0]['prefix_matches']==matches,name
 mapcases.append(dict(name=name,refused=refused,matches=None if refused else matches))
trial('exact old-to-new',mapping);trial('CRLF map',mapping.replace(b'\n',b'\r\n'));trial('no final newline',mapping[:-1]);trial('header only',b'old_commit,new_commit\n',matches=0);trial('unmatched',mapping,prefix='abcdef0',matches=0);trial('ambiguous prefix',mapping+('4205e51'+'3'*33+','+'4'*40+'\n').encode(),matches=2)
for name,raw in [('swapped header',mapping.replace(b'old_commit,new_commit',b'new_commit,old_commit')),('quoted header',mapping.replace(b'old_commit',b'"old_commit"',1)),('uppercase oid',mapping.replace(OLD.encode(),OLD.upper().encode())),('duplicate old',mapping+(OLD+','+'3'*40+'\n').encode()),('duplicate new',mapping+('4'*40+','+NEW+'\n').encode()),('extra column',mapping.replace(NEW.encode(),(NEW+',x').encode())),('short oid',mapping.replace(NEW.encode(),NEW[:-1].encode())),('long oid',mapping.replace(NEW.encode(),(NEW+'1').encode())),('bare CR',mapping[:-1]+b'\r'),('extra blank',mapping+b'\n'),('space',mapping.replace(NEW.encode(),(' '+NEW).encode())),('BOM',b'\xef\xbb\xbf'+mapping),('nonASCII',mapping+b'\xff'),('oversized',b'x'*(2**20+1))]:trial(name,raw,refused=True)
rows='old_commit,new_commit\n'+''.join(f'{i:040x},{i+1000:040x}\n'for i in range(491));trial('491 rows',rows.encode(),refused=True)
for name,prefix in [('bool prefix',True),('uppercase prefix','4205E51'),('short prefix','4205e5'),('long prefix','4205e511'),('bad prefix','zzzzzzz')]:trial(name,mapping,prefix,True)
flows=[];frames={}
for kind,P1,pred,current in [('positive','RECORDED_CODE_SNAPSHOT_MATCH',True,True),('mismatch','RECORDED_CODE_SNAPSHOT_MISMATCH',False,True),('current_changed','RECORDED_CODE_SNAPSHOT_MATCH',True,False),('CRLF_mismatch','RECORDED_CODE_SNAPSHOT_MISMATCH',False,True),('unmatched','NOT_READY_CONTRACT',None,None),('ambiguous','NOT_READY_CONTRACT',None,None),('malformed_map','NOT_READY_CONTRACT',None,None),('bad_split','NOT_READY_CONTRACT',None,None),('unknown_hash_path','NOT_READY_CONTRACT',None,None),('bad_hash','NOT_READY_CONTRACT',None,None),('artifact_link','NOT_READY_CONTRACT',None,None)]:
 stem=root+'/flow_'+kind;c=fixtures(stem,kind);fresh('build_E960_OP.py',['--owned-config',c['frame_config']],stem+'/prepare');fresh('final_E960.py',['--owned-config',c['final_config']],stem+'/compare');v=io.read(c['dest']);assert v['P0']=='PASS_SCOPED_PROVENANCE'and v['P1']==P1 and v['prediction_pass']is pred and v['all_owned_children_ended'],kind
 if v['analysis']is not None:
  assert v['analysis']['current_all_match']is current and v['analysis']['historical_execution_equivalence']==v['analysis']['parser_to_processed_cache_lineage']=='UNVERIFIED'
  assert X(c['frame'])==Y(c['frame'])==v['analysis']
  if pred is not None:assert v['analysis']['resolution']['selected']==dict(old_commit=OLD,new_commit=NEW)
 frames[kind]=c;flows.append(dict(kind=kind,frame=c['frame'],final=c['dest'],P1=P1,prediction_pass=pred))
corrupt=[]
def damaged(name,mut):
 original=io.local(frames['positive']['frame']).parent;dest=root+'/corrupt_'+name;io.local(dest).mkdir();f=io.read(frames['positive']['frame']);mut(f)
 for p in original.iterdir():
  if p.is_file()and p.name!='frame.json':shutil.copyfile(p,io.local(dest+'/'+p.name))
 io.write(dest+'/frame.json',f)
 for fn in [X,Y]:
  try:fn(dest+'/frame.json')
  except(ValueError,TypeError,UnicodeError,KeyError):pass
  else:raise AssertionError(name)
 corrupt.append(name)
for name,mut in [('unknown field',lambda f:f.update(extra=True)),('unknown code path',lambda f:f['code_paths'].__setitem__(0,'data/raw/never_open_native.txt')),('unknown binding',lambda f:f['bindings'].update({'../never_open_native.txt':'0'*64})),('wrong bound hash',lambda f:f['bindings'].update({'current_0.bin':'0'*64})),('bad version',lambda f:f.update(version='UNKNOWN')),('wrong mapped new',lambda f:f['resolution']['selected'].update(new_commit='f'*40)),('swapped map direction',lambda f:f['resolution']['selected'].update(old_commit=NEW,new_commit=OLD)),('unknown source status',lambda f:f.update(status='UNKNOWN'))]:damaged(name,mut)
partials=[]
for role in ['A','B']:
 for fault in ['failure','missing','deadline']:
  stem=root+'/partial_'+role+'_'+fault;io.local(stem).mkdir();v=run(frames['positive']['frame'],stem+'/run',stem+'/final.json','qualification',role,fault);assert v['P0']=='PARTIAL_REQUIRED_CODE_IDENTITY_ACTOR'and v['prediction_pass']is None and v['all_owned_children_ended'];partials.append(dict(role=role,fault=fault,final=stem+'/final.json'))
t=io.owned([io.WORKER,'-I','-S','-B','-c','print(1)'],root+'/success',5);io.write(root+'/success_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];strict=[]
for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(raw)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
io.write(io.BASE+'/qualification.json',dict(status='PASS',owned_fixtures_only=True,historical_repository_blob_retrievals=0,map_cases=mapcases,fresh_full_prepare_and_compare_flows=flows,corrupted_frame_refusals=corrupt,real_actor_partial_controls=partials,strict_JSON_refusals=strict,duplicate_final_key_refused=duplicate,standalone_success=True,all_owned_children_ended=True,no_processed_corpus_or_actual_code_comparison=True));print('E960 owned mapping/identity/full preparation-final and failure controls passed; no actual historical blobs.')
