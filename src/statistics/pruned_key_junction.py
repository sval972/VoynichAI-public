"""Bounded exact/partial bijective visible-key search over a finite grammar.

Inputs are ciphertext equality labels and explicit language/vocabulary oracles.
No corpus, reference plaintext or provider sequence is read by this module.
"""
import time
from collections import defaultdict
from src.statistics.inverse_word_junction import InverseLexicon

def equality_signature(symbols):
    names={};answer=[]
    for s in symbols:
        if s not in names:names[s]=len(names)
        answer.append(names[s])
    return tuple(answer)

def extend_injection(mapping,cipher,emission,unit_ids):
    if len(cipher)!=len(emission):return None
    out=list(mapping);used={v for v in out if v>=0}
    for c,p in zip(cipher,emission):
        value=unit_ids[p]
        if out[c]>=0:
            if out[c]!=value:return None
        else:
            if value in used:return None
            out[c]=value;used.add(value)
    return tuple(out)

class PrunedKeyJunction:
    def __init__(self,words,rules,alphabet,max_records=1000000,max_trie_nodes=1000000):
        self.alphabet=tuple(alphabet)
        if len(set(self.alphabet))!=len(self.alphabet):raise ValueError('Unique plaintext units required')
        self.unit_ids={s:i for i,s in enumerate(self.alphabet)}
        self.compiler=InverseLexicon(words,rules,self.alphabet,max_records,max_trie_nodes)
        self.by_shape=defaultdict(list);lengths=defaultdict(set)
        for i,r in enumerate(self.compiler.records):
            key=r['incoming_prefix'],equality_signature(r['emission']);self.by_shape[key].append(i);lengths[r['incoming_prefix']].add(len(r['emission']))
        for key,choices in self.by_shape.items():choices.sort(key=lambda i:(self.compiler.records[i]['word'],self.compiler.records[i]['rule_id']))
        self.lengths={p:sorted(ll,reverse=True) for p,ll in lengths.items()}

    def search(self,cipher,initial_map=None,max_states=10000,max_edges=100000,seconds_cap=600,checkpoint=None,domains=None,allowed_records=None):
        cipher=tuple(cipher)
        if any(type(c) is not int or c<0 for c in cipher):raise ValueError('Nonnegative integer ciphertext labels required')
        visible=max(cipher)+1 if cipher else 0
        if set(cipher)!=set(range(visible)) or visible>len(self.alphabet):raise ValueError('Observed contiguous label domain required')
        initial=tuple([-1]*visible) if initial_map is None else tuple(initial_map)
        if len(initial)!=visible or any(type(v) is not int or v< -1 or v>=len(self.alphabet) for v in initial):raise ValueError('Invalid partial visible key')
        assigned=[v for v in initial if v>=0]
        if len(set(assigned))!=len(assigned):raise ValueError('Initial map not injective')
        if any(type(n) is not int or n<0 for n in (max_states,max_edges)) or seconds_cap<0:raise ValueError('Invalid search caps')
        if domains is not None:
            domains=[set(d) for d in domains]
            if len(domains)!=visible or any(type(v) is not int or not 0<=v<len(self.alphabet) for d in domains for v in d):raise ValueError('Invalid filter domains')
        start=time.perf_counter();states=[];edges=[];parents=[];expanded=[];ids={};frontier=[];edge_count=0;expanded_count=0;reason=None;decision={};signature_cache={}
        if max_states:
            states=[(0,'',initial)];edges=[[]];parents=[None];expanded=[False];ids[states[0]]=0;frontier=[0]
        else:reason='STATE_CAP';decision=dict(at_state=None,next_record=None)
        def snapshot(active=None,cursor=None):
            return dict(states=[[p,s,list(k)] for p,s,k in states],edges=edges,parents=parents,expanded=expanded,dfs_stack=list(frontier),unfinished_node=active,candidate_cursor=cursor,ciphertext=list(cipher),initial_map=list(initial),expanded_count=expanded_count,edge_count=edge_count,compiler_receipt=self.compiler.receipt)
        while frontier and reason is None:
            node=frontier.pop();pos,prefix,mapping=states[node];newchildren=[];cursor=0
            if expanded[node]:continue
            for width in self.lengths.get(prefix,[]):
                if width>len(cipher)-pos:continue
                cachekey=pos,width
                if cachekey not in signature_cache:signature_cache[cachekey]=equality_signature(cipher[pos:pos+width])
                choices=self.by_shape.get((prefix,signature_cache[cachekey]),[])
                for idx in choices:
                    if time.perf_counter()-start>=seconds_cap:reason='TIME_CAP';decision=dict(at_state=node,next_record=idx,candidate_cursor=cursor);break
                    cursor+=1;r=self.compiler.records[idx];key=extend_injection(mapping,cipher[pos:pos+width],r['emission'],self.unit_ids)
                    if key is None:continue
                    if domains is not None and any(v>=0 and v not in domains[c] for c,v in enumerate(key)):continue
                    if allowed_records is not None and idx not in allowed_records.get((pos,prefix),set()):continue
                    end=pos+width;terminal=end==len(cipher) and not r['outgoing_prefix']
                    if edge_count>=max_edges:reason='EDGE_CAP';decision=dict(at_state=node,next_record=idx,candidate_cursor=cursor-1);break
                    if terminal:
                        assert -1 not in key;next_id=None
                    else:
                        state=(end,r['outgoing_prefix'],key);assert (end,int(not state[1]))>(pos,int(not prefix)),'Non-increasing search rank'
                        if state not in ids:
                            if len(states)>=max_states:reason='STATE_CAP';decision=dict(at_state=node,next_record=idx,candidate_cursor=cursor-1);break
                            ids[state]=len(states);states.append(state);edges.append([]);parents.append(None);expanded.append(False);newchildren.append(ids[state])
                        next_id=ids[state]
                    edge=dict(record=idx,to=next_id,terminal_key=list(key) if terminal else None);edge_index=len(edges[node]);edges[node].append(edge);edge_count+=1
                    if next_id is not None and parents[next_id] is None:parents[next_id]=[node,edge_index]
                if reason is not None:break
            frontier.extend(reversed(newchildren))
            if reason is not None:break
            expanded[node]=True;expanded_count+=1
            if checkpoint is not None and expanded_count%1000==0:checkpoint(expanded_count,snapshot())
        complete=reason is None and not frontier
        if complete:assert all(expanded)
        graph=snapshot(decision.get('at_state') if not complete else None,decision.get('candidate_cursor') if not complete else None)
        graph['censor_decision']=decision if not complete else None
        weighted=[0]*len(states)
        if states:weighted[0]=1
        key_counts=defaultdict(int);first_terminal={}
        for node in sorted(range(len(states)),key=lambda i:(states[i][0],int(not states[i][1]))):
            if not weighted[node]:continue
            for ei,e in enumerate(edges[node]):
                if e['to'] is None:
                    key=tuple(e['terminal_key']);key_counts[key]+=weighted[node];first_terminal.setdefault(key,(node,ei))
                else:weighted[e['to']]+=weighted[node]
        accepted=[]
        for key in sorted(key_counts):
            node,ei=first_terminal[key];path=[(node,ei)]
            while node:
                parent,pe=parents[node];path.append((parent,pe));node=parent
            path.reverse();records=[self.compiler.records[edges[n][j]['record']] for n,j in path]
            output=''.join(r['emission'] for r in records);decoded=''.join(self.alphabet[key[c]] for c in cipher);assert output==decoded
            witness=dict(words=[r['word'] for r in records],rule_ids=[r['rule_id'] for r in records],emissions=[r['emission'] for r in records],cipher_spans=[[states[n][0],states[n][0]+len(r['emission'])] for (n,_),r in zip(path,records)],output=output)
            accepted.append(dict(mapping=list(key),derivation_count_in_retained_graph=str(key_counts[key]),exact_count=complete,witness=witness))
        analysis_total=sum(key_counts.values());summary=dict(status='EXACT' if complete else 'CENSORED',reason=reason,visible_symbols=visible,states=len(states),edges=edge_count,expanded_states=expanded_count,unexpanded_states=sum(not e for e in expanded),valid_key_count_lower_bound=len(key_counts),valid_analysis_count_lower_bound=str(analysis_total),exact_key_count=len(key_counts) if complete else None,exact_analysis_count=str(analysis_total) if complete else None,counts_are='DISTINCT_VISIBLE_MAPS_AND_LABELLED_LEXICAL_RULE_DERIVATIONS',seconds=time.perf_counter()-start)
        return dict(summary=summary,graph=graph,accepted_keys=accepted)
