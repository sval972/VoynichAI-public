"""Necessary domains from complete local-path relaxation and injective matching.

Nonempty fixed-point domains are not a full-key or uniqueness certificate.
"""
from collections import defaultdict,deque
import time
from src.statistics.inverse_word_junction import InverseLexicon
from src.statistics.unknown_key_junction import equality_signature

class RelaxationLimit(RuntimeError):
    def __init__(self,reason,partial):self.reason=reason;self.partial=partial;super().__init__(reason)

def has_matching(domains,forced=None):
    allowed=[set(d) for d in domains]
    if forced is not None:
        label,value=forced
        if value not in allowed[label]:return False
        allowed[label]={value}
        for i in range(len(allowed)):
            if i!=label:allowed[i].discard(value)
    owner={}
    def augment(label,visited):
        for value in sorted(allowed[label]):
            if value in visited:continue
            visited.add(value)
            if value not in owner or augment(owner[value],visited):owner[value]=label;return True
        return False
    return all(augment(label,set()) for label in sorted(range(len(allowed)),key=lambda i:(len(allowed[i]),i)))

class RelaxedKeyDomains:
    def __init__(self,words,rules,alphabet,max_records=1000000,max_trie_nodes=1000000):
        self.alphabet=tuple(alphabet)
        if len(set(self.alphabet))!=len(self.alphabet):raise ValueError('Unique alphabet')
        self.ids={u:i for i,u in enumerate(self.alphabet)};self.compiler=InverseLexicon(words,rules,alphabet,max_records,max_trie_nodes);self.index=defaultdict(list);lengths=defaultdict(set)
        self.units=[]
        for idx,r in enumerate(self.compiler.records):
            self.index[r['incoming_prefix'],equality_signature(r['emission'])].append(idx);lengths[r['incoming_prefix']].add(len(r['emission']));self.units.append([self.ids[u] for u in r['emission']])
        for choices in self.index.values():choices.sort(key=lambda idx:(self.compiler.records[idx]['word'],self.compiler.records[idx]['rule_id']))
        self.lengths={p:sorted(v,reverse=True) for p,v in lengths.items()};self.prefixes=sorted(self.compiler.roots,key=lambda p:(bool(p),p))

    def _candidates(self,cipher,pos,prefix,domains,cache):
        for width in self.lengths.get(prefix,[]):
            if width>len(cipher)-pos:continue
            if (pos,width) not in cache:cache[pos,width]=equality_signature(cipher[pos:pos+width])
            for idx in self.index.get((prefix,cache[pos,width]),[]):
                pairs=dict(zip(cipher[pos:pos+width],self.units[idx]))
                if all(v in domains[c] for c,v in pairs.items()):yield idx,sorted(pairs.items())

    def _graph(self,cipher,domains,max_states,max_edges,deadline,cache):
        back={};states=[];edges=[];expanded=[];queue=deque();edgecount=0;active=None
        def partial(stage,record=None):return dict(stage=stage,at_state=active,next_record=record,backward_cells=[[p,s,b] for (p,s),b in back.items()],states=states,edges=edges,expanded=expanded,queue=list(queue),edge_count=edgecount)
        def timed(stage,record=None):
            if time.perf_counter()>=deadline:raise RelaxationLimit('TIME_CAP',partial(stage,record))
        for pos in range(len(cipher),-1,-1):
            for prefix in self.prefixes:
                active=[pos,prefix];timed('BACKWARD')
                if len(back)>=max_states:raise RelaxationLimit('BACKWARD_CELL_CAP',partial('BACKWARD'))
                alive=False
                for idx,pairs in self._candidates(cipher,pos,prefix,domains,cache):
                    timed('BACKWARD',idx);r=self.compiler.records[idx];end=pos+len(r['emission']);out=r['outgoing_prefix'];terminal=end==len(cipher) and not out
                    if terminal:alive=True;break
                    assert (end,int(not out))>(pos,int(not prefix))
                    if back.get((end,out),False):alive=True;break
                back[pos,prefix]=alive
        if not back.get((0,''),False):return dict(complete=True,root_viable=False,backward_cells=[[p,s,b] for (p,s),b in back.items()],states=[],edges=[],expanded=[],edge_count=0)
        if max_states<1:raise RelaxationLimit('FORWARD_STATE_CAP',partial('FORWARD'))
        states.append([0,'']);edges.append([]);expanded.append(False);index={(0,''):0};queue.append(0)
        while queue:
            node=queue.popleft();pos,prefix=states[node];active=node;timed('FORWARD')
            for idx,pairs in self._candidates(cipher,pos,prefix,domains,cache):
                timed('FORWARD',idx);r=self.compiler.records[idx];end=pos+len(r['emission']);out=r['outgoing_prefix'];terminal=end==len(cipher) and not out
                if not terminal and not back.get((end,out),False):continue
                if edgecount>=max_edges:raise RelaxationLimit('RELAXED_EDGE_CAP',partial('FORWARD',idx))
                to=None
                if not terminal:
                    key=end,out;assert (end,int(not out))>(pos,int(not prefix))
                    if key not in index:
                        if len(states)>=max_states:raise RelaxationLimit('FORWARD_STATE_CAP',partial('FORWARD',idx))
                        index[key]=len(states);states.append([end,out]);edges.append([]);expanded.append(False);queue.append(index[key])
                    to=index[key]
                edges[node].append(dict(record=idx,to=to,end=end,assignments=[list(pair) for pair in pairs]));edgecount+=1
            expanded[node]=True
        return dict(complete=True,root_viable=True,backward_cells=[[p,s,b] for (p,s),b in back.items()],states=states,edges=edges,expanded=expanded,edge_count=edgecount)

    def propagate(self,cipher,domains=None,max_states=10000,max_edges=1000000,max_passes=8,seconds_cap=60):
        start=time.perf_counter();deadline=start+seconds_cap;cipher=tuple(cipher)
        if any(type(c) is not int or c<0 for c in cipher):raise ValueError('Integer cipher labels')
        visible=max(cipher)+1 if cipher else 0
        if set(cipher)!=set(range(visible)) or visible>len(self.alphabet):raise ValueError('Observed label domain')
        if any(type(n) is not int or n<0 for n in (max_states,max_edges,max_passes)) or seconds_cap<0:raise ValueError('Nonnegative caps')
        current=[set(range(len(self.alphabet))) for _ in range(visible)] if domains is None else [set(d) for d in domains]
        if len(current)!=visible or any(type(v) is not int or not 0<=v<len(self.alphabet) for d in current for v in d):raise ValueError('Invalid unit domains')
        steps=[];last_graph=None;cache={};status='CENSORED';reason='PASS_CAP';censor=None
        pack=lambda ds:[sorted(d) for d in ds]
        if any(not d for d in current):status='NO_KEY';reason='INITIAL_EMPTY_DOMAIN'
        else:
            for pass_index in range(max_passes):
                before=pack(current)
                try:graph=self._graph(cipher,current,max_states,max_edges,deadline,cache)
                except RelaxationLimit as error:reason=error.reason;censor=error.partial;break
                last_graph=graph;steps.append(dict(kind='GRAPH',pass_index=pass_index,domains=before,graph=graph))
                if not graph['root_viable']:status='NO_KEY';reason='RELAXED_NO_PATH';break
                support=[set() for _ in cipher]
                for node,ee in enumerate(graph['edges']):
                    pos,prefix=graph['states'][node]
                    for edge in ee:
                        for j,value in enumerate(self.units[edge['record']]):support[pos+j].add(value)
                assert all(support)
                after=[set(d) for d in current]
                for j,c in enumerate(cipher):after[c].intersection_update(support[j])
                steps.append(dict(kind='OCCURRENCE_SUPPORT',pass_index=pass_index,domains_in=before,position_support=pack(support),domains_out=pack(after)))
                current=after
                if any(not d for d in current):status='NO_KEY';reason='EMPTY_OCCURRENCE_INTERSECTION';break
                if not has_matching(current):
                    steps.append(dict(kind='INJECTIVITY',pass_index=pass_index,domains_in=pack(current),has_matching=False,probes=[],domains_out=pack(current)));status='NO_KEY';reason='NO_INJECTIVE_MATCHING';break
                matched=[set() for _ in current];probes=[];interrupted=False
                for c,d in enumerate(current):
                    for value in sorted(d):
                        if time.perf_counter()>=deadline:reason='TIME_CAP';censor=dict(stage='INJECTIVITY',pass_index=pass_index,probes=probes,next_pair=[c,value]);interrupted=True;break
                        possible=has_matching(current,(c,value));probes.append(dict(label=c,value=value,supported=possible))
                        if possible:matched[c].add(value)
                    if interrupted:break
                if interrupted:break
                steps.append(dict(kind='INJECTIVITY',pass_index=pass_index,domains_in=pack(current),has_matching=True,probes=probes,domains_out=pack(matched)));current=matched
                if pack(current)==before:status='FIXPOINT';reason=None;break
        return dict(status=status,reason=reason,domains=pack(current),steps=steps,last_complete_graph=last_graph,censor_partial=censor,seconds=time.perf_counter()-start,key_count_not_computed=True,nonempty_domains_not_solution=True,compiler_receipt=self.compiler.receipt)

def complete_edge_filter(result):
    graph=result['last_complete_graph']
    if graph is None:return None
    assert graph['complete']
    if not graph['root_viable']:return {}
    return {tuple(state):{e['record'] for e in graph['edges'][i]} for i,state in enumerate(graph['states'])}
