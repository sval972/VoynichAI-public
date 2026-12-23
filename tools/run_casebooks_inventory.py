"""E019 fixed-sample source readiness; no extracted reading or prediction."""
import gzip,json,sys,time,traceback
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_provenance_audit import check_priors as older
from tools.run_development_models import load,sha,dump
from src.corpus.casebooks_inventory import inventory

def check_priors():
 older();b=R/'results/E018/v1';r=load(b/'results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(b/p)==h,p
 for p,h in load('results/E018/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def aggregate(records):
 ok=[r for r in records if r['status']=='parsed'];groups=Counter(r['inventory']['group']['key'] for r in ok if r['inventory']['group']['key']);manuscripts=Counter(r['inventory']['group']['manuscript'] for r in ok if r['inventory']['group']['manuscript']);families=Counter();counts=Counter();categories={k:Counter() for k in ['language','handNote','samplingDecl']};group_exclusions=Counter();issues=[]
 for row in ok:
  n=row['inventory']
  for c in n['choices']:
   family='|'.join(b['tag'].rsplit('|',1)[-1]+(':'+b['attrs']['type'] if 'type' in b['attrs'] else '') for b in c['branches']);families[family]+=1
   counts['choices_all']+=1;counts['choices_outside_translation']+=not c['in_translation'];counts['choices_with_glyph_outside_translation']+=(not c['in_translation'] and any(any(t.endswith('|g') for t in b['descendant_tags']) for b in c['branches']))
  for tag,x in n['interventions'].items():counts[tag+'_all']+=x['all_body'];counts[tag+'_outside_translation']+=x['outside_translation'];counts['files_with_'+tag+'_outside_translation']+=x['outside_translation']>0
  counts['translation_divisions']+=sum(d['translation'] for d in n['divisions']);counts['original_candidate_divisions']+=sum(not d['translation'] for d in n['divisions']);counts['files_with_translation']+=any(d['translation'] for d in n['divisions']);counts['nested_divisions']+=sum(d['nested_division'] for d in n['divisions']);counts['translation_links']+=len(n['translation_links']);counts['unresolved_glyph_refs']+=sum(not g['reference_resolves'] for g in n['glyphs']);counts['body_replacement_characters']+=n['body_replacement_characters'];counts['raw_replacement_characters']+=n['raw_replacement_characters']
  for k in categories:
   vals=set()
   for f in n['fields'][k]:vals.add(f['attrs'].get('ident') if k=='language' else f['attrs'].get('http://www.w3.org/XML/1998/namespace|id',f['text']) if k=='samplingDecl' else f['text'])
   categories[k].update(vals)
  group_exclusions.update(n['group']['reasons']);issues.extend({'name':row['name'],'issue':i} for i in n['translation_issues'])
 return {'selected':len(records),'parsed':len(ok),'failed_or_missing':len(records)-len(ok),'physical_folio_keys':dict(sorted(groups.items())),'manuscript_record_counts':dict(sorted(manuscripts.items())),'group_exclusion_reasons':dict(group_exclusions),'choice_families':dict(sorted(families.items())),'counts':dict(sorted(counts.items())),'metadata_record_counts':{k:dict(sorted(v.items())) for k,v in categories.items()},'translation_issues':issues,'gates':{'G1_acquisition':len(ok)>=240,'G2_source_groups':len(groups)>=30 and len(manuscripts)>=3,'G3_editorial_links':not issues}}

def main():
 out=R/'results/E019/v1';assert not out.exists();check_priors();out.mkdir(parents=True);start=time.perf_counter();s=load('data/metadata/E019_selection.json');m=load('data/metadata/E019_source_manifest_v2.json');mf={f['name']:f for f in m['files']};assert len(mf)==len(m['files']);dtd=(R/'data/raw/E018_sources/casebooks_entities.dtd').read_bytes();rows=[]
 for item in s['selection']:
  row={'name':item['name'],'rank':item['rank']}
  if item['name'] not in mf:row['status']='missing'
  else:
   f=mf[item['name']];p=R/f['local_path'];assert sha(p)==f['sha256'];row['source_sha256']=sha(p)
   try:row.update({'status':'parsed','inventory':inventory(p.read_bytes(),dtd)})
   except Exception as e:row.update({'status':'parse_exclusion','error':type(e).__name__+': '+str(e)})
  rows.append(row)
 with gzip.open(out/'records.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 summary=aggregate(rows);dump(out/'summary.json',summary)
 paths=['experiments/E019_casebooks_protocol_v1.md','src/corpus/casebooks_inventory.py','src/corpus/structured_tei.py','tests/test_casebooks_inventory.py','tools/run_casebooks_inventory.py','tools/fetch_casebooks_sample.py','data/metadata/E019_selection.json','data/metadata/E019_source_manifest_v2.json','data/metadata/E019_source_manifest.json','logs/E019_acquisition.jsonl','results/E019/acquisition_repair.json','data/raw/E018_sources/casebooks_entities.dtd','results/E018/report_artifact_manifest.json']
 result={'status':'complete','created_at':datetime.now(timezone.utc).isoformat(),'provenance':{'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,'new_predictive_or_entropy_outcomes':False},'summary':summary,'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()}};dump(out/'results.json',result);print(json.dumps({'status':'complete','selected':summary['selected'],'parsed':summary['parsed'],'groups':len(summary['physical_folio_keys']),'manuscripts':len(summary['manuscript_record_counts']),'gates':summary['gates'],'translation_issues':summary['translation_issues'],'seconds':result['elapsed_seconds']},indent=2))
if __name__=='__main__':main()
