"""Source-free qualification for a proposed, NOT AUTHORIZED href-only read."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urlunsplit
import json,sys

ORIGIN='https://whitehatnetizen.github.io/voynich-investigation/'
ENTITY='data/raw/E1562/primary.html'
ENTITY_SHA='e586fa112c12f0d2d60babb6787523fcbb273d248d18da3f9970fafe17e8f84d'


class Hrefs(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.ignored=[];self.rows=[];self.ordinal=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','template') or self.ignored:
            self.ignored.append(tag);return
        if tag!='a':return
        self.ordinal+=1;values=[v for k,v in attrs if k=='href'];assert len(values)<=1
        if not values:return
        href=values[0];assert isinstance(href,str) and len(href)<=8192
        absolute=urljoin(ORIGIN,href);p=urlsplit(absolute);safe=p.scheme=='https' and bool(p.netloc) and p.username is None and p.password is None
        self.rows.append(dict(anchor_ordinal=self.ordinal,literal_href=href,absolute_href=absolute,https_body_candidate=bool(safe and urlunsplit((p.scheme,p.netloc,p.path,p.query,''))!=ORIGIN)))
    def handle_endtag(self,tag):
        if self.ignored and tag in self.ignored:
            index=len(self.ignored)-1-self.ignored[::-1].index(tag);self.ignored=self.ignored[:index]


def extract(raw):
    assert isinstance(raw,bytes) and len(raw)<=65536
    parser=Hrefs();parser.feed(raw.decode('utf8'));parser.close()
    return dict(entity_sha256=sha256(raw).hexdigest(),links=parser.rows,visible_body_or_anchor_text_exported=False,no_new_network=True)


def qualify():
    fixture=b'<p>QUARANTINED NATIVE EXAMPLE</p><a href="rules.py#x">SECRET CODE LABEL</a><a href="https://example.org/method?a=1&amp;b=2">label</a><a href="javascript:alert(1)">execute</a><a href="#intro">intro</a><a href="rules.py#x">duplicate</a><template><a href="hidden">hidden</a></template><script>var x="<a href=hidden>"</script>'
    r=extract(fixture);assert len(r['links'])==5 and r['links'][0]['literal_href']=='rules.py#x' and r['links'][0]['absolute_href']==ORIGIN+'rules.py#x';assert r['links'][1]['literal_href']=='https://example.org/method?a=1&b=2' and not r['links'][2]['https_body_candidate'] and not r['links'][3]['https_body_candidate']
    assert r['links'][0]['absolute_href']==r['links'][4]['absolute_href'] and r['links'][4]['anchor_ordinal']==5
    assert all(x not in json.dumps(r) for x in ('QUARANTINED','SECRET','hidden'))
    for raw in (b'x'*65537,b'\xff',b'<a href="a" href="b">'):
        try:extract(raw)
        except (AssertionError,UnicodeDecodeError):pass
        else:raise AssertionError('invalid source admitted')
    return dict(status='PASS',actual_source_reads=0,network_actions=0,href_attributes_only_no_body_labels=True,relative_literal_entity_duplicate_fragments_preserved=True,executable_schemes_not_candidates=True,script_style_template_content_excluded=True,oversize_encoding_duplicate_attributes_refused=True,authorization_not_granted_by_check=True)


if __name__=='__main__':
    assert sys.argv[1:]==['--owned'],'No actual-source mode is implemented or authorized'
    print(json.dumps(qualify()))
