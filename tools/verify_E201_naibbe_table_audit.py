"""Independent E201 CSV/cartesian/trie/decoder-policy audit; no native text."""
from pathlib import Path
import sys,csv,io,json,ast,unittest,time
from collections import defaultdict,Counter
import unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E201/v1');reg=load('data/metadata/E201_preregistration.json');assert not (O/'validation.json').exists();start=time.perf_counter()
for group in ('code','inputs'):
 for p,h in reg[group].items():assert sha(p)==h
r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_naibbe_table_audit'));assert r.wasSuccessful() and r.testsRun==22
src=load('data/metadata/LR007_source_inventory_v2.json');paths={z['repository_path']:z['local_path'] for z in src['sources']};reader=csv.DictReader(io.StringIO(Path(paths['references/naibbe_tables.csv']).read_bytes().decode('utf-8-sig'),newline=''));assert reader.fieldnames==['code','glyphs'];rows=list(reader);tables=('alpha','beta1','beta2','beta3','gamma1','gamma2');letters=tuple(chr(i) for i in range(97,123));active=tuple(c for c in letters if c not in ('j','k','w'));states=('unigram','prefix','suffix');seen=set()
for row in rows:
 assert set(row)=={'code','glyphs'} and all(isinstance(x,str) and x for x in row.values());s,t,c=row['code'].split('_');assert s in states and t in tables and c in letters and row['code'] not in seen;seen.add(row['code'])
assert rows==load(O/'table_rows.json');mapping={x['code']:x['glyphs'] for x in rows};reverse={s:defaultdict(set) for s in states};last={s:{} for s in states};trie={}
for row in rows:
 s,t,l=row['code'].split('_');reverse[s][row['glyphs']].add(l);last[s][row['glyphs']]=l
 if s=='prefix':
  node=trie
  for ch in row['glyphs']:node=node.setdefault(ch,{})
  node.setdefault(None,set()).add(l)
def readings(token):
 uni=sorted(reverse['unigram'].get(token,set()));bi=set();node=trie
 for j,ch in enumerate(token):
  if ch not in node:break
  node=node[ch]
  if j+1<len(token):
   for a in node.get(None,set()):
    for b in reverse['suffix'].get(token[j+1:],set()):bi.add(a+b)
 return uni,sorted(bi)
def original_policy(token,basic):
 uni=last['unigram'].get(token);bi=[];node=trie
 for j,ch in enumerate(token):
  if ch not in node:break
  node=node[ch];pre=token[:j+1];suf=token[j+1:]
  if j+1<len(token) and pre in last['prefix'] and suf in last['suffix']:
   pair=last['prefix'][pre]+last['suffix'][suf]
   if pair not in bi:bi.append(pair)
 options=[uni] if basic and uni else bi if basic else ([uni] if uni else [])+bi
 return '[?]' if not options else options[0] if len(options)==1 else '('+'|'.join(options)+')'
# Separate selection and compilation of original functions; no imports/top-level/file path.
module=ast.parse(Path(paths['decrypt_naibbe.py']).read_text(encoding='utf-8-sig'));names={'_uniq','build_reverse_mappings','decrypt_naibbe_token','decrypt_compound_token'};nodes=[n for n in module.body if isinstance(n,ast.FunctionDef) and n.name in names];assert set(n.name for n in nodes)==names;env={'MARK_COMPOUND':True};exec(compile(ast.Module(body=nodes,type_ignores=[]),'LR007 preserved decoder independent adapter','exec'),env)
class RowStream:
 def iterrows(self):
  for i,row in enumerate(rows):yield i,dict(row)
maps=env['build_reverse_mappings'](RowStream());assert maps[:3]==tuple(last[s] for s in states) and maps[3]==set(x['glyphs'] for x in rows)
us=[json.loads(x) for x in (O/'unigrams.jsonl').read_text(encoding='utf8').splitlines()];bs=[json.loads(x) for x in (O/'bigrams.jsonl').read_text(encoding='utf8').splitlines()];assert len(us)==156 and len(bs)==24336
expected_uni=[(f'unigram_{t}_{l}',l) for t in tables for l in letters];prefix=[(f'prefix_{t}_{l}',l) for t in tables for l in letters];suffix=[(f'suffix_{t}_{l}',l) for t in tables for l in letters];catalog=defaultdict(set)
for pc,a in prefix:
 for sc,b in suffix:catalog[mapping.get(pc,pc)+mapping.get(sc,sc)].add((pc,sc))
original_calls=0
for x,(code,l) in zip(us,expected_uni):
 glyph=mapping.get(code,code);u,b=readings(glyph);expected=dict(code=code,plaintext=l,ciphertext=glyph,active=l in active,mapped=code in mapping,unigram_readings=u,bigram_readings=b,basic=original_policy(glyph,True),all_mode=original_policy(glyph,False));assert x==expected
 for flag,key in [(True,'basic'),(False,'all_mode')]:assert env['decrypt_naibbe_token'](glyph,*maps,basic=flag,compound=False)==x[key];original_calls+=1
for x,((pc,a),(sc,b)) in zip(bs,((p,s) for p in prefix for s in suffix)):
 glyph=mapping.get(pc,pc)+mapping.get(sc,sc);u,v=readings(glyph);one=glyph not in reverse['unigram'];two=one and catalog[glyph]=={(pc,sc)};expected=dict(prefix_code=pc,suffix_code=sc,plaintext=a+b,ciphertext=glyph,active=a in active and b in active,mapped=pc in mapping and sc in mapping,raw_catalog_choices=len(catalog[glyph]),unigram_readings=u,bigram_readings=v,v1_accepted=one,v2_safe=two,basic=original_policy(glyph,True),all_mode=original_policy(glyph,False));assert x==expected
 for flag,key in [(True,'basic'),(False,'all_mode')]:assert env['decrypt_naibbe_token'](glyph,*maps,basic=flag,compound=False)==x[key];original_calls+=1
