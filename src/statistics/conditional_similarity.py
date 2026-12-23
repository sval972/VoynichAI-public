"""E022 restricted whole-token reassignment and bounded edit categories."""
from collections import defaultdict,Counter
from functools import lru_cache
import math
from src.statistics.development_models import seeded
from src.statistics.window_benchmark import digest
SCOPES=('FOLIO','LOCUS');ENDPOINTS=('equal','one','near');REFERENCES=199

@lru_cache(maxsize=500000)
def edit_category(a,b):
 """Return 0, 1 or 2; 2 means strictly MORE than one edit."""
 if a==b:return 0
 if abs(len(a)-len(b))>1:return 2
 if len(a)==len(b):return 1 if sum(x!=y for x,y in zip(a,b))==1 else 2
 if len(a)>len(b):a,b=b,a
 i=j=errors=0
 while i<len(a) and j<len(b):
  if a[i]==b[j]:i+=1;j+=1
  else:
   errors+=1;j+=1
   if errors>1:return 2
 return 1

def prepare(records,mapper=None):
 return [{'locus_id':r['locus_id'],'folio_group':r['folio_group'],'tokens':list(r['tokens']),
          'units':[list(t) if mapper is None else mapper.encode(t)[0] for t in r['tokens']]} for r in records]

def design(records,scope):
 if scope not in SCOPES:raise ValueError(scope)
 forms=[];positions=[];pairs=[];cells=defaultdict(list)
 for r in records:
  n=len(r['units']);start=len(forms)
  for j,u in enumerate(r['units']):
   if not u:raise ValueError('Empty token')
   i=len(forms);role='singleton' if n==1 else 'first' if j==0 else 'last' if j==n-1 else 'interior'
   sid=r['folio_group'] if scope=='FOLIO' else r['folio_group']+'|'+r['locus_id']
   key=(sid,role,len(u),u[0],u[-1]);cells[key].append(i);forms.append(tuple(u));positions.append({'folio_group':r['folio_group'],'locus_id':r['locus_id'],'token_index':j,'role':role})
  pairs.extend((start+j,start+j+1,r['folio_group']) for j in range(n-1))
 cellrows=[{'key':list(k),'indices':v,'mutable':len({forms[i] for i in v})>1} for k,v in sorted(cells.items())]
 mutable=[c for c in cellrows if c['mutable']];recipients=[i for c in mutable for i in c['indices']];mutset=set(recipients);groupcounts=Counter(g for a,b,g in pairs);affected=Counter(g for a,b,g in pairs if a in mutset or b in mutset)
 support={'positions':len(forms),'cells':len(cellrows),'mutable_cells':len(mutable),'mutable_positions':len(recipients),'pairs':len(pairs),'affected_pairs':sum(affected.values()),'groups':len(groupcounts),'groups_20_affected':sum(affected[g]>=20 for g in groupcounts),'per_group':{g:{'pairs':groupcounts[g],'affected_pairs':affected[g]} for g in sorted(groupcounts)}}
 support['pass']=support['affected_pairs']>=500 and support['groups_20_affected']>=10
 return {'forms':forms,'positions':positions,'pairs':pairs,'cells':cellrows,'recipients':recipients,'support':support,'fingerprint':digest(records),'scope':scope}

def assignment(d,rep):
 rng=seeded('E022-donors-v1',d['fingerprint'],d['scope'],rep);donors=[]
 for c in d['cells']:
  if c['mutable']:
   xs=list(c['indices']);rng.shuffle(xs);donors.extend(xs)
 return donors

def moved_forms(d,donors):
 assert len(donors)==len(d['recipients']);forms=list(d['forms'])
 for i,j in zip(d['recipients'],donors):forms[i]=d['forms'][j]
 return forms

def score(forms,pairs):
 counts={g:{'pairs':0,'equal':0,'one':0,'near':0} for g in sorted({g for a,b,g in pairs})}
 for a,b,g in pairs:
  cat=edit_category(forms[a],forms[b]);c=counts[g];c['pairs']+=1;c['equal']+=cat==0;c['one']+=cat==1;c['near']+=cat<=1
 total=sum(c['pairs'] for c in counts.values())
 rates={'equal_group':{e:math.fsum(c[e]/c['pairs'] for c in counts.values())/len(counts) for e in ENDPOINTS},'pair_weighted':{e:sum(c[e] for c in counts.values())/total for e in ENDPOINTS}}
 return {'groups':counts,'rates':rates}

def summary(observed,references):
 answer={}
 for weight in ['equal_group','pair_weighted']:
  answer[weight]={}
  for e in ENDPOINTS:
   xs=[r['rates'][weight][e] for r in references];o=observed['rates'][weight][e];m=math.fsum(xs)/len(xs);sd=math.sqrt(math.fsum((x-m)**2 for x in xs)/(len(xs)-1))
   answer[weight][e]={'observed':o,'reference_mean':m,'residual':o-m,'reference_min':min(xs),'reference_max':max(xs),'reference_sd':sd,'reference_mean_mc_se':sd/math.sqrt(len(xs)),'upper_rank':(1+sum(x>=o for x in xs))/(len(xs)+1),'zero_reference_variance':max(xs)==min(xs)}
 answer['per_group']={g:{e:observed['groups'][g][e]/c['pairs']-math.fsum(r['groups'][g][e]/c['pairs'] for r in references)/len(references) for e in ENDPOINTS} for g,c in observed['groups'].items()}
 return answer

def synthetic(mode,seed):
 if mode not in ['independent','copy']:raise ValueError(mode)
 rng=seeded('E022-synthetic-v1',mode,seed);forms=['a'+str(i)+str(j)+'z' for i in range(2) for j in range(4)];rows=[]
 for g in range(8):
  for line in range(8):
   tokens=[rng.choice(forms)]
   for j in range(1,8):tokens.append(tokens[-1] if mode=='copy' and rng.random()<.5 else rng.choice(forms))
   rows.append({'locus_id':f'g{g}l{line}','folio_group':f'g{g}','tokens':tokens,'units':[list(t) for t in tokens]})
 return rows

def calibration(rows):
 out={}
 for scope in SCOPES:
  out[scope]={}
  for mode in ['independent','copy']:
   xs=[r for r in rows if r['mode']==mode and r['scope']==scope];means={e:math.fsum(r['summary']['equal_group'][e]['residual'] for r in xs)/len(xs) for e in ENDPOINTS};variable=any(not r['summary']['equal_group']['near']['zero_reference_variance'] for r in xs)
   passed=variable and (abs(means['near'])<=.02 and abs(means['equal'])<=.02 if mode=='independent' else means['near']>.02 and means['equal']>.05)
   out[scope][mode]={'datasets':len(xs),'mean_residuals':means,'variable_reference':variable,'pass':passed}
 return {'pass':all(v['pass'] for modes in out.values() for v in modes.values()),'scopes':out}
