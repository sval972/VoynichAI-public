"""Independent exact Bellman/cylinder certificate, without producer imports.

Validates all required source contexts and candidates. Source-positive proper
EOS and complete word cover are necessary; no evidence/posterior is computed.
"""
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
from tools.E301_fixed_word_reference import conditional_probability
from tools.E295_forward_reference import matched_paths

def audit_certificate(wc,case,certificate,analyses,exhaustive=False):
 A=tuple(sorted(set(''.join(wc))));tokens=(*A,None);contexts=[(None,None)]+[(None,c) for c in A]+list(product(A,repeat=2));B=case['bound'];rules=tuple(tuple(r) for r in case['rules']);weights=tuple(case['weights']);units=tuple(case['units']);eps=case['background'];counts=defaultdict(Counter)
 for word,n in wc.items():
  seq=(None,None,*word,None)
  for i in range(2,len(seq)):counts[seq[i-2:i]][seq[i]]+=n
 assert certificate['alphabet']==list(A) and certificate['tokens']==list(tokens)
 bindings=certificate['contexts'];assert [tuple(r['context']) for r in bindings]==contexts
 rows=[tuple(F(*p) for p in row) for row in certificate['rows']];assert len(set(rows))==len(rows) and all(all(p>0 for p in row) and sum(row,F())==1 for row in rows)
 table={};intern={};context_groups={};column={c:i for i,c in enumerate(tokens)};used_rows=set();signatures={};group_signatures={}
 for ctx,r in zip(contexts,bindings):
  cs=counts.get(ctx,{});key=tuple(cs.get(c,0) for c in tokens),sum(cs.values())
  if key not in intern:intern[key]=tuple(F(10*n+1,10*key[1]+len(tokens)) for n in key[0])
  row=intern[key];rid=r['row'];assert rows[rid]==row;table[ctx]=row;used_rows.add(rid)
  sig=row,ctx[1];gid=r['group'];context_groups[ctx]=gid
  if sig not in signatures:signatures[sig]=gid
  assert signatures[sig]==gid
  if gid not in group_signatures:group_signatures[gid]=sig
  assert group_signatures[gid]==sig
 assert used_rows==set(range(len(rows))) and set(group_signatures)==set(range(len(group_signatures))) and len(signatures)==len(group_signatures)
 reps=[tuple(ctx) for ctx in certificate['representatives']];assert len(reps)==len(group_signatures) and all(context_groups[ctx]==g for g,ctx in enumerate(reps))
 maxima=[[(F(*pair[0]),pair[1]) for pair in stage] for stage in certificate['maxima']];assert len(maxima)==B+1 and all(len(stage)==len(reps) for stage in maxima)
 bellman=0
 for g,ctx in enumerate(reps):assert maxima[0][g]==(table[ctx][-1],'')
 for t in range(1,B+1):
  for g,ctx in enumerate(reps):
   candidates=[]
   for ci,c in enumerate(A):
    previous,tail=maxima[t-1][context_groups[ctx[1],c]];candidates.append((table[ctx][ci]*previous,c+tail));bellman+=1
   expected=min(candidates,key=lambda pair:(-pair[0],pair[1]));assert maxima[t][g]==expected and len(expected[1])==t and expected[0]>0
 def prefix(word):
  p=F(1);ctx=(None,None)
  for char in word:p*=table[ctx][column[char]];ctx=ctx[1],char
  return p,ctx
 def prior(word):
  mass,ctx=prefix(word);return mass*table[ctx][-1]
 # String-set cylinders independently cover every EOS stop or first prefix
 # divergence. No trie/maximum/row helper from the producer is imported.
 prefixes={s[:k] for s,u in rules for k in range(len(s)+1)}|{''};groups={};cylinders=0
 def add(n,mask,mass,word):
  key=n,mask
  if key not in groups or mass>groups[key][0] or mass==groups[key][0] and word<groups[key][1]:groups[key]=mass,word
 for pre in sorted(prefixes,key=lambda w:(len(w),w)):
  mass,ctx=prefix(pre);n=len(pre);mask=tuple(i for i,(s,u) in enumerate(rules) if pre.startswith(s))
  if n:add(n,mask,mass*table[ctx][-1],pre);cylinders+=1
  if n==B:continue
  for ci,c in enumerate(A):
   if pre+c in prefixes:continue
   child=(ctx[1],c);edge=mass*table[ctx][ci]
   for t in range(B-n):
    p,tail=maxima[t][context_groups[child]];add(n+1+t,mask,edge*p,pre+c+tail);cylinders+=1
 actual={(r['length'],tuple(r['mask'])):(F(*r['mass']),r['word']) for r in certificate['group_modes']};assert len(actual)==len(certificate['group_modes']) and actual==groups
 if exhaustive:
  fullgroups={}
  for n in range(1,B+1):
   for chars in product(A,repeat=n):
    word=''.join(chars);key=n,tuple(i for i,(s,u) in enumerate(rules) if word.startswith(s));mass=prior(word)
    if key not in fullgroups or mass>fullgroups[key][0] or mass==fullgroups[key][0] and word<fullgroups[key][1]:fullgroups[key]=mass,word
  assert fullgroups==groups
 candidate_checks=originals=paths=0
 for r in analyses:
  obs=r['observation'];a=r['analysis'];assert len(obs)<=1 and a['exact_word_mode'] and a['no_evidence_or_posterior_claim'] and 'posterior' not in a
  if not obs:words={''}
  else:
   words={word for p,word in groups.values()} if obs in units else set();words.update(s for s,u in rules if u==obs)
   if obs in A:words.add(obs)
  expected=[]
  for word in sorted(words):
   pi=prior(word);q=conditional_probability(word,obs,units,B,rules,weights,eps)
   if q:expected.append(dict(word=word,source_prior=pi,channel_probability=q,joint_mass=pi*q))
  actual=[dict(word=r['word'],source_prior=F(*r['source_prior']),channel_probability=F(*r['channel_probability']),joint_mass=F(*r['joint_mass'])) for r in a['candidates']];assert actual==expected;candidate_checks+=len(expected)
  winner=min(expected,key=lambda r:(-r['joint_mass'],r['word'])) if expected else None;assert a['mode']==(winner['word'] if winner else None) and a['supported']==bool(winner) and F(*a['winning_joint_mass'])==(winner['joint_mass'] if winner else F())
  if exhaustive:
   allwords=[]
   for n in range(B*len(obs)+1):
    for chars in product(A,repeat=n):
     word=''.join(chars);fp=matched_paths(word,obs,units,B,rules,eps,weights);paths+=fp['paths'];originals+=1
     if fp['mass']:allwords.append((prior(word)*fp['mass'],word))
   exact=min(allwords,key=lambda pair:(-pair[0],pair[1])) if allwords else (F(),None);assert exact==(F(*a['winning_joint_mass']),a['mode'])
 return dict(source_contexts=len(contexts),source_transition_bindings=len(contexts)*len(tokens),rows=len(rows),source_groups=len(reps),bellman_candidate_checks=bellman,prefix_cylinder_checks=cylinders,prefix_group_checks=len(groups),candidate_checks=candidate_checks,exact_original_terms=originals,labelled_paths=paths)
