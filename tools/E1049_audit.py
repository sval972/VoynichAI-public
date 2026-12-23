from fractions import Fraction
from tools import E1049_io as io
from tools.E1039_container import rows
def load(d,p,out):
 assert type(d)is dict and set(d)=={'path','receipt','receipt_SHA256'}and all(io.local(d[k]).is_relative_to(io.local(out))for k in ['path','receipt'])and io.sha(d['receipt'])==d['receipt_SHA256'];return list(rows(d['path'],io.read(d['receipt']),p))
def audit(values,p,out):
 tables=[]
 for v in values:
  names={'source'}if v['status']=='CENSORED_LOGICAL_TERMS'else{'source','contributions'};assert set(v['ledgers'])==names;tables.append({n:load(v['ledgers'][n],p,out)for n in names})
 assert io.canonical(tables[0])==io.canonical(tables[1]);source=tables[0]['source']
 for d in p['inputs'].values():
  receipt=io.read(d['receipt']);assert receipt['decoded_SHA256']==d['decoded_SHA256'];original=list(rows(d['path'],receipt,p['container_limits']));assert io.canonical(source)==io.canonical(original)
 N=len(source);ws=sorted({r['writer']for r in source});cs=sorted({r['codepoint']for r in source});assert len(ws)==p['expected_writers']and len(cs)==p['expected_labels']and N==p['expected_records']==2*len(ws)*len(cs)
 keys=[(r['writer'],r['codepoint'],r['repetition'])for r in source];assert len(set(keys))==N and set(keys)=={(w,c,t)for w in ws for c in cs for t in [1,2]}
 terms=len(ws)+len(cs)+len(ws)*len(cs)+2*N
 if values[0]['status']=='CENSORED_LOGICAL_TERMS':assert terms>p['logical_term_cap']and all(v['projection']is None for v in values);return None,True
 assert terms<=p['logical_term_cap'];S=sum(r['groups']for r in source);grand=Fraction(S,N)
 mean=lambda records:Fraction(sum(r['groups']for r in records),len(records))
 wm={w:mean([r for r in source if r['writer']==w])for w in ws};cm={c:mean([r for r in source if r['codepoint']==c])for c in cs};cells={}
 for r in source:cells.setdefault((r['writer'],r['codepoint']),[]).append(r)
 cellmean={k:mean(rs)for k,rs in cells.items()};expected=[]
 def term(kind,ids,value):expected.append(dict(kind=kind,identity=ids,squared_deviation=[value.numerator,value.denominator]))
 for w in ws:term('writer',[w],2*len(cs)*(wm[w]-grand)**2)
 for c in cs:term('character',[c],2*len(ws)*(cm[c]-grand)**2)
 for w in ws:
  for c in cs:term('interaction',[w,c],2*(cellmean[w,c]-wm[w]-cm[c]+grand)**2)
 for r in source:term('repetition',[r['ordinal']],(r['groups']-cellmean[r['writer'],r['codepoint']])**2)
 for r in source:term('total',[r['ordinal']],(r['groups']-grand)**2)
 assert io.canonical(tables[0]['contributions'])==io.canonical(expected)and len(expected)==terms;kinds=['writer','character','interaction','repetition','total'];sums={k:sum(Fraction(*t['squared_deviation'])for t in expected if t['kind']==k)for k in kinds};assert all(v>=0 for v in sums.values())and sum(sums[k]for k in kinds[:-1])==sums['total'];scaled={}
 for k,value in sums.items():v=N*value;assert v.denominator==1;scaled[k]=v.numerator
 f=lambda v:[v.numerator,v.denominator]
 result=dict(records=N,writers=len(ws),labels=len(cs),recorded_groups=S,logical_terms=terms,common_denominator=N,scaled_sums_of_squares=scaled,sums_of_squares={k:f(sums[k])for k in kinds},shares_of_total=None if not sums['total']else{k:f(sums[k]/sums['total'])for k in kinds[:-1]},primary=sums['character']>sums['writer'],secondary=sums['interaction']>sums['repetition'],adaptive_descriptive_not_causal_or_predictive=True,physical_or_native_reference_admission=False)
 assert all(io.canonical(v['projection'])==io.canonical(result)for v in values);return result,True
