from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E945_io as io
from tools.E945_claims_A import check as A
from tools.E945_claims_B import check as B
io.permit();ret=io.BASE+'/reading/return.json';assert io.read(ret)['status']=='COMPLETE_WINDOW';a=io.read(io.BASE+'/window_audit.json');assert a['window_ready'];frames=a['metadata']['frames'];path='data/metadata/E945_human_reading_decisions.json';decisions=io.read(path);records={}
assert type(decisions)is dict and set(decisions)=={'roles'}and set(decisions['roles'])=={'A','B'}
for role in ['A','B']:
 value=copy.deepcopy(decisions['roles'][role]);assert set(value)=={'assessable','claims','observations','inferences','unknowns','public_native_text_example_observed'};window=frames[role]['window']
 for row in value['claims']:
  literal=row['literal']
  if 'start'not in row:
   assert window.count(literal)==1;row['start']=window.index(literal)
  if 'end'not in row:row['end']=row['start']+len(literal)
 value.update(role=role,source_window_SHA256=frames[role]['window_UTF8_SHA256']);records[role]=value
ledger=dict(roles=records,reading_return_SHA256=io.sha(ret));assert A(ledger,frames)==B(ledger,frames)
dest=io.BASE+'/human_claim_ledger.json';io.write(dest,ledger);io.write('data/metadata/E945_ledger_construction.json',dict(utc=io.now(),operator_decisions=path,operator_decisions_SHA256=io.sha(path),ledger_path=dest,ledger_SHA256=io.sha(dest),reading_return_SHA256=io.sha(ret),frozen_writer_SHA256=io.sha('tools/write_E945_human_ledger.py'),exact_unique_literal_or_explicit_start_only=True,no_semantics_or_confidence_automatically_invented=True,no_sourcebody_displayed=True));print('E945 human ledger spans/schema prevalidated and retained; human meanings not independently certified.')
