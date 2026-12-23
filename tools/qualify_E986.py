from pathlib import Path
import sys,copy,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E986_io as io
from tools.E986_tree_A import inspect_problem as A,verify_tree as VA
from tools.E986_tree_B import inspect_problem as B,verify_tree as VB
from tools.E986_qualification_helpers import make_tree,baseline,problem,inputs,fresh,API
from tools.E986_report import qualify as report_qualify
from tools.E986_view import project
from tools.E986_runtime import qualify as runtime
from tools.E986_driver import run
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
empty=make_tree([]);assert empty['sha']=='4b825dc642cb6eb9a060e54bf8d69288fbee4904'and VA(empty,empty['sha'],API)==VB(empty,empty['sha'],API)==([],1)
def test(name,tree=None,want=True,bad=False,edit=None):
 folder=root+'/case_'+str(len(cases)).zfill(3);p=problem(folder,tree)
 if edit:edit(p)
 values=[]
 for role,fn in [('A',A),('B',B)]:
  try:values.append(fn(copy.deepcopy(p),folder+'/'+role+'_diagnostics.json'))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError):values.append(None)
 assert values[0]==values[1],name
 if bad:assert values[0]is None,name
 else:assert values[0]is not None and values[0]['prediction_pass']is want,name
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return values[0]
test('baseline');test('missing literal',make_tree(baseline(True)),False)
test('Git directory sorting Unicode modes',make_tree(baseline()+[('a.b','100644',b'owned'),('a/file','100644',b'owned'),('é/file','100755',b'owned'),('e\u0301','120000',b'owned-target'),('submodule','160000',b'owned-commit'),('Empty','040000',None)]))
v=test('repeated same object ID',make_tree(baseline()+[('Copies/Casebook_norm','100644',b'owned cleaned norm')]));assert any(len(g['candidate_indices'])>1 for g in v['inventory']['blob_identity_groups'])
for alias in ['casebook_dip','Casebook_dip.txt','Casebook_dip ','CASEBOOK_DIP']:
 test('no alias '+alias,make_tree(baseline(True)+[('Inputs/'+alias,'100644',b'owned')]),False)
test('symlink not ordinary input',make_tree(baseline(True)+[('Inputs/Casebook_dip','120000',b'owned-target')]),False)
for n in [12,13]:
 # Total matching rows: baseline4 plus the constructed copies.
 tree=make_tree(baseline()+[(f'Copy_{i}/Casebook_norm','100644',b'owned copy')for i in range(n-4)]);v=test('candidate boundary '+str(n),tree);assert len(v['inventory']['candidates'])==n
 view=json.loads(project(dict(P0='PASS_SCOPED_PROVENANCE',P1=v['P1'],prediction_pass=v['prediction_pass'],projection=v)))['metadata'];assert len(view['candidate_rows'])==12 and view['omitted_candidate_rows']==n-12
