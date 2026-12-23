"""Posthoc finite root enumeration; never expands a child or ranks a key."""
from collections import Counter
from math import perm

def root_rows(records,cipher,alphabet,retained_record_ids,reference_key,known_first):
    cipher=tuple(cipher);alphabet=tuple(alphabet);visible=max(cipher)+1 if cipher else 0
    if set(cipher)!=set(range(visible)) or len(reference_key)!=visible:raise ValueError('Visible domain mismatch')
    if len(set(alphabet))!=len(alphabet) or len(alphabet)<visible:raise ValueError('Invalid alphabet')
    if len(set(reference_key))!=visible or any(type(v) is not int or not 0<=v<len(alphabet) for v in reference_key):raise ValueError('Invalid reference injection')
    ids={a:i for i,a in enumerate(alphabet)};rows=[]
    for idx,r in enumerate(records):
        if r['incoming_prefix'] or not r['emission'] or len(r['emission'])>len(cipher):continue
        mapping=[-1]*visible;inverse={};valid=True
        for c,u in zip(cipher,r['emission']):
            value=ids[u]
            if (mapping[c]!=-1 and mapping[c]!=value) or (value in inverse and inverse[value]!=c):valid=False;break
            mapping[c]=value;inverse[value]=c
        if not valid:continue
        width=len(r['emission']);bound=sum(v!=-1 for v in mapping)
        rows.append(dict(ordinal=len(rows),record=idx,word=r['word'],rule_id=r['rule_id'],emission=r['emission'],width=width,outgoing_prefix=r['outgoing_prefix'],mapping=mapping,bound_labels=bound,terminal=width==len(cipher) and not r['outgoing_prefix'],retained=idx in retained_record_ids,reference_map_consistent=all(v==-1 or v==reference_key[c] for c,v in enumerate(mapping)),known_successful_first_edge=(r['word'],r['rule_id'],r['emission'])==known_first,raw_injective_key_completions=str(perm(len(alphabet)-bound,visible-bound))))
    return rows

def profile(rows):
    stats=Counter();hist={};children={};retainedchildren=set()
    for row in rows:
        stats['labelled_root_edges']+=1;stats['retained_edges']+=row['retained'];stats['omitted_edges']+=not row['retained'];stats['terminal_edges']+=row['terminal'];stats['reference_consistent_edges']+=row['reference_map_consistent'];stats['retained_reference_consistent_edges']+=row['reference_map_consistent'] and row['retained'];stats['known_successful_first_edges']+=row['known_successful_first_edge'];stats['retained_known_successful_first_edges']+=row['known_successful_first_edge'] and row['retained']
        k=str(row['width']);h=hist.setdefault(k,Counter());h['edges']+=1;h['retained']+=row['retained'];h['reference_consistent']+=row['reference_map_consistent'];h['known_first']+=row['known_successful_first_edge']
        if not row['terminal']:
            state=(row['width'],row['outgoing_prefix'],tuple(row['mapping']));children.setdefault(state,row['bound_labels'])
            if row['retained']:retainedchildren.add(state)
    stats['distinct_child_states']=len(children);stats['retained_distinct_child_states']=len(retainedchildren);stats['omitted_distinct_child_states']=len(children)-len(retainedchildren);stats['duplicate_nonterminal_labelled_edges']=stats['labelled_root_edges']-stats['terminal_edges']-len(children)
    return dict(counts=dict(stats),by_emitted_length={k:dict(v) for k,v in sorted(hist.items(),key=lambda kv:int(kv[0]),reverse=True)},unique_children_by_bound_labels=dict(sorted(Counter(children.values()).items())),no_child_expanded=True,no_unsearched_solution_count_claim=True)
