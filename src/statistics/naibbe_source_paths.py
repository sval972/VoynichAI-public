"""Constructive known-key source paths; Greshko2025 DOI10.1080/01611194.2025.2566408."""
from collections import Counter,defaultdict
from fractions import Fraction
from src.statistics.naibbe_table_audit import source_functions
import ast
from pathlib import Path

class ScriptedRandom:
 def __init__(self,values,prefix):self.values=list(values);self.prefix=list(prefix);self.trace=[];self.shuffles=0
 def random(self):
  if not self.values:raise ValueError('script exhausted')
  v=self.values.pop(0)
  if not 0<=v<1:raise ValueError('uniform support')
  self.trace.append(dict(operation='random',value=v));return v
 def shuffle(self,deck):
  if self.shuffles:raise ValueError('unexpected refill')
  original=list(deck);remaining=list(deck)
  for value in self.prefix:
   if value not in remaining:raise ValueError('unavailable card')
   remaining.remove(value)
  deck[:]=self.prefix+remaining;assert Counter(deck)==Counter(original);self.shuffles+=1;self.trace.append(dict(operation='shuffle',input_deck=original,output_deck=list(deck),requested_prefix=self.prefix))
 def finish(self):
  if self.values or self.shuffles!=1:raise ValueError('unused decisions or shuffle')

def qualified_choices(unigrams,bigrams):
 choices=defaultdict(list)
 for x in unigrams:
  if x['active']:choices[x['ciphertext']].append(dict(plaintext=x['plaintext'],ciphertext=x['ciphertext'],codes=[x['code']]))
 for x in bigrams:
  if x['active'] and x['v2_safe']:choices[x['ciphertext']].append(dict(plaintext=x['plaintext'],ciphertext=x['ciphertext'],codes=[x['prefix_code'],x['suffix_code']]))
 return choices

def plans_for(glyph,choices):
 alternatives=defaultdict(list)
 for x in choices.get(glyph,[]):alternatives[x['plaintext']].append([x])
 for i in range(1,len(glyph)):
  for x in choices.get(glyph[:i],[]):
   for y in choices.get(glyph[i:],[]):alternatives[x['plaintext']+y['plaintext']].append([x,y])
 key=lambda p:(len(p),tuple(x['ciphertext'] for x in p),tuple(code for x in p for code in x['codes']))
 return {text:min(candidates,key=key) for text,candidates in sorted(alternatives.items())}

def decisions(plan):
 values=[];prob=Fraction(1);tokens=[x['plaintext'] for x in plan]
 for i,token in enumerate(tokens):
  if len(token)==1 and i==len(tokens)-1:continue
  if len(token) not in (1,2):raise ValueError('ordinary domain')
  values.append(0.0 if len(token)==1 else .99);prob*=Fraction(17 if len(token)==1 else 19,36)
 if len(plan)==2:values.append(0.0);prob*=Fraction(3,100)
 if len(plan) not in (1,2):raise ValueError('one/two domain')
 return values,prob

def table_prefix(plan):return [code.split('_')[1] for x in plan for code in x['codes']]

def path_mass(plan,weights):
 remaining=dict(weights);den=sum(weights.values());mass=decisions(plan)[1]
 for t in table_prefix(plan):
  if remaining[t]<=0:raise ValueError('no card')
  mass*=Fraction(remaining[t],den);remaining[t]-=1;den-=1
 return mass

def encoder_env(path,rng):
 tree=ast.parse(Path(path).read_text(encoding='utf-8-sig'));literal={}
 for n in tree.body:
  if isinstance(n,ast.Assign):
   try:v=ast.literal_eval(n.value)
   except (ValueError,TypeError):continue
   for target in n.targets:
    if isinstance(target,ast.Name):literal[target.id]=v
 names=['generate_placeholder_tables','respace_plaintext','create_card_deck','encrypt_naibbe','clean_line','respace_line']
 if any(isinstance(n,ast.FunctionDef) and n.name=='build_bigram_catalog' for n in tree.body):names.append('build_bigram_catalog')
 literal.update(random=rng,ambiguity_retries=0)
 return source_functions(path,names,literal)
