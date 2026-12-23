"""Fixed length-slot allocation controls; no adjacency or semantic attribution."""
import math,itertools
from collections import Counter,defaultdict
from src.statistics.prequential_cache import checked_token
SCOPES=('physical_group','development_fold')

def checked_slots(slots):
 if not isinstance(slots,(list,tuple)) or not 1<=len(slots)<=100000:raise ValueError('Bounded nonempty slot list required')
 out=[];pages={};groups={};bases={}
 for r in slots:
  if not isinstance(r,dict) or not {'page','folio_group','fold','token','base_nll_bits'}<=set(r):raise ValueError('Exact required slot fields absent')
  word=checked_token(r['token']);page=r['page'];g=r['folio_group'];fold=r['fold'];b=r['base_nll_bits']
  if any(not isinstance(t,str) or not 1<=len(t)<=64 or any(c.isspace() for c in t) for t in (page,g)) or type(fold) is not int or not 0<=fold<=4 or isinstance(b,bool) or not isinstance(b,(float,int)) or not math.isfinite(b) or not 0<=b<=10000:raise ValueError('Bounded literal identifiers, fold and base required')
  if page in pages and pages[page]!=(g,fold) or g in groups and groups[g]!=fold or (fold,word) in bases and bases[fold,word]!=b:raise ValueError('Frozen page/group/fold/base consistency required')
  pages[page]=(g,fold);groups[g]=fold;bases[fold,word]=b;out.append(dict(page=page,folio_group=g,fold=fold,token=word,base_nll_bits=float(b)))
 return out

def allocation_groups(slots,scope):
 if scope not in SCOPES:raise ValueError('Registered allocation scope required')
 groups=defaultdict(list)
 for i,r in enumerate(slots):groups[(r['folio_group'] if scope=='physical_group' else r['fold'],len(r['token']))].append(i)
 return list(groups.values())

def shuffled_indices(slots,scope,rng):
 index=list(range(len(slots)))
 for bucket in allocation_groups(slots,scope):
  donors=list(bucket);rng.shuffle(donors)
  for i,j in zip(bucket,donors):index[i]=j
 return index

def check_indices(slots,index,scope=None):
 if not isinstance(index,(list,tuple)) or len(index)!=len(slots) or any(type(j) is not int for j in index) or sorted(index)!=list(range(len(slots))):raise ValueError('Every donor exactly once required')
 for i,j in enumerate(index):
  a,b=slots[i],slots[j]
  if len(a['token'])!=len(b['token']) or a['fold']!=b['fold'] or scope=='physical_group' and a['folio_group']!=b['folio_group']:raise ValueError('Donors must preserve registered stratum and supplied length')
 if scope is not None and scope not in SCOPES:raise ValueError('Unknown allocation scope')

class CountAllocationScorer:
 def __init__(self,slots):
  self.slots=checked_slots(slots);self.pages={};self.denominator=defaultdict(float);sizes=Counter((r['page'],len(r['token'])) for r in self.slots);wordcounts=Counter((r['fold'],r['token']) for r in self.slots);self.factors={}
  for (page,L),N in sizes.items():self.denominator[page]+=math.fsum(math.log2(20+j) for j in range(N))
  for r in self.slots:self.pages[r['page']]=(r['folio_group'],r['fold'])
  base={(r['fold'],r['token']):r['base_nll_bits'] for r in self.slots}
  for key,N in wordcounts.items():
   b=base[key];v=[0.];total=0.;correction=0.
   for n in range(1,N+1):
    term=b-math.log2(20) if n==1 else -math.log2(n-1)-math.log1p(20/(n-1)*2**-b)/math.log(2)
    adjusted=term-correction;next_total=total+adjusted;correction=(next_total-total)-adjusted;total=next_total;v.append(total)
   self.factors[key]=v
  self.characters=Counter()
  for r in self.slots:self.characters[r['page']]+=len(r['token'])
 def score(self,index=None,scope=None):
  if index is None:index=list(range(len(self.slots)))
  check_indices(self.slots,index,scope);counts=Counter((self.slots[i]['page'],self.slots[j]['token']) for i,j in enumerate(index));pieces=defaultdict(list)
  for (page,word),n in counts.items():pieces[page].append(self.factors[self.pages[page][1],word][n])
  pagebits={page:math.fsum([self.denominator[page]]+pieces[page]) for page in self.pages};groupbits=defaultdict(list);groupchars=Counter()
  for page,bits in pagebits.items():g=self.pages[page][0];groupbits[g].append(bits);groupchars[g]+=self.characters[page]
  groupbpc={g:math.fsum(bits)/groupchars[g] for g,bits in groupbits.items()};return dict(page_nll_bits=pagebits,folio_bits_per_character=groupbpc,folio_weighted_bits=math.fsum(groupbpc.values())/len(groupbpc),character_weighted_bits=math.fsum(pagebits.values())/sum(self.characters.values()))

def unique_binary_allocations(slots,scope,limit=10000):
 groups=allocation_groups(slots,scope);choices=[];total=1
 for bucket in groups:
  words=sorted({slots[i]['token'] for i in bucket})
  if len(words)>2:raise ValueError('Exact qualification enumerator is binary only')
  a=words[0];first=[i for i in bucket if slots[i]['token']==a];second=[i for i in bucket if slots[i]['token']!=a];count=math.comb(len(bucket),len(first));total*=count
  if total>limit:raise ValueError('Exact enumeration bound exceeded')
  options=[]
  for positions in itertools.combinations(bucket,len(first)):
   chosen=set(positions);A=iter(first);B=iter(second);options.append([(i,next(A) if i in chosen else next(B)) for i in bucket])
  choices.append(options)
 for choice in itertools.product(*choices):
  index=list(range(len(slots)))
  for bucket in choice:
   for i,j in bucket:index[i]=j
  yield index

