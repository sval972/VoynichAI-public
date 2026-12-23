"""Separate regex anchor inventory plus standard text parser; no producer import."""
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin,urlsplit
import re,ipaddress
class Words(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.ignore=[];self.parts=[];self.head=[];self.inhead=False;self.headings=[]
    def handle_starttag(self,t,a):
        if t in ('script','style','template'):self.ignore.append(t)
        if self.ignore:return
        if t in ('h1','h2'):self.inhead=True;self.head=[]
        if t in ('p','div','br','li','td','tr','h1','h2','h3','h4','section','article'):self.parts.append(' ')
    def handle_endtag(self,t):
        if self.ignore:
            if t==self.ignore[-1]:self.ignore.pop()
            return
        if t in ('h1','h2') and self.inhead:
            self.headings.append(' '.join(''.join(self.head).split()));self.inhead=False
        if t in ('p','div','br','li','td','tr','h1','h2','h3','h4','section','article'):self.parts.append(' ')
    def handle_data(self,s):
        if not self.ignore:
            self.parts.append(s)
            if self.inhead:self.head.append(s)
def accepted(base,href):
    if href is None or href=='' or re.search(r'[\s\x00-\x1f<>"`]',href):return None
    try:
        absolute=urljoin(base,href);q=urlsplit(absolute)
        if q.scheme!='https' or not q.hostname or q.username is not None or q.password is not None or q.port not in (None,443):return None
        h=q.hostname.lower()
        try:
            ip=ipaddress.ip_address(h)
            if not ip.is_global:return None
        except ValueError:
            if '.' not in h or h=='localhost' or h.endswith(('.local','.internal','.localhost')):return None
            for token in h.split('.'):
                if not re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?',token):return None
        return absolute
    except ValueError:return None
def inspect_independent(body,base):
    try:s=body.decode('utf-8')
    except UnicodeDecodeError:return dict(identity_ready=False,pointer_ready=False,href=None,resolved=None,span=None)
    words=Words();words.feed(s);words.close()
    objectheads=[h for h in words.headings if re.match(r'^P\.\s*\d',h)]
    identity=bool(objectheads and all(re.match(r'^P\. 5464 Text 2(?=[:\s]|$)',h) for h in objectheads)
        and 'A. Mentz, Die hellenistische Tachygraphie, APF 8, 1927, 37.' in ' '.join(''.join(words.parts).split()))
    # Remove nontext regions while retaining exact offsets for subsequent matches.
    masked=re.sub(r'(?is)<!--.*?-->|<(script|style|template)\b(?:[^"\'>]|"[^"]*"|\'[^\']*\')*>.*?</\1\s*>',lambda m:' '*len(m[0]),s)
    pattern=r'''(?is)<a(?=\s|>)(?:[^"'>]|"[^"]*"|'[^']*')*>(.*?)</a\s*>'''
    for m in re.finditer(pattern,masked):
        full=s[m.start():m.end()];open_match=re.match(r'''(?is)<a(?=\s|>)(?:[^"'>]|"[^"]*"|'[^']*')*>''',full)
        raw=open_match[0];label=Words();label.feed(m[1]);label.close()
        if ' '.join(''.join(label.parts).split())!='472 dpi':continue
        hrefs=list(re.finditer(r'''(?is)(?<![\w:-])href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))''',raw))
        href=None;absolute=None
        if len(hrefs)==1:
            value=next(v for v in hrefs[0].groups() if v is not None);href=unescape(value);absolute=accepted(base,href)
        malformed=bool(re.search(r'(?is)<a(?=\s|>)',m[1]))
        return dict(identity_ready=identity,pointer_ready=bool(identity and absolute and not malformed),
            href=href,resolved=absolute,span=[m.start(),m.end()])
    return dict(identity_ready=identity,pointer_ready=False,href=None,resolved=None,span=None)
