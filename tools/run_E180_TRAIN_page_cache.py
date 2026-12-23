"""E180: unchanged TRAIN archived bases plus registered causal page counts."""
from pathlib import Path
from datetime import datetime,timezone
import sys,csv,gzip,json,math,time,random,hashlib
from collections import defaultdict
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.archive_page_cache import read_archive,score_pages
O=Path('results/E180/v1');VIEWS=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'));KINDS={'M2P':'base_nll_bits','M2P_LEX':'lex_nll_bits','M2P_PAGECACHE':'cache_nll_bits'}
def aggregate(rows,key):
 out=[];groups=defaultdict(list)
 for r in rows:groups[r[key]].append(r)
 for group,items in groups.items():
  for model,k in KINDS.items():
   chars=sum(r['length'] for r in items);bits=math.fsum(r[k] for r in items);out.append({key:group,'model':model,'tokens':len(items),'characters':chars,'nll_bits':bits,'bits_per_character':bits/chars})
 return out

def quantile(values,p):
 a=sorted(values);x=(len(a)-1)*p;i=math.floor(x);return a[i] if i==len(a)-1 else a[i]+(a[i+1]-a[i])*(x-i)

def summarize(rows,states,fingerprint):
 group=aggregate(rows,'folio_group');pages=aggregate(rows,'page');fold=aggregate(rows,'fold');groups=sorted({r['folio_group'] for r in rows});scores={}
 for model,k in KINDS.items():
  selected=[r for r in group if r['model']==model];scores[model]=dict(folio_groups=len(selected),pages=len(states),tokens=len(rows),characters=sum(r['length'] for r in rows),folio_weighted_bits=math.fsum(r['bits_per_character'] for r in selected)/len(selected),character_weighted_bits=math.fsum(r[k] for r in rows)/sum(r['length'] for r in rows))
 contrasts=[];index={(r['model'],r['folio_group']):r for r in group};differences=[]
 for base in ('M2P','M2P_LEX'):
  values=[index[base,g]['bits_per_character']-index['M2P_PAGECACHE',g]['bits_per_character'] for g in groups];rng=random.Random(int.from_bytes(hashlib.sha256(f'E180-bootstrap-v1|{fingerprint}|{base}|M2P_PAGECACHE'.encode()).digest()[:16],'big'));draws=[math.fsum(rng.choice(values) for _ in values)/len(values) for __ in range(2000)];contrasts.append(dict(baseline=base,candidate='M2P_PAGECACHE',mean_folio_improvement_bits=math.fsum(values)/len(values),fixed_score_folio_resampling_2_5_97_5=[quantile(draws,.025),quantile(draws,.975)],replicates=2000,folio_groups=len(groups)));differences.extend(dict(baseline=base,folio_group=g,improvement_bits=d) for g,d in zip(groups,values))
 sub=[];subgroups=defaultdict(list)
 for row in rows:subgroups[(row['seen_earlier_on_page'],row['novel_to_fit'],row['missing_fitting_length'])].append(row)
 for (seen,novel,missing),items in sorted(subgroups.items()):
  for model,k in KINDS.items():
   chars=sum(z['length'] for z in items);bits=math.fsum(z[k] for z in items);sub.append(dict(seen_earlier_on_page=seen,novel_to_fit=novel,missing_fitting_length=missing,model=model,tokens=len(items),characters=chars,nll_bits=bits,bits_per_character=bits/chars))
 return dict(scores=scores,contrasts=contrasts,folio_scores=group,page_scores=pages,fold_scores=fold,folio_differences=differences,subgroup_scores=sub)

def main():
 assert not (O/'summary.json').exists();r=load('data/metadata/E180_preregistration.json');assert sha(r['protocol'])==r['sha256']
 for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
 folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');started=time.perf_counter();allresults={}
 for view in VIEWS:
  target=O/view;assert not target.exists();target.mkdir();root=Path('results/E006/v1')/view;rows=read_archive(root/'token_predictions.csv.gz',folds,split);scored,states=score_pages(rows);reference=load(root/'results.json');z=summarize(scored,states,reference['view_fingerprint'])
  for model in ('M2P','M2P_LEX'):
   for k in ('folio_groups','characters','tokens','folio_weighted_bits','character_weighted_bits'):assert abs(z['scores'][model][k]-reference['prediction'][model][k])<=1e-10,(view,model,k)
  with (root/'folio_scores.csv').open(encoding='utf-8',newline='') as file:original=list(csv.DictReader(file))
  for old in original:
   if old['model'] not in ('M2P','M2P_LEX'):continue
   found=next(q for q in z['folio_scores'] if (q['model'],q['folio_group'])==(old['model'],old['folio_group']))
   for k in ('tokens','characters','nll_bits','bits_per_character'):assert abs(found[k]-float(old[k]))<=1e-10
  (target/'token_predictions.jsonl.gz').write_bytes(gzip.compress(''.join(json.dumps(q,separators=(',',':'))+'\n' for q in scored).encode(),mtime=0));dump(target/'page_states.json',states);dump(target/'results.json',z);allresults[view]=dict(scores=z['scores'],contrasts=z['contrasts'],view_fingerprint=reference['view_fingerprint']);dump(O/'progress.json',dict(completed_views=list(allresults),seconds=time.perf_counter()-started));print(dict(view=view,scores=z['scores'],seconds=time.perf_counter()-started),flush=True)
 dump(O/'summary.json',dict(views=allresults,all_views_improve_M2P=all(z['scores']['M2P_PAGECACHE']['folio_weighted_bits']<z['scores']['M2P']['folio_weighted_bits'] for z in allresults.values()),all_views_improve_global_LEX=all(z['scores']['M2P_PAGECACHE']['folio_weighted_bits']<z['scores']['M2P_LEX']['folio_weighted_bits'] for z in allresults.values()),training_archive_only=True,held_out_text_parsed=False,global_base_fitted=False,alpha=20,word_order_or_semantic_claim=False));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(dict(status='complete',views=6))
if __name__=='__main__':main()
