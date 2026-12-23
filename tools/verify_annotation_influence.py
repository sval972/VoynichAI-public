"""Independently parse E035 comments and reduce saved scores; no analysis-module import."""
import sys,json,re,math,time
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
K=('M2P','GLOBAL','BASE','LINE','MARKER');start=time.perf_counter();prior=prior_checks();d=load('results/E035/v1/results.json');reg=load('data/metadata/E035_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert reg['frozen_utc']<d['provenance']['created_utc']
for p,h in d['provenance']['hashes'].items():assert sha(p)==h,p
for p,h in d['artifacts'].items():assert sha('results/E035/v1/'+p)==h,p
inventory=[]
with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
 for line in f:
  r=json.loads(line)
  if r['split']!='train' or r['source_id'] not in ('ZL','IT'):continue
  text=r['raw_text'];pos=0;cc=[]
  while True:
   a=text.find('<!',pos)
   if a<0:break
   b=text.find('>',a+2)
   if b<0:break
   body=text[a+2:b];flag=any(re.fullmatch('raised',w,re.I) for w in re.findall(r'\w+',body));cc.append(dict(start=a,end=b+1,text=body,raised_mention=flag));pos=b+1
  inventory.append(dict(source=r['source_id'],locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],comments=cc,raised_mention=any(c['raised_mention'] for c in cc)))
assert inventory==readgz('results/E035/v1/comments.jsonl.gz')
flags={s:{r['locus_id'] for r in inventory if r['source']==s and r['raised_mention']} for s in ('ZL','IT')};coverage={}
for s in flags:
 rr=[r for r in inventory if r['source']==s];coverage[s]=dict(training_loci=len(rr),with_any_inline_comment=sum(bool(r['comments']) for r in rr),raised_mention_loci=len(flags[s]),matching_comments=[dict(locus_id=r['locus_id'],page=r['page'],comment=c) for r in rr for c in r['comments'] if c['raised_mention']])
assert coverage==d['coverage']
checks=0

def eq(x,y):
 global checks
 if isinstance(x,float) or isinstance(y,float):assert math.isclose(x,y,rel_tol=1e-11,abs_tol=1e-11),(x,y);checks+=1
 elif isinstance(x,dict):
  assert set(x)==set(y)
  for k in x:eq(x[k],y[k])
 elif isinstance(x,list):
  assert len(x)==len(y)
  for a,b in zip(x,y):eq(a,b)
 else:assert x==y,(x,y)

def summary(rows):
 grouped=defaultdict(list)
 for row in rows:grouped[row['folio_group']].append(row)
 folios=[]
 for group,rr in sorted(grouped.items()):
  n=sum(len(r['token']) for r in rr);bits={k:math.fsum(r['losses'][k] for r in rr) for k in K}
  folios.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=len(rr),characters=n,bits=bits,bpc={k:bits[k]/n for k in K}))
 n=sum(f['characters'] for f in folios);folds={}
 for f in range(5):
  subset=[g for g in folios if g['fold']==f];folds[str(f)]=dict(folios=len(subset),mean_bpc={k:math.fsum(g['bpc'][k] for g in subset)/len(subset) if subset else None for k in K})
 return dict(tokens=len(rows),characters=n,loci=len(set(r['locus_id'] for r in rows)),folios=folios,folds=folds,mean_folio_bpc={k:math.fsum(f['bpc'][k] for f in folios)/len(folios) if folios else None for k in K},weighted_bpc={k:math.fsum(f['bits'][k] for f in folios)/n if n else None for k in K})
cohorts=['ZL|strict-v1|witness_matched','IT|strict-v1|witness_matched','ZL|uncertain-split-v1|spacing_matched','ZL|uncertain-join-v1|spacing_matched'];baseline=load('results/E032/v1/results.json')['configurations'];rows_count=0;configs=0
for i,cohort in enumerate(cohorts):
 scores=[]
 for fold in range(5):scores.extend(readgz(f'results/E032/v1/scores_{i}_{fold}.jsonl.gz'))
 for panel in ['ALL_EVA','STA_STANDALONE']:
  rows=[r for r in scores if r['panel']==panel];rows_count+=len(rows);full=summary(rows);eq(full['mean_folio_bpc'],baseline[cohort+'|'+panel]['mean_folio_bpc']);assert full['tokens']==baseline[cohort+'|'+panel]['tokens']
  for mode in ['SOURCE','WITNESS_UNION']:
   fl=flags[cohort.split('|')[0]] if mode=='SOURCE' else flags['ZL']|flags['IT'];marked=[r for r in rows if r['locus_id'] in fl];kept=[r for r in rows if r['locus_id'] not in fl]
   parts={name:{k:math.fsum(r['losses'][k]-r['losses']['LINE'] for r in rr) for k in ['BASE','M2P']} for name,rr in [('all',rows),('marked',marked),('unmarked',kept)]}
   for k in ['BASE','M2P']:eq(parts['all'][k],parts['marked'][k]+parts['unmarked'][k])
   parts['marked_fraction']={k:parts['marked'][k]/parts['all'][k] if parts['all'][k] else None for k in ['BASE','M2P']}
   expected=dict(marked_loci=sorted(set(r['locus_id'] for r in marked)),marked_tokens=len(marked),marked_characters=sum(len(r['token']) for r in marked),marked_affected_events=sum(r['affected'] for r in marked),saved_bits=parts,original=full,omitting_marked=summary(kept),lost_folios=sorted(set(r['folio_group'] for r in rows)-set(r['folio_group'] for r in kept)))
   key=cohort+'|'+panel+'|'+mode;eq(expected,d['configurations'][key]);configs+=1
for source in ['ZL','IT']:
 z=d['configurations'][source+'|strict-v1|witness_matched|ALL_EVA|WITNESS_UNION']['omitting_marked']['mean_folio_bpc'];eq(z['BASE']-z['LINE'],d['primary_union_omission_gain'][source])
result=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),training_source_loci=len(inventory),score_rows=rows_count,configurations=configs,numeric_checks=checks,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start,verifier_sha256=sha('tools/verify_annotation_influence.py'))
p=ROOT/'results/E035/v1/validation.json'
if not p.exists():dump(p,result)
print(result)
