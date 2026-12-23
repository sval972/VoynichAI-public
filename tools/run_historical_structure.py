"""Inventory one structured historical source without linguistic/statistical comparison."""
import argparse,gzip,hashlib,json,platform,sys,time,unicodedata
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.corpus.structured_tei import inventory,local,TEI,MENOTA
from tools.run_development_models import load,sha,dump,csv_write,json_line
from tools.run_boundary_models import check_priors as older

def check_priors():
 older();r=load('results/E011/v1/results.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for v in r['views'].values():
  assert sha(v['result_path'])==v['sha256'];d=load(v['result_path'])
  for p,h in d['artifacts'].items():assert sha(Path(v['result_path']).parent/p)==h,p
 for p,h in load('results/E011/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E012/v2');ap.add_argument('--records-output',default='data/processed/E012/v2');args=ap.parse_args()
 out=(ROOT/args.output).resolve();recordsout=(ROOT/args.records_output).resolve()
 if not out.is_relative_to(ROOT) or not recordsout.is_relative_to(ROOT):raise ValueError('Keep artifacts inside project')
 if out.exists() or recordsout.exists():raise FileExistsError('Preserve earlier/partial inventory')
 start=time.perf_counter();check_priors();manifest=load('data/metadata/E012_source_manifest.json')
 assert sum(x['role']=='document' for x in manifest['files'])<=8 and sum(x['role']=='corpus' for x in manifest['files'])<=2
 assert sum(x['bytes'] for x in manifest['files'])<=60_000_000
 for f in manifest['files']+manifest['extractions']:assert sha(f['local_path'])==f['sha256'] and (ROOT/f['local_path']).stat().st_size==f['bytes'] and f['bytes']<=20_000_000
 source=ROOT/'data/raw/E012_sources/AM-242-fol.xml';raw=source.read_bytes();response=load('data/raw/E012_sources/AM-242-fol_response.json')
 assert response['documentId']=='AM-242-fol' and response['data'].encode('utf-8')==raw
 entity=ROOT/'data/raw/E012_sources/menota-entities.txt';root,meta,words,events=inventory(raw,{'https://www.menota.org/menota-entities.txt':entity.read_bytes()})
 out.mkdir(parents=True);recordsout.mkdir(parents=True)
 paths=['experiments/E012_source_protocol_v1.md','experiments/E012_parser_scope_v1.md','experiments/E012_parser_scope_v2.md','data/metadata/E012_source_manifest.json',
  'logs/E012_acquisition.jsonl','src/corpus/structured_tei.py','tests/test_structured_tei.py','tools/fetch_historical_structure.py','tools/run_historical_structure.py','results/E011/report_artifact_manifest.json']
 paths+=[x['local_path'] for x in manifest['files']+manifest['extractions']]
 provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'hashes':{p:sha(p) for p in paths},
  'command':'python tools/run_historical_structure.py --output '+args.output+' --records-output '+args.records_output,'main_holdout_used':False,
  'new_statistical_text_comparison':False,'external_entity_resolution':'Pinned local file only; network resolution disabled'}
 dump(out/'provenance.json',provenance)
 wordfile=recordsout/'word_records.jsonl.gz';public=[];flags=Counter();alternatives=Counter();symbols={k:Counter() for k in ['facs','dipl']};pagewords=Counter();unflaggedpages=Counter();entityrefs=Counter()
 with gzip.open(wordfile,'wt',encoding='utf-8',compresslevel=3) as f:
  for word in words:
   json_line(f,word);flags.update(word['flags']);entityrefs.update(word['named_entity_references']);page=word['physical_start']['page'];pagewords[page]+=1
   if not word['flags']:unflaggedpages[page]+=1
   redacted={k:v for k,v in word.items() if k not in ['variants','ancestor_elements']}
   redacted['ancestor_path_tags']=[a['tag'] for a in word['ancestor_elements']]
   redacted['variants']={}
   for level,vs in word['variants'].items():
    alternatives[level+':'+str(len(vs))]+=1;redacted['variants'][level]=[]
    for x in vs:
     symbols[level].update(x['text']);redacted['variants'][level].append({k:v for k,v in x.items() if k!='text'}|{'resolved_text_sha256':hashlib.sha256(x['text'].encode()).hexdigest(),'codepoints':len(x['text'])})
   public.append(redacted)
 with gzip.open(out/'word_inventory.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as f:
  for word in public:json_line(f,word)
 # Comments remain recoverable from raw XML; only their anchors/hashes enter versioned metadata.
 comments=[{'byte_start':c['byte_start'],'text_sha256':hashlib.sha256(c['text'].encode()).hexdigest(),'codepoints':len(c['text']),'replacement_characters':c['text'].count('\ufffd')} for c in meta.pop('comments')]
 dump(out/'schema_inventory.json',meta);dump(out/'comment_inventory.json',comments)
 with gzip.open(out/'milestone_inventory.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as f:
  for e in events:json_line(f,e)
 csv_write(out/'page_inventory.csv',[{'source_page_label':p,'all_word_records':n,'no_flag_records':unflaggedpages[p]} for p,n in pagewords.items()])
 chars=[]
 for level,counter in symbols.items():
  for ch,n in sorted(counter.items(),key=lambda x:ord(x[0])):
   chars.append({'level':level,'codepoint':'U+'+format(ord(ch),'04X'),'unicode_name':unicodedata.name(ch,'UNNAMED'),'category':unicodedata.category(ch),
    'combining_class':unicodedata.combining(ch),'occurrences':n})
 csv_write(out/'codepoint_inventory.csv',chars);dump(out/'named_entity_references.json',dict(sorted(entityrefs.items())))
 labels=defaultdict(Counter);unnamed=Counter()
 for e in events:
  if e['applied_to_physical_state']:
   key=(e['after']['page'],e['after']['column'],e['after']['line']) if e['kind']=='lb' else e['after']['page']
   labels[e['kind']][str(key)]+=1
   if e['attrs'].get('n') is None:unnamed[e['kind']]+=1
 metadata={}
 for key in ['edition','licence','origDate','foliation','extent','normalization','projectDesc']:
  metadata[key]=[{'attrs':n.attrs,'text':n.text(),'source_path':n.path,'byte_start':n.start,'byte_end':n.end} for n in root.elements() if n.tag==TEI+'|'+key]
 # Primary editorial facts are in a local provenance fragment file, avoiding wholesale reproduction in the report.
 dump(recordsout/'edition_metadata.json',metadata)
 result={'status':'complete','provenance':provenance,'source_document':'AM-242-fol','catalogue':load('data/raw/E012_sources/wormianus_catalogue.json')['documents'][0],
  'inventory':{'word_records':len(words),'no_flag_records':sum(not w['flags'] for w in words),'flagged_records':sum(bool(w['flags']) for w in words),
   'flag_counts':dict(sorted(flags.items())),'alternative_count_distribution':dict(sorted(alternatives.items())),
   'source_page_labels_with_records':len(pagewords),'physical_milestones':dict(Counter(e['kind'] for e in events if e['applied_to_physical_state'])),
   'all_milestones':dict(Counter(e['kind'] for e in events)),'internal_word_milestones':sum(e['inside_word'] for e in events),
   'duplicate_physical_labels':{k:{a:n for a,n in c.items() if n>1} for k,c in labels.items()},'unnamed_physical_milestones':dict(unnamed),
   'literal_replacement_codepoints_in_raw_xml':raw.decode().count('\ufffd'),'replacement_codepoints_in_comments':sum(c['replacement_characters'] for c in comments),
   'word_records_with_replacement':sum(any(f.startswith('replacement_character') for f in w['flags']) for w in words),
   'resolved_codepoint_categories':{level:dict(Counter({cat:sum(n for ch,n in counts.items() if unicodedata.category(ch)==cat) for cat in sorted({unicodedata.category(ch) for ch in counts})})) for level,counts in symbols.items()},
   'distinct_referenced_entity_names_in_words':len(entityrefs),'external_entity_reads':meta['external_reads']},
  'local_record_artifacts':{p.relative_to(ROOT).as_posix():sha(p) for p in recordsout.iterdir()},
  'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()}}
 dump(out/'results.json',result);print(json.dumps(result['inventory'],indent=2));print('Seconds',result['elapsed_seconds'])
if __name__=='__main__':main()
