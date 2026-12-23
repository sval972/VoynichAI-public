import sys,time,traceback
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.multiplicity import partition,collision_pairs,stratum,aggregate

def main():
 reg=load('data/metadata/E051_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 prior=prior_checks();out=ROOT/'results/E051/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=list(reg['input_hashes'])+['src/statistics/multiplicity.py','tests/test_multiplicity.py','tools/run_multiplicity.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=reg['sha256'],hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),main_holdout_used=False))
 try:
  rows=readgz('results/E049/v1/occurrences.jsonl.gz');split=load('data/metadata/folio_split.json');assert all(split[r['folio_group']]['split']=='train' for r in rows);occ=[];strata=[];folios=[];lengths=[];configs={}
  for key in load('results/E049/v1/results.json')['configurations']:
   source,panel=key.split('|');rr=[r for r in rows if (r['source'],r['panel'])==(source,panel)];groups=defaultdict(list)
   for r in rr:
    words=r['units'];part=partition(words);occ.append(dict(id=r['id'],source=source,panel=panel,folio_group=r['folio_group'],locus_id=r['locus_id'],token_index=r['token_index'],token=r['token'],units=words,partition=part,collision_pairs=collision_pairs(words),repeated=len(part)<len(words)));groups[r['folio_group'],len(words)].append(r)
   ss=[]
   for (f,length),members in sorted(groups.items()):ss.append(dict(source=source,panel=panel,folio_group=f,ids=[r['id'] for r in members],**stratum([r['units'] for r in members])))
   summary,ff=aggregate(ss);configs[key]=summary;strata+=ss;folios += [dict(source=source,panel=panel,**f) for f in ff]
   for length in sorted({len(r['units']) for r in rr}):
    members=[r for r in rr if len(r['units'])==length];parts=Counter(','.join(map(str,partition(r['units']))) for r in members);lengths.append(dict(source=source,panel=panel,length=length,tokens=len(members),partition_counts=dict(sorted(parts.items())),repeated_tokens=sum(len(set(r['units']))<length for r in members),collision_pairs=sum(collision_pairs(r['units']) for r in members)))
  savegz(out/'occurrences.jsonl.gz',occ);savegz(out/'strata.jsonl.gz',strata);dump(out/'folios.json',folios);dump(out/'lengths.json',lengths);result=dict(status='complete',created_utc=datetime.now(timezone.utc).isoformat(),configurations=configs,occurrence_rows=len(occ),stratum_rows=len(strata),length_rows=len(lengths),elapsed_seconds=time.perf_counter()-start);dump(out/'results.json',result);print('Complete',result['elapsed_seconds'],'seconds')
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
