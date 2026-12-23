"""Synthetic-table qualification; no actual source-record body read."""
from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E819_io as io,E819_model as p,E819_reference as q
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False);checks=[]
cells=[dict(column=c,row=r,literal=f'fixture_{c}_{r}.',confidence='HIGH',uncertainties=[]) for c in range(7) for r in range(11)]
requests=p.requests();assert requests==q.requests() and len(requests)==70
for n,request in enumerate(requests):
    result=p.forward(request,cells);assert result==q.expected(request,cells) and q.check(result,request,cells);checks.append('valid-selector-'+str(n))
    for key,value in [('category','WRONG'),('status','WRONG'),('literal',None),('base_literal','OTHER'),('confidence','LOW')]:
        x=copy.deepcopy(result);x[key]=value;assert not q.check(x,request,cells);checks.append('reject-output-'+str(n)+'-'+key)
    for key,value in [('row',True),('column',True),('row',11)]:
        x=copy.deepcopy(result);x['source_cell'][key]=value;assert not q.check(x,request,cells);checks.append('reject-reference-'+str(n)+'-'+key+str(value))
    x=copy.deepcopy(result);x['request']['planet_column']=True;assert not q.check(x,request,cells);checks.append('reject-request-bool-'+str(n))
    x=copy.deepcopy(result);x['extra']=True;assert not q.check(x,request,cells);checks.append('reject-extra-'+str(n))
bad_inputs=[{},None,[],dict(planet_column=0,mark='DOT',place='A',extra=1)]
for key,values in [('planet_column',[True,-1,7,1.0,'0',None]),('mark',['POINT','dot',True,None,[]]),('place',['U','a','e','',None,True,0])]:
    for value in values:bad_inputs.append({**requests[0],key:value})
for n,r in enumerate(bad_inputs):
    for fun in [p.forward,q.expected]:
        try:fun(r,cells)
        except (ValueError,TypeError):pass
        else:raise AssertionError(('invalid request',r))
    checks.append('unsupported-request-'+str(n))
bad_tables=[cells[:-1],cells+[cells[0]],cells[::-1],[cells[0]]*77]
for key,value in [('column',True),('row',True),('literal',None),('confidence','MEDIUM'),('uncertainties','text')]:
    x=copy.deepcopy(cells);x[1][key]=value;bad_tables.append(x)
x=copy.deepcopy(cells);x[0].update(confidence='LOW',uncertainties=['uncertain base']);bad_tables.append(x)
for n,values in enumerate(bad_tables):
    for fun in [p.forward,q.expected]:
        try:fun(requests[0],values)
        except (ValueError,TypeError):pass
        else:raise AssertionError('invalid table')
    checks.append('malformed-table-'+str(n))
uncertain=copy.deepcopy(cells);positions=[(0,1),(1,2),(2,3),(3,4),(4,5),(6,10)]
for n,(c,r) in enumerate(positions):
    confidence=['MEDIUM','LOW','UNREADABLE'][n%3];uncertain[c*11+r].update(confidence=confidence,uncertainties=['synthetic uncertainty'])
    if confidence=='UNREADABLE':uncertain[c*11+r]['literal']=None
derived=[]
for n,r in enumerate(requests):
    x=p.forward(r,uncertain);assert x==q.expected(r,uncertain) and q.check(x,r,uncertain);derived.append(x);checks.append('uncertain-table-'+str(n))
    if x['status']=='ABSTAIN_UNCERTAIN_LITERAL':
        assert x['literal'] is None;y=copy.deepcopy(x);y['literal']='LEAK';assert not q.check(y,r,uncertain);checks.append('refused-leak-'+str(n))
assert sum(x['status']=='ABSTAIN_UNCERTAIN_LITERAL' for x in derived)==6 and sum(x['status']=='SUPPORTED_LITERAL' for x in derived)==64
children=[]
for name,command,timeout,code,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (code is None or x['returncode']==code) and all(x[k+'_raw']['bytes']<8192 for k in ['stdout','stderr']);children.append(name)
try:io.owned([io.BUNDLED,'-c','raise SystemExit(99)'],O+'/success',1)
except AssertionError:checks.append('exclusive-output-before-launch')
else:raise AssertionError('duplicate child')
stages=[]
for mode in ['all-HIGH','six-uncertain','bad-table','tampered-output']:
    stem=O+'/'+mode;io.local(stem).mkdir();values=uncertain if mode=='six-uncertain' else cells[:-1] if mode=='bad-table' else cells
    bundle=stem+'/input.json';out=stem+'/output.json';report=stem+'/check.json';io.write(bundle,dict(table_cells=values,SYNTHETIC=True))
    x=io.owned([io.BUNDLED,'-X','utf8','tools/E819_producer_child.py',bundle,out],stem+'/producer',30);io.write(stem+'/producer_supervisor.json',x);assert x['child_ended'] and not x['timeout']
    if mode=='bad-table':assert x['returncode']!=0 and not io.local(out).exists();stages.append(dict(mode=mode,producer_refused=True,actual_subprocess=True,no_actual_source_body=True));continue
    assert x['returncode']==0
    if mode=='tampered-output':
        v=io.read(out);io.write(stem+'/unmodified_output.json',v);v['records'][0]['category']='WRONG';io.local(out).write_bytes((json.dumps(v,indent=2)+'\n').encode('utf8'))
    y=io.owned([io.BUNDLED,'-X','utf8','tools/E819_reference_child.py',bundle,out,report],stem+'/reference',30);io.write(stem+'/reference_supervisor.json',y);assert y['child_ended'] and not y['timeout']
    assert (y['returncode']==0)==(mode!='tampered-output')
    if mode!='tampered-output':
        z=io.read(report);assert z['checked_records']==70 and z['abstained']==(6 if mode=='six-uncertain' else 0)
    stages.append(dict(mode=mode,checker_rejected=mode=='tampered-output',actual_producer_and_reference_subprocesses=True,synthetic_table_not_historical_views=True))
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',checks=checks,check_count=len(checks),real_owned_process_cases=children,actual_full_subprocess_stage_cases=stages,no_actual_source_record_body_reads=True,no_synthetic_outer_guards_needed=True))
print(json.dumps(dict(status='PASS',checks=len(checks),real_process_cases=len(children),actual_full_subprocess_stages=len(stages))))
