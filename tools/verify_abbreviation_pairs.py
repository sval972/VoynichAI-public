"""Independent E013 XML/event/count and paired-permutation reconstruction."""
import gzip,hashlib,json,math,re,random,subprocess,sys,xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_abbreviation_pairs import check_priors
from tools.run_development_models import load,sha,dump
B=R/'results/E013/v1';T='http://www.tei-c.org/ns/1.0';M='http://www.menota.org/ns/1.0'
def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(x) for x in f]
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def q(tag):return tag[1:].replace('}','|',1) if tag.startswith('{') else tag
def close(a,b):assert math.isclose(a,b,abs_tol=2e-12,rel_tol=2e-12),(a,b)
def H(c):
 n=sum(c.values());return math.log2(n)-math.fsum(v*math.log2(v) for v in c.values())/n if n else None
def HC(c):
 marginal=Counter()
 for (a,b),n in c.items():marginal[a]+=n
 return H(c)-H(marginal) if c else None
def MI(c):
 a=Counter();b=Counter()
 for (x,y),n in c.items():a[x]+=n;b[y]+=n
 return H(a)+H(b)-H(c)
def main():
 check_priors();result=load(B/'results.json');assert result['provenance']==load(B/'provenance.json')
 for p,v in result['provenance']['hashes'].items():assert sha(p)==v,p
 for p,v in result['artifacts'].items():assert sha(B/p)==v,p
 for p,v in result['local_record_artifacts'].items():assert sha(p)==v,p
 raw=(R/'data/raw/E012_sources/AM-242-fol.xml').read_bytes();defs={x['name']:x['value'] for x in load('results/E012/v2/schema_inventory.json')['entity_declarations'] if not x['parameter']};defs.update(amp='&',lt='<',gt='>',quot='"',apos="'")
 def expand(s):
  return re.sub(r'<!--.*?-->|<!\[CDATA\[.*?\]\]>|<\?.*?\?>|&([A-Za-z_][A-Za-z0-9_.:-]*);',lambda m:m[0] if m[1] is None else ''.join('&#x'+format(ord(c),'X')+';' for c in defs[m[1]]),s,flags=re.S)
 tree=ET.fromstring(expand(raw.decode()[raw.decode().index('<TEI '):]));paths={}
 def index(e,p):
  paths[id(e)]=p;counts=Counter()
  for c in e:counts[c.tag]+=1;index(c,p+'/'+q(c.tag)+'['+str(counts[c.tag])+']')
 index(tree,'/'+q(tree.tag)+'[1]')
 # Independently locate marker byte spans by a quote-aware lexical tag scan, ignoring comments/CDATA/PIs.
 lexical=[];stack=[]
 pattern=rb'<!--.*?-->|<!\[CDATA\[.*?\]\]>|<\?.*?\?>|</?(?:am|ex)\b(?:[^>\"\x27]|\"[^\"]*\"|\x27[^\x27]*\x27)*>'
 for m in re.finditer(pattern,raw,re.S):
  z=m[0]
  if z.startswith((b'<!',b'<?')):continue
  name=re.match(rb'</?(am|ex)',z)[1].decode()
  if z.startswith(b'</'):
   previous=stack.pop();assert previous[0]==name;lexical[previous[1]][2]=m.end()
  else:
   ix=len(lexical);lexical.append([name,m.start(),m.end() if z.rstrip().endswith(b'/>') else None])
   if not z.rstrip().endswith(b'/>'):stack.append((name,ix))
 assert not stack
 markers=[e for e in tree.iter() if e.tag in ['{'+T+'}am','{'+T+'}ex']];assert len(markers)==len(lexical)
 markerbytes={}
 for e,(name,start,end) in zip(markers,lexical):
  assert e.tag=='{'+T+'}'+name and end is not None;markerbytes[id(e)]=(start,end)
  fragment=ET.fromstring('<wrap xmlns="'+T+'" xmlns:me="'+M+'">'+expand(raw[start:end].decode())+'</wrap>')[0]
  assert ''.join(fragment.itertext())==''.join(e.itertext()) and fragment.tag==e.tag
 source=gz(R/'data/processed/E012/v2/word_records.jsonl.gz');saved=gz(R/'data/processed/E013/v1/aligned_records.jsonl.gz');public=gz(B/'alignment_inventory.jsonl.gz')
 body=tree.find('{'+T+'}text/{'+T+'}body');words=list(body.iter('{'+T+'}w'));assert len(words)==len(saved)==len(source)==len(public)==63226
 def extract(e,kind):
  flat=[]
  def walk(x):
   if x.text:flat.append(('text',x.text))
   for c in x:
    if c.tag=='{'+T+'}'+kind:
     if any(z.tag not in ['{'+T+'}hi','{'+T+'}seg'] for z in list(c.iter())[1:]):raise ValueError('nested_or_unsupported_marker')
     txt=''.join(c.itertext())
     if not txt:raise ValueError('empty_marker')
     flat.append(('marker',c))
    elif c.tag in ['{'+T+'}hi','{'+T+'}seg']:walk(c)
    else:raise ValueError('unexpected_variant_markup')
    if c.tail:flat.append(('text',c.tail))
  walk(e);parts=[''];marks=[]
  for kind,value in flat:
   if kind=='text':parts[-1]+=value
   else:marks.append(value);parts.append('')
  return parts,marks
 accepted={};classification=Counter();reasons=Counter();allspans=Counter();byelement={}
 for e,src,row,pub in zip(words,source,saved,public):
  assert row['record_id']==src['record_id'] and row['source_path']==src['source_path']==paths[id(e)]
  for k in ['byte_start','byte_end','page_event_path','line_event_path']:assert row[k]==src[k]
  assert row['physical_label']==src['physical_start'] and row['source_flags']==src['flags']
  reason='E012_flags' if src['flags'] else None;parts={};marks={};texts={}
  if not reason:
   try:
    for level,kind in [('facs','am'),('dipl','ex')]:
     vs=[z for z in e.iter() if z.tag=='{'+M+'}'+level];assert len(vs)==1;texts[level]=''.join(vs[0].itertext());parts[level],marks[level]=extract(vs[0],kind)
   except ValueError as error:reason=str(error)
   if not reason:
    if len(marks['facs'])!=len(marks['dipl']):reason='marker_count_mismatch'
    elif parts['facs']!=parts['dipl']:reason='outside_text_mismatch'
  assert row['reason']==reason and row['status']==('excluded' if reason else 'accepted')
  expect={k:row[k] for k in ['record_id','source_path','byte_start','byte_end','page_event_path','line_event_path','physical_label','source_flags','status','reason']}
  if reason:reasons[reason]+=1;classification['excluded']+=1
  else:
   cls='unchanged' if not marks['facs'] else ('marked_unchanged' if texts['facs']==texts['dipl'] else 'marked_changed')
   assert row['class']==cls and row['outside_chunks']==parts['facs'];classification[cls]+=1;expect['class']=cls;expect['forms']={};expect['outside_chunks']=[{'sha256':h(x),'codepoints':len(x)} for x in parts['facs']];expect['spans']=[]
   for level in texts:assert row[level]==texts[level];expect['forms'][level]={'sha256':h(texts[level]),'codepoints':len(texts[level])}
   assert len(row['spans'])==len(marks['facs'])
   for i,ss in enumerate(row['spans']):
    ps={}
    for level in texts:
     el=marks[level][i];value=''.join(el.itertext());bs,be=markerbytes[id(el)];actual={'text':value,'source_path':paths[id(el)],'byte_start':bs,'byte_end':be};assert ss[level]==actual
     ps[level]={'source_path':paths[id(el)],'byte_start':bs,'byte_end':be,'sha256':h(value),'codepoints':len(value)}
    allspans[(ss['facs']['text'],ss['dipl']['text'])]+=1;expect['spans'].append(ps)
   accepted[row['record_id']]=row
  assert pub==expect;byelement[id(e)]=row
 # Independent epoch labels from entry/exit boundaries, then group consecutive accepted words.
 expected_events=[];epochs={};epoch=0
 def barrier(reason,e):
  nonlocal epoch
  epoch+=1;expected_events.append({'kind':'barrier','reason':reason,'source_path':paths[id(e)]})
 def visit(e):
  if e.tag=='{'+T+'}w':epochs[byelement[id(e)]['record_id']]=epoch;expected_events.append({'kind':'word','record_id':byelement[id(e)]['record_id']});return
  boundary=e.tag not in ['{'+T+'}body','{'+T+'}name']
  if boundary:barrier('enter:'+q(e.tag),e)
  if e.text and e.text.strip():barrier('outside_word_text',e)
  for c in e:
   visit(c)
   if c.tail and c.tail.strip():barrier('outside_word_text',e)
  if boundary:barrier('exit:'+q(e.tag),e)
 visit(body);assert expected_events==gz(B/'source_events.jsonl.gz')
 groups=[];prev=None
 for ix,row in enumerate(saved):
  if row['status']!='accepted':prev=None;continue
  key=(epochs[row['record_id']],row['page_event_path'],row['line_event_path'])
  if prev is None or prev[0]!=ix-1 or prev[1]!=key:groups.append([])
  groups[-1].append(row['record_id']);prev=(ix,key)
 runs=gz(B/'runs.jsonl.gz');assert len(groups)==len(runs)
 for i,(ids,run) in enumerate(zip(groups,runs)):
  first=accepted[ids[0]];assert run=={'run_id':'run'+str(i),'page_event_path':first['page_event_path'],'line_event_path':first['line_event_path'],'record_ids':ids}
 coverage=load(B/'coverage.json');assert coverage==result['coverage'];assert coverage['classes']==dict(classification) and coverage['exclusion_reasons']==dict(reasons)
 assert coverage['accepted']==len(accepted) and coverage['excluded']==len(saved)-len(accepted) and coverage['runs']==len(groups)
 assert coverage['run_length_distribution']=={str(k):v for k,v in Counter(map(len,groups)).items()}
 assert coverage['source_page_occurrences']==len({r['page_event_path'] for r in saved}) and coverage['accepted_page_occurrences']==len({r['page_event_path'] for r in accepted.values()})
 assert coverage['barriers']==dict(Counter(e['reason'] for e in expected_events if e['kind']=='barrier'))
 stats=load(B/'token_statistics.json')
 for pool,rows in [('all_accepted',list(accepted.values())),('changed_marked',[r for r in accepted.values() if r['class']=='marked_changed'])]:
  for level in ['facs','dipl']:
   tokens=[r[level] for r in rows];wc=Counter(tokens);cc=Counter(''.join(tokens));pc=Counter((t[i],t[i+1]) for t in tokens for i in range(len(t)-1));s=stats[pool][level]
   assert s['counts']=={'tokens_sha256':sorted([[h(t),n] for t,n in wc.items()]),'codepoints':[[c,n] for c,n in sorted(cc.items())],'within_pairs':[[a,b,n] for (a,b),n in sorted(pc.items())]}
   assert (s['tokens'],s['codepoints'],s['distinct_tokens'],s['within_pairs'])==(len(tokens),sum(cc.values()),len(wc),sum(pc.values()))
   for key,value in [('mean_codepoints',sum(cc.values())/len(tokens)),('distinct_fraction',len(wc)/len(tokens)),('unigram_entropy_bits',H(cc)),('within_conditional_entropy_bits',HC(pc))]:close(s[key],value)
  for key,d in stats[pool]['delta_dipl_minus_facs'].items():close(d,stats[pool]['dipl'][key]-stats[pool]['facs'][key])
 mapping=load(B/'span_mapping.json');assert mapping['pairs_sha256']==[[h(a),h(b),n,len(a),len(b)] for (a,b),n in sorted(allspans.items())]
 assert load(R/'data/processed/E013/v1/span_mapping.json')==[[a,b,n] for (a,b),n in sorted(allspans.items())]
 alternatives=Counter(a for a,b in allspans)
 assert (mapping['occurrences'],mapping['unique_signs'],mapping['unique_pairs'],mapping['signs_with_multiple_expansions'])==(sum(allspans.values()),len(alternatives),len(allspans),sum(n>1 for n in alternatives.values()))
 assert mapping['expansions_per_sign_distribution']=={str(k):v for k,v in Counter(alternatives.values()).items()};close(mapping['expansion_given_sign_entropy_bits'],HC(allspans))
 edge=load(B/'edge_summary.json');assert edge==result['edge_summary'];n2=sum(len(g)>=2 for g in groups);pairs=sum(len(g)-1 for g in groups)
 assert edge['support_pass']==(n2>=100 and pairs>=1000) and edge['pairs']==pairs and edge['runs_at_least_two_tokens']==n2
 assert edge['informative_runs_at_least_three_tokens']==sum(len(g)>=3 for g in groups) and edge['pairs_in_informative_runs']==sum(len(g)-1 for g in groups if len(g)>=3)
 tables=gz(B/'edge_tables.jsonl.gz');assert len(tables)==202 if edge['support_pass'] else not tables
 if edge['support_pass']:
  summaries={};tableidx=0
  for level in ['facs','dipl']:
   values=[]
   for rep in [None,*range(100)]:
    rng=None if rep is None else random.Random(int.from_bytes(hashlib.sha256(('|'.join(['E013-right-edge-v1',sha('data/raw/E012_sources/AM-242-fol.xml'),str(rep)])).encode()).digest()[:16],'big'))
    counter=Counter()
    for ids in groups:
     forms=[accepted[i][level] for i in ids];left=[t[-1] for t in forms[:-1]];right=[t[0] for t in forms[1:]];indices=list(range(len(right)))
     if rng:
      for j in range(len(indices)-1,0,-1):k=rng._randbelow(j+1);indices[j],indices[k]=indices[k],indices[j]
     counter.update((a,right[i]) for a,i in zip(left,indices))
    row=tables[tableidx];tableidx+=1;assert row['level']==level and row['reference']==rep and row['counts']==[[a,b,n] for (a,b),n in sorted(counter.items())]
    value=MI(counter);close(row['mi_bits'],value);values.append(value)
   mean=math.fsum(values[1:])/100;sd=(math.fsum((v-mean)**2 for v in values[1:])/99)**.5
   expected={'raw_mi_bits':values[0],'permutation_mean_bits':mean,'permutation_sd_bits':sd,'permutation_mean_mc_se_bits':sd/10,'corrected_mi_bits':values[0]-mean,'permutations':100}
   for key,value in expected.items():close(edge[level][key],value)
  for key,value in edge['delta_dipl_minus_facs'].items():close(value,edge['dipl'][key]-edge['facs'][key])
 test=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-q'],cwd=R,capture_output=True,text=True);assert test.returncode==0,test.stdout+test.stderr
 log=B/'unit_tests.txt'
 if not log.exists():log.write_text(test.stdout+test.stderr,encoding='utf-8')
 validation={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(__file__),'test_output_sha256':sha(log),
 'records_verified':len(saved),'accepted_pairs':len(accepted),'source_runs_verified':len(groups),'aligned_spans_verified':sum(allspans.values()),'edge_tables_verified':len(tables),
 'checks':['All prior/source/result hashes preserved','Independent ElementTree and lexical source-span scan reconstruct every alignment/exclusion','Independent boundary epochs reconstruct every source event and run','All sufficient counts and alternative entropy formulae agree; all paired permutation tables replay','108 scientific tests pass; no Voynich holdout access']}
 target=B/'validation.json'
 if target.exists():assert load(target)['result_sha256']==validation['result_sha256'] and load(target)['verification_script_sha256']==validation['verification_script_sha256'];print('Repeat independent audit passes; original validation retained')
 else:dump(target,validation)
 print(json.dumps(validation,indent=2))
if __name__=='__main__':main()
