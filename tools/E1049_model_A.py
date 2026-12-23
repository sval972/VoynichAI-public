import re,math
KEYS={'ordinal','source_record_SHA256','codepoint','site','writer','repetition','groups'}
KINDS=['writer','character','interaction','repetition','total']
def fraction(n,d):
 assert type(n)is int and type(d)is int and n>=0 and d>0;g=math.gcd(n,d);return[n//g,d//g]
def project(rows,p):
 out=[];sites={d['writer_number']:d['site']for d in p['TRAIN_writer_declaration']}
 for i,r in enumerate(rows):
  assert type(r)is dict and set(r)==KEYS and all(type(r[k])is int for k in ['ordinal','codepoint','writer','repetition','groups'])and r['ordinal']==i and 0<=r['codepoint']<=1114111 and not 55296<=r['codepoint']<=57343 and r['writer']in sites and r['site']==sites[r['writer']]and r['repetition']in [1,2]and 1<=r['groups']<=5 and type(r['source_record_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',r['source_record_SHA256']);out.append(r)
 assert len(out)==p['expected_records'];return out
def compute(rows,p):
 index={};ws=set();cs=set()
 for r in rows:
  k=(r['writer'],r['codepoint'],r['repetition']);assert k not in index;index[k]=r;ws.add(r['writer']);cs.add(r['codepoint'])
 W=len(ws);C=len(cs);N=len(rows);assert W==p['expected_writers']and C==p['expected_labels']and N==2*W*C==p['expected_records']and set(index)=={(w,c,t)for w in ws for c in cs for t in [1,2]}
 terms=W+C+W*C+2*N
 if terms>p['logical_term_cap']:return None
 S=sum(r['groups']for r in rows);Q=sum(r['groups']**2 for r in rows);U={w:sum(r['groups']for r in rows if r['writer']==w)for w in ws};V={c:sum(r['groups']for r in rows if r['codepoint']==c)for c in cs};T={(w,c):index[w,c,1]['groups']+index[w,c,2]['groups']for w in ws for c in cs};uu=sum(n*n for n in U.values());vv=sum(n*n for n in V.values());tt=sum(n*n for n in T.values())
 scaled=dict(total=N*Q-S*S,writer=W*uu-S*S,character=C*vv-S*S,interaction=W*C*tt-W*uu-C*vv+S*S,repetition=N*Q-W*C*tt);assert min(scaled.values())>=0 and sum(scaled[k]for k in KINDS[:-1])==scaled['total'];ledger=[]
 def add(kind,ids,n,d):ledger.append(dict(kind=kind,identity=ids,squared_deviation=fraction(n,d)))
 for w in sorted(ws):add('writer',[w],2*C*(W*U[w]-S)**2,N*N)
 for c in sorted(cs):add('character',[c],2*W*(C*V[c]-S)**2,N*N)
 for w in sorted(ws):
  for c in sorted(cs):add('interaction',[w,c],2*(W*C*T[w,c]-W*U[w]-C*V[c]+S)**2,N*N)
 for r in rows:add('repetition',[r['ordinal']],(2*r['groups']-T[r['writer'],r['codepoint']])**2,4)
 for r in rows:add('total',[r['ordinal']],(N*r['groups']-S)**2,N*N)
 value=dict(records=N,writers=W,labels=C,recorded_groups=S,logical_terms=terms,common_denominator=N,scaled_sums_of_squares=scaled,sums_of_squares={k:fraction(scaled[k],N)for k in KINDS},shares_of_total=None if scaled['total']==0 else{k:fraction(scaled[k],scaled['total'])for k in KINDS[:-1]},primary=scaled['character']>scaled['writer'],secondary=scaled['interaction']>scaled['repetition'],adaptive_descriptive_not_causal_or_predictive=True,physical_or_native_reference_admission=False)
 assert len(ledger)==terms;return value,ledger
