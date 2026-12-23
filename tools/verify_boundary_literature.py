from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib,tarfile
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=ROOT/'results/E109/v1';reg=load('data/metadata/E109_preregistration.json')
assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
sources=load(OUT/'sources.json');assert len({s['id'] for s in sources})==len(sources)==6
counts={};pages_checked=0
for s in sources:
 assert sha(s['path'])==s['sha256']
 if 'text' not in s:
  assert s['id']=='TIMM' and '403' in s['status'];continue
 assert Path(s['path']).read_bytes().startswith(b'%PDF')
 pp=PdfReader(s['path']).pages;rr=load(s['text']);assert len(pp)==len(rr)
 for i,(p,r) in enumerate(zip(pp,rr),1):
  assert r['pdf_page']==i and r['text']==(p.extract_text() or '');pages_checked+=1
 assert set(s['visual_pages'])<=set(s['read_pages'])<=set(range(1,len(pp)+1));counts[s['id']]=len(pp)
assert counts==dict(CURRIER=20,REDDY=9,SMITH=19,BOWERN=27,UNITS=33)
ex=load(OUT/'local_extractions.json');assert sha(ex['archive'])==ex['archive_sha256'] and len(ex['selected'])==1
with tarfile.open(ex['archive']) as tar:
 for r in ex['selected']:
  m=tar.getmember(r['member']);assert m.isfile() and not m.issym() and not m.islnk() and m.name=='PAPER1_boundaries_publication.tex'
  p=Path(r['target']).resolve();assert p.is_relative_to(ROOT)
  data=tar.extractfile(m).read();assert len(data)==r['size'] and data==p.read_bytes() and sha(p)==r['sha256']
aa=load(OUT/'anchors.json');ids={a['id'] for a in aa};assert len(ids)==len(aa)==20
for a in aa:
 if 'pdf_page' in a:
  t=load(a['path'])[a['pdf_page']-1]['text'];assert len(t)==a['characters']
 else:t=''.join(Path(a['path']).read_bytes().decode('utf-8').splitlines(keepends=True)[a['line_start']-1:a['line_end']])
 assert hashlib.sha256(t.encode('utf-8')).hexdigest()==a['text_sha256']
cc=load(OUT/'claims.json');assert [c['id'] for c in cc]==['C'+str(i) for i in range(1,9)]
for c in cc:
 assert set(c['anchors'])<=ids
 for p in c.get('local_evidence',[]):assert load(p)['status']=='pass'
acc=load(OUT/'access_summary.json');dd=sum([load(p) for p in sorted(OUT.glob('downloads_*.json'))],[])
assert acc['downloads']==dd and len({d['path'] for d in dd})==6
for d in dd:
 b=Path(d['path']).read_bytes();assert len(b)==d['bytes'] and sha(d['path'])==d['sha256']
 assert b.startswith(b'%PDF')==d['pdf_magic'] and len(b)<=reg['limits']['per_file_bytes']
 if d['status']!=200:assert not d['pdf_magic']
ww=[load(p) for p in sorted(OUT.glob('web_*.json'))];ac=dict(search_queries=sum(len(w.get('queries',[])) for w in ww),page_opens=sum(len(w.get('urls',[])) for w in ww),http_attempts=len(dd))
assert ac==dict(search_queries=7,page_opens=5,http_attempts=6)
for k,v in ac.items():assert acc[k]==v<=reg['limits'][k]
assert acc['downloaded_bytes']==sum(d['bytes'] for d in dd)==2045102 and acc['downloaded_bytes']<=reg['limits']['total_bytes'] and acc['closed']
rr=load(OUT/'render_manifest.json');vv=load(OUT/'visual_review.json');assert len(rr)==len(vv)==12
assert {(r['source'],r['pdf_page']) for r in rr}=={(s['path'],n) for s in sources for n in s.get('visual_pages',[])}
for r,v in zip(rr,vv):assert sha(r['png'])==r['png_sha256'] and v['inspected'] and all(v[k]==x for k,x in r.items())
e=load('data/metadata/E109_public_exposure.json')
for k in ['main_holdout_computation','external_corpus_files_extracted','external_code_executed']:assert e[k] is False
assert set(e['page_anchors'])==ids
assert '## Plain-language explanation' in Path('reports/E109_BOUNDARY_LITERATURE_REPORT.md').read_text(encoding='utf-8')
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),source_records=6,pdf_pages_reextracted=pages_checked,anchors=20,claims=8,visual_pages=12,access_counts=ac,downloaded_bytes=2045102,prior_unique_hash_checks=len(prior),main_holdout_used=False,limitations='Same-engine extraction replay. Visual and substantive interpretations are recorded judgments, not machine-verified truth.'));print(load(OUT/'validation.json'))
