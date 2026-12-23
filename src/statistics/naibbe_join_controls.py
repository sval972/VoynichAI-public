"""Fixed known-key Naibbe separator-removal controls. Attribution: Greshko2025 DOI10.1080/01611194.2025.2566408."""
from collections import defaultdict

def expand_rendered(text):
 if text=='[?]':return []
 pos=0
 def seq():
  nonlocal pos
  res={''};terms=0
  while pos<len(text) and text[pos] not in '|)':
   ch=text[pos]
   if ch==' ':pos+=1;continue
   if ch=='*':
    if not terms:raise ValueError('annotation without atom')
    pos+=1;continue
   if ch=='(':
    pos+=1;value=alt()
    if pos>=len(text) or text[pos]!=')':raise ValueError('unbalanced')
    pos+=1
   elif 'a'<=ch<='z':
    begin=pos
    while pos<len(text) and 'a'<=text[pos]<='z':pos+=1
    value={text[begin:pos]}
   else:raise ValueError('invalid character')
   res={a+b for a in res for b in value};terms+=1
  if not terms:raise ValueError('empty expression')
  return res
 def alt():
  nonlocal pos
  res=seq()
  while pos<len(text) and text[pos]=='|':pos+=1;res |= seq()
  return res
 result=alt()
 if pos!=len(text):raise ValueError('unexpected closing bracket')
 return sorted(result)

def fixture_dictionary(unigrams,bigrams,active):
 u=[dict(kind='U',codes=[x['code']],plaintext=x['plaintext'],ciphertext=x['ciphertext']) for x in unigrams if x['active']]
 b=[]
 for a in active:
  for c in active:
   safe=[x for x in bigrams if x['active'] and x['v2_safe'] and x['plaintext']==a+c]
   if not safe:raise ValueError('unavailable safe pair')
   x=min(safe,key=lambda z:(z['prefix_code'],z['suffix_code']));b.append(dict(kind='B',codes=[x['prefix_code'],x['suffix_code']],plaintext=x['plaintext'],ciphertext=x['ciphertext']))
 return u+b

def legal_dictionary(unigrams,bigrams):
 d=defaultdict(set)
 for x in unigrams:
  if x['active']:d[x['ciphertext']].add(x['plaintext'])
 for x in bigrams:
  if x['active'] and x['v2_safe']:d[x['ciphertext']].add(x['plaintext'])
 return dict(d)

def inverse_join(text,d):
 one=set(d.get(text,()));two=set()
 for i in range(1,len(text)):
  for a in d.get(text[:i],()):
   for b in d.get(text[i:],()):two.add(a+b)
 return sorted(one),sorted(two)

def outcome_category(options,truth):
 return 'unknown' if not options else 'wrong_only' if truth not in options else 'unique_correct' if options==[truth] else 'ambiguous_with_truth'
