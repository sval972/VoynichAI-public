"""Generic independent finite reader checks; no producer reader/job imports."""
from collections import defaultdict
from tools.E678_independent_supplied import projected,independent_match
def check_lattice(lattice,codes,key):
    states={'__UNKNOWN__'};assert lattice['initial_state']=='__UNKNOWN__' and len(lattice['layers'])==len(codes)
    for position,(code,layer) in enumerate(zip(codes,lattice['layers'],strict=True)):
        expected={}
        for previous in sorted(states):
            for index,value in enumerate(key.get(code,[]) or [None]):
                reason=None
                if value is None:out=None;reason='UNKNOWN_CODE'
                elif value['kind']=='SPACE_OUTPUT':assert value['value']=='SPACE';out=' '
                elif value['kind']=='LETTER_OR_CHUNK':out=value['value']
                else:
                    assert value['kind']=='CONTEXT_OPERATOR' and value['value']=='REPEAT_PREVIOUS_CONSONANT';out=previous if len(previous)==1 and previous in 'BCDFGHJKLMNPQRSTVWXYZ' else None
                    if out is None:reason='UNKNOWN_OR_NONCONSONANT_CONTEXT'
                after='__UNKNOWN__' if out is None else out[-1];event=(previous,after,out,reason);expected.setdefault(event,[])
                if value is not None:expected[event].append(index)
        actual={(a['before'],a['after'],a['output'],a['unknown_reason']):a['supplied_value_indices'] for a in layer['arcs']};assert len(actual)==len(layer['arcs']) and actual==expected and layer['position']==position and layer['code']==code;states={x[1] for x in expected};assert layer['states_after']==sorted(states)
    assert lattice['final_states']==sorted(states);partial=any(a['output'] is None for l in lattice['layers'] for a in l['arcs']);assert partial==lattice['any_reachable_unknown'];return partial
def check_summary(lattice,summary):
    if lattice['any_reachable_unknown']:assert summary==dict(status='ABSTAIN_PARTIAL',projected_uniqueness=None,witness_projected_strings=[],literal_arc_paths=None);return
    counts={'__UNKNOWN__':1};state='__UNKNOWN__';reference=''
    for layer in lattice['layers']:
        first=next(a for a in layer['arcs'] if a['before']==state);reference+=projected(first['output']);state=first['after'];new=defaultdict(int)
        for arc in layer['arcs']:new[arc['after']]+=counts[arc['before']]
        counts=dict(new)
    total=sum(counts.values());same,_=independent_match(lattice,reference);singleton=same==total;assert total>0 and 0<same<=total and summary['literal_arc_paths']==total and summary['status']=='ALL_REACHABLE_ARCS_LITERAL';assert summary['projected_uniqueness']==('SINGLETON' if singleton else 'MULTIPLE')
    if singleton:assert summary['witness_projected_strings']==[reference]
    else:
        values=summary['witness_projected_strings'];assert len(values)==len(set(values))==2
        for value in values:assert independent_match(lattice,value)[0]>0
def check_match(lattice,target,result):
    n,_=independent_match(lattice,target);assert result['matching_literal_paths']==n;assert result['status']==('ABSTAIN_PARTIAL' if n is None else 'SUPPLIED_LITERAL_RELATION_COMPATIBLE' if n else 'SUPPLIED_LITERAL_RELATION_MISMATCH')
    if not n:assert result['certificate'] is None;return n
    state='__UNKNOWN__';position=0;certificate=result['certificate'];assert len(certificate)==len(lattice['layers'])
    for layer,step in zip(lattice['layers'],certificate,strict=True):
        arc=layer['arcs'][step['arc_index']];assert arc['before']==state and step['position']==layer['position'];out=projected(arc['output']);assert step['projected_output']==out and step['target_interval']==[position,position+len(out)] and target[position:position+len(out)]==out;position+=len(out);state=arc['after']
    assert position==len(target);return n
