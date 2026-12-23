import json
from tools.E998_input_contract import pins,unchanged
from tools.E997_budget import Budget,Censored
from tools.E991_ledger_io import Writer
from tools.E997_direct_membership import member
from tools.E896_common import local,write

def space(extra=0):
 folder=local('results/E998/v1');size=sum(p.stat().st_size for p in folder.rglob('*')if p.is_file())if folder.exists()else 0
 if size+extra+8*2**20>240*2**20:raise Censored('SCOPE_STORAGE_WITH_RESERVE')

def bounded_json(path,value):
 body=(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
 if len(body)>96*2**20:raise Censored('CERTIFICATE_BYTES')
 space(len(body));local(path).open('xb').write(body)

def inspect_problem(spec,diagnostic,role,owned_stop=False):
 before=pins(spec)
 if role=='producer':
  from tools.E998_input_A import read_all
  from tools.E997_language_A import nfa
  from tools.E998_direction_A import reference_only
 else:
  assert role=='reference'
  from tools.E998_input_B import read_all
  from tools.E997_language_B import nfa
  from tools.E998_direction_B import reference_only
 model,keys,frames,pending,rows=read_all(spec);budget=Budget(spec,seconds=spec['actor_seconds']-20);stem=diagnostic.removesuffix('_diagnostics.json');write(stem+'_input_frames_complete.json',dict(source_frames=frames,both_old_certificates_valid=True,selected_macro_input='macro_A'if role=='producer'else'macro_B',no_native_input=True))
 if owned_stop:
  assert all(d['path'].startswith('results/E998/v1/qualification/')for d in spec['inputs'].values())and diagnostic.startswith('results/E998/v1/qualification/')
  raise Censored('OWNED_AFTER_COMPLETE_INPUT_FRAMES')
 space();macro=Writer(local(stem+'_ledger.jsonl.gz'),spec['ledger_cap']);counts=[0,0]
 try:
  for i,(key,p,wi,ri,q,letters)in enumerate(rows):
   if i%128==0:space()
   try:macro.add(dict(key=key,pending=p,word=wi,rule=ri,next_pending=q,emitted_labels=list(letters)))
   except ValueError as e:raise Censored('MACRO_LEDGER')from e
   counts[key]+=1
  unchanged(before);receipt=macro.receipt();write(stem+'_ledger_complete.json',receipt)
 except Censored:
  prefix=macro.receipt();write(stem+'_macro_prefix_receipt.json',dict(status='CENSORED_COMPLETE_ROW_PREFIX_CONTAINER',retained_rows_by_key=counts,receipt=prefix));raise
 finally:macro.close()
 write(stem+'_cached_graph_complete.json',dict(status='COMPLETE_FIXED_CACHED_GRAPH_ADMISSION',rows=len(rows),rows_by_key=counts,pending_states=len(pending),ledger=receipt,no_original_macro_recompilation=True))
 nf=[nfa(pending,rows,k,budget)for k in [0,1]];search=Writer(local(stem+'_search.jsonl.gz'),spec['ledger_cap']);emitted=0;answer=None
 def emit(row):
  nonlocal emitted
  if emitted%128==0:space()
  try:search.add(row)
  except ValueError as e:raise Censored('SEARCH_LEDGER')from e
  search.gzip.flush();search.file.flush();emitted+=1
 try:answer=reference_only(*nf,len(keys[0]),budget,emit)
 finally:
  search_receipt=search.receipt();write(stem+'_search_prefix_receipt.json',dict(status='COMPLETE_CONTAINER_FOR_RETAINED_PREFIX',search_terminated_normally=answer is not None,rows=emitted,receipt=search_receipt))
 proofs=None
 if answer['reference_only']:
  proofs=[member(model,key,answer['witness'],budget)for key in keys];assert proofs[0]['accepted']is True and proofs[1]['accepted']is False and all(p['exhausted']for p in proofs)
  bounded_json(stem+'_membership_certificate.json',dict(message=answer['witness'],proofs=proofs,source_frames=frames))
 else:assert answer['exhausted']and answer['witness']is None
 unchanged(before);space();bounded_json(diagnostic,dict(role=role,budget_counts=budget.counts,NFA_states=[len(n[0])for n in nf],NFA_arcs=[n[2]for n in nf],search_prefix_rows=emitted,shared_direct_DP_is_third_method_not_independent_source=True))
 return dict(input_frames=frames,input_counts=dict(words=len(model['words']),rules=len(model['rules']),alphabet=len(model['plaintext_alphabet']),keys=2,labels=len(keys[0]),original_ciphertext=len(model['ciphertext']),macro_rows=len(rows)),macro_edges_by_key=counts,pending_states=len(pending),original_frozen_message_both_certificates_valid=True,prior_alternative_only_certificate_reused=True,reference_only=answer['reference_only'],witness=answer['witness'],shortest_witness_length=None if answer['witness']is None else len(answer['witness']),reference_accept=answer['reference_accept'],alternative_accept=answer['alternative_accept'],complete_inclusion_exhaustion=answer['exhausted'],direct_positive_and_negative_membership_certified=proofs is not None,relation='INCOMPARABLE'if answer['reference_only']else'REFERENCE_STRICT_SUBSET_OF_ALTERNATIVE',ledger=receipt,prediction_pass=answer['reference_only'],P1='REFERENCE_ONLY_MESSAGE_EXISTS'if answer['reference_only']else'REFERENCE_LANGUAGE_INCLUDED_IN_ALTERNATIVE',no_native_input_or_new_key_or_independent_observed_message=True)
