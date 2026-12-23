"""Producer uses frozen chunk offsets and Expat character callbacks."""
import hashlib,xml.parsers.expat as expat,json
from tools import E845_io as io

def decode_text(raw):
 data=[];p=expat.ParserCreate();p.CharacterDataHandler=data.append
 p.Parse(b'<w xmlns="http://www.tei-c.org/ns/1.0">'+raw+b'</w>',True)
 return ''.join(data)

def extract(reg,samples,reader):
 result=[];seen=set();total=0
 for ordinal,run in enumerate(reg['locations']):
  key=(run['paragraph'],run['first_ordinal'],run['last_ordinal']);assert key not in seen;seen.add(key)
  sample=next(x['sample'] for x in samples if x['sample']['view']==run['views'][0]);part=next(x for x in sample['paragraphs'] if x['metadata']['path']==run['paragraph']);meta=part['metadata'];assert meta['book_path']==reg['book_path'] and sample['quota_met']
  raw=reader(meta);assert hashlib.sha256(raw).hexdigest()==meta['source_raw_sha256'];text=decode_text(raw);rows=part['chunks'];assert [x['ordinal'] for x in rows]==list(range(rows[0]['ordinal'],rows[-1]['ordinal']+1))
  start=max(rows[0]['ordinal'],run['first_ordinal']-reg['context_each_side']);end=min(rows[-1]['ordinal'],run['last_ordinal']+reg['context_each_side']);chosen=[x for x in rows if start<=x['ordinal']<=end];tokens=[]
  for row in chosen:
   a=row['paragraph_text_start'];b=row['paragraph_text_end'];assert 0<=a<b<=len(text);tokens.append(dict(**row,surface=text[a:b],in_run=run['first_ordinal']<=row['ordinal']<=run['last_ordinal']))
  rr=[x for x in tokens if x['in_run']];assert len(rr)==run['length'] and all(x['eligible'] and ord(x['normalized_core'][0])==run['initial_codepoint'] for x in rr)
  assert [hashlib.sha256(x['normalized_core'].encode()).hexdigest() for x in rr]==run['normalized_token_SHA256']
  result.append(dict(ordinal=ordinal,location=run,metadata=meta,anchor_view=sample['view'],text_SHA256=hashlib.sha256(text.encode()).hexdigest(),first_context_ordinal=start,last_context_ordinal=end,tokens=tokens,distinct_normalized_words_in_run=len({x['normalized_core'] for x in rr}),dependency_visible_hash_check=True));total+=len(tokens)
 if total>reg['max_tokens']:raise ValueError('context token budget exceeded')
 return result

def display(rows,limit):
 lines=['E845 — fixed Arabic medical-source contexts; token order follows original ordinal.','* marks the qualifying run. Literal electronic surfaces; no translation.']
 for row in rows:
  run=row['location'];lines.append(f"CONTEXT {row['ordinal']} {row['anchor_view']} initial U+{run['initial_codepoint']:04X}; run {run['first_ordinal']}..{run['last_ordinal']}.")
  lines.append(' | '.join(str(t['ordinal'])+('*' if t['in_run'] else '')+': '+t['surface']+(' [rejected]' if not t['eligible'] else '') for t in row['tokens']))
 value='\n'.join(lines)+'\n';io.scalar(value)
 if len(value)>limit:raise ValueError('display scalar budget exceeded')
 return value

def inputs(reg):
 if reg.get('SYNTHETIC'):
  bundle=io.read(reg['bundle_path']);assert bundle['SYNTHETIC'];samples=bundle['samples'];source=bundle['source_path']
 else:samples=io.read('results/E844/v1/run/producer/complete.json')['rows'];source='data/raw/E111_sources/canon_current.xml'
 return samples,source

def actual(reg):
 samples,source=inputs(reg)
 with io.local(source).open('rb') as f:
  def reader(meta):f.seek(meta['source_byte_start']);return f.read(meta['source_byte_end']-meta['source_byte_start'])
  return extract(reg,samples,reader)
