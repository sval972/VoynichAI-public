"""E051 order-invariant repetition and exact conditional first moments."""
from collections import Counter
from fractions import Fraction
from math import comb

def partition(word):
 if not word:raise ValueError('Nonempty units required')
 return sorted(Counter(word).values(),reverse=True)
def collision_pairs(word):return sum(comb(v,2) for v in partition(word))
def stratum(words):
 if not words or not words[0] or any(len(w)!=len(words[0]) for w in words):raise ValueError('Nonempty equal-length words required')
 n=len(words);length=len(words[0]);m=n*length;pool=Counter(u for w in words for u in w);cols=[Counter(w[j] for w in words) for j in range(length)]
 ep=Fraction(n*comb(length,2)*sum(v*(v-1) for v in pool.values()),m*(m-1)) if m>=2 else Fraction(0)
 ec=Fraction(sum(sum(cols[j][u]*cols[k][u] for u in pool) for j in range(length) for k in range(j+1,length)),n)
 parts=Counter(','.join(map(str,partition(w))) for w in words)
 return dict(tokens=n,length=length,pool=dict(sorted(pool.items())),columns=[dict(sorted(c.items())) for c in cols],observed_pairs=sum(collision_pairs(w) for w in words),pool_expected=str(ep),column_expected=str(ec),partition_counts=dict(sorted(parts.items())),repeated_tokens=sum(len(set(w))<length for w in words),variable_columns=sum(len(c)>1 for c in cols))

def aggregate(strata):
 groups=sorted({s['folio_group'] for s in strata});folios=[]
 for g in groups:
  ss=[s for s in strata if s['folio_group']==g];n=sum(s['tokens'] for s in ss);obs=sum(s['observed_pairs'] for s in ss);ep=sum((Fraction(s['pool_expected']) for s in ss),Fraction(0));ec=sum((Fraction(s['column_expected']) for s in ss),Fraction(0))
  folios.append(dict(folio_group=g,tokens=n,observed_pairs=obs,pool_expected=str(ep),column_expected=str(ec),observed_per_token=str(Fraction(obs,n)),pool_per_token=str(ep/n),column_per_token=str(ec/n),residual_pool=str((obs-ep)/n),residual_column=str((obs-ec)/n)))
 metrics=['observed_per_token','pool_per_token','column_per_token','residual_pool','residual_column'];primary={k:str(sum((Fraction(f[k]) for f in folios),Fraction(0))/len(folios)) for k in metrics};primary['column_minus_pool']=str(Fraction(primary['column_per_token'])-Fraction(primary['pool_per_token']));n=sum(f['tokens'] for f in folios)
 pooled=dict(observed_pairs=sum(f['observed_pairs'] for f in folios),pool_expected=str(sum((Fraction(f['pool_expected']) for f in folios),Fraction(0))),column_expected=str(sum((Fraction(f['column_expected']) for f in folios),Fraction(0))))
 pooled['observed_per_token']=str(Fraction(pooled['observed_pairs'],n));pooled['pool_per_token']=str(Fraction(pooled['pool_expected'])/n);pooled['column_per_token']=str(Fraction(pooled['column_expected'])/n)
 diagnostics={}
 for model in ['pool','column']:
  vals=[Fraction(f['residual_'+model]) for f in folios];loo=[(sum(vals)-v)/(len(vals)-1) for v in vals] if len(vals)>1 else []
  diagnostics[model]=dict(positive_folios=sum(v>0 for v in vals),negative_folios=sum(v<0 for v in vals),zero_folios=sum(v==0 for v in vals),leave_one_out_min=str(min(loo)) if loo else None,leave_one_out_max=str(max(loo)) if loo else None)
 support=dict(strata=len(strata),singleton_strata=sum(s['tokens']==1 for s in strata),singleton_tokens=sum(s['tokens'] for s in strata if s['tokens']==1),multiple_token_strata=sum(s['tokens']>=2 for s in strata),multiple_stratum_tokens=sum(s['tokens'] for s in strata if s['tokens']>=2),variable_columns=sum(s['variable_columns'] for s in strata),movable_stratum_tokens=sum(s['tokens'] for s in strata if s['variable_columns']>=1),movable_stratum_positions=sum(s['tokens']*s['length'] for s in strata if s['variable_columns']>=1),two_variable_column_tokens=sum(s['tokens'] for s in strata if s['length']>=2 and s['variable_columns']>=2))
 return dict(tokens=n,physical_groups=len(groups),primary=primary,pooled=pooled,diagnostics=diagnostics,support=support),folios
