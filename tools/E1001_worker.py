from pathlib import Path
import sys,os,time,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1001_io as io
from tools.E997_budget import Budget,Censored
from tools.E991_ledger_io import Writer
role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'));assert io.local(dest).is_relative_to(io.local(io.BASE));fault=c.get('faults',{}).get(role)if owned else None
if not owned:io.permit();assert config==io.BASE+'/actual_config.json'and set(c)=={'source_spec','length','caps','counting_seconds'}
if fault=='failure':sys.exit(3)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(5)
stem=dest.removesuffix('.json');writer=Writer(io.local(stem+'_counts.jsonl.gz'),2**20);completed=0;answer=None;frames=None;budget=None
try:
 if role=='A':
  from tools.E997_language_A import nfa
  from tools.E1001_count_A import count
 else:
  from tools.E997_language_B import nfa
  from tools.E1001_count_B import count
 if owned:
  labels=17
  if role=='A':nf=[([{k:1 for k in range(labels)}],[0],labels)]*2
  else:nf=[({0:{k:{0}for k in range(labels)}},{0:set()},labels)]*2
  budget=Budget(c['caps'],seconds=10)
 else:
  from tools.E998_input_contract import pins,unchanged
  s=io.read(c['source_spec']);before=pins(s)
  if role=='A':
   from tools.E998_input_A import read_all
  else:
   from tools.E998_input_B import read_all
  model,keys,frames,pending,rows=read_all(s);labels=len(keys[0]);assert len(model['ciphertext'])==c['length']==41;unchanged(before)
  io.write(stem+'_input_frames.json',dict(source_frames=frames,all_original_cache_equations_and_certificates_checked=True,no_macro_recompilation=True))
  budget=Budget(c['caps'],seconds=c['counting_seconds']);nf=[nfa(pending,rows,k,budget)for k in [0,1]]
 def emit(row):
  global completed
  try:writer.add(row)
  except ValueError as e:raise Censored('COUNT_LEDGER')from e
  completed+=1
  if fault=='censor':raise Censored('OWNED_AFTER_COMPLETE_ROW')
 answer=count(*nf,labels,c['length'],budget,emit);status='COMPLETE';reason=None
 if not owned:unchanged(before)
except Censored as e:status='CENSORED';reason=str(e)
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError,zlib.error):status='CONTRACT_REFUSAL';reason='FIXED_INPUT_OR_COUNT_CONTRACT_REFUSAL'
finally:receipt=writer.receipt()
io.write(stem+'_counts_receipt.json',receipt)
if fault=='ledger_missing':io.local(stem+'_counts.jsonl.gz').unlink()
if fault=='ledger_mutation':
 with io.local(stem+'_counts.jsonl.gz').open('ab')as f:f.write(b'owned mutation')
if fault=='projection'and answer is not None:answer['final_counts']['both']+=1
io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,censor_or_refusal=reason,answer=answer,complete_count_rows=completed,ledger=stem+'_counts.jsonl.gz',receipt=stem+'_counts_receipt.json',budget_counts=None if budget is None else budget.counts,no_native_or_new_key_or_message_example=True));print('E1001 count actor ended; exact counts or explicit unknown, no source words/messages displayed.')
