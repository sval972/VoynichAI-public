from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import gzip,json,re,hashlib,unicodedata,xml.etree.ElementTree as E,sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
OUT=Path('results/E115/v1');reg=load('data/metadata/E115_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and unicodedata.unidata_version==reg['unicode_version']
for p,h in reg['inputs'].items():assert sha(p)==h
order=sorted(reg['books'],key=lambda r:hashlib.sha256(('E115-book-role-v1|'+r['path']).encode()).hexdigest());assert [r['role'] for r in order]==['FIT','FIT','FIT','CALIBRATION','EVALUATION'];fit={r['path'] for r in order[:3]};raw=Path('data/raw/E111_sources/canon_current.xml').read_bytes();nodes=readgz('results/E112/v1/nodes.jsonl.gz');ps=[r for r in nodes if r['tag']=='p' and r['book_path'] in fit];paragraphs=readgz(OUT/'FIT_paragraphs.jsonl.gz');assert len(ps)==len(paragraphs)==1644
with gzip.open(OUT/'FIT_chunks.jsonl.gz','rt',encoding='utf-8') as f:
 stream=iter(f);pools={'INCLUSIVE':[],'UNMARKED_PARAGRAPHS':[]};counts={v:dict(paragraphs=0,surface_chunks=0,eligible_chunks=0,exclusion_reasons=Counter(),unsupported_characters=Counter(),vowel_removals=0,NFC_changed_chunks=0,uncertain_paragraphs=0) for v in pools};nchunks=0
 for p,meta in zip(ps,paragraphs):
  frag=raw[p['byte_start']:p['byte_end']];assert hashlib.sha256(frag).hexdigest()==p['raw_sha256'];el=E.fromstring(b'<w xmlns="http://www.tei-c.org/ns/1.0">'+frag+b'</w>')[0];text=''.join(el.itertext());assert text==p['inclusive_text'];ann=p['annotation_ids'];tags={x.tag.rsplit('}',1)[-1] for x in el.iter()};choice=bool(tags&{'choice','sic','corr'});flag=any(c in '<>[]' for c in text);views=[] if choice else ['INCLUSIVE'];unmarked=not flag and not ann
  if not choice and unmarked:views.append('UNMARKED_PARAGRAPHS')
  flags=dict(paragraph_literal_notation=flag,paragraph_annotation_ids=ann);assert meta==dict(path=p['id'],source_byte_start=p['byte_start'],source_byte_end=p['byte_end'],source_raw_sha256=p['raw_sha256'],book_path=p['book_path'],view_eligibility=views,choice_excluded=choice,**flags);cc=[]
  for i,m in enumerate(re.finditer(r'\S+',text)):
   surface=m.group();left=next((j for j,c in enumerate(surface) if not (unicodedata.category(c)[0]=='P' or c in '<>')),len(surface));right=len(surface)
   while right>left and (unicodedata.category(surface[right-1])[0]=='P' or surface[right-1] in '<>'):right-=1
   core=surface[left:right];nfc=unicodedata.normalize('NFC',core);removed=[dict(nfc_index=j,character=c) for j,c in enumerate(nfc) if c in reg['removed_marks']];word=''.join(c for c in nfc if c not in reg['removed_marks']);bad=sorted(set(word)-set(reg['letters']));reasons=(['empty_core'] if not word else [])+(['unsupported_codepoints'] if bad else [])
   r=dict(ordinal=i,paragraph_text_start=m.start(),paragraph_text_end=m.end(),surface=surface,prefix=surface[:left],suffix=surface[right:],raw_core=core,nfc_core=nfc,removed_vowels=removed,normalized_core=word,unsupported=bad,reasons=reasons,eligible=not reasons,literal_notation=any(c in '<>[]' for c in surface));saved=json.loads(next(stream));assert saved==dict(paragraph=p['id'],book_path=p['book_path'],**flags,**r);cc.append(r);nchunks+=1
  for v in views:
   c=counts[v];c['paragraphs']+=1;c['surface_chunks']+=len(cc);c['eligible_chunks']+=sum(r['eligible'] for r in cc);c['exclusion_reasons'].update(x for r in cc for x in r['reasons']);c['unsupported_characters'].update(x for r in cc for x in r['unsupported']);c['vowel_removals']+=sum(len(r['removed_vowels']) for r in cc);c['NFC_changed_chunks']+=sum(r['raw_core']!=r['nfc_core'] for r in cc);c['uncertain_paragraphs']+=flag or bool(ann)
  rr=[];current=[]
  for r in cc:
   if r['eligible']:current.append(r)
   else:
    if current:rr.append(current);current=[]
  if current:rr.append(current)
  for ri,run in enumerate(rr):
   for j in range(len(run)//4):
    ww=run[4*j:4*j+4];expected=dict(segment_id=p['id']+'|run:'+str(ri),group_id=p['book_path'],start=4*j,content=[r['normalized_core'] for r in ww],chunk_ordinals=[r['ordinal'] for r in ww],paragraph_id=p['id'],**flags)
    assert all(ww[k+1]['ordinal']==ww[k]['ordinal']+1 for k in range(3))
    for v in views:pools[v].append(expected)
 assert next(stream,None) is None
s=load((OUT/'summary.json').as_posix())
for v,pool in pools.items():
 assert pool==readgz(OUT/(v+'_pool.jsonl.gz'));expected={k:dict(x) if isinstance(x,Counter) else x for k,x in counts[v].items()};expected.update(windows=len(pool),groups={b:sum(r['group_id']==b for r in pool) for b in s['fit_books']});assert s['views'][v]==expected
assert set(s['fit_books'])==fit and s['calibration_evaluation_lexical_stats'] is False
assert 'Ran 14 tests' in (OUT/'tests.txt').read_text(encoding='utf-8-sig') and 'OK' in (OUT/'tests.txt').read_text(encoding='utf-8-sig')
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fit_paragraphs=len(ps),fit_chunks=nchunks,windows={v:len(p) for v,p in pools.items()},tests=14,prior_unique_hash_checks=len(prior),main_holdout_used=False,calibration_evaluation_lexical_stats=False));print(load((OUT/'validation.json').as_posix()))
