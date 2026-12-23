"""Execute E030 once into a fresh directory; all interpretation is training-only."""
import argparse,gzip,hashlib,json,platform,sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.corpus.atomic_units import UnitMap
from src.corpus.ivtff import folio_group
from src.statistics.spacing import apply_policy,POLICIES
from src.statistics.positional_inventory import inventory,occurrences,EVA_INVENTORY
RULES={'ZL':'STA-Eva_def.bit','IT':'STA-EvaT_def.bit'}
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with (ROOT/p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def savegz(p,rows):p.write_bytes(gzip.compress((''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows)).encode('utf-8'),mtime=0))
def readgz(p):
 with gzip.open(ROOT/p,'rt',encoding='utf-8') as f:return [json.loads(s) for s in f]
def prior_checks():
 checked={}
 for p in sorted((ROOT/'results').glob('E*/report_artifact_manifest.json'))+[ROOT/'results/LR001/report_artifact_manifest.json']:
  for f,h in load(p)['hashes'].items():
   if f in checked:assert checked[f]==h,f
   else:assert sha(f)==h,f
   checked[f]=h
 for f,h in load('results/E008/v1/results.json')['artifacts'].items():
  p='results/E008/v1/'+f;assert sha(p)==h,p;checked[p]=h
 for f,h in load('results/LR001/report_artifact_manifest.json')['local_cache_hashes'].items():assert sha(f)==h,f
 return checked

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E030/v1');args=ap.parse_args()
 out=(ROOT/args.output).resolve()
 assert out.is_relative_to(ROOT)
 if out.exists():raise FileExistsError('Preserve existing/partial run: '+str(out))
 prereg=load('data/metadata/E030_preregistration.json');assert sha(prereg['protocol'])==prereg['sha256']
 priors=prior_checks();start=time.perf_counter();out.mkdir(parents=True)
 paths=['experiments/E030_positional_protocol_v1.md','data/metadata/E030_preregistration.json','data/processed/loci.jsonl','data/metadata/folio_split.json','results/E008/v1/converted_loci.jsonl.gz','results/E008/v1/mapping_inventory.json','results/LR001/report_artifact_manifest.json','src/corpus/ivtff.py','src/corpus/atomic_units.py','src/statistics/spacing.py','src/statistics/positional_inventory.py','tests/test_positional_inventory.py','tests/test_atomic_units.py','tools/run_positional_inventory.py']+[f'data/raw/E008_sources/{v}' for v in RULES.values()]
 provenance=dict(created_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),command='python tools/run_positional_inventory.py --output '+args.output,hashes={p:sha(p) for p in paths},prior_checks=len(priors),main_holdout_used=False)
 dump(out/'started.json',provenance)
 try:
  split=load('data/metadata/folio_split.json');raw={}
  with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
   for line in f:
    r=json.loads(line)
    if r['split']!='train' or r['source_id'] not in RULES:continue
    assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
    assert folio_group(r['page'])==r['folio_group']
    key=(r['source_id'],r['locus_id']);assert key not in raw;raw[key]=r
  maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/f) for s,f in RULES.items()}
  sealed={(r['view'],r['locus_id']):r for r in readgz('results/E008/v1/converted_loci.jsonl.gz')}
  views={s+'|'+p:{} for s in RULES for p in POLICIES};eligibility=[];records=[]
  for (source,locus),r in sorted(raw.items()):
   for policy in POLICIES:
    view=source+'|'+policy;p=apply_policy(r,policy)
    eligibility.append(dict(view=view,locus_id=locus,folio_group=r['folio_group'],eligible=p['policy_eligible'],reasons=p['policy_exclusions'],uncertain_boundaries=p['uncertain_boundaries']))
    if not p['policy_eligible']:continue
    old=sealed[view,locus];assert old['split']=='train' and old['folio_group']==r['folio_group']
    assert old['tokens']==p['policy_tokens'] and r['alphabet']==maps[source].alphabet
    assert len(old['tokens'])==len(old['units'])==len(old['spans'])
    for word,units,spans in zip(old['tokens'],old['units'],old['spans']):
     assert maps[source].decode(units)==word
     assert maps[source].encode(word)==(units,spans)
    rr=dict(view=view,locus_id=locus,page=r['page'],folio_group=r['folio_group'],split='train',tokens=old['tokens'],units=old['units'],spans=old['spans'],paragraph_end=r['paragraph_end'],paragraph_start=r['paragraph_start'],locus_type=r['locus_type'],locator=r['locator'],source_line_start=r['source_line_start'],source_line_end=r['source_line_end'],source_sha256=r['source_sha256'])
    views[view][locus]=rr;records.append(rr)
  assert set(sealed)=={(v,l) for v,rows in views.items() for l in rows}
  savegz(out/'records.jsonl.gz',records);savegz(out/'eligibility.jsonl.gz',eligibility)
  members={}
  for v,rs in views.items():members[v+'|native']=sorted(rs)
  for p in POLICIES:
   common=sorted(set(views['ZL|'+p])&set(views['IT|'+p]))
   for l in common:assert views['ZL|'+p][l]['folio_group']==views['IT|'+p][l]['folio_group']
   for s in RULES:members[s+'|'+p+'|witness_matched']=common
  for s in RULES:
   common=sorted(set(views[s+'|uncertain-split-v1'])&set(views[s+'|uncertain-join-v1']))
   for p in ('uncertain-split-v1','uncertain-join-v1'):members[s+'|'+p+'|spacing_matched']=common
  assert len(members)==16;dump(out/'memberships.json',members)
  configs={};cells=[];folios=[]
  for name,loci in sorted(members.items()):
   source,policy,cohort=name.split('|');view=source+'|'+policy;selected=[views[view][l] for l in loci]
   for rep in ('EVA','STA'):
    key=name+'|'+rep
    stats,cc,ff=inventory(selected,rep,EVA_INVENTORY if rep=='EVA' else maps[source].inverse)
    configs[key]=stats
    cells.extend(dict(configuration=key,**r) for r in cc);folios.extend(dict(configuration=key,**r) for r in ff)
  savegz(out/'cells.jsonl.gz',cells);savegz(out/'folio_counts.jsonl.gz',folios)
  rms=[]
  for v,rs in views.items():
   for u,wr,lr,pr,word,g,l,ti,ui in occurrences(list(rs.values()),'EVA'):
    if u in ('r','m'):rms.append(dict(view=v,unit=u,word_role=wr,line_role=lr,paragraph_role=pr,token=word,folio_group=g,locus_id=l,token_index=ti,unit_index=ui))
  savegz(out/'rm_occurrences.jsonl.gz',rms)
  coverage={v:dict(training_loci=sum(e['view']==v for e in eligibility),eligible_loci=len(rs),exclusion_reasons=dict(Counter(reason for e in eligibility if e['view']==v for reason in e['reasons'])),eligible_uncertain_loci=sum(e['view']==v and e['eligible'] and e['uncertain_boundaries']>0 for e in eligibility)) for v,rs in views.items()}
  result=dict(status='complete',provenance=provenance,configuration_count=len(configs),configurations=configs,coverage=coverage,elapsed_seconds=time.perf_counter()-start,artifacts={p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file()})
  dump(out/'results.json',result)
  print(json.dumps({'status':'complete','seconds':result['elapsed_seconds'],'configurations':len(configs),'cell_rows':len(cells),'bytes':sum(p.stat().st_size for p in out.iterdir())}))
 except Exception:
  dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
