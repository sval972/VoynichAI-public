from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/E1027_lifecycle.py';h=sha(old);s=(R/old).read_text();s=s[:s.index('\ndef close():')].replace('E1027','E1028')
s=s.replace("'complete_ledgers_identical'","'complete_score_group_ledgers_identical'")
s=s.replace('source-free NEW centered isotropic mathematical diagnostic only. NO model scores or source views.','NEW centered full-canvas model; full52 exposed DEVELOPMENT computational comparison; no raw source views.')
s=s.replace('Constructed new-map domain/stability is not physical stroke/letter/native truth.','Computational compatibility is not physical stroke/letter/native truth; model choice follows development exposure.')
s=s.replace("'tools/E1013_io.py'","'tools/E1013_io.py','tools/E1027_B.py','tools/E1018_data.py','tools/E1018_io.py'")
# The inherited freeze list is deliberately augmented by the new loader/arithmetic dependencies.
needle="'tools/E1017_runtime.py'";s=s.replace(needle,"'tools/E1027_B.py','tools/E1018_data.py','tools/E1018_io.py',"+needle,1)
s=s.replace('actual_family_run=False','actual52_scores=False')
with(R/'tools/E1028_lifecycle.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
new=['tools/E1028_lifecycle.py']
for oldname in ['freeze_E1027.py','issue_E1027_launch.py','prepare_E1027_reading.py','record_E1027_reading.py','close_E1027.py']:
 p='tools/'+oldname.replace('E1027','E1028');text=(R/'tools'/oldname).read_text().replace('E1027','E1028')
 with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(text)
 new.append(p)
assert sha(old)==h;write('data/metadata/E1028_lifecycle_preparation.json',dict(utc=now(),prior_unchanged_SHA256=h,new_bindings={p:sha(p) for p in new},scientific_closure_not_copied=True));print('E1028 scoped operational lifecycle prepared; scientific closure written separately, no source scores.')
