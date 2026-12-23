"""E042 literal-ending supply and fixed E040 sensitivity panels."""
import sys
from pathlib import Path
from fractions import Fraction
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,prior_checks
from tools.analyze_fixed_terminal_outputs import rows_for,aggregate,PANELS

def supply(rows):return Fraction(sum(x['ending']=='m' for x in rows),len(rows)) if rows else None
def reduction(base,other):return (base-other)/base if base else None

def main():
 prior=prior_checks();out=ROOT/'results/E042/v1';m=load(out/'manifest.json');assert m['status']=='run_complete';assert not (out/'analysis_v2.json').exists();results=[];allrows=[];base={}
 for run in m['runs']:
  if run['replay']:continue
  p=out/run['name']/'generated_only.txt';assert sha(p)==run['generated_only_sha256'];rows=rows_for(p.read_text(),run['seed']);assert len({r['line'] for r in rows})==1199
  rate=supply(rows);variant=run['variant'];seed=run['seed']
  if variant=='BASE':base[seed]=rate
  change=reduction(base[seed],rate);s=dict(variant=variant,seed=seed,words=len(rows),m_words=sum(x['ending']=='m' for x in rows),m_rate=str(rate),line_word_histogram=dict(sorted(Counter(x['line_words'] for x in rows if x['index']==1).items())),reduction_from_base=str(change) if change is not None else None,panels=[aggregate(rows,p) for p in PANELS])
  if variant=='IDENTITY':s['prediction']='unassessable' if change is None else 'passed' if change>=Fraction(3,4) else 'failed'
  elif variant=='BLOCK_LR':s['prediction']='passed' if rate<base[seed] else 'failed'
  else:s['prediction']='control'
  for row in rows:row['variant']=variant
  allrows.extend(rows);results.append(s)
 savegz(out/'words_v2.jsonl.gz',allrows);dump(out/'analysis_v2.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),analyzer_sha256=sha('tools/analyze_terminal_intervention_v2.py'),prior_unique_hash_checks=len(prior),runs=results));print([{k:v for k,v in x.items() if k!='panels'} for x in results])
if __name__=='__main__':main()
