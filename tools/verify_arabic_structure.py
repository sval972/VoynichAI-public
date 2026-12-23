from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,re,hashlib,xml.parsers.expat as X,xml.etree.ElementTree as E
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=ROOT/'results/E111/v1';reg=load('data/metadata/E111_preregistration.json')
assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
b=Path('data/raw/E085_sources/openiti_qanun.txt').read_bytes();s=b.decode('utf-8');lines=load(OUT/'line_spans.json');pieces=b.splitlines(keepends=True);assert len(pieces)==len(lines);offset=chars=0;kinds=Counter()
for i,(piece,r) in enumerate(zip(pieces,lines),1):
 t=piece.decode('utf-8');kind='metadata' if piece.startswith(b'#META#') else 'paragraph' if piece.startswith(b'# ') else 'continuation' if piece.startswith(b'~~') else 'blank' if not piece.strip() else 'other'
 assert r==dict(line=i,char_start=chars,char_end=chars+len(t),byte_start=offset,byte_end=offset+len(piece),kind=kind);offset+=len(piece);chars+=len(t);kinds[kind]+=1
assert offset==len(b);starts=[m.start() for m in re.finditer(rb'(?m)^# ',b)];blocks=load(OUT/'paragraph_spans.json');assert len(starts)==len(blocks)==5922
old=load('results/E085/v1/openiti_structure.json')['records'];assert len(old)==len(blocks)
for i,(r,o) in enumerate(zip(blocks,old)):
 end=starts[i+1] if i+1<len(starts) else len(b);assert (r['byte_start'],r['byte_end'])==(starts[i],end) and hashlib.sha256(b[starts[i]:end]).hexdigest()==r['sha256'];assert r['char_start']==o['char_start'] and r['char_end']==o['char_end']
mm=list(re.finditer(r'(?m)^#.*الكتاب[^\n]*',s));samples=load(OUT/'samples.json');assert len(mm)==17 and len(samples)==12
for m,r in zip(mm[:6]+mm[-6:],samples):
 assert r['char_start']==m.start() and r['text']==m.group()[:150] and b[r['byte_start']:r['byte_end']].decode()==r['text'];assert hashlib.sha256(b[r['byte_start']:r['byte_end']]).hexdigest()==r['sha256']
summary=load(OUT/'local_summary.json');assert summary['line_kinds']==dict(kinds) and summary['bytes']==len(b) and summary['characters']==len(s) and summary['prefix_bytes']==starts[0]
assert summary['named_heading_lines']==len(re.findall(rb'(?m)^###\s*\|',b))==0
for k,pattern in [('angle_spans',r'<[^>]+>'),('square_spans',r'\[[^\]]*\]')]:assert summary[k]==len(re.findall(pattern,s))
for k,t in [('page_marker_count','PageV'),('continuation_marker_count','~~')]:assert summary[k]==s.count(t)
html=Path('data/raw/E085_sources/alcorpus_identity.html').read_text(encoding='utf-8');hrefs=re.findall(r'<a\b[^>]*\bhref="([^"]+)"',html);assert hrefs==load(OUT/'links.json') and len(hrefs)==3129
rows=load(OUT/'xml_nodes.json');by={r['path']:r for r in rows};assert len(by)==len(rows)==9172
stack=[];allcounts=Counter();books={};bodychars=Counter();matched=set()
def norm(s):return '{'+s if '}' in s else s
def begin(name,attrs):
 tag=name.rsplit('}',1)[-1];allcounts[tag]+=1
 if stack:
  par=stack[-1];par['children'][tag]+=1;path=par['path']+'/'+tag+'['+str(par['children'][tag])+']';parent=par['path'];book=par['book'];inbody=par['inbody'] or tag=='body'
 else:path='/TEI[1]';parent=None;book=None;inbody=False
 if tag=='div' and attrs.get('type')=='book':
  assert parent=='/TEI[1]/text[1]/body[1]';book=len(books)+1;books[book]=dict(book=book,attributes={norm(k):v for k,v in attrs.items()},tag_counts=Counter(),direct_children=0)
 if book:books[book]['tag_counts'][tag]+=1
 if stack and stack[-1]['tag']=='div' and stack[-1]['attrs'].get('type')=='book':books[book]['direct_children']+=1
 stack.append(dict(tag=tag,path=path,parent=parent,attrs={norm(k):v for k,v in attrs.items()},book=book,inbody=inbody,children=Counter(),hash=hashlib.sha256(),n=0))
def data(t):
 raw=t.encode('utf-8')
 for f in stack:
  if f['path'] in by:f['hash'].update(raw);f['n']+=len(t)
 if stack and stack[-1]['inbody']:
  for c in '<>[]':bodychars[c]+=t.count(c)
def end(name):
 f=stack.pop()
 if f['path'] in by:
  assert by[f['path']]==dict(path=f['path'],parent=f['parent'],tag=f['tag'],attributes=f['attrs'],book=f['book'],decoded_characters=f['n'],decoded_text_sha256=f['hash'].hexdigest());matched.add(f['path'])
p=X.ParserCreate(namespace_separator='}');p.StartElementHandler=begin;p.CharacterDataHandler=data;p.EndElementHandler=end;p.ExternalEntityRefHandler=lambda *args:0
p.Parse(Path('data/raw/E111_sources/canon_current.xml').read_bytes(),True);assert len(matched)==9172 and not stack
xs=load(OUT/'xml_summary.json');assert xs['tag_counts']==dict(allcounts) and xs['books']==list(books.values());assert xs['literal_angle_characters']==dict(left=bodychars['<'],right=bodychars['>']) and xs['literal_square_characters']==dict(left=bodychars['['],right=bodychars[']'])
assert xs['metadata']['version']=='0.4.0' and xs['old_version']=='0.2.0'
assert xs['metadata']['licence']['target']=='https://creativecommons.org/licenses/by-sa/4.0/'
dd=load(OUT/'downloads.json');assert len(dd)==2<=reg['limits']['http_attempts'];assert sum(d['bytes'] for d in dd)<=reg['limits']['total_bytes']
for d in dd:assert sha(d['path'])==d['sha256'] and Path(d['path']).stat().st_size==d['bytes']<=reg['limits']['per_file_bytes']
assert [d['status'] for d in dd]==[200,404]
assert 'Ran 8 tests' in (OUT/'tests.txt').read_text(encoding='utf-8-sig') and 'OK' in (OUT/'tests.txt').read_text(encoding='utf-8-sig')
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),raw_line_spans=len(lines),paragraph_spans=5922,selected_samples=12,xml_nodes=9172,explicit_books=5,tests=8,http_attempts=2,downloaded_bytes=sum(d['bytes'] for d in dd),prior_unique_hash_checks=len(prior),main_holdout_used=False,limitations='Expat callback reconstruction independently checks ElementTree traversal but both use the Expat parsing engine. No cross-version paragraph alignment or editorial interpretation certified.'));print(load(OUT/'validation.json'))
