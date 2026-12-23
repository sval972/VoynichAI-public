"""Fresh standard-library-only finite worker; input universe has no real pixels."""
from pathlib import Path
import sys,json,hashlib,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tools'))
role,mode,out=sys.argv[1:];assert role in ['A','B']and mode in ['qualification3','actual4']
folder=(R/out).resolve();assert folder.is_relative_to(R/'results/E912/v1')
if mode=='qualification3':assert folder.is_relative_to(R/'results/E912/v1/qualification');side=3
else:assert out=='results/E912/v1/run/'+role;side=4
if role=='A':from E912_connector import measure;from E912_summary import summarize
else:from E912_connector_reference import measure;from E912_summary_reference import summarize
conditions=[(2,4),(2,8),(3,4),(3,8)];folder.mkdir(parents=True,exist_ok=False);begin=time.monotonic()
def dump(name,value):
 with(folder/name).open('x',encoding='utf8')as f:json.dump(value,f,sort_keys=True,separators=(',',':'));f.write('\n')
def mask(n):return [[(n>>(y*side+x))&1 for x in range(side)]for y in range(side)]
table=bytearray();digests=bytearray()
dump('start.json',dict(pid=os.getpid(),role=role,mode=mode,side=side,isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.dont_write_bytecode))
for n in range(1<<(side*side)):
 grid=mask(n);graphs=[]
 for d,c in conditions:
  score,candidates=measure(grid,d,c);table.append(score);graphs.append(candidates)
 payload=json.dumps(graphs,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
 digests.extend(hashlib.sha256(payload).digest())
with(folder/'scores.bin').open('xb')as f:f.write(table)
with(folder/'graph_SHA256.bin').open('xb')as f:f.write(digests)
result=summarize(bytes(table),side,side);witnesses=[]
for row in result['conditions']:
 d,c=row['condition'];w=row['first_decrease'];one=dict(condition=[d,c],decrease=None)
 if w is not None:
  one['decrease']={**w,'A_mask':mask(w['A']),'B_mask':mask(w['B']),
   'A_graph':measure(mask(w['A']),d,c)[1],'B_graph':measure(mask(w['B']),d,c)[1]}
 m=row['first_maximum_mask'];one['maximum']=dict(mask_index=m,mask=mask(m),score=row['maximum'],graph=measure(mask(m),d,c)[1]);witnesses.append(one)
dump('result.json',dict(role=role,mode=mode,summary=result,witnesses=witnesses,
 score_SHA256=hashlib.sha256(table).hexdigest(),graph_SHA256=hashlib.sha256(digests).hexdigest(),
 seconds=time.monotonic()-begin,synthetic_only=True,no_source_or_native_access=True))
print('Finite synthetic worker completed; no source image/body/model access.')
