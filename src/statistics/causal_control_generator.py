"""Source-free proper artificial word laws; stopping is generated, not supplied."""
from fractions import Fraction as F
from math import lcm
from src.statistics.causal_token_edit_probability import validate_word,alphabet_value

class ControlGenerationLimit(RuntimeError):pass

def exact_choice(rng,row):
 if not row or any(isinstance(p,bool) or not isinstance(p,(int,F)) or p<0 for p in row.values()) or sum(row.values(),F())!=1:raise ValueError('normalized exact categorical row required')
 den=lcm(*(F(p).denominator for p in row.values()));draw=rng.randrange(den);cumulative=0
 for event,p in row.items():
  cumulative+=F(p).numerator*(den//F(p).denominator)
  if draw<cumulative:return event,dict(denominator=den,draw=draw,event=event)
 raise AssertionError('categorical support exhausted')

def generate_character_word(rng,alphabet,raw_row,first_row=None,max_actions=300,max_length=128):
 alphabet=alphabet_value(alphabet)
 if set(raw_row)!=set(alphabet+'$') or first_row is not None and set(first_row)!=set(alphabet+'$'):raise ValueError('complete character/EOS row required')
 if isinstance(max_actions,bool) or not isinstance(max_actions,int) or max_actions<1 or isinstance(max_length,bool) or not isinstance(max_length,int) or max_length<0:raise ValueError('integer operational limits required')
 word='';trace=[]
 for step in range(max_actions):
  c,r=exact_choice(rng,first_row if step==0 and first_row is not None else raw_row);trace.append(r)
  if c=='$':return word,trace
  word+=c
  if len(word)>max_length:raise ControlGenerationLimit('word length operational cap; no truncation or resampling')
 raise ControlGenerationLimit('character action cap; no conditional redraw')

def generate_edit_word(rng,alphabet,previous,action_rows,emission_rows,max_actions=300,max_length=128):
 alphabet=alphabet_value(alphabet);validate_word(previous,alphabet)
 if set(action_rows)!=set(('INTERIOR','END')) or set(action_rows['INTERIOR'])!=set(('COPY','DELETE','SUBSTITUTE','INSERT','STOP')) or set(action_rows['END'])!=set(('INSERT','STOP')):raise ValueError('complete conditional edit rows required')
 if set(emission_rows)!=set(('INSERT','SUBSTITUTE')) or any(set(row)!=set(alphabet) for row in emission_rows.values()):raise ValueError('complete emission rows required')
 if isinstance(max_actions,bool) or not isinstance(max_actions,int) or max_actions<1 or isinstance(max_length,bool) or not isinstance(max_length,int) or max_length<0:raise ValueError('integer operational limits required')
 i=0;word='';trace=[]
 for step in range(max_actions):
  pos='END' if i==len(previous) else 'INTERIOR';action,r=exact_choice(rng,action_rows[pos]);event=dict(input_position=i,output_position=len(word),position=pos,action_draw=r)
  if action=='STOP':trace.append(event);return word,trace
  if action in ('INSERT','SUBSTITUTE'):c,er=exact_choice(rng,emission_rows[action]);event['emission_draw']=er;word+=c
  elif action=='COPY':word+=previous[i]
  if action in ('COPY','DELETE','SUBSTITUTE'):i+=1
  trace.append(event)
  if len(word)>max_length:raise ControlGenerationLimit('edit word length cap; no truncated or resampled law')
 raise ControlGenerationLimit('edit action cap; no truncated or resampled law')
