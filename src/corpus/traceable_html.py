"""E086 strict source-position HTML extraction; HTML5 verification remains separate."""
from array import array
from collections import Counter
from html.parser import HTMLParser
import html,re,hashlib
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
TEXT_TAGS={'p','h1','h2','h3','h4','h5','h6','li','td','th','pre'}
def extract_html(raw,role_at=None):
    text=raw.decode('utf-8');bytepos=array('I',[0]);total=0
    for ch in text:total+=len(ch.encode('utf-8'));bytepos.append(total)
    starts=[0]+[m.end() for m in re.finditer('\n',text)]
    def digest(fragment):return hashlib.sha256(fragment).hexdigest()
    class Parser(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=False);self.stack=[];self.records=[];self.events=[]
        def position(self):line,col=self.getpos();return starts[line-1]+col
        def context(self):
            page=any('pagenum' in n['attrs'].get('class','').split() for n in self.stack);hidden=any(n['tag'] in {'script','style'} for n in self.stack);ids={n['attrs'].get('id') for n in self.stack};classes={c for n in self.stack for c in n['attrs'].get('class','').split()}
            role='gutenberg_header' if 'pg-header' in ids else 'gutenberg_footer' if 'pg-footer' in ids else 'transcriber_note' if 'tnote' in classes else role_at(self.position()) if role_at else 'body'
            return page,hidden,role
        def emit(self,value,a,b,kind):
            if not any(n['tag']=='body' for n in self.stack):return
            page,hidden,role=self.context();paragraph=next((n['id'] for n in reversed(self.stack) if n['tag']=='p'),None);self.events.append(dict(byte_start=bytepos[a],byte_end=bytepos[b],raw_sha256=digest(raw[bytepos[a]:bytepos[b]]),text=value,kind=kind,parent_path=self.stack[-1]['id'],paragraph_id=paragraph,suppressed_page_navigation=page,suppressed_script_style=hidden,role=role))
            for n in self.stack:
                if n['parts'] is not None:
                    if n['page_capture'] or not(page or hidden):n['parts'].append(value)
        def handle_starttag(self,tag,attrs):
            a=self.position();b=a+len(self.get_starttag_text());at=dict(attrs)
            if self.stack:self.stack[-1]['counts'][tag]+=1;path=self.stack[-1]['id']+'/'+tag+'['+str(self.stack[-1]['counts'][tag])+']'
            else:path='/'+tag+'[1]'
            page_capture='pagenum' in at.get('class','').split();inside=tag=='body' or any(n['tag']=='body' for n in self.stack)
            node=dict(id=path,tag=tag,attrs=at,byte_start=bytepos[a],parts=[] if tag in TEXT_TAGS or page_capture else None,page_capture=page_capture,counts=Counter(),inside=inside)
            if tag=='br':self.emit('\n',a,b,'explicit_br')
            self.stack.append(node);page,hidden,role=self.context();node['role']=role
            if tag in VOID:self.finish(node,bytepos[b]);self.stack.pop()
        def finish(self,node,end):
            record={k:v for k,v in node.items() if k not in {'parts','counts','inside','page_capture'}};record['byte_end']=end;record['raw_sha256']=digest(raw[node['byte_start']:end])
            if node['parts'] is not None:record['text']=''.join(node['parts'])
            if node['inside']:self.records.append(record)
        def handle_startendtag(self,tag,attrs):
            if tag not in VOID:raise ValueError('Nonvoid self-closing HTML requires explicit policy')
            self.handle_starttag(tag,attrs)
        def handle_endtag(self,tag):
            if tag in VOID:raise ValueError('Unexpected closing void tag')
            if not self.stack or self.stack[-1]['tag']!=tag:raise ValueError('HTML nesting mismatch at '+str(self.position())+': '+tag)
            node=self.stack.pop();a=self.position();b=text.index('>',a)+1;self.finish(node,bytepos[b])
        def handle_data(self,value):
            a=self.position();self.emit(value,a,a+len(value),'literal')
        def reference(self,name):
            a=self.position();b=a+len(name)+1
            if text[b:b+1]==';':b+=1
            self.emit(html.unescape(text[a:b]),a,b,'reference')
        def handle_entityref(self,name):self.reference(name)
        def handle_charref(self,name):self.reference('#'+name)
    p=Parser();p.feed(text);p.close()
    if p.stack:raise ValueError('Unclosed HTML elements')
    return sorted(p.records,key=lambda r:r['byte_start']),p.events
