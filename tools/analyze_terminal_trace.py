"""E041 direct-event lineage analysis. No copying ancestry or ablation inference."""
import sys
from pathlib import Path
from collections import Counter
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,prior_checks
MAP=dict(ol='om',or_='om',al='am',ar='am',om='og',am='ag',im='mg',in_='n',iin='im',iiin='im');MAP['or']=MAP.pop('or_');MAP['in']=MAP.pop('in_')
def parse(text):
 lines=[];candidates=[];line=None;c=None;seq=0
 for row in text.splitlines():
  f=row.split('\t');kind=f[0];lid=int(f[1])
  if kind=='L':
   assert len(f)==5 and line is None and c is None and lid==len(lines)+1
   line=dict(line=lid,budget=int(f[2]),paragraph_initial=f[3]=='true',paragraph_final=f[4]=='true',words=[],text='',initial=True,previous_iteration=0,previous_index=-1,previous_size=0)
  else:assert line is not None and lid==line['line']
  if kind=='C':
   assert len(f)==10 and c is None and int(f[2])==seq+1;seq+=1
   c=dict(line=lid,candidate=seq,iteration=int(f[3]),proposal_index=int(f[4]),proposal_size=int(f[5]),before=f[6],available=int(f[7]),before_line_length=int(f[8]),before_words=int(f[9]))
   assert c['before_line_length']==len(line['text']) and c['before_words']==len(line['words']) and c['available']==line['budget']-len(line['text'])
   assert c['iteration']>=line['previous_iteration'] and 0<=c['proposal_index']<c['proposal_size']
   if c['iteration']==line['previous_iteration']:assert c['proposal_index']==line['previous_index']+1 and c['proposal_size']==line['previous_size']
   else:assert c['proposal_index']==0 and (line['previous_size']==0 or line['previous_index']==line['previous_size']-1)
   line.update(previous_iteration=c['iteration'],previous_index=c['proposal_index'],previous_size=c['proposal_size'])
   c['trimmed']=c['available']<=len(c['before']);c['exact_fit_trigger']=c['available']==len(c['before'])
  elif kind in ['T','U','D','A','X']:
   assert c is not None and int(f[2])==c['candidate']
   if kind=='T':
    assert len(f)==6 and c['trimmed'] and 'lookup_in' not in c and 'after' not in c
    c.update(lookup_in=f[3],lookup_out=f[4],tokens_before=f[5].split(','));assert ''.join(c['tokens_before'])==c['before'];assert c['tokens_before'][-1]==c['lookup_in'];assert c['lookup_out']==MAP.get(c['lookup_in'],c['lookup_in'])
   elif kind=='U':
    assert len(f)==6 and 'lookup_in' in c and 'tokens_after' not in c and 'after' not in c
    c.update(tokens_after=f[3].split(','),trim_length=int(f[4]),trim_changed=f[5]=='true');assert len(''.join(c['tokens_after']))==c['trim_length']
   elif kind=='D':
    assert len(f)==4 and 'after' not in c;c['after']=f[3]
    if c['trimmed']:assert 'tokens_after' in c and ''.join(c['tokens_after'])==c['after']
    else:assert c['after']==c['before'] and 'lookup_in' not in c
   else:
    assert 'after' in c and f[4 if kind=='A' else 3]==c['after'];c['accepted']=kind=='A'
    assert c['accepted']==(c['available']>=len(c['after']))
    if kind=='A':
     assert len(f)==7 and int(f[3])==len(line['words'])+1
     separator=''
     if c['proposal_index']==0 and line['initial']:line['initial']=False
     else:separator=' '
     line['text']+=separator+c['after'];line['words'].append(c['after']);c['word_index']=int(f[3]);assert int(f[5])==len(line['text']) and int(f[6])==line['budget']-len(line['text'])
    else:assert len(f)==5 and int(f[4])==c['available']
    c['lookup_changed']=c['trimmed'] and c['lookup_in']!=c['lookup_out']
    c['lookup_survived']=c['trimmed'] and c['tokens_after'][-1]==c['lookup_out'] and c['after'].endswith(c['lookup_out'])
    c['direct_m']=c['accepted'] and c['lookup_changed'] and c['lookup_survived'] and c['lookup_out'].endswith('m')
    candidates.append(c);c=None
  elif kind=='E':
   assert len(f)==6 and c is None;assert int(f[2])==len(line['words']) and int(f[3])==len(line['text']) and int(f[4])==line['budget'] and f[5]==line['text'];assert line['previous_index']==line['previous_size']-1
   lines.append(dict(line=lid,budget=line['budget'],paragraph_initial=line['paragraph_initial'],paragraph_final=line['paragraph_final'],word_count=len(line['words']),text=line['text'],overshoot=len(line['text'])-line['budget']));line=None
  elif kind!='L' and kind!='C':raise AssertionError(kind)
 assert line is None and c is None
 for c in candidates:
  l=lines[c['line']-1];c['line_words']=l['word_count'];c['position']=('last' if c['word_index']==l['word_count'] else 'nonlast') if c['accepted'] else 'rejected'
 return lines,candidates

