"""Actual streaming/fragment adapters on a fully synthetic project tree."""
from pathlib import Path
import sys,gzip,json,hashlib,copy,unicodedata
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E844_io as io,E844_contract as p,E844_reference as q
from tools.E844_preflight import validate
from src.corpus.arabic_electronic import chunks
real=io.R;out=io.BASE+'/adapter_qualification_v2';root=io.local(out);root.mkdir();reg=io.read('data/metadata/E844_preregistration.json');book=reg['book_path'];cases=[]
for path in ['data/metadata','data/raw/E111_sources','results/E115/v1']:(root/path).mkdir(parents=True,exist_ok=True)
def write(path,value):
 with (root/path).open('x',encoding='utf8') as f:json.dump(value,f,ensure_ascii=True);f.write('\n')
write('data/metadata/E115_preregistration.json',dict(books=[dict(path=book,role='FIT')]))
texts=['أَب ب، ج د هـ','[أ] ب ج د هـ و ز','ح ط ي ك ل م ن س ع']
metas=[];ledger=[];source=b'<TEI>';views=reg['views']
for j,text in enumerate(texts):
 frag=('<p>'+text+'</p>').encode();start=len(source);source+=frag;meta=dict(path='SYNTHETIC_P'+str(j),book_path=book,source_byte_start=start,source_byte_end=len(source),source_raw_sha256=hashlib.sha256(frag).hexdigest(),view_eligibility=['INCLUSIVE'] if j==1 else ['INCLUSIVE','UNMARKED_PARAGRAPHS'],choice_excluded=False,paragraph_literal_notation=j==1,paragraph_annotation_ids=[]);metas.append(meta)
 for token in chunks(text,reg['letters'],reg['removed_marks']):ledger.append(dict(paragraph=meta['path'],book_path=book,**token))
source+=b'</TEI>';(root/'data/raw/E111_sources/canon_current.xml').write_bytes(source)
(root/'results/E115/v1/FIT_paragraphs.jsonl.gz').write_bytes(gzip.compress(b''.join(json.dumps(x,separators=(',',':')).encode()+b'\n' for x in metas),mtime=0))
# The foreign-body line is intentionally invalid UTF8/JSON after valid metadata.
foreign=b'{"paragraph":"OTHER","book_path":"OTHER","body":"\xff"}\n'
(root/'results/E115/v1/FIT_chunks.jsonl.gz').write_bytes(gzip.compress(foreign+b''.join(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()+b'\n' for x in ledger),mtime=0))
try:
 io.R=root;rr={**reg,'quota':8};a=p.actual_selection(rr);b=q.actual_selection(rr);assert a==b and all(x['N']==8 for x in a);cases.append('actual-adapters-exact-selected-records')
 assert a[0]['paragraphs'][-1]['metadata']['path']=='SYNTHETIC_P2' and a[1]['paragraphs'][-1]['metadata']['path']=='SYNTHETIC_P1';cases.append('different-fixed-view-selection')
 assert sum(len(x['chunks']) for x in a[0]['paragraphs'])==9 and sum(not z['eligible'] for x in a[0]['paragraphs'] for z in x['chunks'])==1;cases.append('exact-quota-retains-invalid-tatweel-token')
 short=p.actual_selection({**rr,'quota':100});assert all(not x['quota_met'] for x in short);cases.append('source-short-NOT_READY')
 try:p.actual_selection({**rr,'book_path':'CLOSED'})
 except AssertionError:cases.append('closed-book-before-lexical-stream')
 else:raise AssertionError('role')
finally:io.R=real
registration=dict(script='tools/register_E844_v2.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2000-01-01T00:00:00+00:00',finished_utc='2000-01-01T00:00:02+00:00');qualification=dict(script='tools/qualify_E844_v2.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2000-01-01T00:00:03+00:00',finished_utc='2000-01-01T00:00:04+00:00');dummy=dict(utc='2000-01-01T00:00:01+00:00');assert validate(dummy,registration,qualification);cases.append('prospective-guard-positive')
for key,value in [('script','OTHER'),('worker_returncode',True),('worker_returncode',1),('stop_reason','DISK'),('storage_events',[154]),('started_utc','2000-01-01T00:00:03+00:00'),('finished_utc','2000-01-01T00:00:00+00:00'),('started_utc','2000-01-01T00:00:00')]:
 bad={**registration,key:value}
 try:validate(dummy,bad,qualification)
 except (AssertionError,ValueError,TypeError):cases.append('prospective-guard-reject-'+str(len(cases)))
 else:raise AssertionError('guard')
io.write(io.BASE+'/adapter_qualification_v2.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,case_count=len(cases),actual_source_not_read=True,foreign_body_was_metadata_filtered_before_decode=True,Unicode_version=unicodedata.unidata_version));print('adapter qualification PASS '+str(len(cases)))