au=[x for x in us if x['active']];ab=[x for x in bs if x['active']];pair_groups=defaultdict(list)
for x in ab:pair_groups[x['plaintext']].append(x)
pairs=[dict(plaintext=a+b,choices=len(pair_groups[a+b]),v1_accepted=sum(x['v1_accepted'] for x in pair_groups[a+b]),v2_safe=sum(x['v2_safe'] for x in pair_groups[a+b]),different_plaintext_choices=sum(len(set(x['unigram_readings']+x['bigram_readings']))!=1 for x in pair_groups[a+b])) for a in active for b in active];missing=[f'{s}_{t}_{l}' for s in states for t in tables for l in active if f'{s}_{t}_{l}' not in mapping];v1=[x for x in ab if x['v1_accepted']];v2=[x for x in ab if x['v2_safe']];predicates=dict(active_mapping_complete=not missing,active_unigram_unique_and_recovered=all(x['unigram_readings']==[x['plaintext']] and x['basic']==x['plaintext'] for x in au),v1_allowed_unique_plaintext=all(set(x['unigram_readings']+x['bigram_readings'])=={x['plaintext']} for x in v1),v2_safe_choice_every_pair=all(z['v2_safe'] for z in pairs),decoder_v1_exact=bool(v1) and all(x['basic']==x['plaintext'] for x in v1),decoder_v2_exact=bool(v2) and all(x['basic']==x['plaintext'] for x in v2));domains={}
for name,un,bi in [('canonical23',au,ab),('prototype26',us,bs)]:
 domains[name]=dict(unigram_choices=len(un),bigram_choices=len(bi),unigram_mapped=sum(x['mapped'] for x in un),bigram_mapped=sum(x['mapped'] for x in bi),unigram_basic_exact=sum(x['basic']==x['plaintext'] for x in un),bigram_multiple_plaintexts=sum(len(set(x['unigram_readings']+x['bigram_readings']))>1 for x in bi),bigram_unigram_collision=sum(bool(x['unigram_readings']) for x in bi),bigram_raw_alias_or_collision=sum(x['raw_catalog_choices']>1 for x in bi),v1_accepted=sum(x['v1_accepted'] for x in bi),v1_basic_exact=sum(x['v1_accepted'] and x['basic']==x['plaintext'] for x in bi),v2_safe=sum(x['v2_safe'] for x in bi),v2_basic_exact=sum(x['v2_safe'] and x['basic']==x['plaintext'] for x in bi))
counters=dict(unigrams=[x for x in au if x['unigram_readings']!=[x['plaintext']] or x['basic']!=x['plaintext']],v1_ambiguity=[x for x in v1 if set(x['unigram_readings']+x['bigram_readings'])!={x['plaintext']}],v1_decode=[x for x in v1 if x['basic']!=x['plaintext']],v2_decode=[x for x in v2 if x['basic']!=x['plaintext']],v2_unavailable_pairs=[x for x in pairs if not x['v2_safe']]);overwrites={s:[dict(ciphertext=g,letters=sorted(ls)) for g,ls in sorted(reverse[s].items()) if len(ls)>1] for s in states};expected=dict(table_rows=len(rows),missing_active_codes=missing,missing_prototype_codes=[f'{s}_{t}_{l}' for s in states for t in tables for l in letters if f'{s}_{t}_{l}' not in mapping],domains=domains,predicates=predicates,joint_necessary_qualification=all(predicates.values()),per_pair=pairs,counterexamples=counters,reverse_different_letter_overwrites=overwrites);assert load(O/'summary.json')==expected
norm=load(O/'normalization_controls.json');assert len(norm)==36 and all(x['actual']==x['expected'] and x['pass_expected'] for x in norm)
for name in ('naibbe.py','naibbe_v2.py','naibbe_cv_vc_reuse.py'):
 tree=ast.parse(Path(paths[name]).read_text(encoding='utf-8-sig'));node=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='clean_line');e={'unicodedata':unicodedata};exec(compile(ast.Module(body=[node],type_ignores=[]),'independent cleaner selector','exec'),e)
 for x in norm:
  if x['source']==name:assert e['clean_line'](x['input'])==x['actual']
 checks=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CARD_WEIGHTS' for t in x.targets));assert all(set(d)==set(tables) and min(d.values())>=2 for d in checks.values())
tree=ast.parse(Path(paths['naibbe_v2.py']).read_text(encoding='utf-8-sig'));selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'build_bigram_catalog','generate_placeholder_tables'}];e={'defaultdict':defaultdict,'ALPHABET':list(letters),'TABLES':list(tables),'STATES':list(states)};exec(compile(ast.Module(body=selected,type_ignores=[]),'independent catalog selector','exec'),e);assert dict(e['build_bigram_catalog'](letters,tables,mapping))==dict(catalog);p=e['generate_placeholder_tables']();assert all(p[t][s,l]==f'{s}_{t}_{l}' for s in states for t in tables for l in letters)
assert load(O/'source_function_checks.json')==dict(full_catalog_matches=True,prototype_codes=468,normalization_cases=36,all_normalization_controls_match=True,both_decks_all_table_pairs_possible=True,selected_function_AST_only=True,full_source_scripts_imported=False);prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=22,CSV_rows=len(rows),unigram_choices=156,bigram_choices=24336,original_decoder_calls=original_calls,canonical_plaintext_pairs=529,normalization_cases=36,independent_character_trie_and_cartesian_reconstruction=True,all_counterexamples_and_predicates_exact=True,shared_original_function_AST_interface_disclosed=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start,new_corpus_or_native_exposure=False));print(load(O/'validation.json'))
