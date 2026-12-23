"""Direct certificate verification, independent of matching construction."""
from tools.E948_components_reference import parts,validate

def require(ok,label):
 if not ok:raise ValueError(label)

def certificate(row,w,h):
 keys=['L','U','minimum','maximum','minimum_mask','maximum_mask','H','matching','cover','independent']
 require(type(row)is dict and set(row)==set(keys),'row schema')
 for k in keys[:7]:require(type(row[k])is int,'integer fields')
 L,U=row['L'],row['U'];n=w*h;require(0<=L<2**n and 0<=U<2**n and L&U==L,'interval')
 for k in ['minimum_mask','maximum_mask']:require(0<=row[k]<2**n and L&row[k]==L and row[k]&U==row[k],'witness admissibility')
 require(len(parts(row['minimum_mask'],w,h))==row['minimum'] and len(parts(row['maximum_mask'],w,h))==row['maximum'],'witness attainment')
 u_parts=parts(U,w,h);l_parts=parts(L,w,h);relevant=[s for s in u_parts if s&L]
 require(row['minimum']==len(relevant) and row['minimum_mask']==sum(relevant),'minimum certificate')
 optional=[i for i in range(n)if U>>i&1 and not L>>i&1]
 allowed=[i for i in optional if not any(L>>j&1 and abs(i//w-j//w)+abs(i%w-j%w)==1 for j in range(n))]
 require(row['H']==sum(1<<i for i in allowed),'H binding')
 edges={(a,b)for a in allowed for b in allowed if a<b and abs(a//w-b//w)+abs(a%w-b%w)==1}
 for k in ['cover','independent']:
  value=row[k];require(type(value)is list and all(type(i)is int for i in value)and value==sorted(set(value))and set(value)<=set(allowed),'vertex list')
 cover=set(row['cover']);ind=set(row['independent']);require(ind==set(allowed)-cover,'complement')
 require(all(a in cover or b in cover for a,b in edges),'cover every edge')
 require(all(not(a in ind and b in ind)for a,b in edges),'independent every edge')
 require(type(row['matching'])is list,'matching list');seen=set()
 for edge in row['matching']:
  require(type(edge)is list and len(edge)==2 and all(type(i)is int for i in edge),'matching pair')
  a,b=edge;require(tuple(sorted(edge))in edges and a not in seen and b not in seen,'matching edge/disjoint');seen.update(edge)
 require(len(row['matching'])==len(cover),'dual cardinality')
 require(row['maximum']==len(l_parts)+len(ind) and len(ind)==len(allowed)-len(row['matching']),'maximum upper certificate')
 require(row['maximum_mask']==L|sum(1<<i for i in ind),'maximum witness binding')
 return True

def audit(v,a,b):
 w,h=validate(v);n=w*h
 require(type(a)is dict and type(b)is dict,'result dictionaries')
 for result in [a,b]:
  require(all(type(result.get(k))is int for k in ['width','height','connectivity'])and result.get('width')==w and result.get('height')==h and result.get('connectivity')==4,'grid binding')
  require(type(result.get('rows'))is list and type(result.get('mask_component_counts'))is list,'tables')
 expected_counts=[len(parts(k,w,h))for k in range(2**n)]
 require(a['mask_component_counts']==b['mask_component_counts']==expected_counts and all(type(c)is int for c in a['mask_component_counts']+b['mask_component_counts']),'binary counts')
 amap={};bmap={}
 for row in a['rows']:
  certificate(row,w,h);key=(row['L'],row['U']);require(key not in amap,'duplicate producer interval');amap[key]=row
 for row in b['rows']:
  require(type(row)is dict and set(row)==set(['L','U','minimum','maximum','minimum_mask','maximum_mask','completion_visits'])and all(type(x)is int for x in row.values()),'reference schema')
  L,U=row['L'],row['U'];key=(L,U);require(key not in bmap and 0<=L<2**n and 0<=U<2**n and L&U==L,'reference interval')
  require(row['completion_visits']==2**((U^L).bit_count()),'completion visits')
  for name,target in [('minimum_mask','minimum'),('maximum_mask','maximum')]:
   K=row[name];require(0<=K<2**n and K&L==L and K&U==K and expected_counts[K]==row[target],'reference witnesses')
  bmap[key]=row
 expected={(L,U)for U in range(2**n)for L in range(2**n)if L&U==L}
 require(set(amap)==set(bmap)==expected,'complete interval keys')
 for key in expected:
  require(all(amap[key][k]==bmap[key][k]for k in ['minimum','maximum']),'extrema agreement')
 total=sum(x['completion_visits']for x in b['rows']);require(total==b['completion_visits']==4**n,'total visits')
 direct=[]
 if(w,h)==(3,3):
  for L,want in [(0,(0,5)),(16,(1,5))]:
   row=amap[L,511];require((row['minimum'],row['maximum'])==want and len(parts(341,3,3))==5,'endpoint witness');direct.append(dict(L=L,U=511,minimum=row['minimum'],maximum=row['maximum'],K=341))
  d=b['diagonal_counterexample'];require(d==dict(L=0,U=11,K=10,four_count=2,eight_count=1,maximum8=1),'diagonal witness')
  require(amap[0,11]['maximum']==2 and len(parts(10,3,3,8))==1,'no eight-neighbor extension')
 return dict(intervals=len(expected),completion_visits=total,binary_masks=len(expected_counts),all_certificates_verified=True,all_extrema_match_complete_enumeration=True,direct_endpoint_witnesses=direct,diagonal_counterexample=b.get('diagonal_counterexample'),prediction_pass=len(expected)==v['expected_intervals']and total==v['expected_completion_visits'],source_free=True,physical_ink_bounds_and_letter_identity_NOT_ESTABLISHED=True)
