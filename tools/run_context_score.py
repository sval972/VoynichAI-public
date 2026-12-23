"""E091 candidate-only exact contextual score; one checkpoint per combination."""
import sys,time,random
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.run_source_positions import fitting
from tools.run_domain_transfer import make_model
from src.models.known_key_context import decode
from src.statistics.context_score import unigram_product,rational_hash,normalized_log_ratio,ranks,rank_summary
OUT=ROOT/'results/E091/v1';LANGS=['LA','EN'];POSITIONS=['PREFIX','MIDDLE','TAIL'];ARMS=['PREFIX','BALANCED','BIBLE']
CODE=['tools/run_context_score.py','src/statistics/context_score.py','tests/test_context_score.py','src/models/known_key_context.py','tools/run_domain_transfer.py','tools/run_source_positions.py']
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E091_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);(OUT/'requests').mkdir();paths=CODE.copy()
 for lang in LANGS:
  for pos in POSITIONS:
   query={r['token_id']:r for r in readgz(f'results/E090/v1/{lang}/query_{pos}.jsonl.gz')}
   for arm in ARMS:
    model=make_model(fitting(lang,arm));request=[]
    for s in readgz(f'results/E090/v1/{lang}/{arm}_{pos}/segments.jsonl.gz'):
     ids=s['source_token_ids'];gs={query[i]['group'] for i in ids};assert len(gs)==1;up=unigram_product(model,s['candidates']);request.append(dict(segment=s['segment'],group=gs.pop(),token_ids=ids,candidates=s['candidates'],unigram_probability=[up.numerator,up.denominator]))
    p=OUT/'requests'/f'{lang}_{arm}_{pos}.jsonl.gz';savegz(p,request);paths.append(p.relative_to(ROOT).as_posix())
 dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E091_preregistration.json'),hashes={p:sha(p) for p in paths},score_input='Candidates and token/segment IDs only; no target words/correctness',main_holdout_used=False));print('Candidate-only requests frozen',flush=True)

def execute(lang,arm,pos):
 frozen=load(OUT/'frozen.json')
 for p,h in frozen['hashes'].items():assert sha(p)==h
 out=OUT/f'{lang}_{arm}_{pos}';assert not out.exists();out.mkdir();t=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));model=make_model(fitting(lang,arm));expected=load('results/E089/v1/models.json')[lang] if arm=='BALANCED' else load('results/E088/v1/models.json')[lang+'_'+('NEW' if arm=='PREFIX' else arm)];assert model.state()==expected;request=readgz(OUT/'requests'/f'{lang}_{arm}_{pos}.jsonl.gz');groupids=[g['group'] for g in load(f'results/E090/v1/{lang}/intervals.json')];n={g:0 for g in groupids};up={g:Fraction(1) for g in groupids}
 for s in request:n[s['group']]+=len(s['token_ids']);up[s['group']]*=Fraction(*s['unigram_probability'])
 products={g:[] for g in groupids};records=[];group_scores=[]
 for rep in range(100):
  rng=random.Random(910000+10000*LANGS.index(lang)+1000*POSITIONS.index(pos)+rep);context={g:Fraction(1) for g in groupids}
  for s in request:
   order=list(range(len(s['token_ids'])))
   if rep:rng.shuffle(order)
   cs=[s['candidates'][i] for i in order];dec=decode(model,cs);assert unigram_product(model,cs)==Fraction(*s['unigram_probability']);cp=Fraction(*dec['best_probability']);context[s['group']]*=cp;records.append(dict(repetition=rep,segment=s['segment'],order=order,bigram=dec['bigram'],best_probability=dec['best_probability'],optimal_paths=dec['optimal_paths']))
  for g in groupids:products[g].append(context[g]);group_scores.append(dict(repetition=rep,group=g,n=n[g],context_probability_sha256=rational_hash(context[g]),unigram_probability_sha256=rational_hash(up[g]),score=normalized_log_ratio(context[g],up[g],n[g])))
 savegz(out/'paths.jsonl.gz',records);savegz(out/'group_scores.jsonl.gz',group_scores);rankrows=[dict(language=lang,arm=arm,position=pos,group=g,**ranks(products[g],up[g],n[g])) for g in groupids];dump(out/'ranks.json',rankrows);summary=dict(language=lang,arm=arm,position=pos,**rank_summary(rankrows));dump(out/'summary.json',summary);size=sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file());assert size<250000000;dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-t,path_records=len(records),token_predictions=sum(len(r['bigram']) for r in records),project_experiment_bytes=size));print(summary,'seconds',round(time.perf_counter()-t,2),'MB',round(size/1e6,2),flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else execute(*sys.argv[1:4])
