from collections import Counter
def analyse(a,b,old):
 if type(a)is not str or type(b)is not str or type(old)is not dict:raise ValueError('bound arguments')
 n,m=len(a),len(b);common=sum((Counter(a)&Counter(b)).values());length=abs(n-m);lower=max(n,m)-common;assert length<=lower
 d=old.get('global_cost');upper=old.get('span_cost')
 for v in [d,upper]:
  if v is not None and(type(v)is not int or v<0):raise ValueError('frozen cost type')
 complete=d is not None and upper is not None
 if complete and type(old.get('cost_gap'))is not int:raise ValueError('strict original gap')
 if type(old.get('cost_complete'))is not bool or old['cost_complete']!=complete or old.get('compatible')is not(None if not complete else d==upper)or old.get('cost_gap')!=(None if not complete else upper-d):raise ValueError('frozen cost frame')
 if d is not None:assert lower<=d,'count lower bound'
 if upper is not None:assert lower<=upper,'annotation upper bound'
 if complete:assert d<=upper,'annotation feasible cost'
 kind='COST_UNASSESSED'if not complete else'LENGTH_SUFFICIENT'if upper==length else'HISTOGRAM_ONLY_SUFFICIENT'if upper==lower else'NOT_CERTIFIED_BY_THESE_TWO_BOUNDS'
 if kind in ['LENGTH_SUFFICIENT','HISTOGRAM_ONLY_SUFFICIENT']:assert d==upper
 return dict(length_a=n,length_b=m,common_count=common,length_lower=length,count_lower=lower,reference_global_cost=d,reference_span_cost=upper,cost_complete=complete,reference_compatible=old.get('compatible'),certificate_kind=kind,order_gap=None if d is None else d-lower,annotation_gap=None if not complete else upper-d)

def prediction(total,certified,censored):
 if any(type(v)is not int or v<0 for v in [total,certified,censored])or certified+censored>total:raise ValueError('majority frame')
 return None if not total else True if 2*certified>total else False if 2*(certified+censored)<=total else None