def summaries(lines,candidates):
 totals=dict(candidates=len(candidates),trims=sum(c['trimmed'] for c in candidates),changed_lookups=sum(c['lookup_changed'] for c in candidates),accepted=sum(c['accepted'] for c in candidates),rejected=sum(not c['accepted'] for c in candidates),exact_fit_trims=sum(c['exact_fit_trigger'] for c in candidates),overshoot_lines=sum(l['overshoot']>0 for l in lines),overshoot_histogram=dict(sorted(Counter(l['overshoot'] for l in lines).items())))
 pairs=[]
 for a,b in sorted({(c['lookup_in'],c['lookup_out']) for c in candidates if c['trimmed']}):
  group=[c for c in candidates if c['trimmed'] and (c['lookup_in'],c['lookup_out'])==(a,b)]
  pairs.append(dict(input=a,output=b,attempts=len(group),survived=sum(c['lookup_survived'] for c in group),accepted=sum(c['accepted'] for c in group),rejected=sum(not c['accepted'] for c in group),last=sum(c['position']=='last' for c in group),nonlast=sum(c['position']=='nonlast' for c in group),direct_m_last=sum(c['direct_m'] and c['position']=='last' for c in group),direct_m_nonlast=sum(c['direct_m'] and c['position']=='nonlast' for c in group)))
 panels=[]
 for minwords in [3,1]:
  selected=[c for c in candidates if c['accepted'] and c['line_words']>=minwords];m=[c for c in selected if c['after'].endswith('m')];positions={}
  for pos in ['last','nonlast']:
   group=[c for c in m if c['position']==pos];counts=Counter('direct_surviving_m_lookup' if c['direct_m'] else 'm_lookup_not_surviving' if c['lookup_changed'] and c['lookup_out'].endswith('m') else 'no_direct_m_lookup' for c in group);n=len(group);direct=counts['direct_surviving_m_lookup'];positions[pos]=dict(m_words=n,categories=dict(sorted(counts.items())),direct_fraction=str(Fraction(direct,n)) if n else None)
  q=positions['last'];panels.append(dict(min_line_words=minwords,emitted_words=len(selected),positions=positions,majority_prediction='unassessable' if not q['m_words'] else 'passed' if Fraction(q['direct_fraction'])>Fraction(1,2) else 'failed'))
 return dict(totals=totals,lookup_pairs=pairs,panels=panels)
def main():
 prior=prior_checks();m=load('results/E041/v1/manifest.json');assert m['status']=='run_complete';out=ROOT/'results/E041/v1';assert not (out/'analysis.json').exists();results=[]
 for seed in [19,55]:
  p=out/f'traced{seed}/trace.tsv';lines,candidates=parse(p.read_text());assert len(lines)==1199
  savegz(out/f'candidates_{seed}.jsonl.gz',candidates);dump(out/f'lines_{seed}.json',lines);results.append(dict(seed=seed,**summaries(lines,candidates)))
 dump(out/'analysis.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),analyzer_sha256=sha('tools/analyze_terminal_trace.py'),prior_unique_hash_checks=len(prior),seeds=results));print([{k:v for k,v in s.items() if k!='lookup_pairs'} for s in results])
if __name__=='__main__':main()
