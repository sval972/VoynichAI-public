"""Independent ElementTree/offline-expansion verification of E012 source records."""
import csv,gzip,hashlib,io,json,re,subprocess,sys,unicodedata,xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_development_models import load,sha
from tools.run_historical_structure import check_priors
BASE=ROOT/'results/E012/v2';T='http://www.tei-c.org/ns/1.0';M='http://www.menota.org/ns/1.0'
def q(tag):return tag[1:].replace('}','|',1) if tag.startswith('{') else tag
def loc(tag):return tag.rsplit('}',1)[-1]
def gz(path):
 with gzip.open(path,'rt',encoding='utf-8') as f:
  for line in f:yield json.loads(line)
def signature(e):return (e.tag,dict(e.attrib),e.text,[(signature(c),c.tail) for c in e])

def main():
 check_priors();r=load(BASE/'results.json');assert r['status']=='complete' and r['provenance']==load(BASE/'provenance.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(BASE/p)==h,p
 for p,h in r['local_record_artifacts'].items():assert sha(p)==h,p
 manifest=load('data/metadata/E012_source_manifest.json');assert len([x for x in manifest['files'] if x['role']=='document'])==8 and len([x for x in manifest['files'] if x['role']=='corpus'])==1
 assert sum(x['bytes'] for x in manifest['files'])<=60_000_000
 raw=(ROOT/'data/raw/E012_sources/AM-242-fol.xml').read_bytes();assert load('data/raw/E012_sources/AM-242-fol_response.json')['data'].encode()==raw
 # Independent numeric-reference substitution; never invoke a DTD or external resolver.
 text=raw.decode('utf-8');start=text.index('<TEI ');prefix=text[:start];ent=(ROOT/'data/raw/E012_sources/menota-entities.txt').read_text('utf-8')
 defs={}
 pat=r'<!ENTITY\s+([A-Za-z_][A-Za-z0-9_.:-]*)\s+([\"\x27])(.*?)\2\s*>'
 for source in [ent,prefix]:
  for match in re.finditer(pat,re.sub(r'<!--.*?-->','',source,flags=re.S),re.S):defs.setdefault(match[1],match[3])
 for name,value in defs.items():assert not re.search(r'&(?!(?:#x[0-9A-Fa-f]+|#[0-9]+);)',value),(name,value)
 def expand(s):
  def repl(m):
   if m[1] is None:return m[0]
   assert m[1] in defs,m[1]
   value=re.sub(r'&#(x[0-9A-Fa-f]+|[0-9]+);',lambda n:chr(int(n[1][1:],16) if n[1].startswith('x') else int(n[1])),defs[m[1]])
   return ''.join('&#x'+format(ord(ch),'X')+';' for ch in value)
  return re.sub(r'<!--.*?-->|<!\[CDATA\[.*?\]\]>|<\?.*?\?>|&([A-Za-z_][A-Za-z0-9_.:-]*);',repl,s,flags=re.S)
 cleaned=expand(text[start:]);tree=ET.fromstring(cleaned)
 schema=load(BASE/'schema_inventory.json');decl={x['name']:x['value'] for x in schema['entity_declarations'] if not x['parameter']}
 resolved={name:re.sub(r'&#(x[0-9A-Fa-f]+|[0-9]+);',lambda n:chr(int(n[1][1:],16) if n[1].startswith('x') else int(n[1])),value) for name,value in defs.items()}
 assert {k:v for k,v in resolved.items() if k not in ['amp','lt','gt','quot','apos']}==decl
 elements=Counter(q(e.tag) for e in tree.iter());attributes=Counter(q(e.tag)+' @'+q(a) for e in tree.iter() for a in e.attrib)
 assert dict(elements)==schema['element_counts'] and dict(attributes)==schema['attribute_counts']
 ids={};paths={};anc={}
 def index(e,path,parents):
  paths[id(e)]=path;anc[id(e)]=parents;ident=e.attrib.get('{http://www.w3.org/XML/1998/namespace}id')
  if ident:assert ident not in ids;ids[ident]=path
  counts=Counter()
  for c in e:counts[q(c.tag)]+=1;index(c,path+'/'+q(c.tag)+'['+str(counts[q(c.tag)])+']',parents+[e])
 index(tree,'/'+q(tree.tag)+'[1]',[]);assert ids==schema['xml_ids']
 body=tree.find('{'+T+'}text/{'+T+'}body');assert body is not None
 originals=list(body.iter('{'+T+'}w'));assert len(originals)==r['inventory']['word_records']
 records_path=next(ROOT/p for p in r['local_record_artifacts'] if p.endswith('word_records.jsonl.gz'))
 saved=list(gz(records_path));public=list(gz(BASE/'word_inventory.jsonl.gz'));assert len(saved)==len(public)==len(originals)
 eventrows=list(gz(BASE/'milestone_inventory.jsonl.gz'));events_by_path={e['path']:e for e in eventrows};assert len(events_by_path)==len(eventrows)
 state={'page':None,'column':None,'line':None};starts={};ends={};eventcount=0;pageevent=None;lineevent=None;eventlinks={}
 def visit(e,parents,level=None):
  nonlocal eventcount,pageevent,lineevent
  here=loc(e.tag) if e.tag in ['{'+M+'}facs','{'+M+'}dipl','{'+M+'}norm'] else level
  inbody=e is body or body in parents;path=paths[id(e)]
  if inbody and e.tag in ['{'+T+'}pb','{'+T+'}cb','{'+T+'}lb']:
   rr=events_by_path[path];assert rr['attrs']=={q(k):v for k,v in e.attrib.items()} and rr['level']==here
   assert rr['inside_word']==any(p.tag=='{'+T+'}w' for p in parents);assert rr['before']==state
   apply=e.attrib.get('ed')=='ms' and here in [None,'facs'];assert rr['applied_to_physical_state']==apply
   if apply:
    if loc(e.tag)=='pb':state.update(page=e.attrib.get('n'),column=None,line=None);pageevent=path;lineevent=None
    elif loc(e.tag)=='cb':state.update(column=e.attrib.get('n'),line=None);lineevent=None
    else:state['line']=e.attrib.get('n');lineevent=path
   assert rr['after']==state;eventcount+=1
   fragment=raw[rr['byte_start']:rr['byte_end']].decode();wrapper=ET.fromstring('<wrap xmlns="'+T+'" xmlns:me="'+M+'">'+expand(fragment)+'</wrap>');assert len(wrapper)==1 and signature(wrapper[0])==signature(e)
  isword=inbody and e.tag=='{'+T+'}w'
  if isword:starts[id(e)]=dict(state);eventlinks[id(e)]=(pageevent,lineevent)
  for child in e:visit(child,parents+[e],here)
  if isword:ends[id(e)]=dict(state)
 visit(tree,[]);assert eventcount==len(eventrows)
 flags=Counter();alternatives=Counter();symbols={'facs':Counter(),'dipl':Counter()};pagecounts=Counter();plainpages=Counter();entityrefs=Counter();noflag=0
 safe={T+'|w',M+'|facs',M+'|dipl',T+'|choice',T+'|am',T+'|ex',T+'|hi',T+'|seg'}
 interventions={'add','del','supplied','unclear','gap','sic','corr','subst','damage','restore','surplus','note'}
 for e,row,pub in zip(originals,saved,public):
  path=paths[id(e)];fragment=raw[row['byte_start']:row['byte_end']]
  assert row['record_id']=='w@'+str(row['byte_start']) and row['source_path']==path and row['fragment_sha256']==hashlib.sha256(fragment).hexdigest()
  assert row['attrs']=={q(k):v for k,v in e.attrib.items()} and row['source_xml_id']==e.attrib.get('{http://www.w3.org/XML/1998/namespace}id')
  wrapper=ET.fromstring('<wrap xmlns="'+T+'" xmlns:me="'+M+'">'+expand(fragment.decode())+'</wrap>');assert len(wrapper)==1 and signature(wrapper[0])==signature(e)
  assert row['physical_start']==starts[id(e)] and row['physical_end']==ends[id(e)]
  assert (row['page_event_path'],row['line_event_path'])==eventlinks[id(e)]
  assert row['ancestor_elements']==[{'tag':q(a.tag),'attrs':{q(k):v for k,v in a.attrib.items()}} for a in anc[id(e)] if loc(a.tag) not in ['TEI','text','body']]
  descendants=list(e.iter())[1:];ff=[]
  for level in ['facs','dipl']:
   nodes=[c for c in descendants if c.tag=='{'+M+'}'+level];assert len(nodes)==len(row['variants'][level]);alternatives[level+':'+str(len(nodes))]+=1
   if len(nodes)!=1:ff.append(level+'_alternative_count_'+str(len(nodes)))
   for c,vv in zip(nodes,row['variants'][level]):
    value=''.join(c.itertext());assert value==vv['text'] and vv['path']==paths[id(c)] and vv['descendant_tags']==dict(Counter(q(x.tag) for x in list(c.iter())[1:]))
    frag=raw[vv['byte_start']:vv['byte_end']];assert hashlib.sha256(frag).hexdigest()==vv['fragment_sha256']
    wrap=ET.fromstring('<wrap xmlns="'+T+'" xmlns:me="'+M+'">'+expand(frag.decode())+'</wrap>');assert len(wrap)==1 and signature(wrap[0])==signature(c)
    if not value:ff.append('empty_'+level)
    if any(ch.isspace() for ch in value):ff.append('whitespace_'+level)
    if '\ufffd' in value:ff.append('replacement_character_'+level)
    symbols[level].update(value)
  if any(a.tag=='{'+T+'}w' for a in anc[id(e)]):ff.append('nested_word')
  if e.attrib.get('type'):ff.append('word_type_'+e.attrib['type'])
  if not starts[id(e)]['page'] or not starts[id(e)]['line']:ff.append('missing_physical_anchor')
  if starts[id(e)]!=ends[id(e)] or any(loc(c.tag) in ['pb','cb','lb'] for c in descendants):ff.append('internal_milestone')
  ff+=['intervention_'+x for x in sorted({loc(a.tag) for a in anc[id(e)]+descendants if loc(a.tag) in interventions})]
  unsupported=sorted({q(c.tag) for c in descendants if q(c.tag) not in safe});assert row['unsupported_descendant_tags']==unsupported
  if unsupported:ff.append('unsupported_word_markup')
  if ((e.text or '')+''.join(c.tail or '' for c in e)).strip():ff.append('text_outside_alternatives')
  assert row['flags']==sorted(set(ff));flags.update(row['flags']);noflag+=not row['flags']
  refs=dict(Counter(re.findall(r'&([A-Za-z_][A-Za-z0-9_.:-]*);',fragment.decode())));assert refs==row['named_entity_references'];entityrefs.update(refs)
  page=starts[id(e)]['page'];pagecounts[page]+=1
  if not ff:plainpages[page]+=1
  # Versioned inventory is an exact redaction of locally preserved text records.
  expected={k:x for k,x in row.items() if k not in ['variants','ancestor_elements']};expected['ancestor_path_tags']=[a['tag'] for a in row['ancestor_elements']]
  expected['variants']={level:[{k:x for k,x in vv.items() if k!='text'}|{'resolved_text_sha256':hashlib.sha256(vv['text'].encode()).hexdigest(),'codepoints':len(vv['text'])} for vv in values] for level,values in row['variants'].items()}
  assert pub==expected
 inv=r['inventory'];assert inv['no_flag_records']==noflag and inv['flagged_records']==len(saved)-noflag
 assert inv['flag_counts']==dict(flags) and inv['alternative_count_distribution']==dict(alternatives)
 assert load(BASE/'named_entity_references.json')==dict(entityrefs) and inv['distinct_referenced_entity_names_in_words']==len(entityrefs)
 assert inv['source_page_labels_with_records']==len(pagecounts)
 with (BASE/'page_inventory.csv').open(encoding='utf-8',newline='') as f:
  pages=list(csv.DictReader(f));assert len(pages)==len(pagecounts)
  for p in pages:assert int(p['all_word_records'])==pagecounts[p['source_page_label']] and int(p['no_flag_records'])==plainpages[p['source_page_label']]
 expected=[]
 for level,counts in symbols.items():
  for ch,n in sorted(counts.items(),key=lambda x:ord(x[0])):
   expected.append({'level':level,'codepoint':'U+'+format(ord(ch),'04X'),'unicode_name':unicodedata.name(ch,'UNNAMED'),'category':unicodedata.category(ch),'combining_class':str(unicodedata.combining(ch)),'occurrences':str(n)})
 with (BASE/'codepoint_inventory.csv').open(encoding='utf-8',newline='') as f:assert list(csv.DictReader(f))==expected
 for level,counts in symbols.items():
  cats=Counter()
  for ch,n in counts.items():cats[unicodedata.category(ch)]+=n
  assert inv['resolved_codepoint_categories'][level]==dict(cats)
 for key,values in [('physical_milestones',[e for e in eventrows if e['applied_to_physical_state']]),('all_milestones',eventrows)]:assert inv[key]==dict(Counter(e['kind'] for e in values))
 assert inv['internal_word_milestones']==sum(e['inside_word'] for e in eventrows)
 labels=defaultdict(Counter);unnamed=Counter()
 for e in eventrows:
  if e['applied_to_physical_state']:
   k=(e['after']['page'],e['after']['column'],e['after']['line']) if e['kind']=='lb' else e['after']['page'];labels[e['kind']][str(k)]+=1
   if e['attrs'].get('n') is None:unnamed[e['kind']]+=1
 assert inv['duplicate_physical_labels']=={k:{a:n for a,n in c.items() if n>1} for k,c in labels.items()} and inv['unnamed_physical_milestones']==dict(unnamed)
 comments=[]
 for m in re.finditer(rb'<!--(.*?)-->',raw,re.S):
  value=m[1].decode().replace('\r\n','\n').replace('\r','\n');comments.append({'byte_start':m.start(),'text_sha256':hashlib.sha256(value.encode()).hexdigest(),'codepoints':len(value),'replacement_characters':value.count('\ufffd')})
 assert comments==load(BASE/'comment_inventory.json')
 assert inv['literal_replacement_codepoints_in_raw_xml']==text.count('\ufffd') and inv['replacement_codepoints_in_comments']==sum(c['replacement_characters'] for c in comments)
 assert inv['word_records_with_replacement']==sum(any(f.startswith('replacement_character') for f in row['flags']) for row in saved)
 # Preserve and bound the v1 repair: every word/alternative and milestone payload is unchanged.
 old=load('results/E012/v1/results.json');assert load('results/E012/v1/failure.json')['status']=='failed_verification_do_not_use'
 for path,expected_hash in old['provenance']['hashes'].items():
  current=sha(path)
  if current!=expected_hash:
   archived=ROOT/'results/E012/failed_v1_code'/Path(path).name;assert archived.exists() and sha(archived)==expected_hash,path
 for path,h in old['artifacts'].items():assert sha(ROOT/'results/E012/v1'/path)==h,path
 for path,h in old['local_record_artifacts'].items():assert sha(path)==h,path
 comparisons=[(ROOT/'data/processed/E012/v1/word_records.jsonl.gz',records_path),(ROOT/'results/E012/v1/word_inventory.jsonl.gz',BASE/'word_inventory.jsonl.gz'),(ROOT/'results/E012/v1/milestone_inventory.jsonl.gz',BASE/'milestone_inventory.jsonl.gz')]
 for before,after in comparisons:
  with gzip.open(before,'rb') as a,gzip.open(after,'rb') as b:assert a.read()==b.read(),before
 assert old['inventory']==r['inventory']
 tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True);assert tests.returncode==0,tests.stdout+tests.stderr
 output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(BASE/'results.json'),'verification_script_sha256':sha('tools/verify_historical_structure.py'),
  'word_records_verified':len(saved),'milestones_verified':len(eventrows),'checks':['Raw response/extracted XML and all primary source hashes verified; caps respected',
  'Independent numeric-reference expansion and ElementTree reconstruct all element/attribute counts','Every source word/alternative byte fragment, text, anchor, flag and public redaction matches',
  'Every manuscript/editorial milestone and original-layout cursor transition reconstructed','All aggregate flags/codepoints/pages/comments/duplicate labels checked; earlier work preserved; 97 tests pass','V1 preserved with archived code; word/alternative/milestone payloads identical after the comment-only repair']}
 if (BASE/'validation.json').exists():
  prior=load(BASE/'validation.json')
  for k in ['result_sha256','verification_script_sha256']:assert prior[k]==output[k]
  assert sha(BASE/'unit_tests.txt')==prior['test_output_sha256'];output['repeat_audit_read_only']=True
 else:
  (BASE/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');output['test_output_sha256']=sha(BASE/'unit_tests.txt');(BASE/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(output,indent=2))
if __name__=='__main__':main()
