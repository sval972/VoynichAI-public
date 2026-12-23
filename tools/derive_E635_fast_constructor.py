from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
from src.statistics.dictionary_dag_code_decision import _local_z3
runtime=inspect_pinned_runtime();z=_local_z3();syntax=z.AtMost(z.Bool('p0'),z.Bool('p1'),1).sexpr();assert syntax=='((_ at-most 1) p0 p1)';s=z.SolverFor('QF_FD');g=z.Bool('factor_active_0');s.add(z.Implies(g,z.BoolVal(False)));assert s.check(g)==z.unsat and [str(x) for x in s.unsat_core()]==['factor_active_0']
old=Path('src/statistics/boolean_support_table_decision.py');new=Path('src/statistics/boolean_support_table_smt2_decision.py');assert not new.exists();t=old.read_text(encoding='utf8');t=t.replace('nv=len(variables);check_seconds=0','nv=len(variables);check_seconds=0;formula_bytes=0;negative_core=None');t=t.replace('variables=nv,compile_seconds=','variables=nv,formula_bytes=formula_bytes,negative_core_group_indices=negative_core,constructor="NUMERIC_SMT2_NATIVE_PARSE_TRACKED_FACTORS",compile_seconds=')
start=t.index('        tick();z3=_local_z3();solver=');end=t.index('    model=solver.model();',start)
block='''        tick();z3=_local_z3();pairs=sorted(variables);names={p:'support_choice_'+str(i) for i,p in enumerate(pairs)};literals={p:z3.Bool(name) for p,name in names.items()};group_names=['factor_active_'+str(i) for i in range(len(normalized))];assumptions=[z3.Bool(name) for name in group_names];decls={name:literals[p] for p,name in names.items()};decls.update(zip(group_names,assumptions));byunit={};byvalue={};lines=[]
        for u,v in pairs:byunit.setdefault(u,[]).append(names[u,v]);byvalue.setdefault(v,[]).append(names[u,v])
        for family in [byunit,byvalue]:
            for ls in family.values():
                tick()
                if len(ls)>1:lines.append('(assert ((_ at-most 1) '+' '.join(ls)+'))')
        for p in base:lines.append('(assert '+names[p]+')')
        cache={};assembled=0
        for gi,group in enumerate(normalized):
            terms=[]
            for r in group:
                assembled+=1
                if assembled%128==0:tick()
                if r not in cache:
                    values=[names[p] for p in r];cache[r]='true' if not values else values[0] if len(values)==1 else '(and '+' '.join(values)+')'
                terms.append(cache[r])
            expression='false' if not terms else terms[0] if len(terms)==1 else '(or '+' '.join(terms)+')';lines.append('(assert (=> '+group_names[gi]+' '+expression+'))');tick()
        text='\\n'.join(lines);assert text.isascii();formula_bytes=len(text)
        if formula_bytes>268435456:return finish('UNSUPPORTED_SCOPE',reason='FORMULA_TEXT_BYTE_CAP')
        tick();solver=z3.SolverFor('QF_FD');solver.set(timeout=timeout_ms,rlimit=resource_limit,random_seed=0);solver.add(z3.parse_smt2_string(text,decls=decls));tick()
    except _CompileCap:return finish('UNKNOWN_CENSORED',reason='COMPILATION_TIME_CAP')
    ts=time.monotonic();answer=solver.check(*assumptions);check_seconds=time.monotonic()-ts
    if answer==z3.unknown:return finish('UNKNOWN_CENSORED',reason=solver.reason_unknown(),complete=True)
    if answer==z3.unsat:
        positions={name:i for i,name in enumerate(group_names)};core=[str(x) for x in solver.unsat_core()];assert core and len(set(core))==len(core) and set(core)<=set(positions);negative_core=sorted(positions[name] for name in core)
        return finish('IMPOSSIBLE',reason='COMPLETE_TRACKED_BOOLEAN_CARDINALITY_FORMULA',complete=True)
'''
t=t[:start]+block+t[end:];new.write_text(t,encoding='utf8')
oldtest=Path('tests/test_boolean_support_table_decision.py');newtest=Path('tests/test_boolean_support_table_smt2_decision.py');assert not newtest.exists();tt=oldtest.read_text(encoding='utf8').replace('from src.statistics.boolean_support_table_decision import','from src.statistics.boolean_support_table_smt2_decision import');needle="\nif __name__=='__main__':";assert needle in tt
extra='''
    def test_tracked_core(self):
        r=self.call(groups=[[[[0,'a']]],[[[0,'b']]],[[]]]);self.assertEqual(r['status'],'IMPOSSIBLE');core=r['negative_core_group_indices'];self.assertTrue({0,1}<=set(core)<=set(range(3)))
    def test_base_core(self):
        from src.statistics.finite_support_table_bitset_decision import decide_tables
        s=dict(unit_inventory=[0,1,2],atom_alphabet=list('ab'),groups=[[[[0,'a']]],[[[1,'b']]]],base_bindings=[[2,'a']]);r=decide_boolean_tables(**s);core=r['negative_core_group_indices'];self.assertEqual(decide_tables(**dict(s,groups=[s['groups'][i] for i in core]))['status'],'IMPOSSIBLE')
    def test_identifier_safety(self):
        r=self.call(atom_alphabet=['\\n',')'],groups=[[[[0,'\\n']]],[[[1,')']]]]);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(dict(r['witness']['bindings']),{0:'\\n',1:')'});self.assertGreater(r['formula_bytes'],0)
''';tt=tt.replace(needle,'\n'+extra+needle);newtest.write_text(tt,encoding='utf8')
p=Path('data/metadata/E635_source_derivation.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),source=old.as_posix(),source_sha256=sha(old),derived=new.as_posix(),derived_sha256=sha(new),old_tests=oldtest.as_posix(),old_tests_sha256=sha(oldtest),derived_tests=newtest.as_posix(),derived_tests_sha256=sha(newtest),validation_caps_and_witness_projection_unchanged=True,constructor_edits='Numeric SMT2/API declarations, native parsing, all-factor assumptions and returned group core; same all-groups ordinary predicate',local_API_capability_check_not_corpus_experiment=True,AtMost_syntax=syntax,assumption_core_example=['factor_active_0'],runtime=runtime));print(dict(status='DERIVED_FAST_TRACKED_CONSTRUCTOR',tests=16))
