"""Independent source compiler, repeat-distance, residual-flow and DAG checks.

No producer compiler, pruning, signature, unification or search imports.
"""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter,deque
from functools import lru_cache
import sys,json,hashlib,ast,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.perf_counter()
for name in ('preregistration','selection_code_freeze','case_freeze','code_freeze','worker_input_freeze','known_output_freeze','pruning_output_freeze','unknown_output_freeze','audit_code_freeze'):
    verify_bindings(load('data/metadata/E745_'+name+'.json')['bindings'])
for tag in ('E745_FIXED_FRESH_SELECTION','E745_KNOWN_CONTROL','E745_PRUNING_CONTROL','E745_BASE_UNKNOWN','E745_FILTERED_UNKNOWN'):check_guard(tag)
cfg=load('data/processed/E745/search_input.json');truth=load('results/E745/v1/reference_truth.json');sel=load('results/E745/v1/selection_receipt.json')
original=readgz('results/E732/v1/block_consistency.jsonl.gz');inverse={(q['case'],q['block_ordinal']):q for q in readgz('results/E734/v1/inverse_queries.jsonl.gz') if q.get('scope')=='EXPOSED_TRAIN_TYPES_ORACLE' and q.get('target_kind')=='ACTUAL'}
oldgroups={r['group_id'] for r in original if r['case']==0};assert len(oldgroups)==1
eligible=[]
for r in sorted(original,key=lambda x:(x['case'],x['block_ordinal'])):
    if r['case']==0 or r['group_id'] in oldgroups:continue
    if r['disposition']=='READY' and not r['identity'] and int(r['actual']['count'])>0 and 40<=len(r['target'])<=120 and 12<=len(set(r['target']))<=22 and inverse[r['case'],r['block_ordinal']]['status']=='EXACT':eligible.append(r)
r=eligible[0];assert (r['case'],r['block_ordinal'])==(sel['case'],sel['block_ordinal'])==(truth['case'],truth['block_ordinal'])
assert truth['plaintext_unit_stream']==r['target'] and truth['provider_unit_words']==r['words'] and truth['group_id']==r['group_id'] not in oldgroups
minimal=load('results/E743/v1/presentation_input.json');source=load('results/E732/v1/compiled_inventory.json')
alphabet=cfg['plaintext_alphabet'];assert alphabet==minimal['alphabet']==source['alphabet'] and cfg['words']==minimal['words'] and cfg['rules']==source['rules']
assert Counter(tuple(x[k] for k in ('u','v','w')) for x in cfg['rules'])==Counter(map(tuple,minimal['triples']))
names=[];cipher=[]
for u in r['target']:
    if u not in names:names.append(u)
    cipher.append(names.index(u))
key=[alphabet.index(u) for u in names];m=len(key)
assert cipher==cfg['ciphertext'] and key==truth['reference_visible_key'] and m==cfg['visible_symbols']==19
expectedcount=inverse[r['case'],r['block_ordinal']]['result']['count'];assert expectedcount==truth['E734_known_map_expected_count']==sel['known_map_expected_count']=='3'
assert load('results/E745/v1/selection_tests.json')['all_complete'] and load('results/E745/v1/selection_tests.json')['tests']==8
assert set(cfg)=={'ciphertext','visible_symbols','plaintext_alphabet','words','rules','max_states','max_edges','key_phase_seconds','relax_phase_seconds','relax_max_edges','relax_max_states','max_passes'}
assert cfg['max_states']==10000 and cfg['max_edges']==100000 and cfg['key_phase_seconds']==120 and cfg['relax_phase_seconds']==60 and cfg['relax_max_states']==10000 and cfg['relax_max_edges']==1000000 and cfg['max_passes']==8
# Explicit data-flow review, not an operating-system isolation/security claim.
common=Path('tools/E745_worker_common.py').read_text(encoding='utf8');tree=ast.parse(common)
assert 'reference_truth' not in common and 'provider_unit_words' not in common
reads=[ast.literal_eval(n.args[0]) for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('load','readgz')]
assert set(reads)=={'data/metadata/E745_worker_input_freeze.json','data/processed/E745/search_input.json','data/metadata/E745_pruning_output_freeze.json','results/E745/v1/pruning/propagation.jsonl.gz'}
safe=load('data/metadata/E745_worker_input_freeze.json');assert all(not any(x in p for x in ('reference_truth','block_consistency','inverse_queries','vocabulary_oracles','gate_E745','run_E745_known')) for p in safe['bindings'])
for arm in ('pruning','base','filtered'):
    entry=Path('tools/run_E745_'+arm+'.py').read_text(encoding='utf8');assert "run('"+arm+"')" in entry and 'reference_truth' not in entry
    assert load('results/E745/v1/'+arm+'/started.json')['initial_map_supplied'] is False
