from pathlib import Path
from collections import Counter
import sys,gzip,json,time,subprocess,os
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.strict_script_correspondence import convert_literal
p=load('data/metadata/E519_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);o=Path('results/E519/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();env=dict(os.environ);env['PYTHONPATH']=str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve())+os.pathsep+str(Path.cwd());q=subprocess.run([sys.executable,'-m','unittest','tests.test_strict_script_correspondence'],capture_output=True,text=True,env=env);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 22 tests' in q.stderr
segments=[json.loads(line) for line in gzip.decompress(Path('results/E516/v1/strict_context_segments.jsonl.gz').read_bytes()).decode('utf8').splitlines()];cache={};rows=[]
for si,s in enumerate(segments):
 assert time.monotonic()-start<120
 block=load(f"results/E515/v1/case_{s['case']}_full_projection.json")['result']['blocks'][s['block_ordinal']];assert [t['FORM'] for t in block['surface_tokens']]==s['surface_FORM_tokens'];checks=[]
 for word in s['surface_FORM_tokens']:
  if word not in cache:cache[word]=convert_literal(word,'IAST_TO_DEVA',256)
  checks.append(cache[word])
 full=all(c['classification']=='ACCEPTED_LITERAL_ROUNDTRIP' for c in checks);target=None
 if full:
  target=''.join(c['output']+('' if i==len(checks)-1 or block['surface_tokens'][i]['SpaceAfterNo'] else ' ') for i,c in enumerate(checks));reverse=''.join(c['reverse']+('' if i==len(checks)-1 or block['surface_tokens'][i]['SpaceAfterNo'] else ' ') for i,c in enumerate(checks));assert reverse==s['literal_text']
 rows.append(dict(segment_index=si,source_segment=s,word_checks=checks,status='FULL_LITERAL_COVERAGE' if full else 'PARTIAL_REFUSED_COVERAGE',converted_Deva_context=target,not_source_language_or_original_orthography_truth=True))
dump(o/'external_segment_coverage.json',rows);dictionary=load('results/E498/v1/case_0.json')['input']['vocabulary'];known=[]
for i,word in enumerate(dictionary):known.append(dict(vocabulary_index=i,result=convert_literal(word,'DEVA_TO_IAST',256)))
assert len(known)==473;dump(o/'known_dictionary_coverage.json',known)
reference=next(json.loads(line) for line in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines() if json.loads(line)['name']=='udhr-san.txt');text=reference['reference_decoding']['REFERENCE_TRAIN']['text'];positions=[i for i,c in enumerate(text) if c==':' and i>0 and 0x0900<=ord(text[i-1])<=0x097f];lines=[]
for line in text.splitlines(keepends=True):
 if any(c==':' and j>0 and 0x0900<=ord(line[j-1])<=0x097f for j,c in enumerate(line)) and len(lines)<5:lines.append(line)
parity=dict(source_name=reference['name'],source_role='REFERENCE_TRAIN',literal_ASCII_colons=text.count(':'),literal_U0903=text.count('\u0903'),colon_after_Deva_CP=len(positions),sample_literal_source_lines=lines,source_intent='UNKNOWN',status='REPRESENTATION_PARITY_UNESTABLISHED',no_symbol_substitution_or_source_change=True,closed_ranges_unread=True);dump(o/'legacy_punctuation_parity.json',parity)
summary=dict(status='pass_execution',external_segments=522,external_token_occurrences=sum(len(r['word_checks']) for r in rows),external_distinct_strings=len(cache),external_accepted_token_occurrences=sum(c['classification']=='ACCEPTED_LITERAL_ROUNDTRIP' for r in rows for c in r['word_checks']),external_fully_admitted_segments=sum(r['status']=='FULL_LITERAL_COVERAGE' for r in rows),external_refusal_reasons=dict(Counter(c.get('reason') for r in rows for c in r['word_checks'] if c['classification']!='ACCEPTED_LITERAL_ROUNDTRIP')),known_dictionary_words=473,known_dictionary_accepted=sum(c['result']['classification']=='ACCEPTED_LITERAL_ROUNDTRIP' for c in known),known_dictionary_refusal_reasons=dict(Counter(c['result'].get('reason') for c in known if c['result']['classification']!='ACCEPTED_LITERAL_ROUNDTRIP')),parity_unestablished=True,body_seconds=time.monotonic()-start,no_scores_or_training=True);dump(o/'summary.json',summary);print(summary,flush=True)
