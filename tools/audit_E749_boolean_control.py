"""Independent flat grammar, local graph, CNF, candidate and source-key checks."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
import sys,json,hashlib,ast,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.perf_counter()
for name in ('preregistration','selection_code_freeze','case_freeze','code_freeze','worker_input_freeze','known_output_freeze','unknown_output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E749_'+name+'.json')['bindings'])
for t in ('E749_FIXED_FRESH_SELECTION','E749_KNOWN_MAP_CONTROL','E749_FRESH_BOOLEAN_UNKNOWN'):check_guard(t)
cfg=load('data/processed/E749/search_input.json');truth=load('results/E749/v1/reference_truth.json');sel=load('results/E749/v1/selection_receipt.json');rows=readgz('results/E732/v1/block_consistency.jsonl.gz');inv={(q['case'],q['block_ordinal']):q for q in readgz('results/E734/v1/inverse_queries.jsonl.gz') if q.get('scope')=='EXPOSED_TRAIN_TYPES_ORACLE' and q.get('target_kind')=='ACTUAL'}
excluded={r['group_id'] for r in rows if r['case'] in (0,2)};eligible=[]
for r in sorted(rows,key=lambda r:(r['case'],r['block_ordinal'])):
    if r['case'] in (0,2) or r['group_id'] in excluded:continue
    if r['disposition']=='READY' and not r['identity'] and int(r['actual']['count'])>0 and 40<=len(r['target'])<=120 and 12<=len(set(r['target']))<=22 and inv[r['case'],r['block_ordinal']]['status']=='EXACT':eligible.append(r)
r=eligible[0];assert (r['case'],r['block_ordinal'])==(sel['case'],sel['block_ordinal'])==(truth['case'],truth['block_ordinal']) and truth['group_id']==r['group_id'] not in excluded
assert r['target']==truth['plaintext_unit_stream'] and r['words']==truth['provider_unit_words'] and sel['excluded_groups']==sorted(excluded) and sel['excluded_cases']==[0,2] and not sel['fallback']
minimal=load('results/E743/v1/presentation_input.json');source=load('results/E732/v1/compiled_inventory.json');alphabet=cfg['plaintext_alphabet'];assert alphabet==source['alphabet']==minimal['alphabet'] and cfg['words']==minimal['words'] and cfg['rules']==source['rules'];assert Counter(tuple(r[k] for k in ('u','v','w')) for r in cfg['rules'])==Counter(map(tuple,minimal['triples']))
names=[];cipher=[]
for u in r['target']:
    if u not in names:names.append(u)
    cipher.append(names.index(u))
key=[alphabet.index(u) for u in names];m=len(key);n=len(cipher);assert cipher==cfg['ciphertext'] and key==truth['reference_visible_key'] and (n,m)==(41,17)
assert truth['E734_expected_count']==sel['known_map_expected_count']==inv[r['case'],r['block_ordinal']]['result']['count']=='24'
assert load('results/E749/v1/selection_tests.json')['all_complete'] and load('results/E749/v1/selection_tests.json')['tests']==6
unknown=Path('tools/run_E749_unknown.py').read_text(encoding='utf8');assert 'reference_truth' not in unknown and 'provider_unit_words' not in unknown
reads=[ast.literal_eval(node.args[0]) for node in ast.walk(ast.parse(unknown)) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='load'];assert set(reads)=={'data/metadata/E749_worker_input_freeze.json','data/metadata/E747_installation_freeze_v2.json','results/E748/v1/backend_gate.json','data/processed/E749/search_input.json'}
safe=load('data/metadata/E749_worker_input_freeze.json');assert all(not any(t in p for t in ('reference_truth','block_consistency','inverse_queries','vocabulary_oracles','run_E749_known','gate_E749_known')) for p in safe['bindings']);assert load('results/E749/v1/unknown/started.json')['initial_key_supplied'] is False
rules=sorted([dict(id='ID',u='',v='',w='')]+cfg['rules'],key=lambda r:r['id']);byid={r['id']:r for r in rules};words=tuple(sorted(cfg['words']));wordset=set(words);prefixes=sorted({''}|{r['v'] for r in rules if any(w.startswith(r['v']) for w in words)});records=[];pieces=defaultdict(set);h=hashlib.sha256()
for p in prefixes:
    for word in words:
        if not word.startswith(p):continue
        for rule in rules:
            if rule['v'] not in prefixes or not word.endswith(rule['u']):continue
            length=len(word)-len(p)-len(rule['u'])
            if length<0:continue
            mid=word[len(p):len(p)+length];assert word==p+mid+rule['u'];rec=dict(incoming_prefix=p,word=word,rule_id=rule['id'],emission=mid+rule['w'],outgoing_prefix=rule['v']);records.append(rec);pieces[p].add(rec['emission']);h.update((json.dumps(rec,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode())
assert len(records)==51902 and h.hexdigest()==safe['expected_compiler_transition_sha256'];assert records==readgz('results/E749/v1/unknown/compiler_records.jsonl.gz')
def repeats(s):
    previous={};out=[]
    for j,u in enumerate(s):out.append(j-previous[u] if u in previous else 0);previous[u]=j
    return tuple(out)
index=defaultdict(list);unitids={u:j for j,u in enumerate(alphabet)};units=[]
for idx,rec in enumerate(records):index[rec['incoming_prefix'],repeats(rec['emission'])].append(idx);units.append([unitids[u] for u in rec['emission']])
for rr in index.values():rr.sort(key=lambda idx:(records[idx]['word'],records[idx]['rule_id']))
widths={p:sorted({len(s) for s in pieces[p]},reverse=True) for p in prefixes}
@lru_cache(None)
def candidates(pos,p):return tuple(idx for width in widths.get(p,[]) if pos+width<=n for idx in index.get((p,repeats(cipher[pos:pos+width])),[]))
prop=readgz('results/E749/v1/unknown/propagation.jsonl.gz')[0];gs=[s for s in prop['steps'] if s['kind']=='GRAPH'];assert len(gs)==1 and gs[0]['domains']==[list(range(52)) for _ in range(m)];graph=gs[0]['graph'];assert graph['complete'];back={}
for pos in range(n,-1,-1):
    for p in sorted(prefixes,key=lambda p:(bool(p),p)):
        alive=False
        for idx in candidates(pos,p):
            rec=records[idx];end=pos+len(rec['emission']);q=rec['outgoing_prefix']
            if (end==n and not q) or back.get((end,q),False):alive=True;break
        back[pos,p]=alive
assert {(p,q):b for p,q,b in graph['backward_cells']}==back and graph['root_viable']==back[0,'']
states=graph['states'];edges=graph['edges'];ids={tuple(st):j for j,st in enumerate(states)};assert graph['root_viable'] and states[0]==[0,''] and len(ids)==len(states)==len(edges)==len(graph['expanded']) and all(graph['expanded'])
for node,(pos,p) in enumerate(states):
    expected=[]
    for idx in candidates(pos,p):
        rec=records[idx];end=pos+len(rec['emission']);q=rec['outgoing_prefix'];terminal=end==n and not q
        if not terminal and not back[end,q]:continue
        pairs=sorted([c,u] for c,u in dict(zip(cipher[pos:end],units[idx])).items());expected.append(dict(record=idx,to=None if terminal else ids[end,q],end=end,assignments=pairs))
    assert edges[node]==expected
todo=[0];reachable={0}
while todo:
    node=todo.pop()
    for edge in edges[node]:
        if edge['to'] is not None and edge['to'] not in reachable:reachable.add(edge['to']);todo.append(edge['to'])
assert reachable==set(range(len(states))) and graph['edge_count']==sum(map(len,edges))
dump(Path('results/E749/v1/audit_graph_checkpoint.json'),dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,backward_cells=len(back),states=len(states),edges=graph['edge_count'],seconds=time.perf_counter()-start))
enc=readgz('results/E749/v1/unknown/encoded.jsonl.gz')[0];ledger=enc['variables'];x={};nodevars={};edgevars={}
for var,entry in enumerate(ledger,1):
    if entry['kind']=='KEY':x[entry['label'],entry['value']]=var
    elif entry['kind']=='NODE':nodevars[entry['node']]=var
    else:assert entry['kind']=='EDGE';node=entry['node'];ordinal=entry['ordinal'];assert entry['record']==edges[node][ordinal]['record'];edgevars[node,ordinal]=var
assert len(x)==52*m and set(x)=={(c,v) for c in range(m) for v in range(52)} and set(nodevars)==set(range(len(states))) and set(edgevars)=={(j,k) for j,ee in enumerate(edges) for k in range(len(ee))};assert len(ledger)==len(x)+len(nodevars)+len(edgevars)
assert enc['key_variables']==[[x[c,v] for v in range(52)] for c in range(m)] and enc['node_variables']==[nodevars[j] for j in range(len(states))] and enc['edge_variables']==[[edgevars[j,k] for k in range(len(ee))] for j,ee in enumerate(edges)]
def expected_clauses():
    for c in range(m):
        yield [x[c,v] for v in range(52)]
        for a,b in combinations(range(52),2):yield [-x[c,a],-x[c,b]]
    for v in range(52):
        for a,b in combinations(range(m),2):yield [-x[a,v],-x[b,v]]
    for node,ee in enumerate(edges):
        for ordinal,edge in enumerate(ee):
            ev=edgevars[node,ordinal];yield [-ev,nodevars[node]]
            if edge['to'] is not None:yield [-ev,nodevars[edge['to']]]
            for c,u in edge['assignments']:yield [-ev,x[c,u]]
        yield [-nodevars[node]]+[edgevars[node,k] for k in range(len(ee))]
    yield [nodevars[0]]
clausecount=0
for expected,actual in zip(expected_clauses(),enc['clauses'],strict=True):assert actual==expected;clausecount+=1
answer=readgz('results/E749/v1/unknown/solver_answer.jsonl.gz')[0];accepted=readgz('results/E749/v1/unknown/accepted_key.jsonl.gz');summary=load('results/E749/v1/unknown/summary.json');assert summary['variables']==len(ledger) and summary['clauses']==clausecount and summary['solver_calls']==1 and summary['exact_key_count'] is None
assert answer['status']=='SAT' and len(accepted)==1;model=answer['model'];signed=answer['signed_model'];assert len(model)==len(signed)==len(ledger) and all(type(v) is bool for v in model) and {abs(l) for l in signed}==set(range(1,len(ledger)+1)) and all(model[abs(l)-1]==(l>0) for l in signed)
assert all(any(model[abs(l)-1]==(l>0) for l in clause) for clause in enc['clauses']);assert answer['proof'] is None
pred=accepted[0]['mapping'];assert len(pred)==m and len(set(pred))==m and all(model[x[c,v]-1] for c,v in enumerate(pred))
def witness_check(k,w):
    pending='';output='';spans=[];ridpath=[]
    assert len(w['words'])==len(w['rule_ids'])==len(w['emissions'])==len(w['cipher_spans'])
    for word,rid,piece in zip(w['words'],w['rule_ids'],w['emissions']):
        rule=byid[rid];length=len(word)-len(pending)-len(rule['u']);assert word in wordset and length>=0;mid=word[len(pending):len(pending)+length];assert word==pending+mid+rule['u'] and piece==mid+rule['w'];pos=len(output);ridpath.append((pos,pending,word,rid,piece));spans.append([pos,pos+len(piece)]);output+=piece;pending=rule['v']
    assert not pending and output==w['output']==''.join(alphabet[k[c]] for c in cipher) and spans==w['cipher_spans'];return ridpath
predpath=witness_check(pred,accepted[0]['witness']);current=0
assert len(accepted[0]['path'])==len(predpath)
for (node,ordinal),details in zip(accepted[0]['path'],predpath):
    assert node==current and model[nodevars[node]-1] and model[edgevars[node,ordinal]-1];edge=edges[node][ordinal];rec=records[edge['record']];assert (states[node][0],rec['incoming_prefix'],rec['word'],rec['rule_id'],rec['emission'])==details;current=edge['to']
assert current is None
dump(Path('results/E749/v1/audit_cnf_checkpoint.json'),dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,variables=len(ledger),clauses=clausecount,SAT_model_checked=True,candidate_original_word_rule_path=True,seconds=time.perf_counter()-start))
target=truth['plaintext_unit_stream'];flat=defaultdict(list)
for idx,rec in enumerate(records):flat[rec['incoming_prefix']].append(idx)
@lru_cache(None)
def literal_choices(pos,p):return tuple(sorted((idx for idx in flat[p] if target.startswith(records[idx]['emission'],pos)),key=lambda idx:(-len(records[idx]['emission']),records[idx]['word'],records[idx]['rule_id'])))
@lru_cache(None)
def count_literal(pos,p):
    total=0
    for idx in literal_choices(pos,p):
        rec=records[idx];end=pos+len(rec['emission']);q=rec['outgoing_prefix']
        if end==n and not q:total+=1
        else:assert (end,int(not q))>(pos,int(not p));total+=count_literal(end,q)
    return total
assert str(count_literal(0,''))==truth['E734_expected_count']=='24'
known=readgz('results/E749/v1/known/accepted_keys.jsonl.gz');assert len(known)==1 and known[0]['mapping']==key and known[0]['exact_count'] and known[0]['derivation_count_in_retained_graph']=='24';knownpath=witness_check(key,known[0]['witness'])
kg=readgz('results/E749/v1/known/graph.jsonl.gz')[0];ks=load('results/E749/v1/known/summary.json');assert ks['status']=='EXACT' and ks['exact_key_count']==1 and ks['exact_analysis_count']=='24' and kg['ciphertext']==cipher and kg['initial_map']==key and all(kg['expanded']) and kg['unfinished_node'] is None and not kg['dfs_stack'] and kg['censor_decision'] is None
kstates=kg['states'];kedges=kg['edges'];kids={(p,q):j for j,(p,q,k) in enumerate(kstates)};assert len(kids)==len(kstates) and all(k==key for p,q,k in kstates)
for node,(pos,p,k) in enumerate(kstates):
    assert [e['record'] for e in kedges[node]]==list(literal_choices(pos,p))
    for ordinal,e in enumerate(kedges[node]):
        rec=records[e['record']];end=pos+len(rec['emission']);q=rec['outgoing_prefix'];terminal=end==n and not q
        assert e==dict(record=e['record'],to=None if terminal else kids[end,q],terminal_key=key if terminal else None)
    if node:
        par,ordinal=kg['parents'][node];assert kedges[par][ordinal]['to']==node
kweight=[0]*len(kstates);kweight[0]=1;knownanalyses=0
for node in sorted(range(len(kstates)),key=lambda j:(kstates[j][0],int(not kstates[j][1]))):
    for e in kedges[node]:
        if e['to'] is None:knownanalyses+=kweight[node]
        else:kweight[e['to']]+=kweight[node]
assert all(kweight) and knownanalyses==24 and len(kstates)==ks['states'] and sum(map(len,kedges))==ks['edges']
# Construct an independent Boolean extension of the certified reference path.
recordids={(r['incoming_prefix'],r['word'],r['rule_id']):j for j,r in enumerate(records)};truthmodel=[False]*len(ledger)
for c,v in enumerate(key):truthmodel[x[c,v]-1]=True
for pos,p,word,rid,piece in knownpath:
    node=ids[pos,p];record=recordids[p,word,rid];assert records[record]['emission']==piece;ordinal=next(j for j,e in enumerate(edges[node]) if e['record']==record);truthmodel[nodevars[node]-1]=True;truthmodel[edgevars[node,ordinal]-1]=True
assert all(any(truthmodel[abs(l)-1]==(l>0) for l in clause) for clause in enc['clauses'])
evaluation=load('results/E749/v1/evaluation.json');same=pred==key;assert evaluation['reference_key_found']==same and evaluation['nonuniqueness_pending_independent_certificate']==(not same) and evaluation['unknown_output_freeze_sha256']==sha('data/metadata/E749_unknown_output_freeze.json')
status='REFERENCE_KEY_RECOVERED_NO_UNIQUENESS_CLAIM' if same else 'VALID_DISTINCT_KEY_CERTIFIES_MODEL_NONUNIQUENESS'
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1='PASS',P2='PASS' if same else 'FAIL',status=status,selection_fixtures=6,case=sel['case'],block_ordinal=sel['block_ordinal'],unit_length=n,visible_symbols=m,compiler_records=len(records),backward_cells=len(back),complete_relaxed_states=len(states),complete_relaxed_edges=graph['edge_count'],CNF_variables=len(ledger),CNF_clauses=clausecount,all_candidate_model_clauses_checked=True,candidate_original_word_rule_witness_edges=len(predpath),reference_original_word_rule_witness_edges=len(knownpath),reference_model_extension_checked=True,known_inverse_analyses='24',known_search_states=len(kstates),known_search_edges=sum(map(len,kedges)),full_keys_certified=1 if same else 2,distinct_key_count_lower_bound=1 if same else 2,exact_key_count=None,candidate_is_reference=same,unknown_dataflow_reviewed=True,OS_isolation_claim=False,producer_or_backend_helpers_imported=False,unverified_UNSAT_not_accepted=True,no_native_language_key_or_meaning_claim=True,seconds=time.perf_counter()-start)
p=Path('results/E749/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
