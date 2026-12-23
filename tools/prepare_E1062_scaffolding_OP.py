from pathlib import Path
R=Path(__file__).resolve().parents[1]
def put(p,s):
 with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(s)
s=(R/'tools/E1061_io.py').read_text().replace('E1061','E1062');at=s.index("  assert local(path).is_relative_to");end=s.index('\n else:verify()',at);s=s[:at]+"  assert local(path).is_relative_to(local(BASE+'/qualification'));assert type(c['indices'])is list and 0<len(c['indices'])<=8 and all(type(i)is int and 1<=i<=3645 for i in c['indices'])"+s[end:];put('tools/E1062_io.py',s)
s=(R/'tools/E1061_driver.py').read_text().replace('E1061','E1062');at=s.index('def verify_ledger(');end=s.index('\ndef run(',at);s=s[:at]+'''def verify_ledger(path,c,projection):
 wanted=c.get('indices',list(range(1,3646)));seen=0
 assert io.local(path).stat().st_size<=16*2**20
 with io.local(path).open('rb')as f:
  for line in f:
   assert 0<len(line)<=4096 and line.endswith(b'\\n')and seen<len(wanted);v=json.loads(line);assert type(v['index'])is int and v['index']==wanted[seen]and v['status']=='IDENTIFIED_EXACT';assert set(v)=={'index','status','parameters','recovered','triple_table'}and v['parameters']==v['recovered']and len(v['triple_table'])==8;seen+=1
 assert seen==len(wanted)==projection['candidate_count']==projection['recovered_count'];return True
'''+s[end:];s=s.replace('EXACT_SOURCE_FREE_CALIBRATION_MODELS_AGREED','EXACT_THIRD_READER_MODELS_AGREED');put('tools/E1062_driver.py',s)
s=(R/'tools/prepare_E1061_wrappers_OP.py').read_text().replace('E1061','E1062');put('tools/prepare_E1062_wrappers_OP.py',s)
print('E1062 scoped IO/process scaffolding prepared; no actual grid.')
