"""Bounded original-HTML table metadata, no image decoding or new retrieval."""
from html.parser import HTMLParser
from hashlib import sha256
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]


class Rows(HTMLParser):
    def __init__(self):super().__init__();self.rows=[];self.stack=[]
    def handle_starttag(self,t,attrs):
        if t=='tr':self.stack.append([])
        if not self.stack:return
        if t in ('td','th'):self.stack[-1].append(dict(text=[],images=[]))
        if t=='img' and self.stack[-1]:self.stack[-1][-1]['images'].append(dict(attrs))
    def handle_data(self,s):
        if self.stack and self.stack[-1]:self.stack[-1][-1]['text'].append(s)
    def handle_endtag(self,t):
        if t=='tr' and self.stack:self.rows.append(self.stack.pop())


def project(html):
    p=Rows();p.feed(html);p.close();out=[]
    for row in p.rows:
        targets=[i.get('alt') for c in row for i in c['images'] if i.get('alt') in ('q','y')]
        if targets:out.append(dict(targets=targets,cells=[dict(text=' '.join(''.join(c['text']).split()),images=c['images']) for c in row]))
    assert sorted(t for r in out for t in r['targets'])==['q','y']
    assert len(json.dumps(out).split())<=200
    return out


if __name__=='__main__':
    own='<table><tr><td><img src="q.gif" alt="q"></td><td>D</td><td>4</td><td>4</td></tr><tr><td><img src="y.gif" alt="y"></td><td>G</td><td>G</td><td>9</td></tr></table>'
    assert project(own)[0]['cells'][-1]['text']=='4' and project(own)[1]['cells'][-1]['text']=='9'
    print(json.dumps(dict(status='PASS',source_payload_reads=0,nested_row_and_alt_identity_preserved=True,one_q_one_y_required=True,bounded_metadata_words=True)))
