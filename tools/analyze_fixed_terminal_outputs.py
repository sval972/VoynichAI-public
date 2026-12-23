"""E040: literal word endings in two immutable E026 output texts."""
import sys,re
from pathlib import Path
from collections import Counter
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks,savegz
PANELS={'A':(3,1),'B':(3,2),'C':(1,1),'D':(1,2)}
def rows_for(text,seed):
 rows=[]
 for line_no,line in enumerate(text.splitlines(),1):
  assert re.fullmatch(r'[a-z]+(?: [a-z]+)*',line), (seed,line_no)
  words=line.split(' ')
  for i,word in enumerate(words,1):rows.append(dict(seed=seed,line=line_no,index=i,line_words=len(words),word=word,ending=word[-1],position='last' if i==len(words) else 'nonlast'))
 return rows
def ratio(a,b):return str(Fraction(a,b)) if b else None
def aggregate(rows,panel):
 minline,minword=PANELS[panel];selected=[r for r in rows if r['line_words']>=minline and len(r['word'])>=minword];positions={}
 for pos in ['last','nonlast']:
  counts=Counter(r['ending'] for r in selected if r['position']==pos);n=sum(counts.values());pair=counts['r']+counts['m']
  positions[pos]=dict(words=n,endings=dict(sorted(counts.items())),pair=pair,m_share=ratio(counts['m'],pair),ending_rates={e:ratio(c,n) for e,c in sorted(counts.items())})
 last,other=positions['last'],positions['nonlast'];delta=str(Fraction(last['m_share'])-Fraction(other['m_share'])) if last['pair'] and other['pair'] else None
 ends=set(last['endings'])|set(other['endings']);nonlast_fraction={e:ratio(other['endings'].get(e,0),last['endings'].get(e,0)+other['endings'].get(e,0)) for e in sorted(ends)}
 return dict(panel=panel,eligible_lines=len({r['line'] for r in rows if r['line_words']>=minline}),retained_words=len(selected),excluded_words=len(rows)-len(selected),positions=positions,nonlast_fraction_by_ending=nonlast_fraction,delta=delta,prediction='unassessable' if delta is None else ('positive' if Fraction(delta)>0 else 'failed'))
def main():
 out=ROOT/'results/E040/v1';assert not out.exists();out.mkdir(parents=True);prior=prior_checks();reg=load('data/metadata/E040_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];allrows=[];summaries=[]
 for seed in [19,55]:
  p=f'results/E026/v1/primary_{seed}/generated_only.txt';assert sha(p)==reg['inputs'][p];rows=rows_for((ROOT/p).read_text(),seed);assert len({r['line'] for r in rows})==1199;allrows+=rows
  summaries.append(dict(seed=seed,total_words=len(rows),line_word_histogram=dict(sorted(Counter(r['line_words'] for r in rows if r['index']==1).items())),panels=[aggregate(rows,p) for p in PANELS]))
 savegz(out/'words.jsonl.gz',allrows);dump(out/'results.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=sha(reg['protocol']),prior_unique_hash_checks=len(prior),runner_sha256=sha('tools/analyze_fixed_terminal_outputs.py'),word_ledger_sha256=sha(out/'words.jsonl.gz'),summaries=summaries));print(summaries)
if __name__=='__main__':main()
