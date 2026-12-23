from fractions import Fraction
def project(rows,p):
 out=[];required=sorted(['ordinal','source_record_SHA256','codepoint','site','writer','repetition','groups'])
 for r in rows:
  assert type(r)==dict and sorted(r)==required
  for k in ['ordinal','codepoint','writer','repetition','groups']:assert type(r[k])==int
  assert r['ordinal']==len(out)and r['groups']in range(1,6)and r['repetition']in (1,2)and r['codepoint']in range(1114112)and r['codepoint']not in range(55296,57344)
  ds=[d for d in p['TRAIN_writer_declaration']if d['writer_number']==r['writer']];assert len(ds)==1 and ds[0]['site']==r['site'];s=r['source_record_SHA256'];assert type(s)==str and len(s)==64 and all(c in '0123456789abcdef'for c in s);out.append(r)
 assert len(out)==p['expected_records'];return out
def compute(rows,p):
 ordered=sorted(rows,key=lambda r:(r['writer'],r['codepoint'],r['repetition']));cells=[];cursor=0;ws=[];all_cs=None
 while cursor<len(ordered):
  w=ordered[cursor]['writer'];cs=[]
  while cursor<len(ordered)and ordered[cursor]['writer']==w:
   assert cursor+1<len(ordered);a,b=ordered[cursor:cursor+2];assert a['writer']==b['writer']and a['codepoint']==b['codepoint']and a['repetition']==1 and b['repetition']==2 and(not cs or cs[-1]<a['codepoint']);cs.append(a['codepoint']);cells.append((w,a['codepoint'],[a,b]));cursor+=2
  if all_cs is None:all_cs=cs
  else:assert all_cs==cs
  ws.append(w)
 assert len(ws)==p['expected_writers']and len(all_cs)==p['expected_labels']and len(rows)==p['expected_records']==2*len(ws)*len(all_cs)
 terms=len(ws)+len(all_cs)+len(cells)+2*len(rows)
 if terms>p['logical_term_cap']:return None
 N=len(rows);S=sum(r['groups']for r in rows);grand=Fraction(S,N);writer_mean={w:sum(Fraction(r['groups'],2*len(all_cs))for r in rows if r['writer']==w)for w in ws};char_mean={c:sum(Fraction(r['groups'],2*len(ws))for r in rows if r['codepoint']==c)for c in all_cs};means={(w,c):sum(Fraction(r['groups'],2)for r in pair)for w,c,pair in cells};ledger=[]
 def add(kind,ids,v):assert v>=0;ledger.append(dict(kind=kind,identity=ids,squared_deviation=[v.numerator,v.denominator]))
 for w in ws:add('writer',[w],2*len(all_cs)*(writer_mean[w]-grand)**2)
 for c in all_cs:add('character',[c],2*len(ws)*(char_mean[c]-grand)**2)
 for w,c,pair in cells:add('interaction',[w,c],2*(means[w,c]-writer_mean[w]-char_mean[c]+grand)**2)
 for r in rows:add('repetition',[r['ordinal']],(r['groups']-means[r['writer'],r['codepoint']])**2)
 for r in rows:add('total',[r['ordinal']],(r['groups']-grand)**2)
 kinds=['writer','character','interaction','repetition','total'];sums={k:sum(Fraction(*t['squared_deviation'])for t in ledger if t['kind']==k)for k in kinds};assert sum(sums[k]for k in kinds[:-1])==sums['total'];scaled={}
 for k,v in sums.items():n=v*N;assert n.denominator==1;scaled[k]=n.numerator
 ratio=lambda f:[f.numerator,f.denominator]
 return dict(records=N,writers=len(ws),labels=len(all_cs),recorded_groups=S,logical_terms=terms,common_denominator=N,scaled_sums_of_squares=scaled,sums_of_squares={k:ratio(sums[k])for k in kinds},shares_of_total=None if not sums['total']else{k:ratio(sums[k]/sums['total'])for k in kinds[:-1]},primary=sums['character']>sums['writer'],secondary=sums['interaction']>sums['repetition'],adaptive_descriptive_not_causal_or_predictive=True,physical_or_native_reference_admission=False),ledger
