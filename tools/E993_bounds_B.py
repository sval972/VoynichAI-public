def analyse(a,b,old):
 if type(a)!=str or type(b)!=str or type(old)!=dict:raise ValueError('arguments')
 left=sorted(a);right=sorted(b);i=j=shared=0
 while i<len(left)and j<len(right):
  if left[i]==right[j]:shared+=1;i+=1;j+=1
  elif left[i]<right[j]:i+=1
  else:j+=1
 n=len(a);m=len(b);length=n-m if n>=m else m-n;lower=(n if n>=m else m)-shared;assert lower>=length
 d=old.get('global_cost');span=old.get('span_cost')
 for cost in [d,span]:
  if cost is not None and(type(cost)!=int or cost<0):raise ValueError('cost integer')
 complete=(d is not None and span is not None);flag=old.get('cost_complete')
 if complete and type(old.get('cost_gap'))!=int:raise ValueError('gap integer')
 if type(flag)!=bool or flag!=complete:raise ValueError('complete flag')
 want_compatible=None if not complete else bool(d==span)
 if old.get('compatible')is not want_compatible or old.get('cost_gap')!=(None if not complete else span-d):raise ValueError('compatibility/gap')
 if d is not None:assert lower<=d
 if span is not None:assert lower<=span
 if complete:assert d<=span
 if not complete:kind='COST_UNASSESSED'
 elif span==length:kind='LENGTH_SUFFICIENT'
 elif span==lower:kind='HISTOGRAM_ONLY_SUFFICIENT'
 else:kind='NOT_CERTIFIED_BY_THESE_TWO_BOUNDS'
 if kind in ['LENGTH_SUFFICIENT','HISTOGRAM_ONLY_SUFFICIENT']:assert span==d
 return {'length_a':n,'length_b':m,'common_count':shared,'length_lower':length,'count_lower':lower,'reference_global_cost':d,'reference_span_cost':span,'cost_complete':complete,'reference_compatible':old.get('compatible'),'certificate_kind':kind,'order_gap':None if d is None else d-lower,'annotation_gap':None if not complete else span-d}

def prediction(total,certified,censored):
 for v in [total,certified,censored]:
  if type(v)!=int or v<0:raise ValueError('counts')
 if certified+censored>total:raise ValueError('partition')
 if total==0:return None
 low=2*certified-total;high=2*(certified+censored)-total
 return True if low>0 else False if high<=0 else None
