"""Reversible language-neutral terminal symbol split, exact feature populations."""
from collections import Counter

def select_top5(words):
 counts=Counter(x for word in words for x in word)
 return sorted(counts,key=lambda x:(-counts[x],x))[:5]

def encode_words(words,selected=None):
 out=[]
 for word in words:
  if not word or any(type(x) is not int or x<=0 for x in word):raise ValueError('Nonempty tuples of positive opaque IDs required')
  z=list(word)
  if selected is None or z[-1] in selected:z[-1]=-z[-1]
  out.append(z)
 return out

def exact_features(words):
 pattern=Counter();chars=Counter();length=Counter();long=0
 for word in words:
  if not word or any(type(x) is not int or x==0 for x in word):raise ValueError('Nonempty nonzero integer symbols required')
  chars.update(word)
  if len(word)>50:long+=1;continue
  pattern[','.join(map(str,sorted(Counter(word).values(),reverse=True)))]+=1;length[len(word)]+=1
 N=sum(pattern.values());C=sum(chars.values())
 return dict(pattern={k:v/N for k,v in pattern.items()},frequency=[v/C for v in sorted(chars.values(),reverse=True)],length={k:v/N for k,v in length.items()},retained_pattern_tokens=N,long_excluded=long,integer_pattern=dict(pattern),integer_character=dict(chars),integer_length=dict(length))

def change_audit(original,encoded,selected):
 if len(original)!=len(encoded):raise ValueError('Aligned word population required')
 changed=0;retained_changed=0;marked=0
 for a,b in zip(original,encoded):
  if [abs(x) for x in b]!=list(a) or any(x<0 for x in b[:-1]):raise ValueError('Exact reversible terminal split required')
  flag=a[-1] in selected if selected is not None else True
  if (b[-1]<0)!=flag:raise ValueError('Registered selection must be preserved')
  actual=sorted(Counter(a).values())!=sorted(Counter(b).values());prediction=flag and a[-1] in a[:-1]
  if actual!=prediction:raise ValueError('Multiplicity split theorem violated')
  changed+=actual;retained_changed+=actual and len(a)<=50;marked+=flag
 return dict(words=len(original),marked_words=marked,changed_pattern_words=changed,changed_retained_pattern_words=retained_changed,all_negative_symbols_terminal=True,exact_inverse=True)
