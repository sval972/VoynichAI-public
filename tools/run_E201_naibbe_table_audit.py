from pathlib import Path
import sys,json,time,unittest,ast
from collections import defaultdict
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.naibbe_table_audit import parse_table,source_functions,choices,summarize,TABLES,STATES,LETTERS
O=Path('results/E201/v1');reg=load('data/metadata/E201_preregistration.json');assert O.exists() and not (O/'summary.json').exists()
for group in ('code','inputs'):
 for p,h in reg[group].items():assert sha(p)==h
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_naibbe_table_audit');result=unittest.TextTestRunner().run(suite);assert result.wasSuccessful() and result.testsRun==22
start=time.perf_counter();source=load('data/metadata/LR007_source_inventory_v2.json');paths={z['repository_path']:z['local_path'] for z in source['sources']};rows=parse_table(Path(paths['references/naibbe_tables.csv']).read_bytes())
dec=source_functions(paths['decrypt_naibbe.py'],['_uniq','build_reverse_mappings','decrypt_naibbe_token','decrypt_compound_token']);u,b=choices(rows,dec);summary=summarize(rows,u,b)
for name,records in [('unigrams',u),('bigrams',b)]:
 p=O/(name+'.jsonl');assert not p.exists();p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in records),encoding='utf8')
dump(O/'table_rows.json',rows);dump(O/'summary.json',summary)
v2=source_functions(paths['naibbe_v2.py'],['build_bigram_catalog','generate_placeholder_tables']);mapping={x['code']:x['glyphs'] for x in rows};catalog=v2['build_bigram_catalog'](list(LETTERS),list(TABLES),mapping);assert sum(len(v) for v in catalog.values())==24336
manual=defaultdict(set)
for x in b:manual[x['ciphertext']].add((x['prefix_code'],x['suffix_code']))
assert dict(catalog)==dict(manual);prototype=v2['generate_placeholder_tables']();assert all(prototype[t][s,l]==f'{s}_{t}_{l}' for t in TABLES for s in STATES for l in LETTERS)
fixtures=[('', ''),('AbC','abc'),('WJK','uuic'),('café','cafe'),('æœðþłßø','aeoedthlsso'),('a b','ab'),('ab\ncd','abcd'),('x-12.y!','xy'),('αβ','αβ'),('ע','ע'),('İ','i'),('abcdefghijklmnopqrstuvwxyz','abcdefghijklmnopqrstuvwxyz'.replace('w','uu').replace('j','i').replace('k','c'))];clean=[]
for name in ('naibbe.py','naibbe_v2.py','naibbe_cv_vc_reuse.py'):
 fn=source_functions(paths[name],['clean_line'])['clean_line']
 for x,expected in fixtures:
  actual=fn(x);clean.append(dict(source=name,input=x,expected=expected,actual=actual,pass_expected=actual==expected))
 weights=next(ast.literal_eval(n.value) for n in ast.parse(Path(paths[name]).read_text(encoding='utf-8-sig')).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CARD_WEIGHTS' for t in n.targets));assert set(weights)=={False,True} and all(set(w)==set(TABLES) and min(w.values())>=2 for w in weights.values())
dump(O/'normalization_controls.json',clean);dump(O/'source_function_checks.json',dict(full_catalog_matches=True,prototype_codes=468,normalization_cases=36,all_normalization_controls_match=all(x['pass_expected'] for x in clean),both_decks_all_table_pairs_possible=True,selected_function_AST_only=True,full_source_scripts_imported=False));dump(O/'execution.json',dict(seconds=time.perf_counter()-start,fixtures=22,unigrams=len(u),bigrams=len(b),new_native_or_corpus_content=False));print(dict(predicates=summary['predicates'],domains=summary['domains'],seconds=time.perf_counter()-start))
