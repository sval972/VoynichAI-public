from pathlib import Path
import sys,copy,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E823_io as io,E823_model as p,E823_reference as q
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False)
o=dict(SYNTHETIC=True,PDF_page=25,view_status='COMPLETE',visible_literals=[dict(role=k,text=t,confidence='HIGH') for k,t in p.TEXTS.items()])
checks=[];v=p.output(o);assert q.check(v,o);assert [r['span'] for r in v['cases']]==[[1,3],[2,4],[1,3],[1,3]];checks.append('exact-four-spans')
assert v==q.derive(q.source_rows(o)) and not v['cluster_only_function_possible'] and v['distinct_required_outputs']==2;checks.append('conflicting-relation')
for value in ['u','i']:
 rows=copy.deepcopy(v['cases'])
 for r in rows:r['required_vowel']=value
 a=p.certificate(rows);b=q.derive(rows);assert a==b and a['cluster_only_function_possible'] and a['conflicting_pair'] is None;checks.append('synthetic-single-valued-'+value)
bad=[]
for key,value in [('PDF_page',24),('PDF_page',True),('view_status','TRUNCATED'),('visible_literals',[])]:
 x=copy.deepcopy(o);x[key]=value;bad.append(x)
for key,value in [('confidence','MEDIUM'),('role','OTHER'),('text',p.TEXTS['SOURCE_UI_U_DOMINANT_CASE'].replace('suite','Suite'))]:
 x=copy.deepcopy(o);x['visible_literals'][0][key]=value;bad.append(x)
x=copy.deepcopy(o);x['visible_literals'].append(x['visible_literals'][0]);bad.append(x)
for i,x in enumerate(bad):
 for fun in [p.cases,q.source_rows]:
  try:fun(x)
  except (ValueError,KeyError,TypeError):pass
  else:raise AssertionError('invalid premise accepted')
 checks.append('invalid-premise-'+str(i))
for i,r in enumerate(v['cases']):
 for field,value in [('span',[True,3]),('span',[0,1]),('required_vowel','a'),('literal_index',False)]:
  x=copy.deepcopy(v['cases']);x[i][field]=value
  try:p.certificate(x)
  except ValueError:pass
  else:raise AssertionError('bad supplied case')
  checks.append('case-schema-'+str(i)+'-'+field+str(value))
processes=[]
for name,code,timeout,rc,timed in [('success','print("ok")',10,0,False),('failure','raise SystemExit(7)',10,7,False),('timeout','import time;time.sleep(30)',.2,None,True)]:
 x=io.owned([io.BUNDLED,'-c',code],O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);processes.append(name)
stages=[]
for name in ['valid','bad-source','tampered-output']:
 stem=O+'/'+name;io.local(stem).mkdir();src=stem+'/source.json';out=stem+'/output.json';report=stem+'/check.json';io.write(src,bad[4] if name=='bad-source' else o)
 x=io.owned([io.BUNDLED,'-X','utf8','tools/E823_producer_child.py',src,out],stem+'/producer',30);io.write(stem+'/producer_supervisor.json',x);assert x['child_ended'] and not x['timeout']
 if name=='bad-source':assert x['returncode']!=0 and not io.local(out).exists();stages.append(name);continue
 assert x['returncode']==0
 if name=='tampered-output':
  z=io.read(out);io.write(stem+'/original_output.json',z);z['cluster_only_function_possible']=True;io.local(out).write_bytes((json.dumps(z,indent=2)+'\n').encode())
 y=io.owned([io.BUNDLED,'-X','utf8','tools/E823_reference_child.py',src,out,report],stem+'/reference',30);io.write(stem+'/reference_supervisor.json',y);assert y['child_ended'] and not y['timeout'] and (y['returncode']==0)==(name=='valid');stages.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',check_count=len(checks),checks=checks,real_process_cases=processes,actual_subprocess_stages=stages,known_premise_strings_copied_into_synthetic_fixture=True,no_actual_source_record_body_parsed=True))
print(json.dumps(dict(status='PASS',checks=len(checks),real_process_cases=len(processes),actual_subprocess_stages=len(stages))))
