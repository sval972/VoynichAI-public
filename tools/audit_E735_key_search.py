"""Independent flat compiler, repeat-distance matcher and saved-DAG audit.

No imports of producer compiler, signature, unification or search functions.
"""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
from functools import lru_cache
import sys,json,hashlib,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','selection_code_freeze','case_selection_freeze','code_freeze','worker_input_freeze','known_output_freeze','unknown_output_freeze','audit_code_freeze']:
    verify_bindings(load('data/metadata/E735_'+name+'.json')['bindings'])
for tag in ['E735_FIXED_CASE_SELECTION','E735_SCIENTIFIC_QUALIFICATION','E735_KNOWN_MAP_CONTROL','E735_UNKNOWN_VISIBLE_KEY']:check_guard(tag)
cfg=load('data/processed/E735/search_input.json');truth=load('results/E735/v1/reference_truth.json');sel=load('results/E735/v1/selection_receipt.json')
original=readgz('results/E732/v1/block_consistency.jsonl.gz');inv={(r['case'],r['block_ordinal']):r for r in readgz('results/E734/v1/inverse_queries.jsonl.gz') if r.get('scope')=='EXPOSED_TRAIN_TYPES_ORACLE' and r.get('target_kind')=='ACTUAL'}
eligible=[]
for row in sorted(original,key=lambda r:(r['case'],r['block_ordinal'])):
    if row['disposition']=='READY' and not row['identity'] and int(row['actual']['count'])>0 and 40<=len(row['target'])<=120 and 12<=len(set(row['target']))<=22 and inv[row['case'],row['block_ordinal']]['status']=='EXACT':eligible.append(row)
r=eligible[0];assert (r['case'],r['block_ordinal'])==(sel['case'],sel['block_ordinal'])==(truth['case'],truth['block_ordinal'])
assert truth['plaintext_unit_stream']==r['target'] and truth['provider_unit_words']==r['words']
alphabet=load('results/E732/v1/compiled_inventory.json')['alphabet'];assert cfg['plaintext_alphabet']==alphabet and cfg['words']==readgz('results/E734/v1/vocabulary_oracles.jsonl.gz')[0]['words'] and cfg['rules']==load('results/E732/v1/compiled_inventory.json')['rules']
seen=[];cipher=[]
for u in r['target']:
    if u not in seen:seen.append(u)
    cipher.append(seen.index(u))
