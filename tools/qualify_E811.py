from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E811_model as p,E811_reference as q,E811_io as io
io.local(io.BASE+'/qualification').mkdir(parents=True,exist_ok=False)
cases=[];records=[]
# Declared symbols, but no E810 annotations/decision or preregistration opened here.
# Synthetic test graphs do not turn these same symbol tuples into blind test data.
for v in ['e','o']:
    c=dict(id='M_'+v+'_r',initial='M',vowel=v,final='r',mode='GENERAL_CVC');r=p.derive(c);assert r['graph']==q.construct(c) and q.check_derivation(r,c);cases.append('independent-valid-'+v);records.append(r)
    edge=r['graph']['attachments'][0];synthetic_target=dict(components=['great_M_open_up_cup','small_r_horizontal_bar'],attachment=dict(side=edge['side'].upper(),height=edge['level'].upper(),ordinary_slot=edge['slot']),no_separate_vowel_sign=True);assert q.matches_annotation(r['graph'],synthetic_target);cases.append('synthetic-target-'+v)
    synthetic_target['attachment']['side']='WRONG';assert not q.matches_annotation(r['graph'],synthetic_target);cases.append('synthetic-target-reject-'+v)
    for name,x in q.mutations(r):assert not q.check_derivation(x,c),name;cases.append('reject-'+v+'-'+name)
    for key,value in [('initial','B'),('final','s'),('vowel','a'),('vowel',True),('vowel',None),('mode','SPECIAL'),('id','other')]:
        x=dict(c);x[key]=value
        for module,function in [(p,'derive'),(q,'construct')]:
            try:getattr(module,function)(x)
            except (ValueError,TypeError):pass
            else:raise AssertionError((key,value))
        cases.append('unsupported-'+v+'-'+key+'-'+str(value))
    for x in [{},None,[],{**c,'extra':True}]:
        for module,function in [(p,'derive'),(q,'construct')]:
            try:getattr(module,function)(x)
            except (ValueError,TypeError):pass
            else:raise AssertionError('schema')
        cases.append('schema-'+str(len(cases)))
assert p.erase_position(records[0]['graph'])==q.positionless(records[0]['graph'])==p.erase_position(records[1]['graph'])==q.positionless(records[1]['graph']);cases.append('exact-erasure-collapse')
assert records[0]['graph']!=records[1]['graph'];cases.append('positions-distinct')
for r,c in zip(records,records[::-1]):assert not q.check_derivation(r,c['input'])
cases.append('swapped-inputs-rejected')
children=[]
for name,command,timeout,code,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    stem=io.BASE+'/qualification/'+name;x=io.owned(command,stem,timeout);io.write(stem+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (code is None or x['returncode']==code);children.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',checks=cases,check_count=len(cases),real_owned_process_cases=children,no_E810_target_body_reads=True,source_free_synthetic_target_annotations=True,same_declared_symbol_tuples_not_blind_evidence=True))
print(json.dumps(dict(status='PASS',checks=len(cases),owned_process_cases=len(children))))
