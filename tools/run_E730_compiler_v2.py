from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.source_sound_lexer import parse_tables,SoundLexer,SOUND_KEYS,MARKER_KEYS
from src.statistics.source_sandhi_rules import generate_rules
from tests.test_source_rule_components_v2 import TestSourceRuleComponents
reg=load('data/metadata/E730_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E730_code_v2_freeze.json')['bindings'])
r=Path('results/E730/v2');assert not r.exists();r.mkdir(parents=True);start=time.perf_counter()
stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestSourceRuleComponents))
dump(r/'scientific_tests.json',dict(all_complete=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),output=stream.getvalue()))
assert result.wasSuccessful(),stream.getvalue()
commit=reg['source_commit'];table=Path(f'literature/raw/E729/{commit}/vidyut-lipi/src/autogen_schemes.rs');gen=Path(f'literature/raw/E728/{commit}/vidyut-sandhi/src/generator.rs')
parsed=parse_tables(table.read_text(encoding='utf8'));lexer=SoundLexer(parsed);rules=generate_rules(gen.read_text(encoding='utf8'))
dump(r/'parsed_tables.json',parsed);dump(r/'mapping_ledger.json',dict(sound_keys=SOUND_KEYS,marker_keys=MARKER_KEYS,aliases=lexer.alias_rows,excluded=lexer.excluded,policy='EXPLICIT_LITERAL_BASIC_SOUNDS_PLUS_TYPED_MARKERS_NO_NORMALIZATION',table_sha256=sha(table)))
aliases=sorted(lexer.mapping);rows=[]
for token in aliases:rows.append(dict(kind='SINGLE_ALIAS',input=[token],answer=lexer.convert_word(token)))
for left,right in product(aliases,repeat=2):
    assert time.perf_counter()-start<600
    rows.append(dict(kind='SEPARATE_COMPONENT_PAIR',input=[left,right],answer=lexer.convert_components([left,right])))
    rows.append(dict(kind='WHOLE_CONCATENATED_PAIR',input=[left+right],answer=lexer.convert_word(left+right)))
savegz(r/'conversion_grid.jsonl.gz',rows);savegz(r/'generated_rules.jsonl.gz',rules)
summary=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,scientific_fixtures=result.testsRun,sound_keys=len(SOUND_KEYS),marker_keys=len(MARKER_KEYS),literal_aliases=len(aliases),conversion_queries=len(rows),generated_rows=len(rules),unique_literal_triples=len({(q['first'],q['second'],q['result_literal']) for q in rules}),spaced_results=sum(' ' in q['result_literal'] for q in rules),empty_right_rows=sum(not q['second'] for q in rules),source_commit=commit,corpus_queries=0,original_Rust_executed=False,seconds=time.perf_counter()-start)
dump(r/'summary.json',summary);assert sum(p.stat().st_size for p in r.rglob('*') if p.is_file())<67108864;print(summary)
