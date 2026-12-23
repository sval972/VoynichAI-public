"""Move fixed proposed words across formal routes by visible word identity."""
def _surface(raw,renderer,direction):
    if direction not in ['FORWARD','REVERSED_UNITS']:raise ValueError('Explicit formal direction required')
    if type(raw) is not str or not raw or not isinstance(renderer,dict) or any(c not in renderer or type(renderer[c]) is not str or not renderer[c] for c in raw):raise ValueError('Literal raw and complete nonempty renderer required')
    return ''.join(renderer[c] for c in (raw[::-1] if direction=='REVERSED_UNITS' else raw))
def extract_assignment(queries,renderer,direction):
    if not isinstance(queries,list) or not queries:raise ValueError('Positive word/raw equations required')
    result={}
    for word,raw in queries:
        if not isinstance(word,list) or not word or any(type(u) is not int or u<0 for u in word):raise ValueError('Literal proposed unit word required')
        surface=_surface(raw,renderer,direction)
        if surface in result and result[surface]!=word:raise ValueError('One proposed word per visible type required')
        result[surface]=list(word)
    return {s:result[s] for s in sorted(result)}
def attach_assignment(raws,assignment,renderer,direction):
    if not isinstance(raws,list) or not raws or not isinstance(assignment,dict):raise ValueError('Explicit raw types and assignment required')
    surfaces=[_surface(raw,renderer,direction) for raw in raws]
    if len(surfaces)!=len(set(surfaces)) or set(surfaces)!=set(assignment):raise ValueError('Exact visible-word coverage required')
    return [[list(assignment[surface]),raw] for surface,raw in zip(surfaces,raws)]
