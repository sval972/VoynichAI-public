import json
from pathlib import Path
from tools.E997_input_contract import pins,unchanged
from tools.E997_budget import Budget,Censored
from tools.E991_ledger_io import Writer
from tools.E997_direct_membership import member
from tools.E896_common import local,write

def space(extra=0):
 folder=local('results/E997/v1');size=sum(p.stat().st_size for p in folder.rglob('*')if p.is_file())if folder.exists()else 0
 if size+extra+8*2**20>240*2**20:raise Censored('SCOPE_STORAGE_WITH_RESERVE')

def bounded_json(path,value):
 body=(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
 if len(body)>96*2**20:raise Censored('CERTIFICATE_BYTES')
 space(len(body));local(path).open('xb').write(body)

def inspect_problem(spec,diagnostic,role,owned_stop=False):
 before=pins(spec)
 if role=='producer':
  from tools.E997_input_A import read_all
  from tools import E997_language_A as algorithm
 else:
  assert role=='reference'
  from tools.E997_input_B import read_all
  from tools import E997_language_B as algorithm
 model,keys,frames=read_all(spec);budget=Budget(spec,seconds=spec['actor_seconds']-20);stem=diagnostic.removesuffix('_diagnostics.json');write(stem+'_input_frames_complete.json',dict(source_frames=frames,both_old_certificates_valid=True,no_native_input=True))
 if owned_stop:
  assert all(d['path'].startswith('results/E997/v1/qualification/')for d in spec['inputs'].values())and diagnostic.startswith('results/E997/v1/qualification/')
  raise Censored('OWNED_AFTER_COMPLETE_INPUT_FRAMES')
 space();pending,rows=algorithm.compile(model,keys,budget);macro=Writer(local(stem+'_ledger.jsonl.gz'),spec['ledger_cap']);by_key=[0,0]
 try:
  for i,(key,p,word,rule,q,letters)in enumerate(rows):
   if i%128==0:space()
   try:macro.add(dict(key=key,pending=p,word=word,rule=rule,next_pending=q,emitted_labels=list(letters)))
   except ValueError as e:raise Censored('MACRO_LEDGER')from e
   by_key[key]+=1
  unchanged(before);macro_receipt=macro.receipt();write(stem+'_ledger_complete.json',macro_receipt)
 except Censored:
  prefix=macro.receipt();write(stem+'_macro_prefix_receipt.json',dict(status='CENSORED_CONTAINER_FOR_COMPLETE_MACRO_ROWS_ONLY',retained_rows_by_key=by_key,receipt=prefix));raise
 finally:macro.close()
 write(stem+'_compilation_complete.json',dict(status='COMPLETE_COMPILATION',macro_edges=len(rows),macro_edges_by_key=by_key,pending_states=len(pending),macro_ledger=macro_receipt,source_frames=frames))
 nf=[algorithm.nfa(pending,rows,k,budget)for k in [0,1]];search=Writer(local(stem+'_search.jsonl.gz'),spec['ledger_cap']);emitted=0;answer=None
 def emit(row):
  nonlocal emitted
  if emitted%128==0:space()
  try:search.add(row)
  except ValueError as e:raise Censored('SEARCH_LEDGER')from e
  search.gzip.flush();search.file.flush();emitted+=1
 try:answer=algorithm.decide(*nf,len(keys[0]),budget,emit)
 finally:
  receipt=search.receipt();write(stem+'_search_prefix_receipt.json',dict(status='COMPLETE_CONTAINER_FOR_RETAINED_PREFIX',search_terminated_normally=answer is not None,rows=emitted,receipt=receipt))
 proofs=None
 if answer['distinguishable']:
  proofs=[member(model,key,answer['witness'],budget)for key in keys]
  assert proofs[0]['accepted']is answer['reference_accept']and proofs[1]['accepted']is answer['alternative_accept']and proofs[0]['accepted']!=proofs[1]['accepted']and all(p['exhausted']for p in proofs)
  bounded_json(stem+'_membership_certificate.json',dict(message=answer['witness'],proofs=proofs,source_frames=frames))
 else:assert answer['exhausted']and answer['witness']is None
 unchanged(before);space();bounded_json(diagnostic,dict(algorithm=algorithm.__name__,budget_counts=budget.counts,source_frames=frames,NFA_states=[len(n[0])for n in nf],NFA_arcs=[n[2]for n in nf],search_prefix_rows=emitted,search_prefix_receipt=receipt,shared_direct_DP_oracle_not_independent_documentary_evidence=True))
 return dict(input_frames=frames,input_counts=dict(words=len(model['words']),rules=len(model['rules']),alphabet=len(model['plaintext_alphabet']),keys=2,labels=len(keys[0]),original_ciphertext=len(model['ciphertext'])),macro_edges_by_key=by_key,macro_edges=len(rows),pending_states=len(pending),original_frozen_message_both_certificates_valid=True,distinguishable=answer['distinguishable'],witness=answer['witness'],shortest_witness_length=None if answer['witness']is None else len(answer['witness']),reference_accept=answer['reference_accept'],alternative_accept=answer['alternative_accept'],complete_language_exhaustion=answer['exhausted'],direct_positive_and_negative_membership_certified=proofs is not None,ledger=macro_receipt,prediction_pass=answer['distinguishable'],P1='FROZEN_KEY_LANGUAGES_DISTINGUISHABLE'if answer['distinguishable']else'FROZEN_KEY_LANGUAGES_EXACTLY_EQUIVALENT',no_native_input_or_new_key_or_independent_holdout_evidence=True)
