"""Exact registered document prefixes and explicit source-string anchors."""
def validate(calls,expected):
    if type(calls) is not list or not 1<=len(calls)<=2:raise ValueError('one/two documents')
    for i,c in enumerate(calls):
        if type(c) is not dict or c.get('kind')!='document' or c.get('args')!=expected[i]:raise ValueError('fixed ordered arguments')
    return True
def span(source,literal,start=None):
    if type(source) is not str or type(literal) is not str or not literal:raise ValueError('text/literal')
    if start is None:
        start=source.find(literal)
        if start<0 or source.find(literal,start+1)>=0:raise ValueError('missing/ambiguous literal')
    if type(start) is not int or start<0 or start+len(literal)>len(source) or source[start:start+len(literal)]!=literal:raise ValueError('invalid span')
    return dict(start=start,end=start+len(literal),literal=literal)