# Flat source-definition compiler, prefix and literal suffix tests before slicing.
rules=sorted([dict(id='ID',u='',v='',w='')]+cfg['rules'],key=lambda x:x['id']);byid={r['id']:r for r in rules};words=tuple(sorted(cfg['words']));wordset=set(words)
prefixes=sorted({''}|{r['v'] for r in rules if any(w.startswith(r['v']) for w in words)})
records=[];pieces=defaultdict(set);h=hashlib.sha256()
for prefix in prefixes:
    for word in words:
        if not word.startswith(prefix):continue
        for rule in rules:
            if rule['v'] not in prefixes or not word.endswith(rule['u']):continue
            n=len(word)-len(prefix)-len(rule['u'])
            if n<0:continue
            mid=word[len(prefix):len(prefix)+n]
            assert word==prefix+mid+rule['u']
            rec=dict(incoming_prefix=prefix,word=word,rule_id=rule['id'],emission=mid+rule['w'],outgoing_prefix=rule['v'])
            records.append(rec);pieces[prefix].add(rec['emission']);h.update((json.dumps(rec,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode())
receipt=dict(status='COMPLETE',words=len(words),incoming_prefixes=len(prefixes),transition_records=len(records),trie_nodes=sum(1+len({s[:j] for s in ss for j in range(1,len(s)+1)}) for ss in pieces.values()),transition_sha256=h.hexdigest(),word_list_sha256=hashlib.sha256(json.dumps(words,ensure_ascii=True,separators=(',',':')).encode()).hexdigest(),ordering='EMISSION_LENGTH_THEN_WORD_STRING_THEN_RULE_ID')
assert len(records)==51902 and receipt['transition_sha256']==safe['expected_compiler_transition_sha256']
assert records==readgz('results/E745/v1/pruning/compiler_records.jsonl.gz')
def repeats(seq):
    previous={};out=[]
    for j,x in enumerate(seq):out.append(j-previous[x] if x in previous else 0);previous[x]=j
    return tuple(out)
pattern=defaultdict(list);units=[];unitids={u:j for j,u in enumerate(alphabet)}
for idx,rec in enumerate(records):pattern[rec['incoming_prefix'],repeats(rec['emission'])].append(idx);units.append([unitids[u] for u in rec['emission']])
for ll in pattern.values():ll.sort(key=lambda i:(records[i]['word'],records[i]['rule_id']))
widths={p:sorted({len(s) for s in pieces[p]},reverse=True) for p in prefixes}
@lru_cache(None)
def candidate_ids(pos,prefix):
    return tuple(idx for width in widths.get(prefix,[]) if pos+width<=len(cipher) for idx in pattern.get((prefix,repeats(cipher[pos:pos+width])),[]))
def pairs(idx,pos):return sorted(dict(zip(cipher[pos:pos+len(units[idx])],units[idx])).items())
def unify(mapping,idx,pos):
    p=dict(enumerate(mapping));inverse={v:c for c,v in p.items() if v!=-1}
    for c,v in pairs(idx,pos):
        if p[c]!=-1 and p[c]!=v:return None
        if v in inverse and inverse[v]!=c:return None
        p[c]=v;inverse[v]=c
    return [p[j] for j in range(m)]
def local(idx,pos,domain):return all(v in domain[c] for c,v in pairs(idx,pos))
# Edmonds-Karp residual network: independent of producer's recursive DFS matcher.
def flow_match(domain,forced=None):
    domain=[set(d) for d in domain]
    if forced is not None:
        c,v=forced
        if v not in domain[c]:return False
        domain[c]={v}
        for j in range(m):
            if j!=c:domain[j].discard(v)
    source=0;sink=1+m+len(alphabet);adj=defaultdict(list);capacity={}
    def add(a,b):adj[a].append(b);adj[b].append(a);capacity[a,b]=1;capacity[b,a]=0
    for j,d in enumerate(domain):
        add(source,1+j)
        for v in sorted(d):add(1+j,1+m+v)
    for v in range(len(alphabet)):add(1+m+v,sink)
    total=0
    while total<m:
        parent={source:None};todo=deque([source])
        while todo and sink not in parent:
            a=todo.popleft()
            for b in adj[a]:
                if b not in parent and capacity[a,b]>0:parent[b]=a;todo.append(b)
        if sink not in parent:return False
        b=sink
        while parent[b] is not None:a=parent[b];capacity[a,b]-=1;capacity[b,a]+=1;b=a
        total+=1
    return True
prop=readgz('results/E745/v1/pruning/propagation.jsonl.gz')[0];domain=[list(range(52)) for _ in range(m)];lastgraph=None;graphstats=[];probeschecked=0
for step in prop['steps']:
    if step['kind']=='GRAPH':
        assert step['domains']==domain;g=step['graph'];lastgraph=g;assert g['complete'];back={}
        # Opposite construction direction to saved reachability traversal: recurrence
        # computed over all ranked cells, then validate every reachable successor.
        for pos in range(len(cipher),-1,-1):
            for prefix in sorted(prefixes,key=lambda p:(bool(p),p)):
                alive=False
                for idx in candidate_ids(pos,prefix):
                    if not local(idx,pos,domain):continue
                    rec=records[idx];end=pos+len(rec['emission']);q=rec['outgoing_prefix']
                    if (end==len(cipher) and not q) or back.get((end,q),False):alive=True;break
                back[pos,prefix]=alive
        assert {(p,s):v for p,s,v in g['backward_cells']}==back and g['root_viable']==back[0,'']
        states=g['states'];edges=g['edges'];assert len(states)==len(edges)==len(g['expanded']) and all(g['expanded']);ids={tuple(s):j for j,s in enumerate(states)};assert len(ids)==len(states)
        assert g['root_viable'] and states[0]==[0,''];reachable={0};todo=[0]
        for node,(pos,prefix) in enumerate(states):
            expected=[]
            for idx in candidate_ids(pos,prefix):
                if not local(idx,pos,domain):continue
                rec=records[idx];end=pos+len(rec['emission']);q=rec['outgoing_prefix'];terminal=end==len(cipher) and not q
                if not terminal and not back[end,q]:continue
                expected.append(dict(record=idx,to=None if terminal else ids[end,q],end=end,assignments=[list(p) for p in pairs(idx,pos)]))
            assert edges[node]==expected
        while todo:
            node=todo.pop()
            for e in edges[node]:
                if e['to'] is not None and e['to'] not in reachable:reachable.add(e['to']);todo.append(e['to'])
        assert reachable==set(range(len(states))) and sum(map(len,edges))==g['edge_count']
        graphstats.append(dict(pass_index=step['pass_index'],backward_cells=len(back),states=len(states),edges=g['edge_count']))
    elif step['kind']=='OCCURRENCE_SUPPORT':
        assert step['domains_in']==domain;support=[set() for _ in cipher]
        for node,es in enumerate(lastgraph['edges']):
            pos,prefix=lastgraph['states'][node]
            for e in es:
                for j,v in enumerate(units[e['record']]):support[pos+j].add(v)
        assert [sorted(d) for d in support]==step['position_support'];new=[set(d) for d in domain]
        for pos,c in enumerate(cipher):new[c]&=support[pos]
        domain=[sorted(d) for d in new];assert step['domains_out']==domain
    else:
        assert step['kind']=='INJECTIVITY' and step['domains_in']==domain and step['has_matching']==flow_match(domain)
        expected=[dict(label=j,value=v,supported=flow_match(domain,(j,v))) for j,d in enumerate(domain) for v in d];probeschecked+=len(expected);assert step['probes']==expected
        domain=[[p['value'] for p in expected if p['label']==j and p['supported']] for j in range(m)];assert step['domains_out']==domain
    assert all(v in domain[j] for j,v in enumerate(key))
assert prop['status']=='FIXPOINT' and prop['reason'] is None and prop['censor_partial'] is None and prop['domains']==domain and prop['last_complete_graph']==lastgraph and prop['key_count_not_computed'] and prop['nonempty_domains_not_solution']
assert prop['compiler_receipt']==receipt
assert sum(map(len,domain))==850 and len(graphstats)==3 and len(prop['steps'])==9
mask={tuple(st):{e['record'] for e in lastgraph['edges'][j]} for j,st in enumerate(lastgraph['states'])}
dump(Path('results/E745/v1/audit_pruning_checkpoint.json'),dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,graphs=graphstats,matching_probes=probeschecked,reference_retained=True,seconds=time.perf_counter()-start))
def allowed(state,idx,domains=None,edge_mask=None):
    pos,prefix,mapping=state;k=unify(mapping,idx,pos)
    if k is None:return None
    if domains is not None and any(v!=-1 and v not in domains[j] for j,v in enumerate(k)):return None
    if edge_mask is not None and idx not in edge_mask.get((pos,prefix),set()):return None
    return k
arms={};totalstates=totaledges=witnesses=0
for arm in ('known','base','filtered'):
    out=Path('results/E745/v1',arm);s=load(out/'summary.json');g=readgz(out/'graph.jsonl.gz')[0];accepted=readgz(out/'accepted_keys.jsonl.gz')
    assert receipt==g['compiler_receipt']==load(out/'compiler_receipt.json')
    initial=key if arm=='known' else [-1]*m;assert g['ciphertext']==cipher and g['initial_map']==initial
    ds=domain if arm=='filtered' else None;mk=mask if arm=='filtered' else None
    states=g['states'];edges=g['edges'];expanded=g['expanded'];parents=g['parents'];ids={json.dumps(st):j for j,st in enumerate(states)}
    assert len(ids)==len(states)==s['states'] and len(states)==len(edges)==len(expanded)==len(parents)
    assert states[0]==[0,'',initial] and parents[0] is None
    nedge=0
    for node,state in enumerate(states):
        pos,prefix,mapping=state;values=[v for v in mapping if v!=-1]
        assert 0<=pos<=len(cipher) and prefix in prefixes and len(mapping)==m and len(values)==len(set(values)) and all(-1<=v<52 for v in mapping)
        if node:par,ei=parents[node];assert edges[par][ei]['to']==node
        seen=set()
        for e in edges[node]:
            idx=e['record'];assert idx not in seen;seen.add(idx);rec=records[idx]
            assert rec['incoming_prefix']==prefix and pos+len(rec['emission'])<=len(cipher) and idx in candidate_ids(pos,prefix)
            k=allowed(state,idx,ds,mk);assert k is not None;end=pos+len(rec['emission']);q=rec['outgoing_prefix'];terminal=end==len(cipher) and not q
            assert terminal==(e['to'] is None)
            if terminal:assert -1 not in k and e['terminal_key']==k
            else:assert states[e['to']]==[end,q,k] and e['terminal_key'] is None and (end,int(not q))>(pos,int(not prefix))
            nedge+=1
        if expanded[node]:assert [e['record'] for e in edges[node]]==[idx for idx in candidate_ids(pos,prefix) if allowed(state,idx,ds,mk) is not None]
        elif node!=g['unfinished_node']:assert not edges[node]
    assert nedge==s['edges']==g['edge_count'] and sum(expanded)==s['expanded_states']==g['expanded_count'] and sum(not e for e in expanded)==s['unexpanded_states']
    # Reconstruct DFS discovery, first-parent provenance and exact saved frontier.
    stack=[0];discovered={0};completed=set()
    while stack:
        node=stack.pop();new=[]
        for ei,e in enumerate(edges[node]):
            child=e['to']
            if child is not None and child not in discovered:
                assert child==len(discovered) and parents[child]==[node,ei];discovered.add(child);new.append(child)
        stack.extend(reversed(new))
        if node==g['unfinished_node']:break
        assert expanded[node];completed.add(node)
    assert discovered==set(range(len(states))) and completed=={j for j,x in enumerate(expanded) if x} and stack==g['dfs_stack']
    if s['status']=='EXACT':assert all(expanded) and not stack and g['unfinished_node'] is None and g['censor_decision'] is None
    else:
        decision=g['censor_decision'];node=g['unfinished_node'];cursor=g['candidate_cursor'];assert node==decision['at_state'] and cursor==decision['candidate_cursor'] and not expanded[node]
        choices=candidate_ids(states[node][0],states[node][1]);idx=choices[cursor];assert idx==decision['next_record']
        assert [e['record'] for e in edges[node]]==[i for i in choices[:cursor] if allowed(states[node],i,ds,mk) is not None]
        if s['reason']=='STATE_CAP':
            k=allowed(states[node],idx,ds,mk);assert k is not None and len(states)==cfg['max_states'];rec=records[idx];end=states[node][0]+len(rec['emission']);q=rec['outgoing_prefix']
            assert json.dumps([end,q,k]) not in ids and not (end==len(cipher) and not q)
        elif s['reason']=='EDGE_CAP':assert nedge==cfg['max_edges'] and allowed(states[node],idx,ds,mk) is not None
        else:assert s['reason']=='TIME_CAP'
    weight=[0]*len(states);weight[0]=1;terminal=Counter()
    for node in sorted(range(len(states)),key=lambda j:(states[j][0],int(not states[j][1]))):
        for e in edges[node]:
            if e['to'] is None:terminal[tuple(e['terminal_key'])]+=weight[node]
            else:weight[e['to']]+=weight[node]
    assert all(weight) and len(terminal)==s['valid_key_count_lower_bound'] and str(sum(terminal.values()))==s['valid_analysis_count_lower_bound']
    assert [a['mapping'] for a in accepted]==[list(k) for k in sorted(terminal)]
    for a in accepted:
        k=tuple(a['mapping']);assert str(terminal[k])==a['derivation_count_in_retained_graph'] and a['exact_count']==(s['status']=='EXACT')
        w=a['witness'];pending='';emitted='';spans=[]
        assert len(w['words'])==len(w['rule_ids'])==len(w['emissions'])==len(w['cipher_spans'])
        for word,rid,piece in zip(w['words'],w['rule_ids'],w['emissions']):
            rule=byid[rid];n=len(word)-len(pending)-len(rule['u']);assert word in wordset and n>=0;mid=word[len(pending):len(pending)+n]
            assert word==pending+mid+rule['u'] and piece==mid+rule['w'];spans.append([len(emitted),len(emitted)+len(piece)]);emitted+=piece;pending=rule['v']
        assert not pending and emitted==w['output']==''.join(alphabet[k[c]] for c in cipher) and spans==w['cipher_spans'];witnesses+=1
    if s['status']=='EXACT':assert s['exact_key_count']==len(terminal) and s['exact_analysis_count']==str(sum(terminal.values()))
    else:assert s['exact_key_count'] is None and s['exact_analysis_count'] is None
    if arm!='known':
        root=[];children=set();tk=set();initialstate=[0,'',[-1]*m]
        for idx in candidate_ids(0,''):
            k=allowed(initialstate,idx,ds,mk)
            if k is None:continue
            rec=records[idx];end=len(rec['emission']);q=rec['outgoing_prefix'];term=end==len(cipher) and not q
            root.append(dict(record=idx,end=end,outgoing_prefix=q,mapping=k,terminal=term))
            if term:tk.add(tuple(k))
            else:children.add((end,q,tuple(k)))
        assert root==readgz(out/'root_edges.jsonl.gz');rs=load(out/'root_summary.json')
        assert (rs['labelled_edges'],rs['distinct_children'],rs['distinct_terminal_keys'])==(len(root),len(children),len(tk))
        ev=load('results/E745/v1/evaluation.json')['arms'][arm];assert ev['summary']==s and ev['root']==rs and ev['reference_found']==any(a['mapping']==key for a in accepted)
    arms[arm]=dict(status=s['status'],reason=s['reason'],states=len(states),edges=nedge,expanded_states=sum(expanded),accepted_keys=len(terminal),labelled_analyses_lower_bound=str(sum(terminal.values())))
    totalstates+=len(states);totaledges+=nedge
    dump(Path('results/E745/v1/audit_'+arm+'_checkpoint.json'),dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,arm=arm,**arms[arm]))
