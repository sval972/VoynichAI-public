"""Exact unbound word/raw alignment tables with bijective local pattern reuse.

The local alphabet enumerates only substrings forced by the word equation.
It never replaces the global code capacity. Missing row units are wildcards.
Incomplete tables cannot support a negative common-key decision.
"""
import math,time
from src.statistics.query_key_enumeration import enumerate_query_keys

def pattern(values):
    order=[];index={};p=[]
    for v in values:
        if v not in index:index[v]=len(order);order.append(v)
        p.append(index[v])
    return tuple(p),tuple(order)

class PatternCache:
    def __init__(self,max_nodes=1000000,max_keys=100000,pair_seconds=30,max_entries=100000):
        if type(max_entries) is not int or not 1<=max_entries<=100000:raise ValueError('Bounded cache required')
        # Validate E615 caps even before a cache hit.
        enumerate_query_keys([0],['a'],[[[0],'a']],1,max_nodes,max_keys,pair_seconds)
        self.max_nodes=max_nodes;self.max_keys=max_keys;self.pair_seconds=pair_seconds
        self.max_entries=max_entries;self.entries={};self.hits=0
    def align(self,word,raw,L):
        wp,units=pattern(word);rp,atoms=pattern(raw);identity=(wp,rp,L)
        if identity not in self.entries:
            if len(self.entries)>=self.max_entries:return None
            canonical=''.join(chr(0xe000+i) for i in rp)
            r=enumerate_query_keys(list(range(len(units))),[chr(0xe000+i) for i in range(len(atoms))],[[list(wp),canonical]],L,self.max_nodes,self.max_keys,self.pair_seconds)
            self.entries[identity]=r
        else:self.hits+=1
        result=self.entries[identity]
        rows=[tuple(sorted((units[u],''.join(atoms[ord(c)-0xe000] for c in code)) for u,code in row)) for row in result['bindings']]
        return dict(complete=result['enumeration_complete'],rows=rows,stop_reason=result['stop_reason'],identity=identity)

def compile_tables(spec,cache=None,max_seconds=60,max_rows_per_group=100000,max_total_rows=1000000,max_pairs=2000000):
    start=time.monotonic()
    fields={'plaintext_words','observed_option_groups','unit_inventory','atom_alphabet','max_codeword_length'}
    if not isinstance(spec,dict) or set(spec)!=fields:raise ValueError('Bare five-field model required')
    units=spec['unit_inventory'];alphabet=spec['atom_alphabet'];L=spec['max_codeword_length'];words=spec['plaintext_words'];groups=spec['observed_option_groups']
    # E615 validates inventories, literal scalar atoms, L and original capacity.
    v=enumerate_query_keys(units,alphabet,[],L,max_nodes=1)
    if not isinstance(words,(list,tuple)) or any(not isinstance(w,(list,tuple)) or not 1<=len(w)<=32 or any(type(u) is not int or u not in units for u in w) for w in words):raise ValueError('Bounded literal words required')
    if not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or any(type(raw) is not str or not 1<=len(raw)<=64 or not set(raw)<=set(alphabet) for raw in g) for g in groups):raise ValueError('Bounded literal raw groups required')
    if type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=600:raise ValueError('Bounded time required')
    for n,cap in [(max_rows_per_group,100000),(max_total_rows,1000000),(max_pairs,10000000)]:
        if type(n) is not int or not 1<=n<=cap:raise ValueError('Qualified row/pair bounds required')
    D=v['original_domain']
    if D<len(units):return dict(status='COMPLETE',original_capacity_impossible=True,original_domain=D,tables=None,seconds=time.monotonic()-start)
    cache=cache if cache is not None else PatternCache();tables=[];total=0;pairs=0;reason=None
    for group in groups:
        rows={};complete=True;local_reason=None;filtered=0
        for ri,raw in enumerate(group):
            for wi,word in enumerate(words):
                if not len(word)<=len(raw)<=L*len(word):filtered+=1;continue
                if time.monotonic()-start>=max_seconds:reason='TIME_CAP'
                if pairs>=max_pairs:reason='PAIR_CAP'
                if reason:complete=False;local_reason=reason;break
                pairs+=1;r=cache.align(word,raw,L)
                if r is None:complete=False;local_reason='CACHE_CAP';continue
                if not r['complete']:complete=False;local_reason=r['stop_reason']
                for row in r['rows']:
                    if row not in rows:
                        if len(rows)>=max_rows_per_group or total>=max_total_rows:
                            reason='ROW_CAP';complete=False;local_reason=reason;break
                        rows[row]=[];total+=1
                    rows[row].append([ri,wi])
                if reason:break
            if reason:break
        tables.append(dict(status='COMPLETE' if complete else 'CENSORED',stop_reason=local_reason,rows=[dict(bindings=[list(p) for p in row],supports=rows[row]) for row in sorted(rows)],length_filtered_pairs=filtered))
        if reason:break
    while len(tables)<len(groups):tables.append(dict(status='NOT_RUN',stop_reason=reason,rows=[],length_filtered_pairs=0))
    return dict(status='COMPLETE' if all(t['status']=='COMPLETE' for t in tables) else 'CENSORED',original_capacity_impossible=False,original_domain=D,tables=tables,rows=total,pairs=pairs,cache_entries=len(cache.entries),cache_hits=cache.hits,stop_reason=reason,seconds=time.monotonic()-start,no_global_UD_or_language_claim=True)
