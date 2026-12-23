"""Unexecuted exact one-marker source-word maximum; qualification required.

No evidence/posterior or mode for longer observations is provided by this class.
"""
from fractions import Fraction as F
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence

class ExactOneMarkerWordMode(CompactSourceReverseEvidence):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs)
  self.context_groups={};signatures={};representatives=[]
  for ctx,rid in self.probabilities.context_rows.items():
   key=rid,ctx[1]
   if key not in signatures:signatures[key]=len(representatives);representatives.append(ctx)
   self.context_groups[ctx]=signatures[key]
  self.group_representatives=tuple(representatives)
  self.maxima=[tuple((self.probabilities[ctx,None],'') for ctx in representatives)]
  self.continuation_candidates=0
  for t in range(1,self.bound+1):
   values=[]
   for ctx in representatives:
    candidates=[]
    for c in self.alphabet:
     mass,tail=self.maxima[t-1][self.context_groups[ctx[1],c]];candidates.append((self.probabilities[ctx,c]*mass,c+tail));self.continuation_candidates+=1
    values.append(min(candidates,key=lambda pair:(-pair[0],pair[1])))
   self.maxima.append(tuple(values))
  self.prefix_children=[{}];self.prefix_terminals=[[]]
  for i,(spelling,unit) in enumerate(self.rules):
   node=0
   for c in spelling:
    if c not in self.prefix_children[node]:self.prefix_children[node][c]=len(self.prefix_children);self.prefix_children.append({});self.prefix_terminals.append([])
    node=self.prefix_children[node][c]
   self.prefix_terminals[node].append(i)
  self.group_modes=self._partition_modes()
 def _partition_modes(self):
  modes={};stack=[(0,'',(None,None),F(1),())]
  def add(n,mask,mass,word):
   key=n,mask
   if key not in modes or mass>modes[key][0] or mass==modes[key][0] and word<modes[key][1]:modes[key]=mass,word
  while stack:
   node,prefix,ctx,mass,mask=stack.pop();mask=tuple(sorted((*mask,*self.prefix_terminals[node])));depth=len(prefix)
   if depth:add(depth,mask,mass*self.probabilities[ctx,None],prefix)
   if depth==self.bound:continue
   for char in self.alphabet:
    nextctx=ctx[1],char;pm=mass*self.probabilities[ctx,char]
    if char in self.prefix_children[node]:stack.append((self.prefix_children[node][char],prefix+char,nextctx,pm,mask));continue
    for t in range(self.bound-depth):
     tailmass,tail=self.maxima[t][self.context_groups[nextctx]];add(depth+1+t,mask,pm*tailmass,prefix+char+tail)
  return modes
 def _word_prior(self,word):
  ctx=(None,None);p=F(1)
  for char in (*word,None):p*=self.probabilities[ctx,char];ctx=ctx[1],char
  return p
 def _one_action_probability(self,word,observation):
  n=len(word);mask=tuple(i for i,(s,u) in enumerate(self.rules) if word.startswith(s));den=F(1)+len(self.units)*min(self.bound,n)*self.background+sum((self.weights[i] for i in mask),F());num=F()
  if n<=self.bound and observation in self.units:num+=self.background
  num+=sum((w for (s,u),w in zip(self.rules,self.weights) if s==word and u==observation),F())
  if word==observation and n==1:num+=1
  return num/den
 def analyze_word_mode(self,observation):
  if not isinstance(observation,str) or len(observation)>1:raise ValueError('empty or one-codepoint observation required')
  if not observation:return dict(mode='',supported=True,winning_joint_mass=self.probabilities[(None,None),None],candidates=[dict(word='',source_prior=self.probabilities[(None,None),None],channel_probability=F(1),joint_mass=self.probabilities[(None,None),None])],exact_word_mode=True,no_evidence_or_posterior_claim=True)
  words={w for p,w in self.group_modes.values()} if observation in self.units else set();words.update(s for s,u in self.rules if u==observation)
  if observation in self.alphabet:words.add(observation)
  records=[]
  for w in sorted(words):
   pi=self._word_prior(w);q=self._one_action_probability(w,observation)
   if q:records.append(dict(word=w,source_prior=pi,channel_probability=q,joint_mass=pi*q))
  winner=min(records,key=lambda r:(-r['joint_mass'],r['word'])) if records else None
  return dict(mode=winner['word'] if winner else None,supported=winner is not None,winning_joint_mass=winner['joint_mass'] if winner else F(),candidates=records,exact_word_mode=True,no_evidence_or_posterior_claim=True,source_contexts=len(self.context_groups),source_computation_groups=len(self.group_representatives),continuation_candidate_evaluations=self.continuation_candidates,proved_complete_group_and_special_word_cover=True)
