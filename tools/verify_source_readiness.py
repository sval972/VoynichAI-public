"""Verify E069 documentary provenance, never execute acquired analysis code."""
import sys,json,hashlib,tarfile
from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E069/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E069_preregistration.json')
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256']}.items():assert sha(p)==h
m=load('data/metadata/E069_source_manifest.json');assert len(m['attempts'])<=16 and m['total_bytes']==sum(r['bytes'] for r in m['attempts'])<=80000000
for r in m['attempts']:assert sha(r['path'])==r['sha256'] and (ROOT/r['path']).stat().st_size==r['bytes']<=20000000 and r['started_utc']>reg['frozen_utc']
w=load(out/'web_access.json');assert len(w['queries'])<=12 and len(w['opens'])<=12 and not w['full_timm_article_read'] and not w['zenodo_zip_downloaded']
c=load('data/raw/E069_sources/units_current_commit.json')[0];assert c['sha']=='956a7c4fc39981f4d116fa3f4edfccce6d065571'
t=load('data/raw/E069_sources/units_current_tree.json');assert not t['truncated'] and t['sha']==c['commit']['tree']['sha'];blobs={r['path']:r['sha'] for r in t['tree'] if r['type']=='blob'}
rows=load(out/'selected_sources.json');inv=load(out/'arxiv_inventory.json');assert inv['source_sha256']==sha('data/raw/E069_sources/units_v1_source.payload')
with tarfile.open(ROOT/'data/raw/E069_sources/units_v1_source.payload','r:gz') as a:
 assert len(a.getmembers())==len(inv['members'])==334
 for r in rows:
  p=PurePosixPath(r['member']);member=a.getmember(r['member']);assert member.isfile() and not p.is_absolute() and '..' not in p.parts
  b=a.extractfile(member).read();assert b==(ROOT/r['path']).read_bytes() and len(b)==r['bytes'] and sha(r['path'])==r['sha256']
  g=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert g==r['git_blob'] and blobs[str(p.relative_to('anc'))]==r['repository_blob'];assert r['repository_identical']==(g==r['repository_blob'])
assert len(rows)==7 and sum(r['repository_identical'] for r in rows)==6
b=(ROOT/'data/raw/E069_sources/units_current_LICENSE').read_bytes();assert b'MIT License' in b and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==blobs['LICENSE']
for r in load(out/'claims.json'):
 s=(ROOT/r['path']).read_text(encoding='utf-8');assert sha(r['path'])==r['sha256'] and r['anchor'] in s and s[:s.index(r['anchor'])].count('\n')+1==r['line']
for r in load(out/'numeric_evidence.json'):
 v=load(r['path']);assert sha(r['path'])==r['sha256']
 for key in r['selector']:v=v[key]
 assert v==r['value']
ex=load('data/metadata/E069_public_exposure.json');assert not ex['native_files_read'] and not ex['main_holdout_used']
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_source_readiness.py'),prior_unique_hash_checks=len(prior),archive_members=334,selected_files=len(rows),git_identical_files=6,claim_anchors=9,numeric_anchors=6,search_queries=len(w['queries']),page_opens=len(w['opens']),http_attempts=len(m['attempts']),raw_bytes=m['total_bytes'],external_code_executed=False,main_holdout_used=False));print(load(out/'validation.json'))
