"""E068 explicit event-ID lineage, never a surface-word join."""
from collections import Counter

def boolean(s):
 assert s in ('true','false');return s=='true'
def wordlist(s):return s.split(',') if s else []
def parse(text,no_special=False):
 lines=[];sources=[];calls={};proposals={};draws=[];active_line=None;active_source=None;active_call=None
 for raw in text.splitlines():
  fields=raw.split('\t');event=fields[0];lid,it,cid=map(int,fields[1:4]);f=fields[4:]
  if event=='L':
   assert active_line is None and lid==len(lines)+1 and it==cid==0 and len(f)==3
   active_line=dict(line=lid,budget=int(f[0]),paragraph_initial=boolean(f[1]),paragraph_final=boolean(f[2]),words=[],text='',initial=True);active_source=None;active_call=None;continue
  assert active_line is not None and lid==active_line['line']
  if event=='S':
   assert len(f)==4 and it==len(sources)+1 and cid==0
   active_source=dict(iteration=it,line=lid,use=boolean(f[0]),force=boolean(f[1]),source=wordlist(f[2]),previous=f[3]);assert active_source['previous']==(active_line['words'][-1] if active_line['words'] else '');sources.append(active_source);active_call=None;continue
  if event=='E':
   assert len(f)==2 and int(f[0])==len(active_line['words']) and f[1]==active_line['text'];lines.append({k:v for k,v in active_line.items() if k!='initial'});active_line=None;continue
  assert active_source is not None and it==active_source['iteration']
  if event=='B':
   assert active_source['use'] and active_call is None and cid==len(calls)+1 and len(f)==2
   assert wordlist(f[0])==active_source['source'] and f[1]==active_source['previous']
   active_call=dict(call=cid,line=lid,iteration=it,source=wordlist(f[0]),previous=f[1],proposals=[],draws=[],slots={});calls[cid]=active_call;continue
  assert active_call is not None and cid==active_call['call'];c=active_call
  if event=='C':
   assert len(f)==3 and 'R' not in c and len(c['draws'])==len(c['proposals'])
   j,state,draw=map(int,f);assert 0<=j<7 and state in (0,1,2) and 0<=draw<100 and (state==0)==(c['previous']=='');assert j==len(c['draws']);item=dict(call=cid,j=j,state=state,draw=draw);c['draws'].append(item);draws.append(item)
  elif event=='P':
   assert len(f)==8 and len(c['draws'])==len(c['proposals'])+1
   pid,j=int(f[0]),int(f[1]);assert pid==len(proposals)+1;d=c['draws'][-1];state,draw=int(f[5]),int(f[6]);special=boolean(f[7]);assert (j,state,draw)==(d['j'],d['state'],d['draw']);assert special==(j==0 and state==2 and draw<90 and not no_special);assert not special or f[2]=='q';assert f[3]==c['source'][0] and f[3].startswith(f[4]);p=dict(proposal=pid,call=cid,line=lid,iteration=it,j=j,prefix=f[2],source=f[3],source_first=f[4],previous_state=state,draw=draw,special=special);proposals[pid]=p;c['proposals'].append(pid)
  elif event=='Y':
   assert len(f)==2 and int(f[0])==c['proposals'][-1];p=proposals[int(f[0])];assert 'success_word' not in p and 'R' not in c;p['success_word']=f[1]
  elif event in ('R','H','F'):
   assert len(f)==2 and event not in c;words=wordlist(f[1]);assert int(f[0])==len(words)
   if event=='H':assert c['R'] and len(c['R'])==len(words)
   if event=='F':
    assert 'R' in c
    if c['R']:assert 'H' in c and words[:len(c['H'])]==c['H'] and len(words) in (len(c['H']),len(c['H'])+1)
    else:assert words==[] and 'H' not in c
   c[event]=words
  elif event=='G':
   assert len(f)==3 and c['F'] and 'gate' not in c;c['gate']=dict(use=boolean(f[0]),force=boolean(f[1]),equal_previous=boolean(f[2]));assert c['gate']['force']==active_source['force']
  elif event=='W':
   assert len(f)==4 and (c['gate']['use'] or c['gate']['force']);slot=int(f[0]);assert slot==len(c['slots']) and slot<len(c['F']) and f[1]==c['F'][slot];assert int(f[2])==active_line['budget']-len(active_line['text']) and int(f[3])==len(active_line['words']);c['slots'][slot]=dict(slot=slot,before=f[1],available=int(f[2]))
  elif event=='D':
   assert len(f)==2;slot=c['slots'][int(f[0])];assert 'after' not in slot;slot['after']=f[1]
   if slot['available']>len(slot['before']):assert slot['after']==slot['before']
  elif event in ('A','X'):
   assert len(f)==(4 if event=='A' else 3);slot=c['slots'][int(f[0])];assert f[1]==slot['after'] and 'accepted' not in slot;slot['accepted']=event=='A';assert slot['accepted']==(slot['available']>=len(slot['after']))
   if event=='A':
    assert int(f[2])==len(active_line['words']);separator=''
    if slot['slot']==0 and active_line['initial']:active_line['initial']=False
    else:separator=' '
    active_line['text']+=separator+slot['after'];active_line['words'].append(slot['after']);slot['word_index']=int(f[2]);assert int(f[3])==active_line['budget']-len(active_line['text'])
   else:assert int(f[2])==slot['available']
  else:raise AssertionError(event)
 assert active_line is None
 assert sum(s['use'] for s in sources)==len(calls)
 for c in calls.values():
  assert 'F' in c and len(c['draws'])==len(c['proposals'])
  successes=[proposals[p] for p in c['proposals'] if 'success_word' in proposals[p]];assert len(successes)<=1
  if successes:assert c['R']==[successes[0]['success_word']]
  if c['F']:
   assert 'gate' in c
   if c['gate']['use'] or c['gate']['force']:assert len(c['slots'])==len(c['F']) and all('accepted' in s for s in c['slots'].values())
   else:assert not c['slots']
  else:assert 'gate' not in c and not c['slots']
 details=[]
 for p in proposals.values():
  if p['prefix']=='q':
   eligible=p['source_first'] in ('o','y');assert ('success_word' in p)==eligible
   if eligible:assert p['success_word']=='qo'+p['source'][1:]
  if not p['special']:continue
  c=calls[p['call']];r=dict(**p,raw=c['R'],after_gallows=c.get('H',[]),final_morphology=c['F'],primary=None,secondary=[])
  if 'success_word' not in p:r['status']='prefix_ineligible'
  else:
   assert len(c['R'])==len(c['H'])==1 and len(c['F']) in (1,2)
   if not (c['gate']['use'] or c['gate']['force']):r['status']='group_rejected'
   else:
    r['primary']=c['slots'][0];r['secondary']=[c['slots'][i] for i in sorted(c['slots']) if i>0];r['status']='primary_emitted' if r['primary']['accepted'] else 'primary_space_rejected'
  details.append(r)
 bins=[0]*600
 for d in draws:bins[(300 if d['j']==0 else 0)+100*d['state']+d['draw']]+=1
 counts=Counter(r['status'] for r in details);primary=[r['primary'] for r in details if r['primary'] and r['primary']['accepted']];secondary=[s for r in details for s in r['secondary'] if s['accepted']]
 summary=dict(lines=len(lines),source_iterations=len(sources),morphology_calls=len(calls),prefix_proposals=len(proposals),ordinary_proposals=len(proposals)-len(details),special_proposals=len(details),bins=bins,statuses={k:counts[k] for k in ('prefix_ineligible','group_rejected','primary_space_rejected','primary_emitted')},successful_special=sum('success_word' in r for r in details),primary_emitted=len(primary),primary_q_start=sum(s['after'].startswith('q') for s in primary),primary_trim_changed=sum(s['before']!=s['after'] for s in primary),secondary_slots=sum(len(r['secondary']) for r in details),secondary_emitted=len(secondary),secondary_q_start=sum(s['after'].startswith('q') for s in secondary),total_emitted_words=sum(len(l['words']) for l in lines),unresolved_special=0)
 summary['trigger_opportunities']=sum(p['j']==0 and p['previous_state']==2 and p['draw']<90 for p in proposals.values())
 summary['trigger_prefixes']=dict(sorted(Counter(p['prefix'] for p in proposals.values() if p['j']==0 and p['previous_state']==2 and p['draw']<90).items()))
 return lines,details,summary


def surface_table(lines):
 from fractions import Fraction
 from math import log2
 cells=[[0,0],[0,0]]
 for line in lines:
  words=line.split()
  for a,b in zip(words,words[1:]):cells[int(a.endswith('dy'))][int(b.startswith('q'))]+=1
 total=sum(map(sum,cells));rates=[Fraction(c[1],sum(c)) if sum(c) else None for c in cells];difference=rates[1]-rates[0] if all(x is not None for x in rates) else None;mi=0.0
 if total:
  for i in range(2):
   for j in range(2):
    n=cells[i][j]
    if n:mi+=n/total*log2(n*total/(sum(cells[i])*sum(row[j] for row in cells)))
 def rat(x):return [x.numerator,x.denominator] if x is not None else None
 return dict(cells=cells,boundaries=total,p_q_given_not_dy=rat(rates[0]),p_q_given_dy=rat(rates[1]),risk_difference=rat(difference),mi_bits=mi)
