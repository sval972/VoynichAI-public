"""E015 fixed four-word windows and reversible unit statistics."""
from collections import Counter
import hashlib,json,math,unicodedata
from src.statistics.development_models import seeded
from src.statistics.variant_placement import quantile

def canonical(value):return json.dumps(value,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode('utf-8')
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def mark_units(token):
 units=[]
 for ch in token:
  if unicodedata.category(ch).startswith('M') and units:units[-1]+=ch
  else:units.append(ch)
 assert ''.join(units)==token
 return units

def windows(segments):
 out=[];tails=0
 for segment in segments:
  content=segment['content'];tails+=len(content)%4
  for start in range(0,len(content)-3,4):
   out.append({'segment_id':segment['segment_id'],'group_id':segment['group_id'],'start':start,'content':content[start:start+4]})
 support={'source_segments':len(segments),'source_tokens':sum(len(s['content']) for s in segments),'candidate_windows':len(out),'candidate_tokens':len(out)*4,'tail_tokens':tails,'source_groups_with_windows':len({w['group_id'] for w in out})}
 support['pass']=len(out)>=256 and support['source_groups_with_windows']>=10
 return out,support,digest(out)

def sample_indices(size,fingerprint,budget,rep):
 if budget>size:raise ValueError('Insufficient candidate windows')
 return sorted(seeded('E015-sample-v1',fingerprint,budget,rep).sample(range(size),budget))

def H(counts):
 n=sum(counts.values());return -math.fsum(v/n*math.log2(v/n) for v in counts.values()) if n else None

def token_statistics(forms,units):
 assert len(forms)==len(units) and all(units)
 words=Counter(forms);unigram=Counter(u for word in units for u in word);pairs=Counter(p for word in units for p in zip(word,word[1:]));left=Counter()
 for (a,b),n in pairs.items():left[a]+=n
 total=sum(unigram.values());npairs=sum(pairs.values());conditional=math.fsum(n/npairs*math.log2(left[a]/n) for (a,b),n in pairs.items()) if npairs else None
 return {'tokens':len(forms),'units':total,'mean_units':total/len(forms),'distinct_tokens':len(words),'distinct_fraction':len(words)/len(forms),'unigram_entropy_bits':H(unigram),'within_pairs':npairs,'within_conditional_entropy_bits':conditional,
 'counts':{'tokens_sha256':sorted([[hashlib.sha256(w.encode()).hexdigest(),n] for w,n in words.items()]),'units':[[u,n] for u,n in sorted(unigram.items())],'within_pairs':[[a,b,n] for (a,b),n in sorted(pairs.items())]}}

def aggregate(values):
 return {'mean':math.fsum(values)/len(values),'minimum':min(values),'maximum':max(values),'q025':quantile(values,.025),'q975':quantile(values,.975),'samples':len(values)}
