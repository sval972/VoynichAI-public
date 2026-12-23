"""E036 fixed pooled covariate hierarchy; original strings remain unchanged."""
from collections import Counter,defaultdict
import math
from src.statistics.final_variant_prediction import MODELS as OLD,redistribute
NEW=('POOL_LINE','POOL_MARKER','POOL_LINE_BASE','POOL_MARKER_BASE')
MODELS=OLD+NEW
ALPHABET='abcdefghijklmnopqrstuvxyz'
CONTRASTS=(('M2P','POOL_LINE'),('BASE','POOL_LINE'),('LINE','POOL_LINE'),('POOL_MARKER','POOL_LINE'),('POOL_LINE','POOL_LINE_BASE'),('POOL_MARKER','POOL_MARKER_BASE'),('POOL_MARKER_BASE','POOL_LINE_BASE'))

class PooledChoices:
 def __init__(self,snapshot):
  self.g=Counter(snapshot['global_counts']);self.cells={};self.pools={}
  for name,field in [('LINE','line_counts'),('MARKER','marker_counts')]:
   cells={(r['base'],r['value']):Counter(r['counts']) for r in snapshot[field]};pools=defaultdict(Counter)
   for (base,role),c in cells.items():pools[role].update(c)
   self.cells[name]=cells;self.pools[name]=pools
 def qs(self,base,line,marker):
  q=(self.g['m']+.5)/(sum(self.g.values())+1);result={}
  for kind,role in [('LINE',line),('MARKER',marker)]:
   pool=self.pools[kind].get(role,{});qp=(pool.get('m',0)+20*q)/(sum(pool.values())+20)
   cell=self.cells[kind].get((base,role),{});result['POOL_'+kind]=qp
   result['POOL_'+kind+'_BASE']=(cell.get('m',0)+20*qp)/(sum(cell.values())+20)
  return result
 def snapshot(self):
  return dict(global_counts=dict(self.g),pools={k:{z:dict(c) for z,c in sorted(v.items())} for k,v in self.pools.items()},cells={k:[dict(base=b,value=z,counts=dict(c)) for (b,z),c in sorted(v.items())] for k,v in self.cells.items()},choice_rows={k:1+len(self.pools[k.removeprefix('POOL_').removesuffix('_BASE')])+(len(self.cells[k.removeprefix('POOL_').removesuffix('_BASE')]) if k.endswith('_BASE') else 0) for k in NEW})

def score(row,choices):
 qs=choices.qs(row['base'],row['line_role'],row['paragraph_role']);losses=dict(row['losses']);actual={}
 for k,q in qs.items():
  old=row['baseline_character_probabilities'][-1]
  p=redistribute(row['baseline_final_distribution'],ALPHABET,q)[ALPHABET.index(row['ending'])] if row['eligible'] else old
  actual[k]=p;losses[k]=row['losses']['M2P']+math.log2(old/p) if p!=old else row['losses']['M2P']
 return {**{k:row[k] for k in ['id','configuration','locus_id','token_index','folio_group','fold','token','base','ending','line_role','paragraph_role','panel','eligible','affected','seen_base']},'choice_q':qs,'actual_final_probabilities':actual,'losses':losses}

def summarize(rows):
 groups=defaultdict(list)
 for r in rows:groups[r['folio_group']].append(r)
 folios=[]
 for g,rr in sorted(groups.items()):
  chars=sum(len(r['token']) for r in rr);bits={k:math.fsum(r['losses'][k] for r in rr) for k in MODELS}
  folios.append(dict(folio_group=g,fold=rr[0]['fold'],tokens=len(rr),characters=chars,bits=bits,bpc={k:v/chars for k,v in bits.items()}))
 chars=sum(f['characters'] for f in folios);means={k:math.fsum(f['bpc'][k] for f in folios)/len(folios) for k in MODELS}
 folds={str(i):{k:math.fsum(f['bpc'][k] for f in folios if f['fold']==i)/sum(f['fold']==i for f in folios) for k in MODELS} for i in range(5)}
 contrasts={}
 for a,b in CONTRASTS:
  subsets={}
  for kind in ['affected','seen','unseen']:
   rr=[r for r in rows if r['affected'] and (kind=='affected' or r['seen_base']==(kind=='seen'))]
   subsets[kind]=dict(tokens=len(rr),saved_bits=math.fsum(r['losses'][a]-r['losses'][b] for r in rr))
  contrasts[a+'->'+b]=dict(mean_gain=means[a]-means[b],positive_folds=sum(f[a]>f[b] for f in folds.values()),negative_folds=[int(i) for i,f in folds.items() if f[a]<f[b]],negative_folios=[f['folio_group'] for f in folios if f['bpc'][a]<f['bpc'][b]],subsets=subsets)
 return dict(tokens=len(rows),characters=chars,loci=len({r['locus_id'] for r in rows}),folio_count=len(folios),folios=folios,mean_folio_bpc=means,weighted_bpc={k:math.fsum(f['bits'][k] for f in folios)/chars for k in MODELS},fold_mean_bpc=folds,contrasts=contrasts)

def decision(configs):
 gates={}
 for s in ('ZL','IT'):
  z=configs[s+'|strict-v1|witness_matched|ALL_EVA']['original']['contrasts']
  gates[s]=dict(pooled_transfer=all(z[a+'->POOL_LINE']['mean_gain']>0 for a in ('M2P','BASE','LINE','POOL_MARKER')) and all(z[a+'->POOL_LINE']['positive_folds']>=4 for a in ('LINE','POOL_MARKER')),incremental_base=z['POOL_LINE->POOL_LINE_BASE']['mean_gain']>0 and z['POOL_LINE->POOL_LINE_BASE']['positive_folds']>=4)
 return dict(primary_gates=gates,pooled_transfer=all(v['pooled_transfer'] for v in gates.values()),incremental_base=all(v['incremental_base'] for v in gates.values()))
