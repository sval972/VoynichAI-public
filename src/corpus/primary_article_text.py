"""Non-executing text view of one explicit WordPress article-content container."""
from html.parser import HTMLParser
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
class Article(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.stack=[];self.active=None;self.skip=None;self.count=0;self.parts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);depth=len(self.stack)+1
        if 'entry-content' in a.get('class','').split():
            self.count+=1
            if self.count>1:raise ValueError('Multiple article-content containers')
            self.active=depth
        if self.active is not None and tag in {'script','style','noscript'}:self.skip=depth
        if tag not in VOID:self.stack.append(tag)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        if tag not in self.stack:return
        depth=len(self.stack)-self.stack[::-1].index(tag)
        if self.skip is not None and self.skip>=depth:self.skip=None
        if self.active is not None and self.active>=depth:self.active=None
        self.stack=self.stack[:depth-1]
    def handle_data(self,data):
        if self.active is not None and self.skip is None:self.parts.append(data)
def extract(text):
    if type(text) is not str or len(text)>2097152:raise ValueError('Bounded HTML required')
    p=Article();p.feed(text);p.close()
    if p.count!=1:raise ValueError('Exactly one explicit article container required')
    result='\n'.join(p.parts)
    if len(result)>100000:raise ValueError('Article text bound')
    return result
