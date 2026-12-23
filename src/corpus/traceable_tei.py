"""E086 offline TEI extraction with exact spans and complete body-character coverage."""
import hashlib
from collections import Counter
from xml.parsers import expat
CAPTURE={'div','p','note','add','foreign','head','pb','milestone'}
def digest(raw):return hashlib.sha256(raw).hexdigest()
def tag_end(raw,start):
    quote=None
    for i in range(start,len(raw)):
        c=raw[i]
        if quote:
            if c==quote:quote=None
        elif c in (34,39):quote=c
        elif c==62:return i+1
    raise ValueError('Unclosed tag')
def extract_tei(raw):
    parser=expat.ParserCreate(namespace_separator='}');stack=[];captures=[];events=[];pending=None
    def boundary():
        nonlocal pending
        if pending is not None:
            pending['byte_end']=parser.CurrentByteIndex;fragment=raw[pending['byte_start']:pending['byte_end']];pending['raw_sha256']=digest(fragment);events.append(pending);pending=None
    def path_tag(tag):return tag.rsplit('}',1)[-1]
    def attrs(a):return {('{'+k if '}' in k else k):v for k,v in a.items()}
    def start(tag,a):
        boundary();local=path_tag(tag);parent=stack[-1] if stack else None
        if parent:parent['counts'][local]+=1;path=parent['path']+'/'+local+'['+str(parent['counts'][local])+']'
        else:path='/'+local+'[1]'
        at=attrs(a);node=dict(tag=local,path=path,attrs=at,counts=Counter(),record=None)
        inbody=local=='body' or any(n['tag']=='body' for n in stack)
        if inbody and local in CAPTURE:
            context=stack+[node];divs=[n for n in context if n['tag']=='div'];book=next((n['attrs'].get('n') for n in divs if n['attrs'].get('subtype')=='book'),None);chapter=next((n['attrs'].get('n') for n in divs if n['attrs'].get('subtype')=='chapter'),None)
            record=dict(id=path,tag=local,attrs=at,byte_start=parser.CurrentByteIndex,book=book,chapter=chapter,parent_path=parent['path'] if parent else None,text_parts=[] if local in {'p','note','add','foreign','head'} else None,annotation_ids=[])
            captures.append(record);node['record']=record
            if local in {'note','add','foreign'}:
                for n in stack:
                    if n['tag']=='p' and n['record'] is not None:n['record']['annotation_ids'].append(path)
        stack.append(node)
    def end(tag):
        boundary();node=stack.pop();assert node['tag']==path_tag(tag)
        record=node['record']
        if record is not None:
            open_end=tag_end(raw,record['byte_start']);selfclosing=raw[record['byte_start']:open_end].rstrip().endswith(b'/>');stop=open_end if selfclosing else tag_end(raw,parser.CurrentByteIndex)
            record['byte_end']=stop;record['raw_sha256']=digest(raw[record['byte_start']:stop]);parts=record.pop('text_parts')
            if parts is not None:record['text']=''.join(parts)
    def characters(value):
        nonlocal pending
        boundary()
        if not any(n['tag']=='body' for n in stack):return
        notes=[n['path'] for n in stack if n['tag']=='note'];paragraph=next((n['path'] for n in reversed(stack) if n['tag']=='p'),None);heads=[n['path'] for n in stack if n['tag']=='head']
        pending=dict(byte_start=parser.CurrentByteIndex,text=value,parent_path=stack[-1]['path'],paragraph_id=paragraph,note_ids=notes,role='note' if notes else 'paragraph' if paragraph else 'head' if heads else 'other')
        for node in stack:
            rec=node['record']
            if rec is not None and rec['text_parts'] is not None and not (node['tag']=='p' and notes):rec['text_parts'].append(value)
    def forbidden(*args):raise ValueError('DTD/entities prohibited')
    parser.StartElementHandler=start;parser.EndElementHandler=end;parser.CharacterDataHandler=characters
    parser.CommentHandler=lambda value:boundary();parser.ProcessingInstructionHandler=lambda *args:boundary();parser.StartCdataSectionHandler=boundary;parser.EndCdataSectionHandler=boundary
    parser.StartDoctypeDeclHandler=forbidden;parser.EntityDeclHandler=forbidden;parser.ExternalEntityRefHandler=lambda *args:0;parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    parser.Parse(raw,True);boundary();assert not stack
    return captures,events
