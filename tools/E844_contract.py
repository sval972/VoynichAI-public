"""Producer: unchanged existing ledger, grouped runs, decimal expectations."""
from collections import Counter
from itertools import groupby
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import gzip,re,json,hashlib,unicodedata
from tools import E844_io as io

BOOK_PREFIX=re.compile(rb'^\s*\{\s*"paragraph"\s*:\s*("(?:\\.|[^"\\])*")\s*,\s*"book_path"\s*:\s*("(?:\\.|[^"\\])*")\s*[,}]')
def target_row(raw,book,active_ids=None):
 m=BOOK_PREFIX.match(raw)
 if m is None:raise ValueError('unqualified chunk schema')
 # Decode only the metadata string before deciding whether to decode lexical fields.
 return io.decode(raw) if io.decode(m[2])==book and (active_ids is None or io.decode(m[1]) in active_ids) else None

def metadata(reg):
 assert unicodedata.unidata_version==reg['unicode_version']
 roles=io.read('data/metadata/E115_preregistration.json')['books']
 assert roles[0]['path']==reg['book_path'] and roles[0]['role']=='FIT'
 with gzip.open(io.local('results/E115/v1/FIT_paragraphs.jsonl.gz'),'rb') as f:rows=[io.decode(line) for line in f]
 return [x for x in rows if x['book_path']==reg['book_path']]

def choose(paragraphs,chunk_groups,reg):
 """Keep selected and rejected rows through the exact per-view token quota."""
 out=[]
 for view in reg['views']:
  n=0;selected=[]
  for p,rows in zip(paragraphs,chunk_groups):
   if p['book_path']!=reg['book_path']:raise ValueError('wrong book role')
   if view not in p['view_eligibility']:continue
   chosen=[]
   for row in rows:
    assert row['paragraph']==p['path'] and row['book_path']==p['book_path']
    chosen.append(dict(ordinal=row['ordinal'],eligible=row['eligible'],normalized_core=row['normalized_core'],paragraph_text_start=row['paragraph_text_start'],paragraph_text_end=row['paragraph_text_end']))
    n+=bool(row['eligible'])
    if n==reg['quota']:break
   selected.append(dict(metadata=p,chunks=chosen))
   if n==reg['quota']:break
  out.append(dict(view=view,N=n,quota_met=n==reg['quota'],paragraphs=selected))
 return out

def actual_selection(reg):
 ps=metadata(reg);byid={p['path']:p for p in ps};groups={p['path']:[] for p in ps};counts={v:0 for v in reg['views']};active={p['path'] for p in ps if any(v in p['view_eligibility'] for v in reg['views'])}
 # Only book3 lexical JSON is decoded, all other FIT books are metadata filtered.
 with gzip.open(io.local('results/E115/v1/FIT_chunks.jsonl.gz'),'rb') as f:
  for raw in f:
   row=target_row(raw,reg['book_path'],active)
   if row is not None:
    assert row['paragraph'] in byid;groups[row['paragraph']].append(row)
    for v in reg['views']:
     if counts[v]<reg['quota'] and v in byid[row['paragraph']]['view_eligibility']:
      counts[v]+=bool(row['eligible'])
      if counts[v]==reg['quota']:active={p['path'] for p in ps if any(counts[k]<reg['quota'] and k in p['view_eligibility'] for k in reg['views'])}
    if all(n==reg['quota'] for n in counts.values()):break
 return choose(ps,[groups[p['path']] for p in ps],reg)

def segments(sample):
 out=[]
 for p in sample['paragraphs']:
  run=[]
  for x in p['chunks']:
   if x['eligible']:run.append(x)
   elif run:out.append((p['metadata']['path'],run));run=[]
  if run:out.append((p['metadata']['path'],run))
 return out

def falling(n,r):
 z=1
 for j in range(r):z*=max(n-j,0)
 return z

def analyze(sample,r):
 if type(r) is not int or r<2:raise ValueError('run length')
 ss=segments(sample);counts=Counter();runs=[];windows=0;maximum=0;Ltotal=0
 with localcontext() as ctx:
  ctx.prec=80;perm=D(0)
  for path,rows in ss:
   chars=[x['normalized_core'][0] for x in rows];L=len(chars);Ltotal+=L;local=Counter(chars);counts.update(chars);W=max(L-r+1,0);windows+=W
   if W:perm+=D(W*sum(falling(c,r) for c in local.values()))/D(falling(L,r))
   at=0
   for initial,group in groupby(chars):
    length=sum(1 for _ in group);maximum=max(maximum,length)
    if length>=r:
     chosen=rows[at:at+length];runs.append(dict(paragraph=path,first_ordinal=chosen[0]['ordinal'],last_ordinal=chosen[-1]['ordinal'],length=length,initial_codepoint=ord(initial),normalized_token_SHA256=[hashlib.sha256(x['normalized_core'].encode('utf8')).hexdigest() for x in chosen]))
    at+=length
  assert Ltotal==sample['N'];iid=F(windows*sum(c**r for c in counts.values()),max(Ltotal,1)**r)
  point=D(iid.numerator)/D(iid.denominator)
 return dict(view=sample['view'],N=Ltotal,segments=len(ss),windows=windows,initial_counts={str(ord(k)):v for k,v in sorted(counts.items())},maximum_run=maximum,maximal_qualifying_runs=len(runs),matching_windows=sum(x['length']-r+1 for x in runs),run_records=runs,iid_expected_exact=dict(numerator=str(iid.numerator),denominator=str(iid.denominator)),iid_expected_point=str(point),permutation_expected_point=str(perm),probability_or_p_value=False)
