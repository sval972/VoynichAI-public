"""Pure independent final predicate; no producer imports or writes."""
from tools.E912_summary_reference import summarize
from tools.E912_connector_reference import measure
import hashlib,json,math
def same(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
def audit(score_A,score_B,graph_A,graph_B,A,B,side):
 n=1<<(side*side)
 assert type(graph_A)is bytes and type(graph_B)is bytes and len(graph_A)==len(graph_B)==32*n
 assert type(score_A)is bytes and type(score_B)is bytes and score_A==score_B and graph_A==graph_B
 expected=summarize(score_B,side,side)
 assert A['role']=='A'and B['role']=='B'and A['mode']==B['mode']==('actual4'if side==4 else'qualification3')
 for role,result in [('A',A),('B',B)]:
  assert set(result)=={'role','mode','summary','witnesses','score_SHA256','graph_SHA256','seconds','synthetic_only','no_source_or_native_access'}
  assert type(result['seconds'])in (int,float)and math.isfinite(result['seconds'])and result['seconds']>=0
  assert same(result['summary'],expected)and result['synthetic_only']is True and result['no_source_or_native_access']is True
  assert result['score_SHA256']==hashlib.sha256(score_B).hexdigest()and result['graph_SHA256']==hashlib.sha256(graph_B).hexdigest()
 assert same(A['witnesses'],B['witnesses'])and len(B['witnesses'])==4
 def mask(n):return [[(n>>(y*side+x))&1 for x in range(side)]for y in range(side)]
 for row,wit in zip(expected['conditions'],B['witnesses']):
  d,c=row['condition'];assert set(wit)=={'condition','decrease','maximum'}and same(wit['condition'],[d,c]);w=row['first_decrease'];v=wit['decrease']
  if w is None:assert v is None
  else:
   assert set(v)==set(w)|{'A_mask','B_mask','A_graph','B_graph'}and same({k:v[k]for k in w},w)and w['B']==w['A']|(1<<w['bit'])and not w['A']&(1<<w['bit'])
   assert same(v['A_mask'],mask(w['A']))and same(v['B_mask'],mask(w['B']))
   for letter in ['A','B']:
    sc,gr=measure(v[letter+'_mask'],d,c);assert same(sc,w[letter+'_score'])and same(gr,v[letter+'_graph'])
  mx=wit['maximum'];assert set(mx)=={'mask_index','mask','score','graph'}and same(mx['mask_index'],row['first_maximum_mask'])and same(mx['mask'],mask(mx['mask_index']))
  sc,gr=measure(mx['mask'],d,c);assert same(sc,mx['score'])and sc==row['maximum']and same(gr,mx['graph'])
  assert sum(row['edge_counts'].values())==side*side*(n//2)
  assert sum(x['count']for x in row['completion_support'])==n
 return expected
