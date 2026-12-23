"""Source-only partial supplied relation. Unknown arcs never become letters.

Source choices remain linked by emitted-character state; no target-guided key.
"""
from collections import defaultdict
UNKNOWN='__UNKNOWN__'
CONSONANTS=frozenset('BCDFGHJKLMNPQRSTVWXYZ')

def build_lattice(codes,key):
    layers=[];states=[UNKNOWN]
    for position,code in enumerate(codes):
        arcs={}
        for before in states:
            values=key.get(code,[])
            for vi,value in enumerate(values if values else [None]):
                if value is None:output=None;reason='UNKNOWN_CODE'
                elif value['kind']=='LETTER_OR_CHUNK':
                    output=value['value'];reason=None
                    if not isinstance(output,str) or not output or not output.isalpha():raise ValueError('Literal supplied letters/chunks required')
                elif value['kind']=='SPACE_OUTPUT':
                    if value['value']!='SPACE':raise ValueError('Unknown supplied space instruction')
                    output=' ';reason=None
                elif value['kind']=='CONTEXT_OPERATOR':
                    if value['value']!='REPEAT_PREVIOUS_CONSONANT':raise ValueError('Unknown supplied context operator')
                    output=before if before in CONSONANTS else None;reason=None if output is not None else 'UNKNOWN_OR_NONCONSONANT_CONTEXT'
                else:raise ValueError('Unsupported supplied value kind')
                after=UNKNOWN if output is None else output[-1];ak=(before,after,output,reason)
                if ak not in arcs:arcs[ak]=dict(before=before,after=after,output=output,unknown_reason=reason,supplied_value_indices=[])
                if value is not None:arcs[ak]['supplied_value_indices'].append(vi)
        ordered=list(arcs.values());states=sorted({a['after'] for a in ordered});layers.append(dict(position=position,code=code,arcs=ordered,states_after=states))
    partial=any(a['output'] is None for l in layers for a in l['arcs'])
    return dict(initial_state=UNKNOWN,layers=layers,final_states=states,any_reachable_unknown=partial,source_only=True,no_target_value_used=True)

def source_projection_summary(lattice,projector):
    if lattice['any_reachable_unknown']:return dict(status='ABSTAIN_PARTIAL',projected_uniqueness=None,witness_projected_strings=[],literal_arc_paths=None)
    prefixes={UNKNOWN:{''}};counts={UNKNOWN:1}
    for layer in lattice['layers']:
        nextp=defaultdict(set);nextc=defaultdict(int)
        for arc in layer['arcs']:
            before=arc['before'];after=arc['after'];output=projector(arc['output']);nextc[after]+=counts.get(before,0)
            for prefix in sorted(prefixes.get(before,set())):
                if len(nextp[after])<2:nextp[after].add(prefix+output)
        prefixes=dict(nextp);counts=dict(nextc)
    strings=sorted({s for values in prefixes.values() for s in values})[:2]
    return dict(status='ALL_REACHABLE_ARCS_LITERAL',projected_uniqueness='SINGLETON' if len(strings)==1 else 'MULTIPLE',witness_projected_strings=strings,literal_arc_paths=sum(counts.values()))

def match_literal_lattice(lattice,target,projector):
    if lattice['any_reachable_unknown']:return dict(status='ABSTAIN_PARTIAL',matching_literal_paths=None,certificate=None)
    counts={(UNKNOWN,0):1};witness={(UNKNOWN,0):[]};frontiers=[]
    for layer in lattice['layers']:
        nextc=defaultdict(int);nextw={}
        for ai,arc in enumerate(layer['arcs']):
            output=projector(arc['output'])
            for (state,j),count in counts.items():
                if state!=arc['before'] or not target.startswith(output,j):continue
                end=j+len(output);key=(arc['after'],end);nextc[key]+=count
                if key not in nextw:nextw[key]=witness[state,j]+[dict(position=layer['position'],arc_index=ai,target_interval=[j,end],projected_output=output)]
        counts=dict(nextc);witness=nextw;frontiers.append(dict(position=layer['position'],reachable_state_offsets=len(counts)))
    terminal=sorted(k for k in counts if k[1]==len(target));n=sum(counts[k] for k in terminal)
    return dict(status='SUPPLIED_LITERAL_RELATION_COMPATIBLE' if n else 'SUPPLIED_LITERAL_RELATION_MISMATCH',matching_literal_paths=n,certificate=None if not terminal else witness[terminal[0]],frontiers=frontiers,no_unique_decoding_or_key_recovery_claim=True)
