"""Frozen single-GET text capture; downloaded content is never executed."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlsplit
import json,re,subprocess,sys,time,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1562_body import NoRedirect,Visible
from tools.E1574 import write,AUTH,PROTOCOL


class Content(HTMLParser):
    def __init__(self,base):super().__init__(convert_charrefs=True);self.base=base;self.links=[];self.depth=0;self.articles=[];self.current=[]
    def handle_starttag(self,t,a):
        if t=='a':
            href=dict(a).get('href')
            if href is not None:self.links.append(dict(literal_href=href,absolute_href=urljoin(self.base,href)))
        if t=='article':
            if not self.depth:self.current=[]
            self.depth+=1
        if self.depth:self.current.append(self.get_starttag_text())
    def handle_endtag(self,t):
        if self.depth:self.current.append('</'+t+'>')
        if t=='article' and self.depth:
            self.depth-=1
            if not self.depth:self.articles.append(''.join(self.current))
    def handle_data(self,s):
        if self.depth:self.current.append(s)


def edition(raw,content_type,url,cap,focus=None):
    text=raw.decode('utf8',errors='strict');links=[]
    if 'html' in content_type.lower():
        p=Content(url);p.feed(text);p.close();visible=Visible();visible.feed('\n'.join(p.articles) if p.articles else text);visible.close();text=''.join(visible.parts);links=p.links;selection='ARTICLE_TEXT' if p.articles else 'VISIBLE_TEXT_NO_ACTIVE_CONTENT'
    else:selection='PLAIN_TEXT_OR_CODE_NO_EXECUTION'
    if focus=='U2_METHOD_CONTEXT':
        anchors=[text.lower().find(m) for m in ('def gen_u2','unified generator u2')];anchor=next((a for a in anchors if a>=0),-1)
        if anchor<0:
            m=re.search(r'\bu2\b',text,re.I);anchor=m.start() if m else -1
        if anchor>=0:
            previous=list(re.finditer(r'\S+',text[:anchor]));start=previous[max(0,len(previous)-300)].start() if previous else 0;text=text[start:];selection+='__U2_ANCHOR_MINUS_300_WORDS'
        else:text='';selection+='__NO_U2_ANCHOR'
    words=list(re.finditer(r'\S+',text));selected=text[:words[cap-1].end()] if len(words)>cap and cap>0 else text if cap else '';assert len(selected.split())<=cap
    return selected,dict(selection=selection,assessed_words=len(selected.split()),available_selected_word_count=len(words),unassessed_tail_words=max(0,len(words)-cap),all_native_examples_statistics_quarantined=True,links=links)


def owned():
    raw=b'<nav>NAVIGATION</nav><article><p>Rule</p><pre>def f():\n    return 1</pre><a href="blob/main/rules.py">code</a><script>FORBIDDEN</script></article>'
    text,r=edition(raw,'text/html','https://github.com/owner/repo',20);assert 'NAVIGATION' not in text and 'FORBIDDEN' not in text and 'def f():\n    return 1' in text and r['links'][0]['absolute_href']=='https://github.com/owner/blob/main/rules.py'
    t,r=edition(b'one\ntwo\nthree','text/plain','https://owned.invalid',2);assert t=='one\ntwo' and r['assessed_words']==2 and r['unassessed_tail_words']==1
    return dict(status='PASS',actual_source_reads=0,network_GETs=0,article_or_plaintext_wordcap=True,code_indentation_preserved=True,no_navigation_active_content_or_code_execution=True,literal_links_retained=True)


def main():
    if sys.argv[1:]==['--owned']:print(json.dumps(owned()));return
    assert len(sys.argv)==5 and sys.argv[1]=='--registration' and sys.argv[3]=='--freeze-commit';rp=sys.argv[2];freeze=sys.argv[4];reg=json.loads((ROOT/rp).read_text(encoding='utf8'));auth=json.loads((ROOT/AUTH).read_text(encoding='utf8'));assert auth['status']=='EXPLICIT_NEW_HUMAN_EXCEPTION_GRANTED';assert 1<=reg['GET_ordinal']<=3 and 0<reg['remaining_word_budget']<=6000 and reg['max_bytes']==2*1024**2 and reg['seconds']==30;u=urlsplit(reg['url']);assert u.scheme=='https' and u.hostname=='github.com' and (u.path.casefold()=='/whitehatnetizen/voynich-investigation' or u.path.casefold().startswith('/whitehatnetizen/voynich-investigation/'))
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in reg['bindings'].items());assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (rp,AUTH,PROTOCOL,'tools/E1574_capture.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==sha256((ROOT/p).read_bytes()).hexdigest()
    out=reg['output'];rawpath=reg['raw_path'];write(out+'/intent.json',dict(freeze_commit=freeze,url=reg['url'],GET_ordinal=reg['GET_ordinal'],registration_sha256=sha256((ROOT/rp).read_bytes()).hexdigest(),requests_allowed=1,no_redirects_or_retries=True));start=time.monotonic();captured=False
    try:
        request=urllib.request.Request(reg['url'],headers={'User-Agent':'VoynichAI authorised bounded method-source assessment','Accept':'text/html,text/plain'});opener=urllib.request.build_opener(NoRedirect)
        try:r=opener.open(request,timeout=30)
        except urllib.error.HTTPError as e:r=e
        with r:
            status=r.status;headers=list(r.headers.items());final=r.geturl();ctype=r.headers.get('Content-Type','');body=r.read(2*1024**2+1)
        p=ROOT/rawpath;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(body)
        captured=True;receipt=dict(url=reg['url'],response_url=final,status=status,headers=headers,bytes=len(body),sha256=sha256(body).hexdigest(),raw_path=rawpath,GETs_invoked=1,no_redirects_or_retries=True,seconds=time.monotonic()-start);write(out+'/capture.json',receipt)
        assert time.monotonic()-start<30 and status==200 and final==reg['url'] and len(body)<=2*1024**2,'CAPTURE_TIME_STATUS_URL_OR_SIZE';assert any(x in ctype.lower() for x in ('text/','json')),'NOT_PERMITTED_TEXT'
        text,meta=edition(body,ctype,reg['url'],reg['remaining_word_budget'],reg.get('focus'));p=ROOT/out/'assessment.txt'
        with p.open('x',encoding='utf8',newline='\n') as f:f.write(text)
        write(out+'/link_inventory.json',dict(url=reg['url'],source_sha256=receipt['sha256'],links=meta.pop('links')));write(out+'/complete.json',dict(status='CAPTURED_FOR_METHOD_ASSESSMENT',source_sha256=receipt['sha256'],assessment_sha256=sha256(p.read_bytes()).hexdigest(),**meta));print(json.dumps(dict(status='CAPTURED_FOR_METHOD_ASSESSMENT',bytes=len(body),**meta)))
    except BaseException as e:write(out+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),captured_bytes_preserved=captured,seconds=time.monotonic()-start,no_retry=True,remaining_actions_require_retirement=True));raise


if __name__=='__main__':main()
