"""Lossless-offset structural inventories for documentary text-source audits."""
import re
from html.parser import HTMLParser

def html_headings(text):
    starts=[0]
    for m in re.finditer('\n',text):starts.append(m.end())
    class Inventory(HTMLParser):
        def __init__(self):super().__init__(convert_charrefs=True);self.current=None;self.rows=[]
        def char_position(self):line,col=self.getpos();return starts[line-1]+col
        def handle_starttag(self,tag,attrs):
            if tag in ('h1','h2','h3'):
                if self.current is not None:raise ValueError('Nested heading')
                self.current=dict(tag=tag,attrs=dict(attrs),char_start=self.char_position(),pieces=[])
        def handle_data(self,data):
            if self.current is not None:self.current['pieces'].append(data)
        def handle_endtag(self,tag):
            if self.current is not None and tag==self.current['tag']:
                r=self.current;r['char_end']=text.index('>',self.char_position())+1;r['label']=' '.join(''.join(r.pop('pieces')).split());self.rows.append(r);self.current=None
    p=Inventory();p.feed(text);p.close()
    if p.current is not None:raise ValueError('Unclosed heading')
    return p.rows

def openiti_structure(text):
    marker='#META#Header#End#';end=text.index(marker)+len(marker)
    markers=list(re.finditer(r'(?m)^(#{1,3}) (.*)$',text[end:]));rows=[]
    for i,m in enumerate(markers):
        a=end+m.start();b=end+markers[i+1].start() if i+1<len(markers) else len(text);raw=m.group(2)
        rows.append(dict(ordinal=i+1,kind='heading' if m.group(1)=='###' else 'paragraph',level=len(raw)-len(raw.lstrip('|')) if m.group(1)=='###' else None,label=raw if m.group(1)=='###' else None,char_start=a,char_end=b))
    return rows

def exact_span(text,start,end):
    if not 0<=start<=end<=len(text):raise ValueError('Invalid span')
    return dict(byte_start=len(text[:start].encode('utf-8')),byte_end=len(text[:end].encode('utf-8')),text=text[start:end])
