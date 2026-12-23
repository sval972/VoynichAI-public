"""E188 registered TRAIN nested literal repetition, fixed controls and family."""
from pathlib import Path
import sys,json,gzip,time,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E182_allocation_helpers import VIEWS,read_slots
from src.statistics.literal_pair_allocation import checked_rows,buckets,lines_of,expected_counts,allocated_indices
from tools.E188_pair_helpers import prepared_counter,rng_for,contrast,holm
O=Path('results/E188/v1');r=load('data/metadata/E188_preregistration.json');assert sha(r['protocol'])==r['sha256'] and not (O/'summary.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');pre=load('logs/research_continuation_to_5pct/E188_geometry_preflight_v1.json');views={};cache={};family={};start=time.perf_counter()
for view in VIEWS:
 raw,_=read_slots(Path(f'results/E180/v1/{view}/token_predictions.jsonl.gz'),folds,split);rows=checked_rows(raw);canonical=[{**a,'folio_group':b['folio_group'],'fold':b['fold']} for a,b in zip(rows,raw)];digest=hashlib.sha256(json.dumps(canonical,ensure_ascii=False,separators=(',',':')).encode()).hexdigest();assert digest==pre['views'][view]['canonical_sha256'];target=O/view;assert not target.exists();target.mkdir();score=prepared_counter(rows);observed=score();alias=cache.get(digest);scopes={}
 if alias is None:
  for scope in ('page','line'):
   mean=expected_counts(rows,scope);groups=buckets(rows,scope);movable={i for indices in groups.values() if len({rows[j]['token'] for j in indices})>1 for i in indices};lines=lines_of(rows);mobility=dict(strata=len(groups),word_movable_strata=sum(len({rows[j]['token'] for j in indices})>1 for indices in groups.values()),slots=len(rows),word_movable_slots=len(movable),lines=len(lines),lines_with_movable_slots=sum(any(i in movable for i in positions) for positions in lines),adjacent_slots_with_any_movable_endpoint=sum(a in movable or b in movable for positions in lines for a,b in zip(positions,positions[1:])),movement_is_not_statistic_variance=True,all_original_slots_retained=True);rng=rng_for(digest,scope);values={k:[] for k in ('all_pairs','adjacent')};path=target/(scope+'_allocations.jsonl.gz')
   with path.open('xb') as rawfile,gzip.GzipFile(fileobj=rawfile,mode='wb',mtime=0) as f:
    for n in range(999):
     ids=allocated_indices(rows,scope,rng);z=score(ids)
     if scope=='line':assert z['all_pairs']==observed['all_pairs']
     for k in values:values[k].append(z[k])
     f.write((json.dumps(dict(draw=n,donor_indices=ids,scores=z),separators=(',',':'))+'\n').encode())
     if (n+1)%100==0:f.flush();dump(O/'progress.json',dict(view=view,scope=scope,draws=n+1,seconds=time.perf_counter()-start));print(load(O/'progress.json'),flush=True)
   contrasts={k:contrast(observed[k],values[k],mean[k]) for k in ('all_pairs','adjacent') if scope=='page' or k=='adjacent'};scopes[scope]=dict(expected=mean,mobility=mobility,contrasts=contrasts,allocation_path=path.as_posix(),allocation_sha256=sha(path),line_all_pair_invariant=True if scope=='line' else None)
   for k,z in contrasts.items():family[digest+'|'+scope+'|'+k]=z['two_sided_conditional_tail']
   dump(target/(scope+'_results.json'),scopes[scope])
  cache[digest]=view
 else:scopes=views[alias]['scopes']
 views[view]=dict(canonical_sha256=digest,calculation_alias=alias,observed=observed,slots=len(rows),lines=pre['views'][view]['lines'],pages=pre['views'][view]['pages'],scopes=scopes);dump(target/'results.json',views[view]);dump(O/'progress.json',dict(completed_views=list(views),seconds=time.perf_counter()-start));print(dict(view=view,alias=alias,seconds=time.perf_counter()-start),flush=True)
assert len(cache)==4 and len(family)==12;adjusted=holm(family);tests={key:dict(raw_two_sided_tail=p,Holm_adjusted_tail=adjusted[key],family_adjusted_at_05=adjusted[key]<=.05) for key,p in family.items()};dump(O/'summary.json',dict(views=views,distinct_calculations=4,distinct_family_tests=12,permutations_per_scope=999,unique_allocations=7992,view_allocations=11988,tests=tests,adaptive_exploratory=True,no_directional_semantic_prediction=True,TRAIN_archive_only=True,held_out_text_parsed=False));dump(O/'execution.json',dict(seconds=time.perf_counter()-start,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(dict(status='complete',tests=tests,seconds=time.perf_counter()-start),flush=True)
