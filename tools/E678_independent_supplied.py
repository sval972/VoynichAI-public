"""Independent exhaustive tiny-path oracle; no producer reader imports."""
import unicodedata
def projected(s):
    out=''
    for c in s:
        if not unicodedata.category(c).startswith('L'):continue
        out+=chr(ord(c)+32) if 'A'<=c<='Z' else {'Ä':'ä','Ö':'ö','Ü':'ü'}.get(c,c)
    return out
def oracle(codes,key):
    paths={()}
    for code in codes:
        new=set()
        for path in paths:
            before=path[-1][1] if path else '__UNKNOWN__';alternatives=key.get(code,[]) or [None]
            for value in alternatives:
                reason=None
                if value is None:output=None;reason='UNKNOWN_CODE'
                elif value['kind']=='LETTER_OR_CHUNK':output=value['value']
                elif value['kind']=='SPACE_OUTPUT':assert value['value']=='SPACE';output=' '
                else:
                    assert value==dict(kind='CONTEXT_OPERATOR',value='REPEAT_PREVIOUS_CONSONANT') or value['kind']=='CONTEXT_OPERATOR' and value['value']=='REPEAT_PREVIOUS_CONSONANT'
                    if len(before)==1 and before in 'BCDFGHJKLMNPQRSTVWXYZ':output=before
                    else:output=None;reason='UNKNOWN_OR_NONCONSONANT_CONTEXT'
                after='__UNKNOWN__' if output is None else output[-1];new.add(path+((before,after,output,reason),))
        paths=new
        if len(paths)>65536:raise ValueError('Tiny oracle not a corpus solver')
    partial=any(step[2] is None for path in paths for step in path)
    strings=None if partial else {projected(''.join(step[2] for step in path)) for path in paths}
    return dict(paths=paths,partial=partial,strings=strings)

def independent_match(lattice,target):
    if any(a['output'] is None for l in lattice['layers'] for a in l['arcs']):return None,None
    states={('__UNKNOWN__',0):(1,[])}
    for layer in lattice['layers']:
        new={}
        for (state,offset),(n,path) in states.items():
            for i,a in enumerate(layer['arcs']):
                if a['before']!=state:continue
                out=projected(a['output']);end=offset+len(out)
                if end>len(target) or target[offset:end]!=out:continue
                k=(a['after'],end)
                if k not in new:new[k]=(0,path+[(layer['position'],i,offset,end)])
                new[k]=(new[k][0]+n,new[k][1])
        states=new
    final=[v for (state,offset),v in states.items() if offset==len(target)];return sum(x[0] for x in final),None if not final else final[0][1]
