"""Lossless ALTO String CONTENT spans; no text normalization or word inference."""
import re
from collections import Counter
from xml.parsers import expat
MARKS="[]()/':·\ufb4f"

def tag_end(data,start):
    quote=None
    for i in range(start,len(data)):
        b=data[i]
        if quote is not None:
            if b==quote:quote=None
        elif b in (34,39):quote=b
        elif b==62:return i+1
    raise ValueError('Unterminated XML tag')

def delimiters(text):
    stack=[];issues=[]
    for i,c in enumerate(text):
        if c in '[(':stack.append((c,i))
        elif c in '])':
            want='[' if c==']' else '('
            if not stack or stack[-1][0]!=want:issues.append(dict(index=i,kind='unmatched_close',character=c))
            else:stack.pop()
    issues.extend(dict(index=i,kind='unmatched_open',character=c) for c,i in stack)
    return sorted(issues,key=lambda x:x['index'])

def extract(data):
    parser=expat.ParserCreate(namespace_separator='|');lines=[];active=None
    def forbid(*args):raise ValueError('DTD/entities not allowed')
    parser.StartDoctypeDeclHandler=forbid;parser.ExternalEntityRefHandler=forbid
    def start(name,attrs):
        nonlocal active
        local=name.rsplit('|',1)[-1]
        if local=='TextLine':
            if active is not None:raise ValueError('Nested TextLine')
            active=dict(line_index=len(lines),line_id=attrs.get('ID'),attributes=dict(attrs),strings=[]);lines.append(active)
        elif local=='String':
            if active is None:raise ValueError('String outside TextLine')
            if 'CONTENT' not in attrs:raise ValueError('String lacks CONTENT')
            a=parser.CurrentByteIndex;b=tag_end(data,a);tag=data[a:b]
            # Match all attributes, so CONTENT-like text inside another quoted value cannot match.
            found=[]
            for m in re.finditer(rb'([^\s=<>/]+)\s*=\s*([\x22\x27])(.*?)\2',tag,re.S):
                if m.group(1)==b'CONTENT':found.append(m)
            if len(found)!=1:raise ValueError('Ambiguous CONTENT span')
            m=found[0];value=attrs['CONTENT'];raw_a=a+m.start(3);raw_b=a+m.end(3)
            active['strings'].append(dict(string_index=len(active['strings']),string_id=attrs.get('ID'),attributes=dict(attrs),content=value,content_byte_start=raw_a,content_byte_end=raw_b,raw_content_utf8=data[raw_a:raw_b].decode('utf-8'),quote=m.group(2).decode(),marks={c:value.count(c) for c in MARKS if c in value},delimiter_issues=delimiters(value)))
    def end(name):
        nonlocal active
        if name.rsplit('|',1)[-1]=='TextLine':active=None
    parser.StartElementHandler=start;parser.EndElementHandler=end;parser.Parse(data,True)
    return lines

def inventory(lines):
    strings=[s for l in lines for s in l['strings']];counts=Counter(c for s in strings for c in s['content'])
    return dict(lines=len(lines),strings=len(strings),empty_strings=sum(not s['content'] for s in strings),decoded_codepoints=sum(counts.values()),codepoints={f'U+{ord(c):04X}':n for c,n in sorted(counts.items())},marks={c:counts[c] for c in MARKS},marked_lines=sum(any(s['marks'] for s in l['strings']) for l in lines),strings_with_delimiter_issues=sum(bool(s['delimiter_issues']) for s in strings))
