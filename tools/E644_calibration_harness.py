"""Generic blind/length-only workers; no truth or construction metadata parsed."""
from pathlib import Path
import time,gzip,json,collections
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.word_pattern_support import PatternCache,compile_tables
from src.statistics.finite_support_table_bitset_decision import decide_tables
from src.statistics.fixed_length_support import compile_fixed_lengths,decide_fixed_length_tables

def run(kind):
    assert kind in ['BLIND','ASSISTED'];p=load('data/metadata/E644_preregistration.json')
    for n in ['preregistration','preparation_code_freeze','input_freeze','blind_code_freeze']:
        verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
    check_guard('E644_INDEPENDENT_CONTROL_INPUT_AUDIT')
    if kind=='ASSISTED':
        verify_bindings(load('data/metadata/E644_blind_output_freeze.json')['bindings']);verify_bindings(load('data/metadata/E644_oracle_input_freeze.json')['bindings']);check_guard('E644_INDEPENDENT_BLIND_CALIBRATION_AUDIT')
        input_path='results/E644/v1/ORACLE_INPUT/models_with_lengths_only.jsonl.gz'
    else:input_path='results/E644/v1/INPUT/models_without_answers.jsonl.gz'
    out=Path('results/E644/v1')/kind;out.mkdir(exist_ok=False);(out/'cases').mkdir();start=time.monotonic();paths=[];counts=collections.Counter();compcounts=collections.Counter();halt=None;seen=[]
    with gzip.open(input_path,'rt',encoding='utf8') as f:
        for line in f:
            if time.monotonic()-start>=p['blind_phase_seconds' if kind=='BLIND' else 'assisted_phase_seconds'] or Path(p['stop_marker']).exists():break
            c=json.loads(line);assert set(c)==({'case_id','spec'} if kind=='BLIND' else {'case_id','spec','unit_lengths'});s=c['spec'];cache=None;censors=[];case_start=time.monotonic()
            options=dict(max_seconds=p['compiler_seconds'],max_rows_per_group=p['max_rows_per_group'],max_total_rows=p['max_total_rows'],max_pairs=p['max_pairs'])
            if kind=='BLIND':
                cache=PatternCache(max_nodes=1000000,max_keys=100000,pair_seconds=30,max_entries=100000);t=compile_tables(s,cache,**options)
                for identity,r in cache.entries.items():
                    if not r['enumeration_complete']:censors.append(dict(word_pattern=list(identity[0]),raw_pattern=list(identity[1]),L=identity[2],partial_result=r))
            else:t=compile_fixed_lengths(s,c['unit_lengths'],**options)
            rows=None if t['tables'] is None else [[r['bindings'] for r in table['rows']] for table in t['tables']]
            complete=t['status']=='COMPLETE';solver=None;reason=None
            if rows is None:
                status='IMPOSSIBLE' if complete else 'UNKNOWN_CENSORED';reason='CAPACITY_GUARD' if complete else t['stop_reason']
            elif not complete and any(not g for g in rows):
                status='UNKNOWN_CENSORED';reason='INCOMPLETE_FACTOR_COVERAGE'
            else:
                search=dict(max_seconds=p['search_seconds'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_codeword_length=s['max_codeword_length'])
                if kind=='BLIND':solver=decide_tables(s['unit_inventory'],s['atom_alphabet'],rows,**search)
                else:solver=decide_fixed_length_tables(s['unit_inventory'],s['atom_alphabet'],rows,c['unit_lengths'],**search)
                status=solver['status']
                if status=='IMPOSSIBLE' and not complete:status='UNKNOWN_CENSORED';reason='PARTIAL_SUPPORT_IS_NOT_A_MODEL_REJECTION'
                elif status=='UNKNOWN_CENSORED':reason=solver['stop_reason']
            record=dict(case_id=c['case_id'],method=kind,status=status,reason=reason,compilation=t,solver=solver,
                        censored_patterns=censors,cache_statistics=None if cache is None else dict(entries=len(cache.entries),hits=cache.hits),
                        no_teacher_key_or_intended_word_seed=True,seconds=time.monotonic()-case_start)
            if kind=='ASSISTED':record['unit_lengths']=c['unit_lengths']
            path=out/'cases'/(c['case_id']+'.jsonl.gz');savegz(path,[record]);paths.append(path.as_posix());seen.append(c['case_id']);counts[status]+=1;compcounts[t['status']]+=1
            if status=='IMPOSSIBLE':halt='KNOWN_POSITIVE_REJECTED'
            if sum(q.stat().st_size for q in out.rglob('*') if q.is_file())>=p['max_artifact_bytes']:halt=halt or 'ARTIFACT_BUDGET'
            dump(out/'progress.json',dict(processed=len(paths),counts=dict(counts),compilation_counts=dict(compcounts),seconds=time.monotonic()-start,halt=halt));print(dict(case_id=c['case_id'],compilation=t['status'],status=status,seconds=time.monotonic()-start),flush=True)
            if halt:break
    planned=['L'+str(i).zfill(4) for i in range(32)];dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt=='KNOWN_POSITIVE_REJECTED' else 'COMPLETE_EXECUTION' if len(paths)==32 and halt is None else 'CENSORED',method=kind,processed=len(paths),planned=32,case_paths=paths,counts=dict(counts),compilation_counts=dict(compcounts),not_run_case_ids=[cid for cid in planned if cid not in seen],halt=halt,seconds=time.monotonic()-start));assert halt!='KNOWN_POSITIVE_REJECTED'
