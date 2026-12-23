"""Only synthetic records are parsed; no actual historical record bodies."""
from pathlib import Path
import sys,copy,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E821_io as io,E821_model as p,E821_reference as q
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False)
fields={v:dict(PDF_page=14,literal_index=i,value=v,position_description=t[0],relation_confidence='HIGH',basis='LABELLED_DIAGRAM') for i,(v,t) in enumerate(q.DESCRIPTIONS.items())}
no='An Aphthonge is a small Character, standing in a place where no Vowell is supposed to be: namely beneath at the right side of great Characters.'
b=dict(SYNTHETIC=True,page14=dict(PDF_page=14,view_status='COMPLETE',visible_literals=[dict(text=v,role='PLACE_'+v,confidence='HIGH') for v in q.LABELS[:-1]]+[dict(text=no,role='SOURCE_NO_VOWEL_DEFINITION',confidence='HIGH')]),decision=dict(position_fields=fields),page15=dict(PDF_page=15,view_status='COMPLETE',visible_literals=[dict(text='a e i o u',role='SOURCE_VOWEL_LIST',confidence='HIGH'),dict(text='standing in the sixt place, they are called Aphthonges.',role='SOURCE_NO_VOWEL_DEFINITION',confidence='HIGH')]))
checks=[];v=p.output(b);assert v==q.expected(b) and q.check(v,b)
assert [x['location'] for x in v['forward']]==[[-1,-1],[-1,0],[-1,1],[1,1],[1,0],[1,-1],[0,-1],[-1,-1],[-1,1],[0,1],[1,1],[1,-1]]
for i,r in enumerate(v['forward']):
 assert p.forward(r['request'],v['maps'])==q.forward(r['request'],v['maps']);checks.append('forward-'+str(i))
 x=copy.deepcopy(v);x['forward'][i]['location']=[0,0];assert not q.check(x,b);checks.append('forward-mutant-'+str(i))
for i,r in enumerate(v['inverse']):
 assert p.inverse(r['request'],v['maps'])==q.inverse(r['request'],v['maps']);checks.append('inverse-'+str(i))
 x=copy.deepcopy(v);x['inverse'][i]['status']='WRONG';assert not q.check(x,b);checks.append('inverse-mutant-'+str(i))
assert [x['candidates'] for x in v['inverse'] if x['request']['class']=='UNKNOWN' and x['status']=='AMBIGUOUS']==[['A','E'],['O','u']]
bad=[({},False),([],False),({'class':'UNKNOWN','place':'A'},False),({'class':'FLAT','place':'U'},False),({'class':'FLAT','place':'A','extra':1},False),({'class':'FLAT','location':[True,1]},True),({'class':'FLAT','location':[1.0,1]},True),({'class':'FLAT','location':[2,0]},True),({'class':'FLAT','location':(1,0)},True),({'class':'FLAT','location':[0]},True),({'class':'UNKNOWN','location':[0,0],'extra':1},True)]
for n,(r,inv) in enumerate(bad):
 for fun in [p.inverse if inv else p.forward,q.inverse if inv else q.forward]:
  try:fun(r,v['maps'])
  except (ValueError,TypeError):pass
  else:raise AssertionError(('bad request',r))
 checks.append('invalid-request-'+str(n))
badbundles=[]
for name,value in [('relation_confidence','MEDIUM'),('basis','DIRECT_PROSE'),('literal_index',True),('literal_index',99),('position_description','UNSUPPORTED'),('value','a'),('PDF_page',15)]:
 x=copy.deepcopy(b);x['decision']['position_fields']['A'][name]=value;badbundles.append(x)
for page in ['page14','page15']:
 x=copy.deepcopy(b);x[page]['view_status']='TRUNCATED';badbundles.append(x)
x=copy.deepcopy(b);del x['decision']['position_fields']['u'];badbundles.append(x)
x=copy.deepcopy(b);x['page14']['visible_literals'][0]['confidence']='LOW';badbundles.append(x)
x=copy.deepcopy(b);x['page14']['visible_literals'][-1]['confidence']='MEDIUM';badbundles.append(x)
x=copy.deepcopy(b);x['page15']['visible_literals']=[];badbundles.append(x)
for n,x in enumerate(badbundles):
 for fun in [p.maps,q.maps]:
  try:fun(x)
  except (ValueError,KeyError,TypeError,IndexError):pass
  else:raise AssertionError('bad anchor admitted')
 checks.append('invalid-source-'+str(n))
x=copy.deepcopy(v);x['maps']['FLAT']['A']=[False,-1];assert not q.check(x,b);checks.append('boolean-map-refusal')
children=[]
for name,code,timeout,rc,timed in [('success','print("ok")',10,0,False),('failure','raise SystemExit(7)',10,7,False),('timeout','import time;time.sleep(30)',.2,None,True)]:
 x=io.owned([io.BUNDLED,'-c',code],O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);children.append(name)
stages=[]
for name in ['valid','bad-source','tampered-output']:
 stem=O+'/'+name;io.local(stem).mkdir();bundle=stem+'/input.json';out=stem+'/output.json';report=stem+'/check.json'
 io.write(bundle,badbundles[0] if name=='bad-source' else b)
 x=io.owned([io.BUNDLED,'-X','utf8','tools/E821_producer_child.py',bundle,out],stem+'/producer',30);io.write(stem+'/producer_supervisor.json',x);assert x['child_ended'] and not x['timeout']
 if name=='bad-source':assert x['returncode']!=0 and not io.local(out).exists();stages.append(name);continue
 assert x['returncode']==0
 if name=='tampered-output':
  z=io.read(out);io.write(stem+'/original_output.json',z);z['inverse'][-1]['status']='WRONG';io.local(out).write_bytes((json.dumps(z,indent=2)+'\n').encode())
 y=io.owned([io.BUNDLED,'-X','utf8','tools/E821_reference_child.py',bundle,out,report],stem+'/reference',30);io.write(stem+'/reference_supervisor.json',y);assert y['child_ended'] and not y['timeout'] and (y['returncode']==0)==(name=='valid');stages.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',check_count=len(checks),checks=checks,real_process_cases=children,actual_subprocess_stages=stages,synthetic_only=True,no_actual_source_records_parsed=True))
print(json.dumps(dict(status='PASS',checks=len(checks),real_process_cases=len(children),actual_subprocess_stages=len(stages))))
