from pathlib import Path
import sys,itertools
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1011_common_v3 as io
from tools.E1011_parser_A import parse as A,number as AN
from tools.E1011_parser_B import parse as B,number as BN
from tools.E1011_driver_v3 import run
Q=io.BASE+'/qualification/operational_v3_v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False)
 token_count=0;accepted=0
 for length in range(5):
  for letters in itertools.product(b'01+-.eE2',repeat=length):
   token=bytes(letters);answers=[]
   for reader in [AN,BN]:
    try:answers.append(('VALUE',reader(token)))
    except (io.Grammar,io.Bound) as e:answers.append((type(e).__name__,str(e)))
   assert answers[0]==answers[1],('token',token,answers)
   if answers[0][0]=='VALUE':
    expected=Fraction(token.decode('ascii'));assert answers[0][1]==[expected.numerator,expected.denominator];accepted+=1
   token_count+=1
 boundary=[(b'-0.00',[0,1]),(b'1e100',[10**100,1]),(b'1e-100',[1,10**100]),(b'0.'+b'1'*63+b'e-100',None),(b'1'*64,[int(b'1'*64),1]),(b'1'*65,'coefficient_digits'),(b'1e101','explicit_exponent'),(b'1e-101','explicit_exponent'),(b'1e+'+b'0'*126,'token_bytes'),(b'1e+'+b'0'*125,[1,1])]
 for token,expected in boundary:
  for reader in [AN,BN]:
   if type(expected)is str:
    try:reader(token);raise AssertionError('expected bound')
    except io.Bound as e:assert str(e)==expected
   else:
    v=reader(token);f=Fraction(token.decode('ascii'));assert v==[f.numerator,f.denominator] and (expected is None or v==expected)
 good=b'START\n0,0,0\n-0.00,.5,1\n1.,+2e-1,3\nBREAK\n2,3,4\nBREAK\n'
 cases=[('good',good,True),('CRLF',good.replace(b'\n',b'\r\n'),True),('mixed',good.replace(b'START\n',b'START\r\n'),True),('empty',b'',False),('STARTonly',b'START\n',False),('missingSTART',good[6:],False),('repeatedSTART',good+b'START\n',False),('emptyblock',good+b'BREAK\n',False),('unterminated',good[:-1],False),('loneCR',good.replace(b'\n',b'\r'),False),('blank',good+b'\n',False),('space',good.replace(b'0,0,0',b'0, 0,0'),False),('twofields',good.replace(b'0,0,0',b'0,0'),False),('fourfields',good.replace(b'0,0,0',b'0,0,0,0'),False),('nan',good.replace(b'0,0,0',b'NaN,0,0'),False),('unicode',good.replace(b'0,0,0',b'\xff,0,0'),False),('BOM',b'\xef\xbb\xbf'+good,False),('NUL',good.replace(b'0,0,0',b'\0,0,0'),False),('VT',good.replace(b'0,0,0',b'0,\x0b,0'),False),('oversize',b'a'*65537,None),('4096rows',b'START\n'+b'0,0,0\n'*4096+b'BREAK\n',True),('4097rows',b'START\n'+b'0,0,0\n'*4097+b'BREAK\n',None),('tokenbound',b'START\n'+b'1'*129+b',0,0\nBREAK\n',None),('reset',b'START\n0,0,2\nBREAK\n0,0,1\nBREAK\n',True),('negative',b'START\n0,0,-1\n0,0,0\nBREAK\n',True),('uniform',b'START\n0,0,0\n0,0,1\n0,0,2\nBREAK\n',True)]
 checks=[]
 for name,raw,expected in cases:
  a=A(raw);b=B(raw);assert a==b,(name,a.get('error'),b.get('error'));assert a['grammar'] is expected,name
  if expected is True:
   assert b''.join(bytes.fromhex(line['raw_hex']) for line in a['lines'])==raw
   assert sum(line['bytes'] for line in a['lines'])==len(raw)
  checks.append(dict(name=name,expected=expected,pass_check=True))
 s=A(good)['summary'];assert s['rows']==4 and s['blocks']==2 and s['block_rows']==[3,1] and s['distinct_positive_within_block_gaps']==2
 assert A(cases[-3][1])['summary']['field3_nondecreasing'] is False
 assert A(cases[-2][1])['summary']['field3_nonnegative'] is False
 assert A(cases[-1][1])['summary']['distinct_positive_within_block_gaps']==1
 process=[]
 for n,(role,fault) in enumerate([(None,None)]+[(r,f) for r in ['A','B'] for f in ['failure','missing','deadline','disagreement','ledger_mutation','ledger_truncation','file_missing','file_mutation','input_mutation']]):
  root=Q+'/process/'+str(n);io.local(root).mkdir(parents=True);inputs={}
  for r in ['A','B']:
   entries=[]
   for i in range(8):
    p=root+'/'+r+'_'+str(i)+'.bin';io.local(p).open('xb').write(good);entries.append(dict(ordinal=i,slot=1,path=p,bytes=len(good),SHA256=io.sha(p)))
   inputs[r]=entries
  config=root+'/config.json';io.write(config,dict(inputs=inputs,faults={} if role is None else {role:fault}));audit=run(config,root+'/run',True);io.write(root+'/audit.json',audit)
  if role is None:assert audit['prediction_pass'] is True and audit['secondary_prediction_pass'] is True and audit['complete_ledgers_identical'] is True
  else:assert audit['prediction_pass'] is None and audit['projection'] is None,(role,fault,audit['P0'])
  assert audit['all_owned_children_ended'];process.append(dict(role=role,fault=fault,pass_check=True))
 from tools.E1011_git_batches import batches,verify_committed
 preparation=io.read('data/metadata/E1011_operational_release_v3_preparation.json')
 for change in preparation['changes']:
  text=io.local(change['original']).read_text()
  assert io.sha(change['original'])==change['original_SHA256']
  for before,after in change['literal_replacements']:text=text.replace(before,after)
  assert text==io.local(change['new']).read_text() and io.sha(change['new'])==change['new_SHA256']
 paths0=sorted(set(io.read('data/metadata/E1011_code_freeze.json')['bindings'])|{'data/metadata/E1011_code_freeze.json'})
 assert sum(len(p)+3 for p in paths0)>32767 and [p for group in batches(paths0) for p in group]==paths0 and verify_committed(paths0)==len(paths0)
 try:list(batches(['a','a']));raise AssertionError('duplicate accepted')
 except ValueError:pass
 paths=['tools/E1011_common.py','tools/E1011_parser_A.py','tools/E1011_parser_B.py','tools/E1011_worker.py','tools/E1011_driver.py','tools/qualify_E1011.py','tools/qualify_E1011_v2.py','tools/E1010_process_tree_v2.py','tools/E1011_common_v3.py','tools/E1011_driver_v3.py','tools/E1011_worker_v3.py','tools/E1011_lifecycle_v3.py','tools/E1011_git_batches.py','tools/qualify_E1011_operational_v3.py','data/metadata/E1011_operational_release_v3_preparation.json']
 io.write('data/metadata/E1011_operational_v3_qualification.json',dict(utc=io.now(),status='PASS',short_tokens=token_count,Fraction_oracle_accepted=accepted,numeric_boundaries=len(boundary),grammar_cases=checks,process_cases=process,bindings={p:io.sha(p) for p in paths},actual_source_parses=0))
 print('E1011 owned qualifications PASS; no actual source parsing.')
if __name__=='__main__':main()
