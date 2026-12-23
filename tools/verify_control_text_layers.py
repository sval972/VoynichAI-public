"""E054 independent whole-source coverage and alternate scoped text reconstruction."""
import sys,re,html,io,unittest,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
prior=prior_checks();reg=load('data/metadata/E054_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E054/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
result=load('results/E054/v1/results.json');assert len(result['books'])==20;verse_count=word_count=event_count=coverage_chars=0;outcomes=[];observed_samples={}
def tag(e):return e.tag.rsplit('}',1)[-1]
for source,summary in zip(load('results/E053/v1/source_inventory.json'),result['books']):
 lang,book=source['candidate'],source['book'];prefix=lang+'_'+book;rows=readgz(f'results/E054/v1/{prefix}_verses.jsonl.gz');outside=readgz(f'results/E054/v1/{prefix}_outside.jsonl.gz');raw=(ROOT/source['path']).read_bytes().decode(source['encoding']);assert [r['id'] for r in rows]==source['verse_ids'];pieces=sorted([(r['start'],r['end'],r['raw']) for r in rows+outside]);assert pieces[0][0]==0 and pieces[-1][1]==len(raw) and all(a[1]==b[0] for a,b in zip(pieces,pieces[1:]));assert ''.join(p[2] for p in pieces)==raw;coverage_chars+=len(raw)
 if lang=='Hebrew':
  tree=ET.fromstring(raw);verses=[v for v in tree.iter() if tag(v)=='verse'];assert [v.get('osisID') for v in verses]==source['verse_ids']
 kinds=Counter();foreign=[];mixed=[];ketiv=[]
 for i,r in enumerate(rows):
  assert raw[r['start']:r['end']]==r['raw'] and r['candidate']==lang and r['book']==book and r['source_path']==source['path'] and r['source_sha256']==source['sha256'] and r['encoding']==source['encoding'];verse_count+=1
  if lang=='Hebrew':
   node=verses[i];words=[c for c in node if tag(c)=='w'];notes=[c for c in node if tag(c)=='note'];events=[c for c in node if tag(c) in ['note','seg']];ensure_text=' '.join(''.join(w.itertext()) for w in words);assert r['text']==ensure_text and len(r['base_words'])==len(words) and len(r['events'])==len(events)
   for w,saved in zip(words,r['base_words']):
    assert saved['attributes']==w.attrib and saved['form']==''.join(w.itertext()) and saved['source_word_id']==w.get('id') and raw[saved['start']:saved['end']]==saved['raw'];x=ET.fromstring(saved['raw']);assert x.attrib==w.attrib and ''.join(x.itertext())==saved['form'];m=w.get('morph','');language=m[0] if m and m[0] in 'HA' else 'other' if m else 'unknown';assert saved['morphology_language']==language and saved['ketiv']==(w.get('type')=='x-ketiv');assert saved['nested_segments']==[dict(attributes=dict(c.attrib),text=c.text or '') for c in w]
    if language=='A':mixed.append(w.get('id'))
    if saved['ketiv']:ketiv.append(w.get('id'))
    word_count+=1
   words_before=0;expected_events=[]
   for child in node:
    if tag(child)=='w':words_before+=1
    else:expected_events.append((child,words_before-1))
   for (child,after),e in zip(expected_events,r['events']):
    assert e['attributes']==child.attrib and e['after_word']==after and raw[e['start']:e['end']]==e['raw'];x=ET.fromstring(e['raw']);assert tag(x)==tag(child) and x.attrib==child.attrib and ''.join(x.itertext())==''.join(child.itertext());assert e['kind']==('editorial_note' if tag(child)=='note' else 'boundary_segment')
    if tag(child)=='note':assert e['readings']==[dict(attributes=dict(c.attrib),xml=ET.tostring(c,encoding='unicode')) for c in x if tag(c)=='rdg']
    else:assert e['text']==(child.text or '')
   kinds.update(e['kind'] for e in r['events']);event_count+=len(r['events'])
  else:
   segments=r['segments'];assert segments[0]['start']==r['start'] and segments[-1]['end']==r['end'] and all(a['end']==b['start'] for a,b in zip(segments,segments[1:]));assert ''.join(e['raw'] for e in segments)==r['raw'] and ''.join(e['text'] for e in segments)==r['text']
   for e in segments:assert raw[e['start']:e['end']]==e['raw']
   if lang=='Latin':
    body=re.sub(r'^\{[0-9]+:[0-9]+\}','',r['raw']);body=re.sub(r'<BR>\s*$','',body,flags=re.I);expected=html.unescape(re.sub(r'<[^>]+>','',body));assert r['text']==expected
   else:
    text=re.sub(r'^\\v[ \t]+[^\s]+[ \t]*','',r['raw']);notes=re.findall(r'\\f(?!\*)[ \t].*?\\f\*',text,re.S);assert notes==[e['raw'] for e in segments if e['kind']=='footnote'];text=re.sub(r'\\f(?!\*)[ \t].*?\\f\*','',text,flags=re.S)
    # Alternative whole-block reconstruction; production uses a marker scanner/segment ledger.
    text=re.sub(r'\\(\+?w)[ \t]([^\\]*?)\\\1\*',lambda m:m.group(2).split('|',1)[0],text)
    text=re.sub(r'\\bk[ \t]','',text);text=text.replace('\\bk*','');text=re.sub(r'\\s1[^\n]*(?:\n|$)','',text);text=re.sub(r'\\(?:q1|q2|nb|p|b|m)(?![a-z0-9*])[ \t]?',lambda m:'\n',text);assert '\\' not in text and text==r['text'],(lang,book,r['id'])
    for e in segments:
     if e['kind'] in ['literal','word_surface']:assert e['text']==e['raw']
     elif e['kind']=='paragraph':assert e['text']=='\n'
     else:assert e['text']==''
   kinds.update(e['kind'] for e in segments);event_count+=len(segments)
  if lang=='English' and any(0x0590<=ord(c)<=0x05ff or 0x0600<=ord(c)<=0x06ff for c in r['text']):foreign.append(r['id'])
  if lang=='Hebrew' and any(c.isascii() and c.isalpha() for c in r['text']):foreign.append(r['id'])
  parts=r['id'].split('.')
  if parts[-2]=='1' and parts[-1] in list('12345') and book in ['GEN','EXO']:observed_samples[lang,book,parts[-1]]=r['text']
 assert summary['candidate']==lang and summary['book']==book and summary['verses']==len(rows) and summary['base_word_records']==sum(len(r.get('base_words',[])) for r in rows) and summary['event_counts']==dict(sorted(kinds.items())) and summary['outside_spans']==len(outside) and summary['foreign_script_alert_verse_ids']==foreign and summary['mixed_morphology_word_ids']==mixed and summary['ketiv_word_ids']==ketiv;outcomes.append(dict(candidate=lang,book=book,verses=len(rows),foreign_alerts=foreign))
assert len(observed_samples)==40;assert 'BHS' not in observed_samples['Hebrew','EXO','3'];assert 'Jacob’s' in observed_samples['English','EXO','5'];assert 'cælum' in observed_samples['Latin','GEN','1'];assert not any(0x0590<=ord(c)<=0x05ff for c in observed_samples['English','GEN','1'])
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_control_text_layers');test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E054/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful();v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),verses=verse_count,base_word_records=word_count,events_or_segments=event_count,decoded_source_characters_covered=coverage_chars,fixture_samples=40,tests=test.testsRun,verifier_sha256=sha('tools/verify_control_text_layers.py'),benchmark_ready=False,native_text_accessed=False);dump(ROOT/'results/E054/v1/validation.json',v);print(v)
