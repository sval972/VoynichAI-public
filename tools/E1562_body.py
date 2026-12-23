"""One authorized original HTML capture and bounded, nonexecuted text edition."""
from datetime import datetime,timezone
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json,re,subprocess,sys,time,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[1]
URL='https://whitehatnetizen.github.io/voynich-investigation/'
REG=ROOT/'data/metadata/E1562_body_registration.json';OUT=ROOT/'results/E1562/body';RAW=ROOT/'data/raw/E1562/primary.html'


class Visible(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.skip=[];self.parts=[];self.pres=[];self.pre=None
    def handle_starttag(self,t,a):
        if t in ('script','style','noscript','svg','template'):self.skip.append(t)
        if not self.skip and t=='pre':self.pre=[]
        if not self.skip and t in ('p','div','br','li','pre','h1','h2','h3','h4','tr'):self.parts.append('\n')
    def handle_endtag(self,t):
        if self.skip:
            if t==self.skip[-1]:self.skip.pop()
            return
        if t=='pre' and self.pre is not None:self.pres.append(''.join(self.pre));self.pre=None
        if t in ('p','div','li','pre','h1','h2','h3','h4','tr'):self.parts.append('\n')
    def handle_data(self,s):
        if not self.skip:
            self.parts.append(s)
            if self.pre is not None:self.pre.append(s)


def edition(html):
    def truncate(s,n):
        matches=list(re.finditer(r'\S+',s))
        return s[:matches[n-1].end()] if n and len(matches)>n else s if n else ''
    p=Visible();p.feed(html);p.close();text=''.join(p.parts);words=text.split();sections=[('IDENTITY_CONTEXT',' '.join(words[:350]))];marks=('gen_u2','gen_lenlock','split_by_frequency','def mutate','p_copy','markov');code=[]
    for block in p.pres:
        if any(m in block.lower() for m in marks):code.append(block)
    code_text='\n\n'.join(code);sections.append(('METHOD_CODE_TEXT_ONLY',truncate(code_text,4000)));low=text.lower();anchor=low.find('unified generator u2')
    if anchor<0:anchor=low.find('def gen_u2')
    if anchor>=0:
        n=len(text[:anchor].split());a=max(0,n-1000);sections.append(('U2_METHOD_CONTEXT',' '.join(words[a:a+3000])))
    sections.append(('VERSION_ATTRIBUTION_TAIL',' '.join(words[-400:])));remaining=8000;out=[];counts={}
    for name,s in sections:
        s=truncate(s,remaining);count=len(s.split());remaining-=count;counts[name]=count;out.extend(['=== '+name+' ===',s,''])
    assert sum(counts.values())<=8000
    return '\n'.join(out),dict(assessed_word_counts=counts,total_assessed_words=sum(counts.values()),captured_visible_word_count=len(words),captured_pre_blocks=len(p.pres),selected_method_code_words_before_cap=len(code_text.split()),U2_anchor_found=anchor>=0,all_unselected_and_examples_quarantined=True)


def selfcheck():
    s='<h1>Identity</h1><script>forbidden()</script><style>secret</style><pre>def gen_u2(x):\n    return x</pre><p>unified generator U2 '+('word '*9000)+'</p>'
    out,meta=edition(s);assert 'forbidden' not in out and 'secret' not in out and 'def gen_u2(x):\n    return x' in out and meta['total_assessed_words']<=8000
    return dict(status='PASS',source_payload_reads=0,skip_active_elements=True,wordcap_including_duplicates=True,code_indentation_preserved=True,no_code_execution=True)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None


def write(name,obj):
    with (OUT/name).open('x',encoding='utf8') as f:json.dump(obj,f,indent=2);f.write('\n')


def main():
    if '--owned' in sys.argv:print(json.dumps(selfcheck()));return
    reg=json.loads(REG.read_text(encoding='utf8'));assert reg['url']==URL and all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    OUT.mkdir(parents=True,exist_ok=True);RAW.parent.mkdir(parents=True,exist_ok=True);write('intent.json',dict(utc=datetime.now(timezone.utc).isoformat(),freeze=freeze,url=URL,managed_body_opens=0,direct_GET_budget=1,registration_sha256=sha256(REG.read_bytes()).hexdigest()));start=time.monotonic();captured=False
    try:
        req=urllib.request.Request(URL,headers={'User-Agent':'VoynichAI bounded research source assessment','Accept':'text/html,application/xhtml+xml'})
        opener=urllib.request.build_opener(NoRedirect)
        try:r=opener.open(req,timeout=30)
        except urllib.error.HTTPError as e:r=e
        with r:
            status=r.status;headers=list(r.headers.items());final=r.geturl();body=r.read(4*1024**2+1)
        with RAW.open('xb') as f:f.write(body)
        captured=True;write('capture.json',dict(utc=datetime.now(timezone.utc).isoformat(),url=URL,response_url=final,status=status,headers=headers,bytes=len(body),sha256=sha256(body).hexdigest(),raw_path=str(RAW.relative_to(ROOT)).replace('\\','/'),requests_invoked=1,no_redirects_or_retries=True,not_guaranteed_live_or_uncached=True))
        assert status==200 and final==URL and len(body)<=4*1024**2,'CAPTURE_STATUS_URL_OR_SIZE'
        text=body.decode('utf8',errors='strict');out,meta=edition(text)
        with (OUT/'assessment.txt').open('x',encoding='utf8') as f:f.write(out)
        write('complete.json',dict(status='CAPTURED_FOR_RULE_ASSESSMENT',seconds=time.monotonic()-start,source_entity_sha256=sha256(body).hexdigest(),assessment_sha256=sha256(out.encode()).hexdigest(),**meta));print(json.dumps(dict(status='CAPTURED_FOR_RULE_ASSESSMENT',seconds=time.monotonic()-start,**meta)))
    except BaseException as e:write('original_failure.json',dict(error_type=type(e).__name__,error=str(e),captured_bytes_preserved=captured,seconds=time.monotonic()-start,remaining_source_actions_closed=True));raise


if __name__=='__main__':main()
