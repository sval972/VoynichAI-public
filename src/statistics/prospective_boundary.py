"""Locked prospective boundary diagnostics; no rule selection or corpus-wide loader."""
from collections import defaultdict
from pathlib import Path
import math,hashlib,random
from src.corpus.ivtff import PAGE,parse_ivtff,folio_group
from src.statistics.spacing import apply_policy
from src.statistics.window_benchmark import windows
from src.statistics.qy_compression import QYModel,from_snapshot
from src.statistics.matched_prediction import examples
MODELS=('CTX','QY','EDGE')
PAIRS=(('CTX','QY'),('CTX','EDGE'),('QY','EDGE'))
def selected_loci(raw,source_id,source_sha256,allowed_pages,roles):
 header=raw.splitlines()[0];assert header.startswith('#=IVTFF')
 groups={};offsets={};active=None
 for number,line in enumerate(raw.splitlines(),1):
  match=PAGE.match(line)
  if match:
   active=match[1] if match[1] in allowed_pages else None
   if active:
    if active in groups:raise ValueError('Repeated selected page')
    groups[active]=[header,line];offsets[active]=[1,number]
  elif active:
   groups[active].append(line);offsets[active].append(number)
 rows=[]
 for page,chunk in groups.items():
  parsed,_=parse_ivtff('\n'.join(chunk)+'\n',source_id,source_sha256)
  for row in parsed:
   row['source_line_start']=offsets[page][row['source_line_start']-1];row['source_line_end']=offsets[page][row['source_line_end']-1]
   if row['page'] not in allowed_pages or row['split']!=roles[folio_group(row['page'])]['split']:raise ValueError('Role/page mismatch')
   rows.append(row)
 return rows,dict(selected_page_headers=sorted(groups),absent_allowed_pages=sorted(set(allowed_pages)-set(groups)))
def frame(rows,unit,mapper):
 if unit not in ['EVA','STA']:raise ValueError('Unsupported representation')
 eligibility=[];eligible={}
 for row in rows:
  v=apply_policy(row,'strict-v1');eligibility.append(dict(source=row['source_id'],locus_id=row['locus_id'],page=row['page'],group_id=row['folio_group'],eligible=v['policy_eligible'],exclusions=v['policy_exclusions'],tokens=v['policy_tokens'],effective_variables=row['effective_variables'],page_variables=row['page_variables']))
  if v['policy_eligible']:
   if row['locus_id'] in eligible:raise ValueError('Duplicate eligible locus')
   eligible[row['locus_id']]=dict(row,tokens=v['policy_tokens'])
 pool,support,fingerprint=windows([dict(segment_id=k,group_id=r['folio_group'],content=r['tokens']) for k,r in sorted(eligible.items())])
 for w in pool:
  w['units']=[list(t) if unit=='EVA' else mapper.encode(t)[0] for t in w['content']]
  for raw,u in zip(w['content'],w['units']):
   if (''.join(u) if unit=='EVA' else mapper.decode(u))!=raw:raise ValueError('Unit roundtrip')
  row=eligible[w['segment_id']];w['page']=row['page'];w['variables']=row['effective_variables']
 return pool,eligibility,support,fingerprint
def summaries(rows):
 result={}
 for part in ['ALL','KNOWN']:
  rr=[r for r in rows if part=='ALL' or r['known_target']];n=len(rr)
  result[part]=dict(n=n,loss={k:math.fsum(r['bits'][k] for r in rr)/n if n else None for k in MODELS},gains={a+'_minus_'+b:math.fsum(r['bits'][a]-r['bits'][b] for r in rr)/n if n else None for a,b in PAIRS})
 return result
def score(pool,snapshot):
 m=QYModel(from_snapshot(snapshot['base']),snapshot['y_unit'],snapshot['q_unit'])
 if m.snapshot()!=snapshot:raise ValueError('Frozen snapshot replay mismatch')
 ee=examples([w['units'] for w in pool]);rows=[]
 for e in ee:
  w=pool[e['window_index']];t=m.base.ids.get(e['y'],0);p=m.probabilities(t,e['c'],e['x']);p={k:p[k] for k in MODELS}
  if any(not 0<v<=1 for v in p.values()):raise ValueError('Improper probability')
  row=dict(e,group_id=w['group_id'],page=w['page'],locus_id=w['segment_id'],window_start=w['start'],variables=w['variables'],target_id=t,known_target=t!=0,b=e['x']==m.y_unit,q=e['y']==m.q_unit,probabilities=p,bits={k:-math.log2(v) for k,v in p.items()},unseen_control=tuple(e['c']) not in m.base.cn,unseen_edge_context=(e['x'],tuple(e['c'])) not in m.base.xn,unseen_ending=e['x'] not in m.base.endings,unseen_binary_context=(e['x']==m.y_unit,tuple(e['c'])) not in m.counts)
  rows.append(row)
 return rows
def categories(rows,key):
 groups=defaultdict(list)
 for r in rows:
  if key=='Currier':
   value=r['variables'].get('L','unknown');value=value if value in ['A','B'] else 'unknown'
  elif key=='I':value=r['variables'].get('I','unknown')
  elif key=='context':value=','.join(map(str,r['c']))
  else:raise ValueError('Unknown frozen category')
  groups[value].append(r)
 return {k:summaries(rr) for k,rr in sorted(groups.items())}
def folio_summary(rows,config,reps=2000):
 by=defaultdict(list)
 for r in rows:by[r['group_id']].append(r)
 groups={g:summaries(rr) for g,rr in sorted(by.items())}
 primary='CTX_minus_QY';n=len(groups)
 if not n:return dict(groups=groups,macro=None,positive_groups=0,bootstrap=None)
 macro=math.fsum(s['ALL']['gains'][primary] for s in groups.values())/n
 seed=int.from_bytes(hashlib.sha256(('E128-v1|'+config+'|folio-bootstrap').encode()).digest()[:16],'big');rng=random.Random(seed);stats=[(s['ALL']['n'],s['ALL']['n']*s['ALL']['gains'][primary],s['ALL']['gains'][primary]) for s in groups.values()];pooled=[];macros=[]
 for _ in range(reps):
  sample=[rng.choice(stats) for _ in stats];pooled.append(math.fsum(v[1] for v in sample)/sum(v[0] for v in sample));macros.append(math.fsum(v[2] for v in sample)/n)
 def percentile(vals,q):
  vals=sorted(vals);x=(len(vals)-1)*q;lo=math.floor(x);hi=math.ceil(x);return vals[lo]*(hi-x)+vals[hi]*(x-lo) if lo!=hi else vals[lo]
 return dict(groups=groups,macro=macro,positive_groups=sum(s['ALL']['gains'][primary]>0 for s in groups.values()),bootstrap=dict(seed=seed,replicates=reps,pooled_percentiles=[percentile(pooled,q) for q in [.025,.975]],macro_percentiles=[percentile(macros,q) for q in [.025,.975]],scope='Conditional fixed-score physical-group resampling; not calibrated population confidence'))
def cells(rows):
 n=len(rows);return [dict(b=b,q=q,n=sum(r['b']==b and r['q']==q for r in rows),contributions={a+'_minus_'+z:math.fsum(r['bits'][a]-r['bits'][z] for r in rows if r['b']==b and r['q']==q)/n if n else None for a,z in PAIRS}) for b in [False,True] for q in [False,True]]

