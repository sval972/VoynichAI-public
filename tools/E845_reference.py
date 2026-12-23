"""Reference re-scans raw fragment text and checks frozen selection independently."""
import hashlib,xml.etree.ElementTree as ET
from tools import E845_io as io
from tools.E844_reference import scan

def extract(reg,samples,reader,reading):
 output=[];identities=[]
 for number in range(len(reg['locations'])):
  r=reg['locations'][number];identity=(r['paragraph'],r['first_ordinal'],r['last_ordinal']);assert identity not in identities;identities.append(identity)
  anchor=r['views'][0];matches=[p for v in samples if v['sample']['view']==anchor for p in v['sample']['paragraphs'] if p['metadata']['path']==r['paragraph']];assert len(matches)==1;selected=matches[0];m=selected['metadata'];assert m['book_path']==reg['book_path'] and anchor in m['view_eligibility']
  raw=reader(m);assert hashlib.sha256(raw).hexdigest()==m['source_raw_sha256'];element=ET.fromstring(b'<w xmlns="http://www.tei-c.org/ns/1.0">'+raw+b'</w>')[0];text=''.join(element.itertext());allrows=scan(text,set(reading['letters']),set(reading['removed_marks']))
  original=selected['chunks'];assert original and [x['ordinal'] for x in original]==list(range(original[0]['ordinal'],original[-1]['ordinal']+1))
  assert [allrows[x['ordinal']] for x in original]==original
  lower=max(r['first_ordinal']-reg['context_each_side'],original[0]['ordinal']);upper=min(r['last_ordinal']+reg['context_each_side'],original[-1]['ordinal']);tokens=[]
  for j in range(lower,upper+1):
   x=allrows[j];tokens.append({**x,'surface':text[x['paragraph_text_start']:x['paragraph_text_end']],'in_run':r['first_ordinal']<=j<=r['last_ordinal']})
  words=[allrows[j]['normalized_core'] for j in range(r['first_ordinal'],r['last_ordinal']+1)];assert len(words)==r['length'] and all(word and ord(word[0])==r['initial_codepoint'] for word in words) and [hashlib.sha256(word.encode()).hexdigest() for word in words]==r['normalized_token_SHA256']
  output.append(dict(ordinal=number,location=r,metadata=m,anchor_view=anchor,text_SHA256=hashlib.sha256(text.encode()).hexdigest(),first_context_ordinal=lower,last_context_ordinal=upper,tokens=tokens,distinct_normalized_words_in_run=len(set(words)),dependency_visible_hash_check=True))
 assert sum(len(x['tokens']) for x in output)<=reg['max_tokens']
 return output

def actual(reg):
 if reg.get('SYNTHETIC'):
  b=io.read(reg['bundle_path']);assert b['SYNTHETIC'];samples=b['samples'];source=b['source_path'];reading=b['reading']
 else:
  samples=io.read('results/E844/v1/run/producer/complete.json')['rows'];source='data/raw/E111_sources/canon_current.xml';reading=io.read('data/metadata/E844_preregistration.json')
 with io.local(source).open('rb') as f:
  def reader(m):f.seek(m['source_byte_start']);return f.read(m['source_byte_end']-m['source_byte_start'])
  return extract(reg,samples,reader,reading)