key=[alphabet.index(u) for u in seen];assert cipher==cfg['ciphertext'] and key==truth['reference_visible_key'] and len(key)==cfg['visible_symbols']==21
assert sel['known_map_expected_count']==truth['E734_expected_known_map_analysis_count']==inv[r['case'],r['block_ordinal']]['result']['count']=='1'
assert set(cfg)=={'ciphertext','visible_symbols','plaintext_alphabet','words','rules','max_states','max_edges','seconds_cap','max_compiler_records','max_trie_nodes'}
safe=load('data/metadata/E735_worker_input_freeze.json');assert set(safe['bindings'])=={'data/processed/E735/search_input.json','src/statistics/unknown_key_junction.py','src/statistics/inverse_word_junction.py','tools/E735_worker_common.py','tools/run_E735_unknown.py'}
unknown=Path('tools/run_E735_unknown.py').read_text(encoding='utf8');common=Path('tools/E735_worker_common.py').read_text(encoding='utf8')
assert "run_worker('unknown',None)" in unknown
# Code/data-flow review of explicit reads, not an OS sandbox or security audit.
assert [ast.literal_eval(n.args[0]) for n in ast.walk(ast.parse(common)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='load']==['data/metadata/E735_worker_input_freeze.json','data/processed/E735/search_input.json']
assert 'reference_truth' not in common and 'reference_truth' not in unknown
assert load('results/E735/v1/unknown/started.json')['initial_map_supplied'] is False
rules=sorted([dict(id='ID',u='',v='',w='')]+cfg['rules'],key=lambda r:r['id']);byid={r['id']:r for r in rules};words=tuple(sorted(cfg['words']));wordset=set(words)
prefixes=[p for p in sorted({''}|{r['v'] for r in rules}) if any(w.startswith(p) for w in words)]
records=[];h=hashlib.sha256();pieces=defaultdict(set)
for prefix in prefixes:
    for word in words:
        if word[:len(prefix)]!=prefix:continue
        for rule in rules:
            n=len(word)-len(prefix)-len(rule['u'])
            if n<0 or rule['v'] not in prefixes:continue
            middle=word[len(prefix):len(prefix)+n]
            if word!=prefix+middle+rule['u']:continue
            rec=dict(incoming_prefix=prefix,word=word,rule_id=rule['id'],emission=middle+rule['w'],outgoing_prefix=rule['v'])
            records.append(rec);h.update((json.dumps(rec,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode());pieces[prefix].add(rec['emission'])
receipt=dict(status='COMPLETE',words=len(words),incoming_prefixes=len(prefixes),transition_records=len(records),trie_nodes=sum(1+len({e[:j] for e in es for j in range(1,len(e)+1)}) for es in pieces.values()),transition_sha256=h.hexdigest(),word_list_sha256=hashlib.sha256(json.dumps(words,ensure_ascii=True,separators=(',',':')).encode()).hexdigest(),ordering='EMISSION_LENGTH_THEN_WORD_STRING_THEN_RULE_ID')
assert len(records)==51902
# Previous receipt adds scope/case/block fields; compare only actual compiler fields.
previous=load('results/E734/v1/compiler_receipts.json')[0];assert all(previous[k]==v for k,v in receipt.items())
def repeats(seq):
    last={};out=[]
    for i,x in enumerate(seq):out.append(i-last[x] if x in last else 0);last[x]=i
    return tuple(out)
pattern_index=defaultdict(list)
for idx,rec in enumerate(records):pattern_index[rec['incoming_prefix'],repeats(rec['emission'])].append(idx)
for choices in pattern_index.values():choices.sort(key=lambda i:(records[i]['word'],records[i]['rule_id']))
widths={p:sorted({len(e) for e in pieces[p]},reverse=True) for p in prefixes}
unitids={u:i for i,u in enumerate(alphabet)}
def unify(mapping,labels,units):
    proposed=dict(enumerate(mapping));inverse={v:c for c,v in proposed.items() if v!=-1}
    for c,u in zip(labels,units):
        v=unitids[u]
        if proposed[c]!=-1 and proposed[c]!=v:return None
        if v in inverse and inverse[v]!=c:return None
        proposed[c]=v;inverse[v]=c
    return [proposed[j] for j in range(len(mapping))]
def candidates(state):
    pos,prefix,mapping=state
    for width in widths.get(prefix,[]):
        if pos+width>len(cipher):continue
        for idx in pattern_index.get((prefix,repeats(cipher[pos:pos+width])),[]):
            yield idx,unify(mapping,cipher[pos:pos+width],records[idx]['emission'])
counts={};totalstates=totaledges=0
for arm in ['known','unknown']:
    out=Path('results/E735/v1')/arm;s=load(out/'summary.json');g=readgz(out/'graph.jsonl.gz')[0];accepted=readgz(out/'accepted_keys.jsonl.gz')
    assert receipt==g['compiler_receipt']==load(out/'compiler_receipt.json')
    assert g['ciphertext']==cipher and g['initial_map']==(key if arm=='known' else [-1]*21)
    states=g['states'];edges=g['edges'];expanded=g['expanded'];parents=g['parents'];ids={json.dumps(st):i for i,st in enumerate(states)}
    assert len(ids)==len(states)==s['states'] and len(states)==len(edges)==len(expanded)==len(parents)
    assert states[0]==[0,'',g['initial_map']] and parents[0] is None
    nedge=0;terminal=Counter();weight=[0]*len(states);weight[0]=1
    for node,state in enumerate(states):
        pos,prefix,mapping=state;assigned=[v for v in mapping if v!=-1]
        assert 0<=pos<=len(cipher) and prefix in prefixes and len(mapping)==21 and len(set(assigned))==len(assigned) and all(-1<=v<52 for v in mapping)
        if node:
            par,ei=parents[node];assert edges[par][ei]['to']==node
        seenrecords=set()
        for e in edges[node]:
            idx=e['record'];assert idx not in seenrecords;seenrecords.add(idx);rec=records[idx]
            assert rec['incoming_prefix']==prefix and pos+len(rec['emission'])<=len(cipher)
            newmap=unify(mapping,cipher[pos:pos+len(rec['emission'])],rec['emission']);assert newmap is not None
            end=pos+len(rec['emission']);newprefix=rec['outgoing_prefix'];is_terminal=end==len(cipher) and not newprefix
            assert is_terminal==(e['to'] is None)
            if is_terminal:assert -1 not in newmap and e['terminal_key']==newmap
            else:
                assert states[e['to']]==[end,newprefix,newmap] and e['terminal_key'] is None
                assert (end,int(not newprefix))>(pos,int(not prefix))
            nedge+=1
        if expanded[node]:
            expected=[idx for idx,k in candidates(state) if k is not None]
            assert [e['record'] for e in edges[node]]==expected
    assert nedge==s['edges']==g['edge_count'] and sum(expanded)==s['expanded_states']==g['expanded_count']
    if s['status']=='EXACT':assert all(expanded) and not g['dfs_stack'] and g['unfinished_node'] is None and g['censor_decision'] is None
    else:
        # This actual run stopped while enumerating the root, before DFS could visit children.
        assert s['reason']=='STATE_CAP' and len(states)==10000 and not any(expanded) and g['unfinished_node']==0
        cursor=g['candidate_cursor'];choices=list(candidates(states[0]));idx,newmap=choices[cursor]
        assert idx==g['censor_decision']['next_record'] and newmap is not None
        rec=records[idx];nextstate=[len(rec['emission']),rec['outgoing_prefix'],newmap]
        assert json.dumps(nextstate) not in ids and not (len(rec['emission'])==len(cipher) and not rec['outgoing_prefix'])
        assert [e['record'] for e in edges[0]]==[i for i,k in choices[:cursor] if k is not None]
        assert set(g['dfs_stack'])==set(range(1,len(states))) and len(set(g['dfs_stack']))==len(g['dfs_stack'])
        assert all(not es for es in edges[1:]) and not list(out.glob('checkpoint_*.jsonl.gz'))
    for node in sorted(range(len(states)),key=lambda i:(states[i][0],int(not states[i][1]))):
        for e in edges[node]:
            if e['to'] is None:terminal[tuple(e['terminal_key'])]+=weight[node]
            else:weight[e['to']]+=weight[node]
    assert all(weight) and len(terminal)==s['valid_key_count_lower_bound'] and str(sum(terminal.values()))==s['valid_analysis_count_lower_bound']
    assert len(accepted)==len(terminal) and [a['mapping'] for a in accepted]==[list(k) for k in sorted(terminal)]
    for a in accepted:
        k=tuple(a['mapping']);assert str(terminal[k])==a['derivation_count_in_retained_graph'] and a['exact_count']==(s['status']=='EXACT')
        w=a['witness'];pending='';pos=0;emitted=[]
        assert len(w['words'])==len(w['rule_ids'])==len(w['emissions'])==len(w['cipher_spans'])
        for word,rid,piece,span in zip(w['words'],w['rule_ids'],w['emissions'],w['cipher_spans']):
            rule=byid[rid];n=len(word)-len(pending)-len(rule['u']);assert word in wordset and n>=0
            middle=word[len(pending):len(pending)+n];assert word==pending+middle+rule['u'] and piece==middle+rule['w'] and span==[pos,pos+len(piece)]
            pos+=len(piece);pending=rule['v'];emitted.append(piece)
        assert not pending and pos==len(cipher) and ''.join(emitted)==w['output']==''.join(alphabet[k[c]] for c in cipher)
    if s['status']=='EXACT':assert s['exact_key_count']==len(terminal) and s['exact_analysis_count']==str(sum(terminal.values()))
    else:assert s['exact_key_count'] is None and s['exact_analysis_count'] is None
    counts[arm]=dict(states=len(states),edges=nedge,accepted_keys=len(terminal),labelled_analyses_lower_bound=str(sum(terminal.values())),status=s['status'])
    totalstates+=len(states);totaledges+=nedge
# Independently solve the known plaintext with backward flat emissions.
target=truth['plaintext_unit_stream'];flat=defaultdict(list)
for rec in records:flat[rec['incoming_prefix']].append(rec)
@lru_cache(None)
def back(pos,prefix):
    total=0
    for rec in flat[prefix]:
        if not target.startswith(rec['emission'],pos):continue
        end=pos+len(rec['emission']);p=rec['outgoing_prefix']
        if end==len(target) and not p:total+=1
        else:
            assert (end,int(not p))>(pos,int(not prefix));total+=back(end,p)
    return total
assert back(0,'')==1 and counts['known']['accepted_keys']==1
assert load('results/E735/v1/scientific_tests.json')['all_complete'] and load('results/E735/v1/known_gate.json')['status']=='PASS'
evaluation=load('results/E735/v1/evaluation.json');assert evaluation['status']=='SEARCH_INSUFFICIENT' and evaluation['P1']==evaluation['P2']=='NOT_ACHIEVED_WITHIN_CAP' and evaluation['unknown_output_freeze_sha256']==sha('data/metadata/E735_unknown_output_freeze.json')
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1=evaluation['P1'],P2=evaluation['P2'],status='SEARCH_INSUFFICIENT',compiler_records=len(records),states_checked=totalstates,edges_checked=totaledges,arms=counts,independent_known_plaintext_inverse_count='1',selection_and_canonical_renaming_replayed=True,unknown_input_dataflow_reviewed=True,unknown_security_isolation_claim=False,producer_helpers_imported=False,method='Independent flat source compiler, repeat-distance patterns, bidirectional unification, all retained graph edges/states/parents, complete-node successor checks and DAG forward pathweights',no_unsearched_solution_count_claim=True,no_native_key_or_language_claim=True)
p=Path('results/E735/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
