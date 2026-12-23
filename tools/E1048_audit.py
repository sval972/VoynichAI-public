from collections import Counter
from tools import E1048_io as io
from tools.E1039_container import rows
def load(d,p,out):
 assert type(d)is dict and set(d)=={'path','receipt','receipt_SHA256'}and all(io.local(d[k]).is_relative_to(io.local(out))for k in ['path','receipt'])and io.sha(d['receipt'])==d['receipt_SHA256'];return list(rows(d['path'],io.read(d['receipt']),p))
def audit(values,p,out):
 tables=[]
 for v in values:
  names={'source'}if v['status']=='CENSORED_LOGICAL_PAIRS'else{'source','matched','controls'};assert set(v['ledgers'])==names;tables.append({n:load(v['ledgers'][n],p,out)for n in names})
 assert io.canonical(tables[0])==io.canonical(tables[1]);t=tables[0];source=t['source'];assert len(source)==p['expected_records'];seen=set();byordinal={r['ordinal']:r for r in source};assert len(byordinal)==len(source)
 for role in ['A','B']:
  d=p['inputs'][role];rec=io.read(d['receipt']);assert rec['decoded_SHA256']==d['decoded_SHA256'];count=0
  for original in rows(d['path'],rec,p['container_limits']):
   r=source[count];h=original['header'];assert io.canonical(r)==io.canonical(dict(ordinal=count,source_record_SHA256=__import__('hashlib').sha256(io.canonical(original)).hexdigest(),codepoint=h['codepoint'],site=h['site'],writer=h['writer_number'],repetition=h['repetition'],groups=original['stroke_count']));count+=1
  assert count==len(source)
 for i,r in enumerate(source):
  assert r['ordinal']==i and type(r['groups'])is int and 1<=r['groups']<=5;key=(r['writer'],r['codepoint'],r['repetition']);assert key not in seen;seen.add(key)
 writers=sorted({r['writer']for r in source});labels=sorted({r['codepoint']for r in source});assert len(writers)==p['expected_writers']and len(labels)==p['expected_labels']and seen=={(w,c,k)for w in writers for c in labels for k in [1,2]}
 if v['status']=='CENSORED_LOGICAL_PAIRS':assert len(writers)*len(labels)**2>p['logical_pair_cap']and all(v['projection']is None for v in values);return None,True
 assert len(writers)*len(labels)**2<=p['logical_pair_cap'];matched=t['matched'];controls=t['controls'];assert len(matched)==len(writers)*len(labels)and len(controls)==len(writers)
 matched_counts=Counter();differences=Counter();control_counts=Counter();per=[];cursor=0
 for wi,w in enumerate(writers):
  left=sorted((r for r in source if r['writer']==w and r['repetition']==1),key=lambda r:r['codepoint']);right=sorted((r for r in source if r['writer']==w and r['repetition']==2),key=lambda r:r['codepoint']);same=other=total=0;cm=[0]*25;bucket=[[[]for _ in range(5)]for _ in range(2)]
  for side,rs in enumerate([left,right]):
   for r in rs:bucket[side][r['groups']-1].append(r['ordinal'])
  for a,b in zip(left,right):
   assert a['codepoint']==b['codepoint'];m=matched[cursor];cursor+=1;x,y=a['groups'],b['groups'];assert io.canonical(m)==io.canonical(dict(writer=w,codepoint=a['codepoint'],ordinals=[a['ordinal'],b['ordinal']],counts=[x,y],equal=x==y,difference=y-x));same+=x==y;matched_counts[x,y]+=1;differences[y-x]+=1
  for a in left:
   for b in right:
    if a['codepoint']==b['codepoint']:continue
    x,y=a['groups'],b['groups'];cm[5*(x-1)+y-1]+=1;control_counts[x,y]+=1;other+=x==y;total+=1
  assert io.canonical(controls[wi])==io.canonical(dict(writer=w,buckets=[[sorted(b)for b in side]for side in bucket],matrix=cm));per.append([w,same,len(left),other,total])
 n=len(matched);m=sum(control_counts.values());s=sum(v for(x,y),v in matched_counts.items()if x==y);o=sum(v for(x,y),v in control_counts.items()if x==y)
 result=dict(records=len(source),recorded_groups=sum(r['groups']for r in source),matched_pairs=n,matched_equal=s,matched_different=n-s,control_pairs=m,control_equal=o,matched_matrix_rowmajor_1_to_5=[matched_counts[x,y]for x in range(1,6)for y in range(1,6)],control_matrix_rowmajor_1_to_5=[control_counts[x,y]for x in range(1,6)for y in range(1,6)],signed_difference_minus4_to4=[differences[d]for d in range(-4,5)],per_writer_equal_total_matched_control=per,logical_pairs=n+m,primary=s<n,secondary=s*m>o*n,exact_rate_cross_product_margin=s*m-o*n,provided_identities_only=True,physical_or_native_reference_admission=False)
 assert all(io.canonical(v['projection'])==io.canonical(result)for v in values);return result,True
