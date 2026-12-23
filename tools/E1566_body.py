"""One original documentation capture; no corpus, scripts or fallback requests."""
from datetime import datetime,timezone
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json,re,subprocess,sys,time,urllib.request,urllib.error
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.E1562_body import Visible,NoRedirect
URL='https://www.voynich.nu/transcr.html'
REG=ROOT/'data/metadata/E1566_body_registration.json';OUT=ROOT/'results/E1566/body';RAW=ROOT/'data/raw/E1566/transcr.html'


class Images(HTMLParser):
    def __init__(self):super().__init__();self.items=[]
    def handle_starttag(self,tag,attrs):
        if tag=='img':self.items.append(dict(attrs))


def edition(html):
    visible=Visible();visible.feed(html);visible.close();text=''.join(visible.parts);words=list(re.finditer(r'\S+',text));segments=[(0,min(350,len(words)),'IDENTITY')]
    for pattern in ('Currier','Friedman','alphabet','EVA','Claston'):
        hits=list(re.finditer(pattern,text,re.I))[:4]
        for hit in hits:
            index=sum(w.end()<=hit.start() for w in words);segments.append((max(0,index-100),min(len(words),index+450),pattern))
    chosen=set();chunks=[];counts=[]
    for first,last,label in segments:
        ids=[i for i in range(first,last) if i not in chosen][:4000-len(chosen)]
        if ids:chunks.append('=== '+label+' ===\n'+' '.join(words[i].group() for i in ids));chosen.update(ids);counts.append(dict(label=label,first_word=ids[0],last_word=ids[-1],selected_words=len(ids)))
        if len(chosen)==4000:break
    images=Images();images.feed(html);images.close()
    return '\n\n'.join(chunks)+'\n',dict(visible_words=len(words),assessed_words=len(chosen),omitted_words=len(words)-len(chosen),sections=counts,all_native_examples_and_statistics_quarantined=True),images.items


def write(name,obj):
    with (OUT/name).open('x',encoding='utf8') as f:json.dump(obj,f,indent=2);f.write('\n')


def main():
    if '--owned' in sys.argv:
        text,meta,images=edition('<h1>Identity</h1><script>secret</script><p>Currier alphabet EVA '+('word '*5000)+'</p><img src="chart.png" alt="alphabet">');assert 'secret' not in text and meta['assessed_words']<=4000 and images==[dict(src='chart.png',alt='alphabet')];print(json.dumps(dict(status='PASS',source_payload_reads=0,visible_only=True,wordcap_and_offsets=True,metadata_only_image_inventory=True)));return
    reg=json.loads(REG.read_text(encoding='utf8'));assert reg['url']==URL and all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    OUT.mkdir(parents=True,exist_ok=False);RAW.parent.mkdir(parents=True,exist_ok=True);write('intent.json',dict(utc=datetime.now(timezone.utc).isoformat(),url=URL,freeze=freeze,requests_allowed=1,corpus_or_source_diagram_reads=0));start=time.monotonic();captured=False
    try:
        request=urllib.request.Request(URL,headers={'User-Agent':'VoynichAI bounded documentation assessment','Accept':'text/html,application/xhtml+xml'});opener=urllib.request.build_opener(NoRedirect)
        try:response=opener.open(request,timeout=30)
        except urllib.error.HTTPError as e:response=e
        with response:status=response.status;final=response.geturl();headers=list(response.headers.items());body=response.read(4*1024**2+1)
        with RAW.open('xb') as f:f.write(body)
        captured=True;write('capture.json',dict(status=status,url=URL,response_url=final,headers=headers,bytes=len(body),sha256=sha256(body).hexdigest(),original_path=RAW.relative_to(ROOT).as_posix(),requests_invoked=1,no_redirects_or_retries=True));assert status==200 and final==URL and len(body)<=4*1024**2,'CAPTURE_STATUS_URL_SIZE'
        out,meta,images=edition(body.decode('utf8',errors='strict'))
        with (OUT/'assessment.txt').open('x',encoding='utf8') as f:f.write(out)
        write('image_metadata_inventory.json',dict(images=images,assets_opened=0));write('complete.json',dict(status='CAPTURED_FOR_DOCUMENTARY_READINESS',seconds=time.monotonic()-start,source_entity_sha256=sha256(body).hexdigest(),assessment_sha256=sha256(out.encode()).hexdigest(),**meta));print(json.dumps(dict(status='CAPTURED_FOR_DOCUMENTARY_READINESS',seconds=time.monotonic()-start,**meta)))
    except BaseException as e:write('original_failure.json',dict(error_type=type(e).__name__,error=str(e),captured_bytes_preserved=captured,seconds=time.monotonic()-start,no_retry=True));raise


if __name__=='__main__':main()
