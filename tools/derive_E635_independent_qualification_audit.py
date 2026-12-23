from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/verify_E618_table_solver.py');new=Path('tools/verify_E635_fast_qualification.py');assert not new.exists();t=old.read_text(encoding='utf8');replacements={"['preregistration','input_freeze','output_freeze']":"['preregistration','qualification_output_freeze']","data/metadata/E618_":"data/metadata/E635_","check_guard('E618_SOURCE_FREE_TABLE_DECISIONS')":"check_guard('E635_FAST_BOOLEAN_QUALIFICATION')","out=Path('results/E618/v1')":"out=Path('results/E635/v1/QUAL')","cases=read(out/'cases.jsonl.gz')":"cases=read('results/E618/v1/cases.jsonl.gz')","read(out/'large_truth_AUDIT_ONLY.jsonl.gz')":"read('results/E618/v1/large_truth_AUDIT_ONLY.jsonl.gz')","'Ran 14 tests'":"'Ran 16 tests'","fixtures=14":"fixtures=16","positive=0;summary=":"positive=0;core_checks=0;summary=","no_table_engine_or_producer_import=True":"no_boolean_engine_or_producer_import=True,independent_bitset_for_large_cores=True,negative_core_questions_checked=core_checks"}
for a,b in replacements.items():assert a in t,a;t=t.replace(a,b)
needle='        counts[expected]+=1';assert needle in t
extra='''        if expected=='IMPOSSIBLE' and D>=len(units):
            core=r['negative_core_group_indices'];assert isinstance(core,list) and core and len(set(core))==len(core) and all(type(i) is int and 0<=i<len(s['groups']) for i in core);subset=dict(s,groups=[s['groups'][i] for i in core])
            if c['mode']!='ORIGINAL_LARGE':assert not any(matches(full,subset) for full in families[identity])
            else:
                from src.statistics.finite_support_table_bitset_decision import decide_tables
                independent=decide_tables(**subset,max_nodes=100000,max_states=100000,max_seconds=15);assert independent['status']=='IMPOSSIBLE'
            core_checks+=1
''';t=t.replace(needle,extra+needle);t=t.replace("assert processed==summary['processed']==69792", "assert core_checks==14987;assert processed==summary['processed']==69792");new.write_text(t,encoding='utf8');p=Path('data/metadata/E635_audit_derivation.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),source=old.as_posix(),source_sha256=sha(old),derived=new.as_posix(),derived_sha256=sha(new),literal_replacements=replacements,additional_core_checks='All small full-key families; independently qualified bitset decision on large cores; no minimum-core claim',original_full_key_oracle_logic_preserved=True))