# Independent literal-stream inverse count, no unknown-key solver involvement.
target=truth['plaintext_unit_stream'];flat=defaultdict(list)
for idx,rec in enumerate(records):flat[rec['incoming_prefix']].append(idx)
@lru_cache(None)
def back_count(pos,prefix):
    total=0
    for idx in flat[prefix]:
        rec=records[idx]
        if not target.startswith(rec['emission'],pos):continue
        end=pos+len(rec['emission']);q=rec['outgoing_prefix']
        if end==len(target) and not q:total+=1
        else:assert (end,int(not q))>(pos,int(not prefix));total+=back_count(end,q)
    return total
assert str(back_count(0,''))==expectedcount
known=readgz('results/E745/v1/known/accepted_keys.jsonl.gz');assert len(known)==1 and known[0]['mapping']==key
recordids={(r['incoming_prefix'],r['word'],r['rule_id']):j for j,r in enumerate(records)};knownwitnessedges=0
for step in prop['steps']:
    if step['kind']!='GRAPH':continue
    gg=step['graph'];stateids={tuple(st):j for j,st in enumerate(gg['states'])};pos=0;pending=''
    for word,rid,piece in zip(known[0]['witness']['words'],known[0]['witness']['rule_ids'],known[0]['witness']['emissions']):
        idx=recordids[pending,word,rid];assert records[idx]['emission']==piece and idx in {e['record'] for e in gg['edges'][stateids[pos,pending]]};pos+=len(piece);pending=records[idx]['outgoing_prefix'];knownwitnessedges+=1
    assert pos==len(cipher) and not pending
evaluation=load('results/E745/v1/evaluation.json');assert evaluation['P1']=='PASS' and evaluation['P2']=='PASS' and evaluation['unknown_output_freeze_sha256']==sha('data/metadata/E745_unknown_output_freeze.json')
assert load('results/E745/v1/known_gate.json')['status']==load('results/E745/v1/pruning_gate.json')['status']=='PASS'
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1='PASS',P2='PASS',P3=evaluation['P3'],P4=evaluation['P4'],status=evaluation['status'],selection_fixtures=8,compiler_records=len(records),relaxed_graphs=graphstats,independent_matching_probes=probeschecked,reference_path_edges_checked=knownwitnessedges,assignment_states_checked=totalstates,assignment_edges_checked=totaledges,full_key_witnesses=witnesses,arms=arms,known_literal_inverse_count=expectedcount,source_group_exclusion_and_first_selection_replayed=True,unknown_dataflow_reviewed=True,operating_system_isolation_claim=False,producer_helpers_imported=False,seconds=time.perf_counter()-start,no_native_language_or_key_claim=True)
p=Path('results/E745/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
