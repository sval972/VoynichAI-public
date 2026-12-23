"""Use the original E1711 role callable with the E2175 bounds engine."""
from tools import E1711 as layout
from tools import E2175_spacing_bounds as original

PANELS=original.PANELS
ROLES=original.ROLES
group_bounds=original.group_bounds


def tail_roles(words):
    # The inherited fourth tape stays empty when the original callable has three roles.
    cells={role:[] for role in ROLES}
    for i,w in enumerate(words[1:],1):
        role=layout.role(i,len(words))
        assert role in ("SECOND","INTERIOR","LAST")
        cells[role].append(w)
    return tuple(tuple(cells[k]) for k in ROLES)


def compile_lines(lines,score,audit,budget):
    states=[tuple(() for _ in ROLES)]
    levels=[]
    total_edges=0
    max_states=1
    for options in lines:
        assert 1<=len(options)<=2
        options=tuple(tail_roles(o) for o in options)
        raw=[]
        for i,state in enumerate(states):
            for j,option in enumerate(options):
                next_state,features=original.advance(state,option,score,audit)
                raw.append((i,next_state,j,features))
            budget()
        future=sorted({item[1] for item in raw})
        ids={state:i for i,state in enumerate(future)}
        levels.append([original.Edge(i,ids[state],j,features) for i,state,j,features in raw])
        states=future
        total_edges+=len(raw)
        max_states=max(max_states,len(states))
        assert len(states)<=original.MAX_STATES and total_edges<=original.MAX_EDGES
    assert levels
    return levels,max_states,total_edges
