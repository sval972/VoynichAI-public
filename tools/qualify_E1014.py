from pathlib import Path
import sys,copy,gzip,hashlib,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1014_io as io
from tools.E1014_query_A import query as A
from tools.E1014_query_B import query as B
from tools.E1014_owned_fixtures import node,nodes_to_rows,fixture,ROOT
from tools.E1014_driver import run
Q=io.BASE+'/qualification/v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);cases=[]
 ordinary=node('owned_stroke.py');shared=node('other_stroke.py');shared['sha']=ordinary['sha'];shared['url']=ordinary['url']
 definitions=[('one',[ordinary],True),('zero',[node('owned.py')],False),('multiple',[ordinary,node('other_stroke.py')],False),('case',[node('owned_Stroke.py')],False),('extension',[node('owned_stroke.PY')],False),('path_only',[node('stroke',kind='tree',mode='040000'),node('stroke/owned.py')],False),('directory',[node('owned_stroke.py',kind='tree',mode='040000')],False),('symlink',[node('owned_stroke.py',mode='120000')],False),('zero_size',[node('owned_stroke.py',size=0)],False),('Unicode_distinct',[node('é_stroke.py'),node('é_stroke.py')],False),('same_object_distinct',[ordinary,shared],False),('source_order',[node('owned.py'),ordinary],True),('exact20',[node('owned_stroke_'+str(i)+'.py') for i in range(20)],False),('over20',[node('owned_stroke_'+str(i)+'.py') for i in range(21)],None)]
 descriptors={}
 for name,nodes,expected in definitions:
  rows=nodes_to_rows(nodes);d=fixture(Q+'/'+name,rows);descriptors[name]=d;a=A(d,ROOT,len(rows));b=B(d,ROOT,len(rows));assert a==b and a[0]['primary'] is expected,name;assert len(a[1])==len(rows);cases.append(dict(name=name,primary=expected,pass_check=True))
 good=nodes_to_rows([ordinary]);bad=[]
 for name,mutator in [('missing_size',lambda x:(x.update(size_present=False,reported_size=None),x['field_presence'].remove('size'))),('negative_size',lambda x:x.update(reported_size=-1)),('boolean_size',lambda x:x.update(reported_size=True)),('bad_index',lambda x:x.update(index=True)),('extra_field',lambda x:x.update(owned_extra=True)),('parent_missing',lambda x:x.update(path='missing/owned_stroke.py'))]:
  rows=copy.deepcopy(good);mutator(rows[0]);bad.append((name,fixture(Q+'/'+name,rows)))
 def variant(name,body,receipt_changes=None):
  root=Q+'/'+name;io.local(root).mkdir();path=root+'/nodes.gz';io.local(path).open('xb').write(body);receipt=io.read(descriptors['one']['receipt']);receipt.update(compressed_bytes=len(body),compressed_SHA256=io.sha(path));receipt.update(receipt_changes or {});rp=root+'/receipt.json';io.write(rp,receipt);return dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp))
 source=io.local(descriptors['one']['path']).read_bytes()
 bad.extend([('truncated',variant('truncated',source[:-1])),('trailing',variant('trailing',source+b'X')),('second_empty',variant('second_empty',source+gzip.compress(b'',mtime=0))),('first_empty',variant('first_empty',gzip.compress(b'',mtime=0)+source)),('CRC',variant('CRC',source[:-8]+bytes([source[-8]^1])+source[-7:])),('row_count',variant('row_count',source,dict(rows=2))),('decoded_hash',variant('decoded_hash',source,dict(decoded_SHA256='0'*64))),('declared_bound',variant('declared_bound',source,dict(decoded_bytes=4*2**20+1))),('inflate_bound',variant('inflate_bound',gzip.compress(b'X'*(4*2**20+1),mtime=0)))])
 pretty=(__import__('json').dumps(good[0],sort_keys=True)+'\n').encode('ascii');bad.append(('noncanonical',variant('noncanonical',gzip.compress(pretty,mtime=0),dict(decoded_bytes=len(pretty),decoded_SHA256=hashlib.sha256(pretty).hexdigest()))))
 for name,d in bad:
  for reader in [A,B]:
   try:reader(d,ROOT,1);raise RuntimeError('bad source accepted:'+name)
   except (AssertionError,ValueError,OSError,EOFError,TypeError,KeyError,zlib.error):pass
  cases.append(dict(name=name,primary=None,pass_check=True))
 process=[]
 for n,(role,fault) in enumerate([(None,None)]+[(r,f) for r in ['A','B'] for f in ['failure','missing','deadline','disagreement','ledger_mutation','ledger_truncation','file_missing','file_mutation','input_mutation']]):
  root=Q+'/process/'+str(n);io.local(root).mkdir(parents=True);inputs={r:fixture(root+'/'+r,good) for r in ['A','B']};config=root+'/config.json';io.write(config,dict(inputs=inputs,root=ROOT,expected_rows=1,faults={} if role is None else {role:fault}));audit=run(config,root+'/run',True);io.write(root+'/audit.json',audit)
  if role is None:assert audit['prediction_pass'] is True and audit['complete_classification_ledgers_identical'] is True
  else:assert audit['prediction_pass'] is None and audit['projection'] is None,(role,fault,audit['P0'])
  assert audit['all_owned_children_ended'];process.append(dict(role=role,fault=fault,pass_check=True))
 # A complete corrupt gzip pipeline must remain an agreed unknown, not False.
 root=Q+'/corrupt_pipeline';io.local(root).mkdir();config=root+'/config.json';io.write(config,dict(inputs={r:dict(bad[6][1]) for r in ['A','B']},root=ROOT,expected_rows=1));audit=run(config,root+'/run',True);io.write(root+'/audit.json',audit);assert audit['P0']=='PASS_SCOPED_PROVENANCE' and audit['prediction_pass'] is None
 paths=['tools/E1014_io.py','tools/E1014_query_A.py','tools/E1014_query_B.py','tools/E1014_worker.py','tools/E1014_driver.py','tools/E1014_owned_fixtures.py','tools/qualify_E1014.py','tools/E1005_tree_frame_A.py','tools/E1005_tree_frame_B.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E991_ledger_io.py','tools/E1010_process_tree_v2.py']
 io.write('data/metadata/E1014_qualification.json',dict(utc=io.now(),status='PASS',source_selector_cases=cases,process_cases=process,corrupt_pipeline_unknown=True,actual_candidate_queries=0,bindings={p:io.sha(p) for p in paths}));print('E1014 owned literal-selector/frame/process checks PASS; actual new names not selected/displayed.')
if __name__=='__main__':main()
