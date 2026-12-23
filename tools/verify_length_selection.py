"""E093 independent exact three-model selection and reference-family comparison."""
import sys,hashlib,math
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,readgz
OUT=ROOT/'results/E093/v1';ARMS=['PREFIX','BALANCED','BIBLE']
def digest(p):return hashlib.sha256((str(p.numerator)+'/'+str(p.denominator)).encode()).hexdigest()
def verify_family():
 rows=[];orderrows=[];summaries=[];old={(r['language'],r['position'],r['group']):r for r in load('results/E092/v1/selection.json')};oldorders={(r['language'],r['position'],r['group']):r for r in readgz('results/E092/v1/selection_orders.jsonl.gz') if r['repetition']==0}
 for lang in ['LA','EN']:
  for pos in ['PREFIX','MIDDLE','TAIL']:
   groupids=[g['group'] for g in load(f'results/E090/v1/{lang}/intervals.json')];values={g:{a:[Fraction(1) for _ in range(100)] for a in ARMS} for g in groupids};counts={};allorders=None
   for arm in ARMS:
    stem=f'{lang}_{arm}_{pos}';requests=readgz(OUT/'requests'/f'{stem}.jsonl.gz');paths=readgz(OUT/stem/'paths.jsonl.gz');oo=[(r['repetition'],r['segment'],r['order']) for r in paths]
    if allorders is None:allorders=oo
    else:assert allorders==oo
    for g in groupids:
     n=sum(len(r['token_ids']) for r in requests if r['group']==g)
     if g in counts:assert counts[g]==n
     counts[g]=n
    for path in paths:
     r=requests[path['segment']];values[r['group']][arm][path['repetition']]*=Fraction(path['best_probability'][0]*r['unigram_probability'][1],path['best_probability'][1]*r['unigram_probability'][0])
   current=[]
   for g in groupids:
    tops=[];winnerlists=[]
    for rep in range(100):
     top=max(values[g][a][rep] for a in ARMS);winners=[a for a in ARMS if values[g][a][rep]==top];tops.append(top);winnerlists.append(winners);record=dict(language=lang,position=pos,group=g,repetition=rep,maximizing_models=winners,max_ratio_sha256=digest(top),max_score=(math.log(top.numerator)-math.log(top.denominator))/counts[g] if counts[g] else None);orderrows.append(record)
     if rep==0:assert record['max_ratio_sha256']==oldorders[lang,pos,g]['max_ratio_sha256'] and winners==oldorders[lang,pos,g]['maximizing_models']
    winner=winnerlists[0][0];naive=1+sum(x>=tops[0] for x in values[g][winner][1:]);adjusted=1+sum(x>=tops[0] for x in tops[1:]);assert adjusted>=naive;row=dict(language=lang,position=pos,group=g,n=counts[g],actual_winners=winnerlists[0],displayed_winner=winner,naive_rank_numerator=naive,selection_aware_rank_numerator=adjusted,denominator=100,rank_change=adjusted-naive,unrestricted_rank_numerator=old[lang,pos,g]['selection_aware_rank_numerator']);rows.append(row);current.append(row)
   summaries.append(dict(language=lang,position=pos,groups=len(current),length_conditioned_beats_all=sum(r['selection_aware_rank_numerator']==1 for r in current),unrestricted_beats_all=sum(r['unrestricted_rank_numerator']==1 for r in current),weaker_rank=sum(r['selection_aware_rank_numerator']>r['unrestricted_rank_numerator'] for r in current),equal_rank=sum(r['selection_aware_rank_numerator']==r['unrestricted_rank_numerator'] for r in current),stronger_rank=sum(r['selection_aware_rank_numerator']<r['unrestricted_rank_numerator'] for r in current)))
 assert rows==load(OUT/'selection.json') and orderrows==readgz(OUT/'selection_orders.jsonl.gz') and summaries==load(OUT/'summary.json');return dict(selection_rows=len(rows),selection_orders=len(orderrows),all_model_permutations_identical=True,all_actual_ratios_identical_to_E092=True)
if __name__=='__main__':print(verify_family())
