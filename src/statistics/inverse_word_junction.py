"""Exact inverse finite lexical relation with explicit vocabulary oracle.

No provider sequence reaches graph construction, counting or first witness.
Separate provider diagnostics run only after the main inverse result exists.
"""
from collections import deque
from dataclasses import dataclass
import hashlib,json

class CompilerCensored(RuntimeError):
    def __init__(self,certificate):
        self.certificate=certificate
        super().__init__(certificate['reason'])

class DiagnosticCensored(RuntimeError):pass

@dataclass
class InverseResult:
    summary:dict
    target:str
    states:list
    edges:list
    counts:object

class InverseLexicon:
    def __init__(self,words,rules,alphabet,max_records=1000000,max_nodes=1000000):
        words=list(words);self.alphabet=frozenset(alphabet)
        if any(not isinstance(a,str) or len(a)!=1 for a in self.alphabet):raise ValueError('Single-unit alphabet required')
        if not words or len(set(words))!=len(words) or any(not isinstance(w,str) or not w or any(c not in self.alphabet for c in w) for w in words):raise ValueError('Unique nonempty known-unit words required')
        self.words=tuple(sorted(words));self.rules=[dict(id='ID',u='',v='',w='')]+[dict(r) for r in rules]
        if len({r['id'] for r in self.rules})!=len(self.rules):raise ValueError('Duplicate rule ID')
        for r in self.rules[1:]:
            if any(not isinstance(r[k],str) for k in ('u','v','w')) or not r['u'] or not r['w']:raise ValueError('Positive nonoptional rule required')
            if any(c not in self.alphabet for k in ('u','v','w') for c in r[k]):raise ValueError('Unknown rule unit')
        if any(type(n) is not int or n<0 for n in (max_records,max_nodes)):raise ValueError('Nonnegative compiler caps required')
        prefixes=sorted({''}|{r['v'] for r in self.rules});allowed={p for p in prefixes if any(w.startswith(p) for w in self.words)}
        self.roots={};self.nodes=[];self.records=[]
        def stop(reason,p=None,w=None,r=None):raise CompilerCensored(dict(status='CENSORED_COMPILER',reason=reason,records=len(self.records),trie_nodes=len(self.nodes),incoming_prefix=p,word=w,rule_id=r,count=None))
        def node(p,w=None,r=None):
            if len(self.nodes)>=max_nodes:stop('TRIE_NODE_CAP',p,w,r)
            self.nodes.append(dict(next={},choices=[]));return len(self.nodes)-1
        options={w:sorted((r for r in self.rules if (not r['u'] or w.endswith(r['u'])) and r['v'] in allowed),key=lambda r:r['id']) for w in self.words}
        for prefix in prefixes:
            if prefix not in allowed:continue
            root=node(prefix);self.roots[prefix]=root
            for word in self.words:
                if not word.startswith(prefix):continue
                for r in options[word]:
                    if len(prefix)+len(r['u'])>len(word):continue
                    end=len(word)-len(r['u']) if r['u'] else len(word);emission=word[len(prefix):end]+r['w']
                    assert emission or (r['id']=='ID' and prefix and word==prefix and not r['v'])
                    if len(self.records)>=max_records:stop('TRANSITION_RECORD_CAP',prefix,word,r['id'])
                    rec=dict(incoming_prefix=prefix,word=word,rule_id=r['id'],emission=emission,outgoing_prefix=r['v']);idx=len(self.records);self.records.append(rec)
                    at=root
                    for c in emission:
                        if c not in self.nodes[at]['next']:self.nodes[at]['next'][c]=node(prefix,word,r['id'])
                        at=self.nodes[at]['next'][c]
                    self.nodes[at]['choices'].append(idx)
        h=hashlib.sha256()
        for r in self.records:h.update((json.dumps(r,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode())
        self.receipt=dict(status='COMPLETE',words=len(self.words),incoming_prefixes=len(self.roots),transition_records=len(self.records),trie_nodes=len(self.nodes),transition_sha256=h.hexdigest(),word_list_sha256=hashlib.sha256(json.dumps(self.words,ensure_ascii=True,separators=(',',':')).encode()).hexdigest(),ordering='EMISSION_LENGTH_THEN_WORD_STRING_THEN_RULE_ID')

    def matching(self,prefix,target,pos):
        if prefix not in self.roots:return
        at=self.roots[prefix]
        yield from self.nodes[at]['choices']
        for c in target[pos:]:
            if c not in self.nodes[at]['next']:break
            at=self.nodes[at]['next'][c]
            yield from self.nodes[at]['choices']

    def witness(self,result,edge_choices=None):
        node=0;path=[]
        while True:
            available=[e for e in result.edges[node] if e['to'] is None or result.counts[e['to']]>0]
            if not available:raise ValueError('No viable witness edge')
            edge=available[0] if edge_choices is None else edge_choices(node,available,len(path))
            path.append((node,edge));
            if edge['to'] is None:break
            node=edge['to']
        records=[self.records[e['record']] for _,e in path]
        answer=dict(words=[r['word'] for r in records],rule_ids=[r['rule_id'] for r in records],emissions=[r['emission'] for r in records],unit_spans=[[result.states[n][0],e['end']] for n,e in path],output=''.join(r['emission'] for r in records))
        assert answer['output']==result.target and len(records)<=2*len(result.target)+2
        return answer

    def query(self,target,max_states=10000,max_edges=100000):
        if not isinstance(target,str) or any(c not in self.alphabet for c in target):raise ValueError('Unknown target unit')
        if any(type(n) is not int or n<0 for n in (max_states,max_edges)):raise ValueError('Nonnegative query caps required')
        states=[];edges=[];ids={};queue=deque();edge_count=0;arc_hash=hashlib.sha256()
        def censored(reason,state=None,record=None):
            cert=dict(reason=reason,at_state=list(state) if state is not None else None,next_record=record,frontier_count=len(queue),frontier_first32=[list(states[i]) for i in list(queue)[:32]],explored_arc_sha256=arc_hash.hexdigest())
            return InverseResult(dict(status='CENSORED',count=None,states=len(states),edges=edge_count,witness=None,censor=cert,analysis_count_unit='LABELLED_LEXICAL_RULE_ANALYSES'),target,states,edges,None)
        if max_states==0:return censored('STATE_CAP')
        states.append((0,''));edges.append([]);ids[states[0]]=0;queue.append(0)
        while queue:
            node=queue.popleft();pos,prefix=states[node]
            for idx in self.matching(prefix,target,pos):
                r=self.records[idx];end=pos+len(r['emission']);terminal=end==len(target) and not r['outgoing_prefix']
                if terminal:next_id=None
                else:
                    state=(end,r['outgoing_prefix']);assert (end,1 if not state[1] else 0)>(pos,1 if not prefix else 0),'Non-increasing inverse rank'
                    if state not in ids:
                        if len(states)>=max_states:return censored('STATE_CAP',states[node],idx)
                        ids[state]=len(states);states.append(state);edges.append([]);queue.append(ids[state])
                    next_id=ids[state]
                if edge_count>=max_edges:return censored('EDGE_CAP',states[node],idx)
                edge=dict(record=idx,to=next_id,end=end);edges[node].append(edge);edge_count+=1
                arc_hash.update((json.dumps([node,idx,next_id,end],separators=(',',':'))+'\n').encode())
        counts={}
        for node in sorted(range(len(states)),key=lambda i:(states[i][0],1 if not states[i][1] else 0),reverse=True):counts[node]=sum(1 if e['to'] is None else counts[e['to']] for e in edges[node])
        result=InverseResult(dict(status='EXACT',count=str(counts[0]),states=len(states),edges=edge_count,witness=None,censor=None,analysis_count_unit='LABELLED_LEXICAL_RULE_ANALYSES'),target,states,edges,counts)
        if counts[0]:result.summary['witness']=self.witness(result)
        return result

    def provider_diagnostic(self,result,provider,max_states=10000,max_edges=100000):
        """Post-search exclusion diagnostic; never ranks the main witness."""
        if result.summary['status']!='EXACT':return dict(status='NOT_RUN_MAIN_CENSORED',provider_count=None,alternative_count=None,alternative_witness=None)
        provider=tuple(provider)
        if not provider or any(not isinstance(w,str) or not w for w in provider):raise ValueError('Nonempty provider sequence required')
        if any(type(n) is not int or n<0 for n in (max_states,max_edges)):raise ValueError('Nonnegative diagnostic caps required')
        cache={};active=0;edge_count=0;decision={}
        def fixed(node,j):
            nonlocal active,edge_count
            key=node,j
            if key in cache:return cache[key]
            if len(cache)+active>=max_states:
                decision.update(at_state=list(result.states[node]),provider_index=j,cached_states=len(cache),active_states=active,limit=max_states)
                raise DiagnosticCensored('PROVIDER_STATE_CAP')
            active+=1;total=0
            try:
                if j<len(provider):
                    for e in result.edges[node]:
                        r=self.records[e['record']]
                        if r['word']!=provider[j]:continue
                        if edge_count>=max_edges:
                            decision.update(at_state=list(result.states[node]),provider_index=j,matching_edges=edge_count,limit=max_edges)
                            raise DiagnosticCensored('PROVIDER_EDGE_CAP')
                        edge_count+=1
                        total+=int(j==len(provider)-1) if e['to'] is None else fixed(e['to'],j+1)
                cache[key]=total;return total
            finally:active-=1
        try:
            provider_count=fixed(0,0);total=result.counts[0];assert provider_count<=total
            alternate=None
            if total>provider_count:
                differs=False
                def select(node,available,j):
                    nonlocal differs
                    if differs:return available[0]
                    for e in available:
                        r=self.records[e['record']];same=j<len(provider) and r['word']==provider[j]
                        possible=1 if e['to'] is None else result.counts[e['to']]
                        same_count=(int(j==len(provider)-1) if e['to'] is None else fixed(e['to'],j+1)) if same else 0
                        if possible>same_count:
                            if not same or (e['to'] is None and j!=len(provider)-1):differs=True
                            return e
                    raise ValueError('Alternative count lacked witness')
                alternate=self.witness(result,select);assert tuple(alternate['words'])!=provider
            return dict(status='EXACT',provider_count=str(provider_count),alternative_count=str(total-provider_count),alternative_witness=alternate,states=len(cache),edges=edge_count,provider_used_only_after_main_search=True)
        except DiagnosticCensored as e:
            return dict(status='CENSORED_PROVIDER_DIAGNOSTIC',reason=str(e),certificate=decision,provider_count=None,alternative_count=None,alternative_witness=None,states=len(cache),edges=edge_count,provider_used_only_after_main_search=True)
