import itertools,gzip,json,hashlib
from tools.E995_last_eligible_A import decode as A,parameters as PA,accepts as SA
from tools.E995_last_eligible_B import decode as B,parameters as PB,accepts as SB
from src.statistics.carry_copy_shapes import accepts_shape as old,shape_parameters as oldp
from tools.E991_ledger_io import canonical
def qualify(folder):
 from pathlib import Path
 folder=Path(folder);folder.mkdir(parents=True,exist_ok=False);alphabet='ABC';chunks=[''.join(p)for n in [1,2]for p in itertools.product(alphabet,repeat=n)];models=[{'a':x,'b':y}for x in chunks for y in chunks]+[{'a':None,'b':x}for x in chunks]+[{'a':x,'b':None}for x in chunks];roots=[''.join(v)for n in [1,2,3]for v in itertools.product('ab',repeat=n)];questions=defined=undefined=0;digest=hashlib.sha256()
 with(folder/'teacher_questions.jsonl.gz').open('xb')as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=3)as file:
  for model_id,key in enumerate(models):
   operator=next((u for u,v in key.items()if v is None),None)
   for mask in range(8):
    eligible={c for i,c in enumerate(alphabet)if mask>>i&1}
    for incoming in [None]+sorted(eligible):
     for root in roots:
      for e in [2,3]:
       p=PA(root,e,operator,2);assert p==PB(root,e,operator,2);x=A(root*e,key,eligible,incoming);assert x==B(root*e,key,eligible,incoming)
       if x['status']=='DEFINED':assert SA(x['text'],p)and SB(x['text'],p);defined+=1
       else:undefined+=1
       value=canonical(dict(model_id=model_id,eligible_mask=mask,incoming=incoming,root=root,exponent=e,result=x));file.write(value);digest.update(value);questions+=1
 assert questions==94080 and questions==defined+undefined
 predicate_queries=old_inclusions=0
 words=[''.join(v)for n in range(9)for v in itertools.product('AB',repeat=n)];seen=set()
 for root in roots:
  for op in [None,'a','b']:
   for e in [2,3]:
    p=PA(root,e,op,2);sig=tuple(p[k]for k in ['exponent','root_length','copy_units_per_root','initial_copy_run','L','all_copy'])
    if sig in seen:continue
    seen.add(sig)
    for word in words:
     accepted=SA(word,p);assert accepted==SB(word,p);predicate_queries+=1
     if old(word,oldp(root,e,op,2)):assert accepted;old_inclusions+=1
 sample=A('ababab',{'a':None,'b':'BA'},{'B','C'},'C');assert sample['text']=='CBABBABBA';p=PA('ab',3,'a',2);assert SA(sample['text'],p)and SB(sample['text'],p)and not old(sample['text'],p)
 sample=A('ababab',{'a':None,'b':'A'},{'B'},'B');assert sample['text']=='BABABA'and SA(sample['text'],PA('ab',3,'a',1))and not old(sample['text'],oldp('ab',3,'a',1))
 for a,b in [('é','e\u0301'),('\0','\r\n'),('\ue000','x')]:
  key={'a':None,'b':a+b};eligible={a[0]};x=A('abab',key,eligible,a[0]);assert x==B('abab',key,eligible,a[0]);p=PA('ab',2,'a',4);assert SA(x['text'],p)and SB(x['text'],p)
 refusals=0
 for fn in [PA,PB]:
  for args in [([],2,None,1),(['a'],True,None,1),(['a'],2,None,True),(['a','b','c'],2,'a',2),([''],2,None,2)]:
   try:fn(*args)
   except ValueError:refusals+=1
   else:raise AssertionError('parameter refusal')
 for fn in [A,B]:
  for key,eligible,incoming in [({'a':''},{'A'},None),({'a':None,'b':None},{'A'},'A'),({'a':'A'},{'A'},'B'),({'a':'A'},['A'],None)]:
   try:fn('a',key,eligible,incoming)
   except ValueError:refusals+=1
   else:raise AssertionError('decoder refusal')
 return dict(status='PASS',teacher_models=len(models),teacher_questions=questions,defined=defined,undefined=undefined,teacher_log_decoded_SHA256=digest.hexdigest(),predicate_queries=predicate_queries,old_shape_inclusions=old_inclusions,owned_separating_anchored_and_no_eligible_examples=True,Unicode_NUL_CRLF_and_domain_type_refusals=refusals,no_native_or_resource_cache_read=True)
