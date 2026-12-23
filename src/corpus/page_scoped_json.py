"""Qualified top-level metadata prefix filtering, before JSON body parsing."""
import json

PREFIX_KEYS={'source_id','source_sha256','alphabet','format_version'}

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON object key')
        result[key]=value
    return result

def page_prefix(line):
    """Inspect only preceding metadata values and the first top-level page field.

    The rest of an excluded record is never parsed as JSON. Unexpected key order
    refuses rather than falling back to a whole-record parser.
    """
    decoder=json.JSONDecoder();position=0
    def whitespace(i):
        while i<len(line) and line[i].isspace():
            i+=1
        return i
    position=whitespace(position)
    if position>=len(line) or line[position]!='{':
        raise ValueError('Expected record object')
    position+=1;seen=set()
    while True:
        position=whitespace(position)
        key,end=decoder.raw_decode(line,position)
        if not isinstance(key,str) or key in seen:
            raise ValueError('Invalid or duplicate prefix key')
        seen.add(key);position=whitespace(end)
        if position>=len(line) or line[position]!=':':
            raise ValueError('Missing metadata separator')
        position=whitespace(position+1)
        if key not in PREFIX_KEYS|{'page'}:
            raise ValueError('Unexpected field before page; refuse body parsing')
        value,end=decoder.raw_decode(line,position)
        if key=='page':
            if not isinstance(value,str):
                raise ValueError('Invalid page metadata')
            return value
        if not isinstance(value,(str,int,float,type(None))):
            raise ValueError('Non-scalar prefix metadata')
        position=whitespace(end)
        if position>=len(line) or line[position]!=',':
            raise ValueError('Missing page metadata')
        position+=1

def selected_json(lines,allowed_pages,authorized=False):
    if not authorized:
        raise PermissionError('Explicit protected-data authorization absent')
    for index,line in enumerate(lines):
        if isinstance(line,bytes):
            line=line.decode('utf-8')
        page=page_prefix(line)
        if page not in allowed_pages:
            yield index,page,None
            continue
        row=json.loads(line,object_pairs_hook=unique_object)
        if row.get('page')!=page:
            raise ValueError('Duplicate/contradictory page field')
        yield index,page,row