for name,edit in [('extra spec',lambda p:p.update(extra=True)),('wrong version',lambda p:p.update(version='wrong')),('query repair',lambda p:p.update(query_basenames=['Casebook_diplomatic','Casebook_norm','Casebook_dip'])),('bool prefix',lambda p:p.update(human_candidate_prefix=True)),('larger prefix',lambda p:p.update(human_candidate_prefix=13)),('changed primary count',lambda p:p.update(primary_input_query_count=3)),('wrong expected bytes',lambda p:p.update(expected_source_bytes=1)),('bool bytes',lambda p:p.update(expected_source_bytes=True)),('wrong source SHA',lambda p:p['source'].update(sha256='0'*64)),('changed source URL',lambda p:p['source'].update(url='https://owned.invalid/')),('bad root ID',lambda p:p.update(root_tree_SHA1='z'*40)),('commit authentication',lambda p:p.update(reported_commit_link_not_freshly_authenticated=False)),('body follow',lambda p:p.update(no_commit_body_blob_or_source_code_follow=False)),('wrong anchor SHA',lambda p:p['anchors'][0].update(Git_blob_SHA1='0'*40)),('wrong anchor bytes',lambda p:p['anchors'][0].update(bytes=1)),('anchor order',lambda p:p.update(anchors=list(reversed(p['anchors']))))]:test(name,bad=True,edit=edit)
base=make_tree(baseline())
for name,change in [('truncated',lambda t:t.update(truncated=True)),('extra root',lambda t:t.update(extra=1)),('root URL',lambda t:t.update(url='https://owned.invalid/')),('duplicate path',lambda t:t['tree'].append(copy.deepcopy(t['tree'][0]))),('wrong node SHA',lambda t:t['tree'][0].update(sha='0'*40)),('bool size',lambda t:next(r for r in t['tree']if r['type']=='blob').update(size=True)),('unknown mode',lambda t:t['tree'][0].update(mode='0100644')),('wrong type',lambda t:t['tree'][0].update(type='unknown')),('wrong node URL',lambda t:t['tree'][0].update(url='https://owned.invalid/')),('missing parent',lambda t:t.update(tree=[r for r in t['tree']if r['path']!='Corpora'])),('dot path',lambda t:t['tree'][0].update(path='../owned')),('NULpath',lambda t:t['tree'][0].update(path='owned\0')),('long path',lambda t:t['tree'][0].update(path='x'*2049))]:
 t=copy.deepcopy(base);change(t);test(name,t,bad=True)
t=copy.deepcopy(base);r=next(r for r in t['tree']if r['path']=='Inputs/Casebook_dip');r['size']=999;v=test('nonanchor size remains API assertion',t);assert next(r for r in v['inventory']['candidates']if r['query_literal']=='Casebook_dip')['reported_size']==999
test('exact path scalar bound',make_tree(baseline()+[('x'*2048,'100644',b'owned')]))
for count in [4096,4097]:
 tree=make_tree(baseline()+[(f'Owned{i:04d}','100644',b'x')for i in range(count-9)]);assert len(tree['tree'])==count;test('entry count '+str(count),tree,bad=count>4096)
def source_bytes(p,raw):
 old=io.local(p['source']['path']);path=old.with_name('explicit_altered_owned_source.bin');path.open('xb').write(raw);p['source']['path']=path.relative_to(R).as_posix();p['source']['sha256']=hashlib.sha256(raw).hexdigest();p['expected_source_bytes']=len(raw)
def padded(p,n):
 raw=io.local(p['source']['path']).read_bytes();assert len(raw)<n;source_bytes(p,raw+b' '*(n-len(raw)))
test('exact entity cap',edit=lambda p:padded(p,1048576));test('entity cap exceeded',bad=True,edit=lambda p:padded(p,1048577))
for name,raw in [('bad UTF8',b'\xff'),('duplicate JSON',b'{"sha":1,"sha":2}'),('nonfinite JSON',b'{"sha":NaN}'),('BOM JSON',b'\xef\xbb\xbf{}'),('deep JSON',b'['*2000+b']'*2000)]:test(name,bad=True,edit=lambda p,raw=raw:source_bytes(p,raw))
assert json.loads(project(dict(P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_CONTRACT',prediction_pass=None,projection=None)))['metadata']is None
git_oracle=io.read(io.BASE+'/git_fixture_qualification.json');assert git_oracle['status']=='PASS'and git_oracle['actual_cached_tree_not_interpreted']and git_oracle['all_owned_children_ended']
rt=runtime();report=report_qualify();flows=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('nonpass',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];flows.append(kind)
partials=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(role+'_'+kind)
strict=[]
for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(raw)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E986_worker.py','producer',root+'/full_positive/source.json',root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['projection']['prediction_pass']is True
io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,known_empty_Git_tree_verified=True,installed_Git_oracle_SHA256=io.sha(io.BASE+'/git_fixture_qualification.json'),report_qualification=report,runtime_qualification=rt,fresh_full_outer_flows=flows,real_both_position_partial_controls=partials,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_only=True,actual_tree_not_JSON_interpreted=True,no_commit_or_blob_body_read=True,all_owned_children_ended=True))
print('E986 owned Git-tree/anchor/exact-candidate/report/process qualification PASS; actual metadata tree not interpreted.')
