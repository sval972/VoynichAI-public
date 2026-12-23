"""Conservative, source-free-qualified selection for E753's frozen contract."""
from dataclasses import dataclass,field
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from pathlib import PurePosixPath
import re

VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
SOURCE=re.compile(r'\b(?:CNT|NB|Schmitz)\b',re.I)
NUMBER=re.compile(r'\b[0-9]{1,3}\s*[,.:]\s*[0-9]{1,3}\b')
UI={'cnt','nb','schmitz','incipit','admonitio','structura','basis','historia','notae','terminationes'}

@dataclass
class Node:
    tag:str
    attrs:dict
    start:int
    end:int|None=None
    closed:bool=False
    children:list=field(default_factory=list)


class DocumentTree(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.source=text;self.lines=[0]+[m.end() for m in re.finditer('\n',text)]
        self.root=Node('root',{},0,len(text),True);self.stack=[self.root];self.nodes=[]
    def current_offset(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        node=Node(tag,dict(attrs),self.current_offset());self.stack[-1].children.append(node);self.nodes.append(node)
        if tag in VOID:node.end=node.start+len(self.get_starttag_text());node.closed=True
        else:self.stack.append(node)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:
            node=self.stack.pop();node.end=node.start+len(self.get_starttag_text());node.closed=True
    def handle_endtag(self,tag):
        match=next((i for i in range(len(self.stack)-1,0,-1) if self.stack[i].tag==tag),None)
        if match is not None:
            node=self.stack[match];node.end=self.source.find('>',self.current_offset())+1;node.closed=True
            self.stack=self.stack[:match]
    def handle_data(self,data):self.stack[-1].children.append(data)


def descendants(node,tag):
    result=[]
    for child in node.children:
        if isinstance(child,Node):
            if child.tag==tag:result.append(child)
            result.extend(descendants(child,tag))
    return result


def text_of(node):
    if node.tag in ('script','style'):return ''
    return ''.join(text_of(c) if isinstance(c,Node) else c for c in node.children)


def non_ui_image(node):
    source=node.attrs.get('src') or '';name=PurePosixPath(urlsplit(source).path).name.lower()
    return bool(source) and name not in {'0.gif','spacer.gif','blank.gif'} and not any(t in name for t in ['inc','admon','struct','basis','hist','next','prev','back'])


def allowed_url(base,href,*,kind='html',visited=()):
    try:
        resolved=urljoin(base,href);parsed=urlsplit(resolved);port=parsed.port
    except ValueError:
        return None,'malformed_URL'
    if parsed.scheme not in ('http','https') or parsed.hostname!='www.martinellus.de':return None,'off_host_or_scheme'
    if parsed.username is not None or parsed.password is not None or port not in (None,80,443):return None,'credentials_or_port'
    if parsed.query or parsed.fragment or '%' in parsed.path:return None,'query_fragment_or_encoded_path'
    prefix='/snt2/notae/' if kind=='html' else '/snt2/'
    if not parsed.path.startswith(prefix):return None,'outside_declared_subtree'
    if kind=='html' and not parsed.path.lower().endswith(('.htm','.html')):return None,'not_HTML_path'
    if resolved in visited:return None,'visited'
    return resolved,'eligible'


def select_word_note(text,base,visited=()):
    tree=DocumentTree(text);tree.feed(text);tree.close()
    rows=[];selected=None
    for node in tree.nodes:
        if node.tag!='tr':continue
        rowtext=' '.join(' '.join(text_of(cell).split()) for cell in descendants(node,'td'))
        images=[n for n in descendants(node,'img') if non_ui_image(n)]
        expansions=[]
        for cell in descendants(node,'td'):
            value=' '.join(text_of(cell).split())
            if (re.fullmatch(r'[A-Za-z][A-Za-z .()/\-]*',value or '') and sum(c.isalpha() for c in value)>=2
                and value.lower() not in UI and not SOURCE.search(value)):
                expansions.append(dict(text=value,start=cell.start,end=cell.end))
        unique={r['text'] for r in expansions}
        source=bool(SOURCE.search(rowtext) and NUMBER.search(rowtext))
        reasons=[]
        if not node.closed:reasons.append('row_not_explicitly_closed')
        if len(images)!=1:reasons.append('not_exactly_one_non_UI_image')
        if len(unique)!=1:reasons.append('not_exactly_one_distinct_expansion_cell')
        if not source:reasons.append('no_literal_source_and_numeric_pair')
        record=dict(start=node.start,end=node.end,closed=node.closed,image_sources=[n.attrs.get('src') for n in images],
                    expansion_cells=expansions,source_text=rowtext,eligible=not reasons,reasons=reasons)
        if not reasons:
            image_url,reason=allowed_url(base,images[0].attrs['src'],kind='image')
            if image_url is None:record['eligible']=False;record['reasons'].append(reason)
            elif selected is None:
                selected=dict(row_start=node.start,row_end=node.end,expansion=next(iter(unique)),
                              source_reference=rowtext,image_literal_src=images[0].attrs['src'],image_url=image_url)
        rows.append(record)
    links=[];next_url=None
    for node in tree.nodes:
        if node.tag!='a' or not any(non_ui_image(n) for n in descendants(node,'img')):continue
        href=node.attrs.get('href') or '';resolved,reason=allowed_url(base,href,visited=visited)
        links.append(dict(start=node.start,end=node.end,literal_href=href,resolved=resolved,reason=reason))
        if next_url is None and resolved is not None:next_url=resolved
    return dict(rows=rows,selected=selected,links=links,next_url=next_url,
                source_text_preserved=True,source_execution=False)
