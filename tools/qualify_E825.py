from pathlib import Path
import sys,copy,itertools,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E825_io as io,E825_model as p,E825_reference as q
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False)
b={'SYNTHETIC':True}
for page,(role,text) in p.PREMISES.items():b['page'+str(page)]=dict(PDF_page=page,view_status='COMPLETE',visible_literals=[dict(role=role,text=text,confidence='HIGH')],SYNTHETIC=True)
v=p.output(b);assert q.check(v,b);checks=[]
for i,ps in enumerate(itertools.product(*[[j for j in range(4) if j!=child] for child in [1,2,3]])):
 a=p.graph(ps);z=q.graph(ps);assert a==z and p.tree(a)==q.tree(a);checks.append('parent-assignment-'+str(i))
assert (v['assignment_count'],v['valid_tree_count'],v['invalid_graph_count'],v['source_matching_count'])==(27,16,11,1);checks.append('finite-domain-counts')
assert len(v['parent_mismatches'])==2 and v['parent_erasure_equal'];checks.append('root-star-and-erasure')
assert [n['is_local_carrier'] for n in v['source_graph']['nodes']]==[True,True,True,False];checks.append('relative-local-carrier-roles')
badgraphs=[]
for name in ['boolean-id','boolean-parent','wrong-slot','missing-node','missing-edge','duplicate-child','wrong-local-carrier','extra-field']:
 g=copy.deepcopy(v['source_graph'])
 if name=='boolean-id':g['nodes'][0]['id']=False
 elif name=='boolean-parent':g['edges'][0]['parent']=False
 elif name=='wrong-slot':g['edges'][0]['slot']='O'
 elif name=='missing-node':g['nodes'].pop()
 elif name=='missing-edge':g['edges'].pop()
 elif name=='duplicate-child':g['edges'][1]['child']=1
 elif name=='wrong-local-carrier':g['nodes'][1]['is_local_carrier']=False
 else:g['extra']=1
 badgraphs.append((name,g))
for name,g in badgraphs:assert not p.tree(g) and not q.tree(g);checks.append('malformed-graph-'+name)
bad=[]
for page in [29,30,32]:
 x=copy.deepcopy(b);x['page'+str(page)]['view_status']='TRUNCATED';bad.append(x)
 x=copy.deepcopy(b);x['page'+str(page)]['visible_literals'][0]['confidence']='MEDIUM';bad.append(x)
x=copy.deepcopy(b);x['page32']['visible_literals'].append(x['page32']['visible_literals'][0]);bad.append(x)
x=copy.deepcopy(b);x['page32']['visible_literals'][0]['text']='CHANGED';bad.append(x)
x=copy.deepcopy(b);del x['page29'];bad.append(x)
x=copy.deepcopy(b);x['page32']['PDF_page']=31;bad.append(x)
for n,x in enumerate(bad):
 for fun in [p.premises,q.source]:
  try:fun(x)
  except (ValueError,KeyError,TypeError):pass
  else:raise AssertionError('bad premise accepted')
 checks.append('malformed-source-'+str(n))
processes=[]
for name,code,timeout,rc,timed in [('success','print("ok")',10,0,False),('failure','raise SystemExit(7)',10,7,False),('timeout','import time;time.sleep(30)',.2,None,True)]:
 x=io.owned([io.BUNDLED,'-c',code],O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);processes.append(name)
stages=[]
for name in ['valid','bad-source','tampered-output']:
 stem=O+'/'+name;io.local(stem).mkdir();src=stem+'/source.json';out=stem+'/output.json';report=stem+'/check.json';io.write(src,bad[1] if name=='bad-source' else b)
 x=io.owned([io.BUNDLED,'-X','utf8','tools/E825_producer_child.py',src,out],stem+'/producer',30);io.write(stem+'/producer_supervisor.json',x);assert x['child_ended'] and not x['timeout']
 if name=='bad-source':assert x['returncode']!=0 and not io.local(out).exists();stages.append(name);continue
 assert x['returncode']==0
 if name=='tampered-output':
  z=io.read(out);io.write(stem+'/original_output.json',z);z['valid_tree_count']=27;io.local(out).write_bytes((json.dumps(z,indent=2)+'\n').encode())
 y=io.owned([io.BUNDLED,'-X','utf8','tools/E825_reference_child.py',src,out,report],stem+'/reference',30);io.write(stem+'/reference_supervisor.json',y);assert y['child_ended'] and not y['timeout'] and (y['returncode']==0)==(name=='valid');stages.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',check_count=len(checks),checks=checks,real_process_cases=processes,actual_subprocess_stages=stages,known_premises_copied_into_synthetic_fixture=True,no_actual_source_record_body_parsed=True));print(json.dumps(dict(status='PASS',checks=len(checks),real_process_cases=len(processes),actual_subprocess_stages=len(stages))))
