"""Query covered words from complete key sets before consulting an oracle."""
from collections import defaultdict

def refine(solutions,queries,max_anchors=8,wrong_first=False):
    if not solutions or type(max_anchors) is not int or max_anchors<0:
        raise ValueError('Complete nonempty keys and nonnegative anchor cap required')
    keys=[dict(v) for v in solutions]
    units=set(keys[0])
    if any(set(key)!=units for key in keys):raise ValueError('Same observed-unit domains required')
    pool=[q for q in queries if set(q['encoded'])<=units]
    if len({q['source_word_index'] for q in pool})!=len(pool):
        raise ValueError('Unique source word indices required')
    current=list(range(len(keys)));steps=[];used=set();false_oracle_key=None;stop='ANCHOR_CAP'
    for step in range(max_anchors):
        if len(current)<=1:stop='UNIQUE_MODEL_KEY';break
        choices=[]
        for q in pool:
            if q['source_word_index'] in used:continue
            groups=defaultdict(list)
            for index in current:
                groups[''.join(keys[index][u] for u in q['encoded'])].append(index)
            if len(groups)>1:
                score=(max(map(len,groups.values())),-len(groups),q['source_word_index'])
                choices.append((score,q,dict(groups)))
        if not choices:stop='NO_DISCRIMINATING_COVERED_QUERY';break
        _,q,groups=min(choices,key=lambda v:v[0])
        if wrong_first and not steps:
            alternatives=sorted(v for v in groups if v!=q['truth'])
            if not alternatives:stop='NO_WRONG_ALTERNATIVE';break
            answer=alternatives[0]
            false_oracle_key=groups[answer][0]
        elif wrong_first:
            answer=''.join(keys[false_oracle_key][u] for u in q['encoded'])
        else:answer=q['truth']
        before=current;current=groups.get(answer,[])
        steps.append(dict(step=step+1,source_word_index=q['source_word_index'],
          encoded=q['encoded'],partition={k:groups[k] for k in sorted(groups)},
          worst_case_partition_size=max(map(len,groups.values())),
          oracle_answer=answer,actual_word=q['truth'],oracle_answer_correct=answer==q['truth'],
          before_key_indices=before,after_key_indices=current))
        used.add(q['source_word_index'])
        if not current:stop='NO_MODEL_KEY';break
    if len(current)==1:stop='UNIQUE_MODEL_KEY'
    return dict(initial_keys=len(keys),covered_query_pool=len(pool),steps=steps,
                remaining_key_indices=current,remaining_keys=len(current),stop_reason=stop,
                wrong_first_and_subsequent_coherent_false_oracle=wrong_first,
                false_oracle_key_index=false_oracle_key,
                semantic_truth_not_established=True)
