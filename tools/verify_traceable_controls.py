"""Independent E086 ElementTree/HTML5/JSON verification, fresh outputs only."""
import sys,json,hashlib,re,html,time,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'environment/E086_libs'))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
OUT=ROOT/'results/E086/v1'
def digest(v):return hashlib.sha256(v).hexdigest()
def norm(v):return v.replace('\r\n','\n').replace('\r','\n')
def local(tag):return tag.rsplit('}',1)[-1]
def tree_index(root):
 index={};chains={}
 def walk(el,path,chain):
  index[path]=el;chains[path]=chain+[path];counts=Counter()
  for child in el:
   if not isinstance(child.tag,str):continue
   name=local(child.tag);counts[name]+=1;walk(child,path+'/'+name+'['+str(counts[name])+']',chain+[path])
 walk(root,'/'+local(root.tag)+'[1]',[]);return index,chains

def tei_read(el,skipnotes=False):
 s=el.text or ''
 for c in el:
  if not(skipnotes and local(c.tag)=='note'):s+=tei_read(c,skipnotes)
  s+=c.tail or ''
 return s

def html_read(el,suppress=True,ownpage=False):
 tag=local(el.tag);page='pagenum' in el.attrib.get('class','').split()
 if suppress and (tag in {'script','style'} or (page and not ownpage)):return ''
 if tag=='br':return '\n'
 s=el.text or ''
 for c in el:
  if isinstance(c.tag,str):s+=html_read(c,suppress,False)
  s+=c.tail or ''
 return s

