"""E014 exact-word-conditioned reassignment of observed abbreviated tokens."""
from collections import Counter,defaultdict
import hashlib,math
from src.statistics.edge_coupling import mutual_information

def cells(rows,scheme):
 if scheme not in ['W','WP']:raise ValueError('Unknown scheme')
 bykey=defaultdict(list);hashes={}
 for i,r in enumerate(rows):
  digest=hashlib.sha256(r['dipl'].encode()).hexdigest()
  if digest in hashes:assert hashes[digest]==r['dipl']
  hashes[digest]=r['dipl'];key=(digest,r['page_event_path'] if scheme=='WP' else '')
  bykey[key].append(i)
 out=[]
 for (digest,page),ix in sorted(bykey.items()):
  forms=Counter(rows[i]['facs'] for i in ix);first=sorted({t[0] for t in forms});last=sorted({t[-1] for t in forms})
  out.append({'cell_id':len(out),'expanded_sha256':digest,'page_event_path':page or None,'indices':ix,
   'forms':[[hashlib.sha256(t.encode()).hexdigest(),n,len(t)] for t,n in sorted(forms.items(),key=lambda x:hashlib.sha256(x[0].encode()).hexdigest())],
   'mutable':len(forms)>1,'endpoint_mutable':len(first)>1 or len(last)>1,'first_codepoints':first,'last_codepoints':last})
 return out

def pair_indices(rows,runs):
 pos={r['record_id']:i for i,r in enumerate(rows)};pairs=[]
 for run in runs:
  ix=[pos[i] for i in run['record_ids']];pairs.extend(zip(ix,ix[1:]))
 return pairs

def support(grouped,pairs):
 membership={i:c for c in grouped for i in c['indices']};mutable=[c for c in grouped if c['endpoint_mutable']]
 affected=sum(len(membership[a]['last_codepoints'])>1 or len(membership[b]['first_codepoints'])>1 for a,b in pairs)
 out={'cells':len(grouped),'full_variant_mutable_cells':sum(c['mutable'] for c in grouped),'full_variant_mutable_occurrences':sum(len(c['indices']) for c in grouped if c['mutable']),
 'endpoint_mutable_cells':len(mutable),'endpoint_mutable_occurrences':sum(len(c['indices']) for c in mutable),'affected_pairs':affected}
 out['pass']=out['endpoint_mutable_cells']>=100 and out['endpoint_mutable_occurrences']>=1000 and affected>=1000
 return out

def assignment(grouped,n,rng):
 donors=list(range(n));saved=[]
 for cell in grouped:
  if not cell['mutable']:continue
  moved=list(cell['indices']);rng.shuffle(moved);saved.extend(moved)
  for target,source in zip(cell['indices'],moved):donors[target]=source
 return donors,saved

def counts(forms,pairs,donors=None):
 donor=range(len(forms)) if donors is None else donors
 return Counter((forms[donor[a]][-1],forms[donor[b]][0]) for a,b in pairs)

def quantile(values,q):
 if not values or not 0<=q<=1:raise ValueError('Nonempty values and unit probability required')
 v=sorted(values);x=(len(v)-1)*q;i=int(x);j=min(i+1,len(v)-1);return v[i]+(v[j]-v[i])*(x-i)

def summarize(values,observed,expanded):
 n=len(values);mean=math.fsum(values)/n;sd=math.sqrt(math.fsum((x-mean)**2 for x in values)/(n-1))
 return {'references':n,'mean_raw_mi':mean,'sd_raw_mi':sd,'mean_mc_se':sd/math.sqrt(n),'minimum':min(values),'maximum':max(values),'reference_q025':quantile(values,.025),'reference_q975':quantile(values,.975),
 'observed_minus_mean':observed-mean,'observed_minus_expanded':observed-expanded,'mean_minus_expanded':mean-expanded}
