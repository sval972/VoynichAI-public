"""E087 freeze structural usage before any fitting-only feature extraction."""
import sys,time,bisect,hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.corpus.source_control_views import VIEWS,ALPHABETS,assign_groups,spans
OUT=ROOT/'results/E087/v1'
CODE=['tools/run_source_views.py','src/corpus/source_control_views.py','tests/test_source_control_views.py']
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E087_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);groups=[];paragraphs=[]
 la=readgz('results/E086/v1/LA/nodes.jsonl.gz');books=[r['attrs']['n'] for r in la if r['tag']=='div' and r['attrs'].get('subtype')=='book'];assert books==[str(i) for i in range(1,38)];roles=assign_groups('LA',books[1:]);roles['1']='documentary'
 for book in books:groups.append(dict(language='LA',group=book,usage=roles[book]))
 for r in la:
  if r['tag']=='p':paragraphs.append(dict(language='LA',id=r['id'],group=r['book'],usage=roles[r['book']],byte_start=r['byte_start'],byte_end=r['byte_end'],annotation_ids=r['annotation_ids']))
 heads=load('results/E085/v1/culpeper_structure.json')['headings'];raw=(ROOT/'data/raw/E085_sources/culpeper.html').read_bytes().decode();bounds=[len(raw[:h['char_start']].encode()) for h in heads[6:333]];ids=['entry:'+str(i).zfill(3) for i in range(6,332)];roles=assign_groups('EN',ids,ids[:2]);en=readgz('results/E086/v1/EN/nodes.jsonl.gz')
 for i,g in enumerate(ids):groups.append(dict(language='EN',group=g,usage=roles[g],byte_start=bounds[i],byte_end=bounds[i+1],documentary_sample_exposed=i<2))
 for r in en:
  if r['tag']!='p':continue
  j=bisect.bisect_right(bounds,r['byte_start'])-1;g=ids[j] if 0<=j<len(ids) else None;usage=roles[g] if g and r['role']=='herbal' else 'documentary'
  if usage!='documentary':assert r['byte_end']<=bounds[j+1]
  paragraphs.append(dict(language='EN',id=r['id'],group=g,usage=usage,byte_start=r['byte_start'],byte_end=r['byte_end'],source_role=r['role']))
 for r in readgz('results/E086/v1/HE/paragraphs.jsonl.gz'):paragraphs.append(dict(language='HE',id=r['id'],group='introduction',usage='descriptive',json_pointer=r['json_pointer']))
 groups.append(dict(language='HE',group='introduction',usage='descriptive'));dump(OUT/'groups.json',groups);savegz(OUT/'paragraph_usage.jsonl.gz',paragraphs)
 dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E087_preregistration.json'),hashes={p:sha(p) for p in CODE+['results/E087/v1/groups.json','results/E087/v1/paragraph_usage.jsonl.gz']},views=VIEWS,alphabets=ALPHABETS,main_holdout_used=False,exposure='Full structural parsing E085/E086; source sample exposure retained; reserved groups not tokenized in E087.'))
 print('Groups frozen',dict(Counter((r['language'],r['usage']) for r in groups)),flush=True)
def tokenize(lang):
 frozen=load(OUT/'frozen.json')
 for p,h in frozen['hashes'].items():assert sha(p)==h
 out=OUT/lang;assert not out.exists();out.mkdir();t=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')))
 usage={r['id']:r for r in readgz(OUT/'paragraph_usage.jsonl.gz') if r['language']==lang and r['usage'] in {'fit','descriptive'}}
 source=readgz('results/E086/v1/'+lang+('/paragraphs.jsonl.gz' if lang=='HE' else '/nodes.jsonl.gz'));rows=[];counts=Counter();chars=Counter();groups=Counter()
 for p in source:
  if p['id'] not in usage:continue
  u=usage[p['id']];ss=spans(p['text'],lang);row=dict(language=lang,view=VIEWS[lang],paragraph_id=p['id'],group=u['group'],usage=u['usage'],paragraph_text_sha256=hashlib.sha256(p['text'].encode()).hexdigest(),annotation_ids=u.get('annotation_ids',[]),spans=ss)
  for s in ss:
   if s['kind']!='word':continue
   s['token_id']=lang+'|'+p['id']+'|'+str(s['span_index']);counts['word_spans']+=1;counts['eligible' if s['eligible'] else s['reason']]+=1;counts['hyphen_adjacent']+=int(s['hyphen_adjacent'])
   if s['eligible']:chars.update(s['target']);groups[u['group']]+=1
  rows.append(row)
 assert set(usage)=={r['paragraph_id'] for r in rows};savegz(out/'paragraph_spans.jsonl.gz',rows);dump(out/'summary.json',dict(language=lang,view=VIEWS[lang],paragraphs=len(rows),counts=dict(counts),eligible_characters=dict(sorted(chars.items())),eligible_words_by_group=dict(groups),fit_budget_20000_ready=lang!='HE' and counts['eligible']>=20000,seconds=time.perf_counter()-t,reserved_text_tokenized=False));print(lang,load(out/'summary.json'),flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else tokenize(sys.argv[1])
