"""Independent fixed-prefix/anchor verification; producer not imported."""
def reference_validate(calls,expected):
    if not isinstance(calls,list) or len(calls)==0 or len(calls)>2:raise ValueError('count')
    for i in range(len(calls)):
        c=calls[i]
        if not isinstance(c,dict) or c.get('kind')!='document' or c.get('args')!=expected[i]:raise ValueError('prefix')
    return True
def reference_span(text,literal,start=None):
    if not isinstance(text,str) or not isinstance(literal,str) or len(literal)==0:raise ValueError('strings')
    if start is None:
        positions=[i for i in range(len(text)-len(literal)+1) if text[i:i+len(literal)]==literal]
        if len(positions)!=1:raise ValueError('ambiguous/missing')
        start=positions[0]
    if type(start)!=int or start<0 or start+len(literal)>len(text) or text[start:start+len(literal)]!=literal:raise ValueError('bounds')
    return dict(start=start,end=start+len(literal),literal=literal)
