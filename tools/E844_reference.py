"""Independent raw-fragment/manual-scanner selection, sliding windows and rationals."""
from collections import Counter
from fractions import Fraction as F
from decimal import Decimal as D,localcontext,ROUND_FLOOR,ROUND_CEILING
from math import prod
import gzip,hashlib,unicodedata,xml.etree.ElementTree as ET
from tools import E844_io as io

def scan(text,letters,marks):
 out=[];i=0
 while i<len(text):
  if text[i].isspace():i+=1;continue
  start=i
  while i<len(text) and not text[i].isspace():i+=1
  end=i;a=start;b=end
  while a<b and (unicodedata.category(text[a])[0]=='P' or text[a] in '<>'):a+=1
  while b>a and (unicodedata.category(text[b-1])[0]=='P' or text[b-1] in '<>'):b-=1
  word=''.join(c for c in unicodedata.normalize('NFC',text[a:b]) if c not in marks)
  out.append(dict(ordinal=len(out),eligible=bool(word) and all(c in letters for c in word),normalized_core=word,paragraph_text_start=start,paragraph_text_end=end))
 return out

def fragment(raw,meta,reg):
 assert hashlib.sha256(raw).hexdigest()==meta['source_raw_sha256']
 node=ET.fromstring(b'<w xmlns="http://www.tei-c.org/ns/1.0">'+raw+b'</w>')[0]
 tags={x.tag.rsplit('}',1)[-1] for x in node.iter()};text=''.join(node.itertext())
 choice=bool(tags&{'choice','sic','corr'});flag=any(c in '<>[]' for c in text)
 assert choice==meta['choice_excluded'] and flag==meta['paragraph_literal_notation']
 views=[] if choice else ['INCLUSIVE']
 if not choice and not flag and not meta['paragraph_annotation_ids']:views.append('UNMARKED_PARAGRAPHS')
 assert set(views)==set(meta['view_eligibility'])
 return scan(text,set(reg['letters']),set(reg['removed_marks']))

def actual_selection(reg):
 assert unicodedata.unidata_version==reg['unicode_version']
 roles=io.read('data/metadata/E115_preregistration.json')['books'];assert roles[0]['path']==reg['book_path'] and roles[0]['role']=='FIT'
 with gzip.open(io.local('results/E115/v1/FIT_paragraphs.jsonl.gz'),'rb') as f:ps=[io.decode(x) for x in f]
 ps=[p for p in ps if p['book_path']==reg['book_path']];rows=[]
 # Only exact, already FIT paragraph spans are sought/read, no other book parsed.
 with io.local('data/raw/E111_sources/canon_current.xml').open('rb') as f:
  for view in reg['views']:
   count=0;selected=[]
   for p in ps:
    if view not in p['view_eligibility']:continue
    f.seek(p['source_byte_start']);raw=f.read(p['source_byte_end']-p['source_byte_start']);tokens=fragment(raw,p,reg);chosen=[]
    for x in tokens:
     chosen.append(x);count+=x['eligible']
     if count==reg['quota']:break
    selected.append(dict(metadata=p,chunks=chosen))
    if count==reg['quota']:break
   rows.append(dict(view=view,N=count,quota_met=count==reg['quota'],paragraphs=selected))
 return rows

def parts(sample):
 result=[]
 for paragraph in sample['paragraphs']:
  current=[]
  for row in paragraph['chunks']:
   if row['eligible']:current.append(row)
   else:
    if current:result.append((paragraph['metadata']['path'],current))
    current=[]
  if current:result.append((paragraph['metadata']['path'],current))
 return result

def enclosure(x):
 values=[]
 for rounding in [ROUND_FLOOR,ROUND_CEILING]:
  with localcontext() as c:c.prec=60;c.rounding=rounding;values.append(str(D(x.numerator)/D(x.denominator)))
 return dict(lower=values[0],upper=values[1])

def analyze(sample,r):
 if type(r) is not int or r<2:raise ValueError('run length')
 pieces=parts(sample);counts=Counter();W=0;matches=0;maxrun=0;runs=[];expectation=F(0);N=0
 for path,rows in pieces:
  s=[row['normalized_core'][0] for row in rows];L=len(s);N+=L;cc=Counter(s);counts.update(cc);w=max(L-r+1,0);W+=w
  numerator=w*sum(prod(range(n-r+1,n+1)) if n>=r else 0 for n in cc.values());denominator=prod(range(L-r+1,L+1)) if L>=r else 1
  expectation+=F(numerator,denominator)
  for at in range(w):matches+=len(set(s[at:at+r]))==1
  for at in range(L):
   if at and s[at]==s[at-1]:continue
   end=at+1
   while end<L and s[end]==s[at]:end+=1
   length=end-at;maxrun=max(maxrun,length)
   if length>=r:runs.append(dict(paragraph=path,first_ordinal=rows[at]['ordinal'],last_ordinal=rows[end-1]['ordinal'],length=length,initial_codepoint=ord(s[at]),normalized_token_SHA256=[hashlib.sha256(row['normalized_core'].encode('utf8')).hexdigest() for row in rows[at:end]]))
 iid=F(W*sum(n**r for n in counts.values()),max(N,1)**r)
 return dict(view=sample['view'],N=N,segments=len(pieces),windows=W,initial_counts={str(ord(k)):v for k,v in sorted(counts.items())},maximum_run=maxrun,maximal_qualifying_runs=len(runs),matching_windows=matches,run_records=runs,iid_expected_exact=dict(numerator=str(iid.numerator),denominator=str(iid.denominator)),iid_expected_bounds=enclosure(iid),permutation_expected_bounds=enclosure(expectation),probability_or_p_value=False)
