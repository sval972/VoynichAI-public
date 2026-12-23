"""E092 replay model selection for every reference; retain all exact certificates."""
import sys,math
from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.run_source_positions import fitting
from tools.run_domain_transfer import make_model
from src.models.known_key_context import decode
from src.statistics.context_score import rational_hash,normalized_log_ratio,unigram_product
from src.statistics.selected_context import ARMS,selected_ranks,abstention_ratio
OUT=ROOT/'results/E092/v1';CODE=['tools/run_selected_context.py','src/statistics/selected_context.py','tests/test_selected_context.py','src/statistics/context_score.py','src/models/known_key_context.py']
def main():
 assert not OUT.exists();reg=load('data/metadata/E092_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E092_preregistration.json'),hashes={p:sha(p) for p in CODE}));selection=[];orders=[];unknown=[];length_checks=[]
 for lang in ['LA','EN']:
  for pos in ['PREFIX','MIDDLE','TAIL']:
   groupids=[g['group'] for g in load(f'results/E090/v1/{lang}/intervals.json')];ratios={g:{} for g in groupids};baseids=None;ngroups={}
   for arm in ARMS:
    stem=f'{lang}_{arm}_{pos}';requests=readgz(f'results/E091/v1/requests/{stem}.jsonl.gz');paths=readgz(f'results/E091/v1/{stem}/paths.jsonl.gz');model=make_model(fitting(lang,arm));ids=[(s['segment'],s['group'],s['token_ids']) for s in requests]
    if baseids is None:baseids=ids
    else:assert ids==baseids
    n=Counter();j=Counter();up={g:Fraction(1) for g in groupids};context={g:[Fraction(1)]*100 for g in groupids}
    for s in requests:g=s['group'];n[g]+=len(s['token_ids']);j[g]+=1;up[g]*=Fraction(*s['unigram_probability'])
    for r in paths:g=requests[r['segment']]['group'];context[g][r['repetition']]*=Fraction(*r['best_probability'])
    for length in sorted({len(s['token_ids']) for s in requests}):
     cs=[['<UNK>']]*length;dec=decode(model,cs);u=unigram_product(model,cs);ratio=Fraction(*dec['best_probability'])/u;assert ratio==abstention_ratio(model.contexts['<BOS>'],1);length_checks.append(dict(language=lang,arm=arm,position=pos,length=length,bos_count=model.contexts['<BOS>'],context_probability=dec['best_probability'],unigram_probability=[u.numerator,u.denominator],ratio=[ratio.numerator,ratio.denominator],optimal_paths=dec['optimal_paths']))
    for g in groupids:
     rr=[c/up[g] for c in context[g]];ratios[g][arm]=rr;unknown_ratio=abstention_ratio(model.contexts['<BOS>'],j[g]);natural=rr[0];unknown.append(dict(language=lang,arm=arm,position=pos,group=g,n=n[g],segments=j[g],bos_count=model.contexts['<BOS>'],abstention_ratio=[unknown_ratio.numerator,unknown_ratio.denominator],natural_ratio_sha256=rational_hash(natural),natural_score=normalized_log_ratio(natural,Fraction(1),n[g]),abstention_score=normalized_log_ratio(unknown_ratio,Fraction(1),n[g]),comparison='greater' if unknown_ratio>natural else 'equal' if unknown_ratio==natural else 'lower',conditional_rank_numerator=100,conditional_rank_denominator=100))
     if g in ngroups:assert ngroups[g]==n[g]
     ngroups[g]=n[g]
   for g in groupids:
    result,winners,maxima=selected_ranks(ratios[g]);selection.append(dict(language=lang,position=pos,group=g,n=ngroups[g],**result))
    for rep in range(100):orders.append(dict(language=lang,position=pos,group=g,repetition=rep,n=ngroups[g],maximizing_models=winners[rep],max_ratio_sha256=rational_hash(maxima[rep]),max_score=normalized_log_ratio(maxima[rep],Fraction(1),ngroups[g]),model_ratio_sha256={a:rational_hash(ratios[g][a][rep]) for a in ARMS}))
   print(lang,pos,'complete',flush=True)
 dump(OUT/'selection.json',selection);savegz(OUT/'selection_orders.jsonl.gz',orders);dump(OUT/'abstention_certificates.json',unknown);dump(OUT/'abstention_length_checks.json',length_checks);summary=[]
 for lang in ['LA','EN']:
  for pos in ['PREFIX','MIDDLE','TAIL']:
   rr=[r for r in selection if r['language']==lang and r['position']==pos];summary.append(dict(language=lang,position=pos,groups=len(rr),naive_beats_all=sum(r['naive_rank_numerator']==1 for r in rr),adjusted_beats_all=sum(r['selection_aware_rank_numerator']==1 for r in rr),weakened=sum(r['rank_change']>0 for r in rr),max_rank_change=max((r['rank_change'] for r in rr),default=0),winner_counts=dict(Counter(r['displayed_winner'] for r in rr))))
 dump(OUT/'summary.json',summary);dump(OUT/'abstention_summary.json',[dict(language=l,arm=a,position=p,comparisons=dict(Counter(r['comparison'] for r in unknown if (r['language'],r['arm'],r['position'])==(l,a,p)))) for l in ['LA','EN'] for a in ARMS for p in ['PREFIX','MIDDLE','TAIL']]);print(summary,flush=True)
if __name__=='__main__':main()
