"""Independent E055 regex segmentation, transformations, and budget reconstruction."""
import sys,re,unicodedata as ud,io,unittest
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
reg=load('data/metadata/E055_preregistration.json');prior=prior_checks();assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
started=load('results/E055/v1/started.json');assert started['created_utc']>reg['frozen_utc'] and started['unicode_version']==ud.unidata_version
for p,h in started['hashes'].items():assert sha(p)==h
roles={'GEN':'fit','EXO':'fit','LEV':'calibration','NUM':'evaluation','DEU':'evaluation'};views={'Hebrew':['HE_FINAL','HE_FOLDED'],'Arabic':['AR_LETTERS'],'Latin':['LA_LITERAL','LA_EXPANDED','LA_ABJAD'],'English':['EN_LETTERS','EN_ABJAD']}
selections={(s['candidate'],s['book'],s['view']):s for s in readgz('results/E055/v1/selected_blocks.jsonl.gz')};result=load('results/E055/v1/results.json');assert len(result['books'])==20 and len(selections)==40
verses=tokens=outputs=delimiters=selected=zero=excluded=0;char_changes={};seen_by_role={};summaries=[]
for path in sorted(reg['input_hashes']):
 source=readgz(path);lang,book=source[0]['candidate'],source[0]['book'];saved=readgz(f'results/E055/v1/{lang}_{book}_tokens.jsonl.gz');assert len(saved)==len(source);seq={v:[] for v in views[lang]};zero_by_view={v:0 for v in views[lang]};n=bad=delims=0;mixed=[]
 for orig,row in zip(source,saved):
  assert row['candidate']==lang and row['book']==book and row['verse_id']==orig['id'] and row['role']==roles[book] and row['layer_path']==path and row['layer_sha256']==reg['input_hashes'][path];verses+=1
  flags=[w['source_word_id'] for w in orig.get('base_words',[]) if w['morphology_language']!='H'];assert row['mixed_flag_ids']==flags
  if flags:mixed.append(orig['id'])
  if lang=='Hebrew':
   spans=[(None,None,w['form']) for w in orig['base_words']];assert not row['delimiters']
  else:
   text=orig['text'];script='ARABIC' if lang=='Arabic' else 'LATIN';letters=''.join(sorted({c for c in text if ud.category(c).startswith('L') and script in ud.name(c,'')}));marks=''.join(sorted({c for c in text if ud.category(c).startswith('M') and 'ARABIC' in ud.name(c,'')})) if lang=='Arabic' else ''
   assert all(not ud.category(c).startswith(('L','M')) or c in letters+marks for c in text)
   if lang=='Arabic':pattern='['+re.escape(letters+marks)+']+' if letters+marks else '(?!)'
   else:pattern='['+re.escape(letters)+']+(?:[\x27\u2019]['+re.escape(letters)+']+)*' if letters else '(?!)'
   spans=[(m.start(),m.end(),m.group()) for m in re.finditer(pattern,text)];expected_delims=[];pos=0
   for a,b,s in spans:
    if pos<a:expected_delims.append(dict(start=pos,end=a,surface=text[pos:a],kind='delimiter'))
    pos=b
   if pos<len(text):expected_delims.append(dict(start=pos,end=len(text),surface=text[pos:],kind='delimiter'))
   assert row['delimiters']==expected_delims;delims+=len(expected_delims);delimiters+=len(expected_delims)
   pieces=sorted([(s['start'],s['surface']) for s in row['tokens']+row['delimiters']]);assert ''.join(s for _,s in pieces)==text
  assert len(spans)==len(row['tokens'])
  for i,((a,b,surface),t) in enumerate(zip(spans,row['tokens'])):
   tid=f'{lang}|{book}|{orig["id"]}|{i}';assert t['token_id']==tid and t['surface']==surface and t['eligible']==(not flags) and t['exclusion_reason']==('mixed_morphology_verse' if flags else None)
   if lang=='Hebrew':
    assert t['word_index']==i and t['source_word_id']==orig['base_words'][i]['source_word_id'];drop=''.join({c for c in surface if c=='/' or (ud.category(c).startswith('M') and 'HEBREW' in ud.name(c,''))});base=surface.translate({ord(c):None for c in drop});assert all(0x5d0<=ord(c)<=0x5ea for c in base);fold={0x5da:0x5db,0x5dd:0x5de,0x5df:0x5e0,0x5e3:0x5e4,0x5e5:0x5e6};expected={'HE_FINAL':base,'HE_FOLDED':base.translate(fold)}
   else:
    assert (t['start'],t['end'])==(a,b)
    if lang=='Arabic':expected={'AR_LETTERS':re.sub('[\u0640'+re.escape(marks)+']','',surface)}
    else:
     base=re.sub('[\x27\u2019]','',surface).lower()
     if lang=='English':expected={'EN_LETTERS':base,'EN_ABJAD':re.sub('[aeiou]','',base)}
     else:
      expanded=''.join({'\u00e6':'ae','\u0153':'oe'}.get(c,c) for c in base);expected={'LA_LITERAL':base,'LA_EXPANDED':expanded,'LA_ABJAD':re.sub('[aeiou]','',expanded)}
   assert expected==t['outputs'];tokens+=1;n+=1;bad+=bool(flags);excluded+=bool(flags)
   for view,word in expected.items():
    outputs+=1;assert all(ud.category(c).startswith('L') for c in word)
    if not word:zero_by_view[view]+=1;zero+=1
    if not flags and word:seq[view].append((tid,word))
   if lang=='Hebrew':char_changes['hebrew_final_changed_tokens']=char_changes.get('hebrew_final_changed_tokens',0)+(expected['HE_FINAL']!=expected['HE_FOLDED'])
   if lang=='Latin':char_changes['latin_ligature_changed_tokens']=char_changes.get('latin_ligature_changed_tokens',0)+(expected['LA_LITERAL']!=expected['LA_EXPANDED'])
 vsummary=[]
 for view in views[lang]:
  s=selections[lang,book,view];required=5000 if roles[book]=='fit' else 2000;width=5000 if roles[book]=='fit' else 500;passed=len(seq[view])>=required;assert s['available']==len(seq[view]) and s['required']==required and s['pass_gate']==passed and s['role']==roles[book]
  expected_blocks=[]
  if passed:
   for idx,start in enumerate(range(0,required,width)):
    portion=seq[view][start:start+width];expected_blocks.append(dict(index=idx,token_ids=[x[0] for x in portion],words=[x[1] for x in portion]));selected+=len(portion)
    key=(lang,view,roles[book]);seen_by_role.setdefault(key,set()).update(x[0] for x in portion)
  assert s['blocks']==expected_blocks;vsummary.append(dict(view=view,eligible_nonempty=len(seq[view]),zero_outputs=zero_by_view[view],selected_tokens=required if passed else 0,pass_gate=passed))
 summaries.append(dict(candidate=lang,book=book,role=roles[book],verses=len(source),input_tokens=n,ineligible_tokens=bad,mixed_verse_ids=mixed,delimiters=delims,views=vsummary))
assert summaries==result['books'] and result['corpus_preparation_gate']==all(s['pass_gate'] for s in selections.values()) and result['benchmark_validated'] is False
for lang,vs in views.items():
 for view in vs:
  groups=[seen_by_role.get((lang,view,r),set()) for r in ['fit','calibration','evaluation']];assert not (groups[0]&groups[1] or groups[0]&groups[2] or groups[1]&groups[2])
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_control_views');test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E055/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful()
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),verses=verses,input_tokens=tokens,transformed_outputs=outputs,delimiter_spans=delimiters,zero_outputs=zero,ineligible_tokens=excluded,selected_view_tokens=selected,view_books=len(selections),transform_changes=char_changes,tests=test.testsRun,verifier_sha256=sha('tools/verify_control_views.py'),native_text_accessed=False,benchmark_validated=False);dump(ROOT/'results/E055/v1/validation.json',v);print(v)
