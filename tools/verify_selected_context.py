"""Independent E092 products, per-order family maxima and abstention formula."""
import sys,math,subprocess,hashlib
from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from src.models.context_path_reference import decoder
OUT=ROOT/'results/E092/v1';ARMS=['PREFIX','BALANCED','BIBLE']
def hashed(p):return hashlib.sha256((str(p.numerator)+'/'+str(p.denominator)).encode()).hexdigest()
def score(p,n):return (math.log(p.numerator)-math.log(p.denominator))/n if n else None

def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E092_preregistration.json');start=load(OUT/'started.json');assert start['created_utc']>reg['frozen_utc']
 for p,h in {**reg['inputs'],**start['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
 selection=[];orders=[];unknown=[];lengthchecks=[];summary=[]
 for lang in ['LA','EN']:
  for pos in ['PREFIX','MIDDLE','TAIL']:
   groupids=[r['group'] for r in load(f'results/E090/v1/{lang}/intervals.json')];ratios={g:{} for g in groupids};nn={};common=None
   for arm in ARMS:
    stem=f'{lang}_{arm}_{pos}';req=readgz(f'results/E091/v1/requests/{stem}.jsonl.gz');paths=readgz(f'results/E091/v1/{stem}/paths.jsonl.gz');identities=[(r['group'],r['token_ids']) for r in req]
    if common is None:common=identities
    else:assert common==identities
    st=load('results/E089/v1/models.json')[lang] if arm=='BALANCED' else load('results/E088/v1/models.json')[lang+'_'+('NEW' if arm=='PREFIX' else arm)];assert '<UNK>' not in st['words'] and '<UNK>' not in st['contexts'];assert not any(a=='<UNK>' or b=='<UNK>' for a,b,n in st['transitions']);ref=decoder(st);bos=st['contexts']['<BOS>'];n=Counter();j=Counter()
    for r in req:g=r['group'];n[g]+=len(r['token_ids']);j[g]+=1
    for g in groupids:ratios[g][arm]=[Fraction(1) for _ in range(100)]
    for r in paths:
     q=req[r['segment']];ratios[q['group']][arm][r['repetition']]*=Fraction(*r['best_probability'])/Fraction(*q['unigram_probability'])
    for length in sorted({len(r['token_ids']) for r in req}):
     d=ref([['<UNK>']]*length);u=Fraction(1,2*st['n']+st['k'])**length;ratio=Fraction(*d['best_probability'])/u;assert ratio==Fraction(20,bos+20);lengthchecks.append(dict(language=lang,arm=arm,position=pos,length=length,bos_count=bos,context_probability=d['best_probability'],unigram_probability=[u.numerator,u.denominator],ratio=[ratio.numerator,ratio.denominator],optimal_paths=d['optimal_paths']))
    for g in groupids:
     fake=Fraction(20**j[g],(bos+20)**j[g]);actual=ratios[g][arm][0];unknown.append(dict(language=lang,arm=arm,position=pos,group=g,n=n[g],segments=j[g],bos_count=bos,abstention_ratio=[fake.numerator,fake.denominator],natural_ratio_sha256=hashed(actual),natural_score=score(actual,n[g]),abstention_score=score(fake,n[g]),comparison='greater' if fake>actual else 'equal' if fake==actual else 'lower',conditional_rank_numerator=100,conditional_rank_denominator=100))
     if g in nn:assert nn[g]==n[g]
     nn[g]=n[g]
   rr=[]
   for g in groupids:
    maxima=[];winners=[]
    for rep in range(100):
     ordered=sorted(((ratios[g][a][rep],i,a) for i,a in enumerate(ARMS)),key=lambda x:(-x[0],x[1]));top=ordered[0][0];ww=[a for a in ARMS if ratios[g][a][rep]==top];maxima.append(top);winners.append(ww);orders.append(dict(language=lang,position=pos,group=g,repetition=rep,n=nn[g],maximizing_models=ww,max_ratio_sha256=hashed(top),max_score=score(top,nn[g]),model_ratio_sha256={a:hashed(ratios[g][a][rep]) for a in ARMS}))
    winner=winners[0][0];naive=1+len([x for x in ratios[g][winner][1:] if x>=maxima[0]]);adjusted=1+len([x for x in maxima[1:] if x>=maxima[0]]);assert adjusted>=naive;row=dict(language=lang,position=pos,group=g,n=nn[g],actual_winners=winners[0],displayed_winner=winner,naive_rank_numerator=naive,selection_aware_rank_numerator=adjusted,denominator=100,rank_change=adjusted-naive);selection.append(row);rr.append(row)
   summary.append(dict(language=lang,position=pos,groups=len(rr),naive_beats_all=sum(r['naive_rank_numerator']==1 for r in rr),adjusted_beats_all=sum(r['selection_aware_rank_numerator']==1 for r in rr),weakened=sum(r['rank_change']>0 for r in rr),max_rank_change=max((r['rank_change'] for r in rr),default=0),winner_counts=dict(Counter(r['displayed_winner'] for r in rr))))
 assert selection==load(OUT/'selection.json') and orders==readgz(OUT/'selection_orders.jsonl.gz') and unknown==load(OUT/'abstention_certificates.json') and lengthchecks==load(OUT/'abstention_length_checks.json') and summary==load(OUT/'summary.json');unk_summary=[dict(language=l,arm=a,position=p,comparisons=dict(Counter(r['comparison'] for r in unknown if (r['language'],r['arm'],r['position'])==(l,a,p)))) for l in ['LA','EN'] for a in ARMS for p in ['PREFIX','MIDDLE','TAIL']];assert unk_summary==load(OUT/'abstention_summary.json')
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_selected_context','tests.test_context_score'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0;prior=len(prior_checks());dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=12,selection_groups=len(selection),selection_orders=len(orders),abstention_certificates=len(unknown),distinct_length_checks=len(lengthchecks),main_holdout_used=False));print('PASS',len(selection),len(orders),len(unknown),len(lengthchecks),prior,flush=True)
if __name__=='__main__':main()