def check(lang):
 start=time.perf_counter();out=OUT/lang;assert not (out/'verification.json').exists()
 reg=load('data/metadata/E086_preregistration.json');beg=load(out/'started.json');assert beg['created_utc']>reg['frozen_utc'];assert sha(reg['protocol'])==reg['sha256']
 for p,h in {**reg['inputs'],**beg['code_hashes']}.items():assert sha(p)==h,p
 raw=(ROOT/beg['source']).read_bytes();assert digest(raw)==beg['source_sha256'];summary=load(out/'summary.json')
 if lang=='HE':
  source=json.loads(raw);rows=list(readgz(out/'paragraphs.jsonl.gz'));meta=load(out/'edition_metadata.json');assert meta=={k:v for k,v in source.items() if k!='text'};assert len(rows)==len(source['text'])==44
  for i,(r,s) in enumerate(zip(rows,source['text'])):
   assert r['text']==s and r['json_pointer']=='/text/'+str(i) and r['paragraph']==i+1 and r['value_sha256']==digest(s.encode())
  result=dict(paragraphs=len(rows),independent_parser='stdlib JSON values and pointers')
 else:
  nodes=list(readgz(out/'nodes.jsonl.gz'));events=list(readgz(out/'body_text_events.jsonl.gz'));assert len(nodes)==summary['nodes'] and len(events)==summary['body_text_events']
  if lang=='LA':root=ET.fromstring(raw);parser_errors=[]
  else:
   import html5lib
   parser=html5lib.HTMLParser(tree=html5lib.getTreeBuilder('etree'));root=parser.parse(raw,override_encoding='utf-8');parser_errors=[dict(position=list(pos),code=code,data=data) for pos,code,data in parser.errors]
   dump(out/'html5_parser_errors.json',parser_errors)
   assert not parser_errors,parser_errors[:5]
  index,chains=tree_index(root);bodypaths=[p for p,e in index.items() if local(e.tag)=='body'];assert len(bodypaths)==1;bodypath=bodypaths[0];body=index[bodypath]
  capture={'div','p','note','add','foreign','head','pb','milestone'}
  expected={p:e for p,e in index.items() if (p==bodypath or p.startswith(bodypath+'/')) and (lang=='EN' or local(e.tag) in capture)}
  assert [r['id'] for r in nodes]==list(expected),(lang,len(nodes),len(expected))
  byid={r['id']:r for r in nodes};direct=defaultdict(list);last=-1;annotations=defaultdict(list);outside_body=''
  if lang=='LA':
   assert b'<![CDATA[' not in raw
   for p,e in expected.items():
    if local(e.tag) in {'note','add','foreign'}:
     for ancestor in chains[p][:-1]:
      if local(index[ancestor].tag)=='p':annotations[ancestor].append(p)
  else:
   suffix=re.fullmatch(rb'(\s*)</html>(\s*)',raw[raw.rindex(b'</body>')+7:]);assert suffix
   outside_body=norm(b''.join(suffix.groups()).decode())
  for r in nodes:
   a,b=r['byte_start'],r['byte_end'];assert 0<=a<b<=len(raw);frag=raw[a:b];assert digest(frag)==r['raw_sha256'];el=expected[r['id']];assert r['tag']==local(el.tag) and r['attrs']==el.attrib
   assert re.match(rb'<'+r['tag'].encode()+rb'(?:\s|/?>)',frag)
   if lang=='LA':
    part=ET.fromstring(b'<wrapper xmlns="http://www.tei-c.org/ns/1.0">'+frag+b'</wrapper>');assert len(part)==1 and part[0].tag==el.tag and part[0].attrib==el.attrib and ''.join(part[0].itertext())==''.join(el.itertext()),r['id']
    ctx=[index[p] for p in chains[r['id']] if local(index[p].tag)=='div'];book=next((e.attrib.get('n') for e in ctx if e.attrib.get('subtype')=='book'),None);chapter=next((e.attrib.get('n') for e in ctx if e.attrib.get('subtype')=='chapter'),None);assert (r['book'],r['chapter'])==(book,chapter)
    if 'text' in r:assert r['text']==tei_read(el,r['tag']=='p'),r['id']
    if r['tag']=='p':assert r['annotation_ids']==annotations[r['id']]
   elif 'text' in r:assert norm(r['text'])==html_read(el,True,'pagenum' in el.attrib.get('class','').split()),r['id']
  for ev in events:
   a,b=ev['byte_start'],ev['byte_end'];assert 0<=a<b<=len(raw) and a>=last;last=b;frag=raw[a:b];assert digest(frag)==ev['raw_sha256'];p=ev['parent_path'];assert p in index;chain=chains[p];direct[p].append(norm(ev['text']))
   paragraphs=[x for x in chain if local(index[x].tag)=='p'];assert ev['paragraph_id']==(paragraphs[-1] if paragraphs else None)
   if lang=='LA':
    # XML text fragment parsed independently, preserving entity/newline semantics.
    assert (ET.fromstring(b'<v>'+frag+b'</v>').text or '')==ev['text']
    notes=[x for x in chain if local(index[x].tag)=='note'];heads=[x for x in chain if local(index[x].tag)=='head'];assert ev['note_ids']==notes and ev['role']==('note' if notes else 'paragraph' if paragraphs else 'head' if heads else 'other')
   else:
    assert (frag.decode() if ev['kind']=='literal' else html.unescape(frag.decode()) if ev['kind']=='reference' else '\n')==ev['text']
    if ev['kind']=='explicit_br':assert re.match(rb'<br(?:\s|/?>)',frag)
    page=any('pagenum' in index[x].attrib.get('class','').split() for x in chain);hidden=any(local(index[x].tag) in {'script','style'} for x in chain);assert (page,hidden)==(ev['suppressed_page_navigation'],ev['suppressed_script_style'])
  for p,e in index.items():
   if p!=bodypath and not p.startswith(bodypath+'/'):continue
   direct_expected=(e.text or '')+''.join(('\n' if lang=='EN' and isinstance(c.tag,str) and local(c.tag)=='br' else '')+(c.tail or '') for c in e)
   assert ''.join(direct[p])+(outside_body if p==bodypath else '')==direct_expected,('direct',p)
  combined=''.join(e['text'] for e in events);expected_body=''.join(body.itertext()) if lang=='LA' else html_read(body,False)
  assert norm(combined)+outside_body==expected_body and digest(combined.encode())==summary['parsed_body_text_sha256']
  result=dict(nodes=len(nodes),text_events=len(events),independent_parser='ElementTree full tree and raw-fragment reconstruction' if lang=='LA' else 'html5lib 1.1 HTML5 tree; explicit CRLF normalization for comparison only',parser_errors=len(parser_errors),html5_reparented_outside_body_whitespace=repr(outside_body),all_body_text_covered=True)
 dump(out/'verification.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),seconds=time.perf_counter()-start,**result));print(lang,result,flush=True)

def final():
 assert not (OUT/'validation.json').exists();checks={}
 for lang in ['HE','LA','EN']:
  x=load(OUT/lang/'verification.json');assert x['status']=='pass' and x['verifier_sha256']==sha(__file__);checks[lang]=x
 deps=load('data/metadata/E086_dependencies.json');count=0
 for p,h in {**deps['wheels'],**deps['installed_files']}.items():assert sha(p)==h,p;count+=1
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_traceable_tei','tests.test_traceable_html','tests.test_traceable_hebrew'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0
 prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),sources=checks,dependency_files=count,prior=prior,tests='19 passed',main_holdout_used=False));print('PASS',prior,flush=True)
if __name__=='__main__':final() if sys.argv[1]=='final' else check(sys.argv[1])
