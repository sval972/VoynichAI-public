"""E185 fixed native TRAIN mean companion; no new tail/fit."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,gzip,math,time,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E182_allocation_helpers import VIEWS,SCOPES,read_slots
from src.statistics.allocation_expectation import expected_allocation_score
O=Path('results/E185/v1');r=load('data/metadata/E185_preregistration.json');assert not (O/'summary.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');E182=load('results/E182/v1/summary.json');started=time.perf_counter();cache={};views={};unique_terms=0;view_terms=0
for view in VIEWS:
 rows,slots=read_slots(Path('results/E180/v1')/view/'token_predictions.jsonl.gz',folds,split);slotsha=hashlib.sha256(json.dumps(slots,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest();fingerprint=E182['views'][view]['view_fingerprint'];target=O/view;assert not target.exists();target.mkdir();scopes={};alias=None
 if fingerprint in cache:
  priorview,priorhash,scopes=cache[fingerprint];assert priorhash==slotsha;alias=priorview
 else:
  for scope in SCOPES:
   z=expected_allocation_score(slots,scope);terms=z.pop('marginal_terms');path=target/(scope+'_marginals.jsonl.gz')
   with path.open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as file:
    for n,term in enumerate(terms):file.write((json.dumps(dict(marginal=n,**term),ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))
   unique_terms+=len(terms);scopes[scope]=dict(expected=z,marginal_terms=len(terms),marginal_path=path.as_posix(),marginal_sha256=sha(path));dump(target/(scope+'_expected.json'),scopes[scope]);dump(O/'progress.json',dict(view=view,scope=scope,unique_terms_saved=unique_terms,seconds=time.perf_counter()-started));print(dict(view=view,scope=scope,terms=len(terms),seconds=time.perf_counter()-started),flush=True)
  cache[fingerprint]=(view,slotsha,scopes)
 results={}
 for scope,z in scopes.items():
  original=E182['views'][view]['scopes'][scope];observed=E182['views'][view]['observed_total_nll_bits'];expected=z['expected']['total_nll_bits'];results[scope]={**z,'observed_total_nll_bits':observed,'analytical_mean_minus_observed_bits':expected-observed,'analytical_mean_minus_observed_bits_per_character':(expected-observed)/sum(len(x['token']) for x in slots),'E182_MonteCarlo_mean_total_nll_bits':original['mean_null_total_nll_bits'],'analytical_minus_MonteCarlo_mean_bits':expected-original['mean_null_total_nll_bits'],'unchanged_E182_conditional_tail':original['conditional_tail'],'adaptive_prediction_pass':expected>observed};view_terms+=z['marginal_terms']
 views[view]=dict(view_fingerprint=fingerprint,slot_sha256=slotsha,slot_count=len(slots),characters=sum(len(x['token']) for x in slots),calculation_alias=alias,scopes=results);dump(target/'results.json',views[view])
pred={scope:all(v['scopes'][scope]['adaptive_prediction_pass'] for v in views.values()) for scope in SCOPES};dump(O/'summary.json',dict(views=views,predictions=pred,all_predictions_pass=all(pred.values()),distinct_calculations=len(cache),unique_marginal_terms=unique_terms,view_marginal_terms=view_terms,adaptive_not_independent_confirmation=True,TRAIN_archive_only=True,held_out_text_parsed=False,original_E182_tails_or_draws_changed=False,mean_only_not_variance_or_tail=True));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(dict(status='complete',predictions=pred,unique_terms=unique_terms,seconds=time.perf_counter()-started))
