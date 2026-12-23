"""E093 score unchanged candidates under length-conditioned order references."""
import sys,time,random
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.run_source_positions import fitting
from tools.run_domain_transfer import make_model
from src.models.known_key_context import decode
from src.statistics.context_score import unigram_product,rational_hash,normalized_log_ratio,ranks,rank_summary
from src.statistics.selected_context import selected_ranks,ARMS
from src.statistics.length_order import conditioned_order,movement
OUT=ROOT/'results/E093/v1';LANGS=['LA','EN'];POSITIONS=['PREFIX','MIDDLE','TAIL']
CODE=['tools/run_length_order.py','src/statistics/length_order.py','tests/test_length_order.py','src/statistics/context_score.py','src/statistics/selected_context.py','src/models/known_key_context.py','tools/run_source_positions.py','tools/run_domain_transfer.py']
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E093_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);(OUT/'requests').mkdir();paths=CODE.copy()
 for lang in LANGS:
  for pos in POSITIONS:
   lens={r['token_id']:len(r['target']) for r in readgz(f'results/E090/v1/{lang}/query_{pos}.jsonl.gz')}
   for arm in ARMS:
    stem=f'{lang}_{arm}_{pos}';req=readgz(f'results/E091/v1/requests/{stem}.jsonl.gz')
    for r in req:r['lengths']=[lens[i] for i in r['token_ids']]
    p=OUT/'requests'/f'{stem}.jsonl.gz';savegz(p,req);paths.append(p.relative_to(ROOT).as_posix())
 dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E093_preregistration.json'),hashes={p:sha(p) for p in paths},main_holdout_used=False));print('Length-annotated requests frozen',flush=True)
def execute(lang,arm,pos):
 frozen=load(OUT/'frozen.json')
 for p,h in frozen['hashes'].items():assert sha(p)==h
 stem=f'{lang}_{arm}_{pos}';out=OUT/stem;assert not out.exists();out.mkdir();t=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));model=make_model(fitting(lang,arm));expected=load('results/E089/v1/models.json')[lang] if arm=='BALANCED' else load('results/E088/v1/models.json')[lang+'_'+('NEW' if arm=='PREFIX' else arm)];assert model.state()==expected;req=readgz(OUT/'requests'/f'{stem}.jsonl.gz');natural=[r for r in readgz(f'results/E091/v1/{stem}/paths.jsonl.gz') if r['repetition']==0];groupids=[r['group'] for r in load(f'results/E090/v1/{lang}/intervals.json')];n=Counter();up={g:Fraction(1) for g in groupids}
 for s in req:n[s['group']]+=len(s['token_ids']);up[s['group']]*=Fraction(*s['unigram_probability'])
 products={g:[] for g in groupids};paths=[];group_scores=[]
 for rep in range(100):
  rng=random.Random(930000+10000*LANGS.index(lang)+1000*POSITIONS.index(pos)+rep);cp={g:Fraction(1) for g in groupids};moved=Counter();changed=Counter()
  for s in req:
   order=list(range(len(s['token_ids']))) if rep==0 else conditioned_order(s['lengths'],rng);assert sorted(order)==list(range(len(order))) and [s['lengths'][i] for i in order]==s['lengths'];cs=[s['candidates'][i] for i in order];d=decode(model,cs);assert unigram_product(model,cs)==Fraction(*s['unigram_probability']);r=dict(repetition=rep,segment=s['segment'],order=order,bigram=d['bigram'],best_probability=d['best_probability'],optimal_paths=d['optimal_paths'])
   if rep==0:assert r==natural[s['segment']]
   paths.append(r);cp[s['group']]*=Fraction(*d['best_probability']);m=movement(order,s['candidates']);moved[s['group']]+=m['identity_moved'];changed[s['group']]+=m['candidate_values_changed']
  for g in groupids:products[g].append(cp[g]);group_scores.append(dict(repetition=rep,group=g,n=n[g],context_probability_sha256=rational_hash(cp[g]),unigram_probability_sha256=rational_hash(up[g]),score=normalized_log_ratio(cp[g],up[g],n[g]),identity_moved=moved[g],candidate_values_changed=changed[g]))
 savegz(out/'paths.jsonl.gz',paths);savegz(out/'group_scores.jsonl.gz',group_scores);rr=[dict(language=lang,arm=arm,position=pos,group=g,**ranks(products[g],up[g],n[g])) for g in groupids];dump(out/'ranks.json',rr);summary=dict(language=lang,arm=arm,position=pos,**rank_summary(rr));dump(out/'summary.json',summary);size=sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file());assert size<250000000;dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-t,paths=len(paths),token_predictions=sum(len(r['bigram']) for r in paths),bytes=size));print(stem,'beats all',summary['beats_all_99'],'seconds',round(time.perf_counter()-t,2),flush=True)
def aggregate():
 assert not (OUT/'selection.json').exists();rows=[];orders=[];summary=[];unrestricted={(r['language'],r['position'],r['group']):r for r in load('results/E092/v1/selection.json')}
 for lang in LANGS:
  for pos in POSITIONS:
   groupids=[r['group'] for r in load(f'results/E090/v1/{lang}/intervals.json')];ratios={g:{} for g in groupids};nn={};base=None
   for arm in ARMS:
    stem=f'{lang}_{arm}_{pos}';req=readgz(OUT/'requests'/f'{stem}.jsonl.gz');paths=readgz(OUT/stem/'paths.jsonl.gz');identities=[(r['group'],r['token_ids'],r['lengths']) for r in req]
    if base is None:base=identities
    else:assert identities==base
    for g in groupids:ratios[g][arm]=[Fraction(1)]*100;nn[g]=sum(len(r['token_ids']) for r in req if r['group']==g)
    for r in paths:s=req[r['segment']];ratios[s['group']][arm][r['repetition']]*=Fraction(*r['best_probability'])/Fraction(*s['unigram_probability'])
   current=[]
   for g in groupids:
    result,winners,maxima=selected_ranks(ratios[g]);row=dict(language=lang,position=pos,group=g,n=nn[g],**result,unrestricted_rank_numerator=unrestricted[lang,pos,g]['selection_aware_rank_numerator']);rows.append(row);current.append(row)
    for rep in range(100):orders.append(dict(language=lang,position=pos,group=g,repetition=rep,maximizing_models=winners[rep],max_ratio_sha256=rational_hash(maxima[rep]),max_score=normalized_log_ratio(maxima[rep],Fraction(1),nn[g])))
   summary.append(dict(language=lang,position=pos,groups=len(current),length_conditioned_beats_all=sum(r['selection_aware_rank_numerator']==1 for r in current),unrestricted_beats_all=sum(r['unrestricted_rank_numerator']==1 for r in current),weaker_rank=sum(r['selection_aware_rank_numerator']>r['unrestricted_rank_numerator'] for r in current),equal_rank=sum(r['selection_aware_rank_numerator']==r['unrestricted_rank_numerator'] for r in current),stronger_rank=sum(r['selection_aware_rank_numerator']<r['unrestricted_rank_numerator'] for r in current)))
 dump(OUT/'selection.json',rows);savegz(OUT/'selection_orders.jsonl.gz',orders);dump(OUT/'summary.json',summary);print(summary,flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else aggregate() if sys.argv[1]=='aggregate' else execute(*sys.argv[1:4])
