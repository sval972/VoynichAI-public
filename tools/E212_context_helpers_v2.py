"""E212 frozen source-prefix, odds and original encoder controls.
Greshko2025 DOI10.1080/01611194.2025.2566408; original licenses retained."""
from hashlib import sha256
from collections import Counter
from fractions import Fraction
import random
from src.statistics.naibbe_table_audit import ACTIVE
from src.statistics.naibbe_source_paths import encoder_env
from tools.E205_codebook_helpers import source_books
from src.statistics.context_reading_graph import ContextReadingGraph
LETTERS=''.join(ACTIVE)
def seed(s):return int(sha256(s.encode()).hexdigest(),16)
def normalize23(s):
 if not isinstance(s,str) or set(s)-set('abcdefghijklmnopqrstuvwxyz'):raise ValueError('E087 ASCII26 only')
 return s.replace('w','uu').replace('j','i').replace('k','c')
def group_roles(groups,lang):
 ids=[g['group'] for g in groups if g['language']==lang and g['usage']=='fit' and not(lang=='LA' and g['group']=='16')]
 if len(ids)!=len(set(ids)) or len(ids)<4:raise ValueError('distinct groups')
 ids=sorted(ids,key=lambda g:(sha256(('E212|'+lang+'|'+g).encode()).hexdigest(),g));n=3*len(ids)//4
 return dict(language=lang,context_fit=ids[:n],message_probe=ids[n:],selected_probe_groups=ids[n:n+12],excluded_public_group='16' if lang=='LA' else None)
def paragraph(row):
 chosen=[s for s in row['spans'] if s.get('kind')=='word' and s.get('eligible')]
 text=normalize23(''.join(s['target'] for s in chosen))
 ids=[s['token_id'] for s in chosen]
 return text,ids
def counts(paragraphs):
 uni=Counter({c:0 for c in LETTERS});pairs=Counter({a+b:0 for a in LETTERS for b in LETTERS})
 for s in paragraphs:
  if set(s)-set(LETTERS):raise ValueError('canonical23')
  uni.update(s);pairs.update(a+b for a,b in zip(s,s[1:]))
 return dict(total=sum(uni.values()),unigrams=dict(sorted(uni.items())),pairs=dict(sorted(pairs.items())),paragraphs=len(paragraphs))
def odds(c,kind):
 if kind not in ('uniform','unigram','bigram'):raise ValueError('score kind')
 n=c['total'];u=c['unigrams'];b=c['pairs']
 if n!=sum(u.values()) or set(u)!=set(LETTERS) or set(b)!={a+d for a in LETTERS for d in LETTERS}:raise ValueError('count coverage')
 if any(type(v)is not int or v<0 for v in [n,*u.values(),*b.values()]):raise ValueError('nonnegative integer counts')
 start={a:Fraction(1) if kind=='uniform' else Fraction(23*(u[a]+1),n+23) for a in LETTERS}
 transition={(a,d):Fraction(1) if kind=='uniform' else start[d] if kind=='unigram' else Fraction(23*(b[a+d]+1),sum(b[a+x] for x in LETTERS)+23) for a in LETTERS for d in LETTERS}
 return start,transition
class TracedRandom:
 def __init__(self,n):self.rng=random.Random(n);self.trace=[]
 def random(self):
  v=self.rng.random();self.trace.append(dict(operation='random',value=v));return v
 def shuffle(self,a):
  before=list(a);self.rng.shuffle(a);self.trace.append(dict(operation='shuffle',before=before,after=list(a)))
def env(version,rng,rows):
 if version not in ('v1','v2'):raise ValueError('source version')
 e=encoder_env('data/raw/LR007_naibbe/v2_sources/'+('06_naibbe.py' if version=='v1' else '07_naibbe_v2.py'),rng)
 assert e['RESPACING']==17 and e['UNAMBIGUOUS'] and e['SPACE_REMOVAL_RATE']==.03 and e['USE_78_CARD_DECK']==(version=='v2')
 assert e['MAX_BIGRAM_RETRIES']==10000 if version=='v2' else 'MAX_BIGRAM_RETRIES' not in e
 mapping={x['code']:x['glyphs'] for x in rows};e['placeholder_to_glyph']=mapping;e['unigram_glyphs']={x['glyphs'] for x in rows if x['code'].startswith('unigram_')}
 if version=='v2':e['bigram_catalog']=e['build_bigram_catalog'](e['ALPHABET'],e['TABLES'],mapping)
 return e
def exact_distance(a,b):
 row=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  q=[i]
  for j,y in enumerate(b,1):q.append(min(q[-1]+1,row[j]+1,row[j-1]+(x!=y)))
  row=q
 return row[-1]
