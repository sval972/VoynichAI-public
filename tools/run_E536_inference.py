from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segmented_lexical_adapter import decode_key
p=load('data/metadata/E536_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E536_solver_input_binding_v1.json')['bindings']);o=Path('results/E536/v1');assert not (o/'summary.json').exists();start=time.monotonic();source=load('results/E498/v1/case_0.json')['input'];truth=source['actual_observed_key'];counter=load('results/E500/v1/admissible_countermodels.json')[0]['full_key'];variants={r['identity']:r for r in load(o/'dictionary_variant_inputs.json')};summaries=[]
for case in load(o/'prepared_cases.json'):
    identity=case['identity'];t=time.monotonic();error=None
    if t-start>p['phase_seconds']:error='CENSORED_TOTAL_PHASE_TIME'
    else:
        try:
            r=subprocess.run([sys.executable,'-X','utf8','tools/solve_E536_worker.py',identity],capture_output=True,timeout=p['child_seconds']);(o/f'{identity}_stdout.txt').write_bytes(r.stdout);(o/f'{identity}_stderr.txt').write_bytes(r.stderr)
            if r.returncode:error='REFUSED_WORKER_ERROR'
        except subprocess.TimeoutExpired as e:
            (o/f'{identity}_stdout.txt').write_bytes(e.stdout or b'');(o/f'{identity}_stderr.txt').write_bytes(e.stderr or b'');error='CENSORED_EXTERNAL_CHILD_TIME'
    if error:summary=dict(**case,status=error,seconds=time.monotonic()-t,not_zero_or_unique=True)
    else:
        raw=load(o/f'{identity}_raw_result.json');a=load(o/f'{identity}_adapter_bridge.json');keys=None if raw.get('keys') is None else sorted(decode_key(a,k) for k in raw['keys']);summary=dict(**case,status=raw['status'],seconds=time.monotonic()-t,solutions=None if keys is None else len(keys))
        if keys is not None:
            dump(o/f'{identity}_decoded_raw_keys.json',keys);summary.update(actual_key_present=truth in keys,countermodel_present=counter in keys)
            if variants[case['variant']]['oracle_base_retained'] and raw['status']=='COMPLETE':assert truth in keys and counter in keys
            ledger=[]
            for wi,actual in enumerate(source['actual_plaintext']):
                options=sorted({''.join(dict(key)[u] for u in source['encoded'][wi]) for key in keys});same=len(options)==1;ledger.append(dict(word_index=wi,readings=options,unanimous=same,unanimous_correct=(options[0]==actual) if same else None))
            dump(o/f'{identity}_word_reading_ledger.json',ledger);summary.update(unanimous_positions=sum(r['unanimous'] for r in ledger),wrong_unanimous=sum(r['unanimous_correct'] is False for r in ledger),varying_positions=sum(len(r['readings'])>1 for r in ledger))
    summaries.append(summary);dump(o/f'{identity}_evaluated_result.json',summary);dump(o/'progress.json',dict(completed=len(summaries),total=14,seconds=time.monotonic()-start));print(summary,flush=True)
for variant in variants:
    rows=[r for r in summaries if r['variant']==variant]
    if all(r['status']=='COMPLETE' for r in rows):assert load(o/f"{rows[0]['identity']}_decoded_raw_keys.json")==load(o/f"{rows[1]['identity']}_decoded_raw_keys.json")
positive=[r for r in summaries if r['variant'] in ['ORACLE_PLUS_010','ORACLE_PLUS_025','ORACLE_PLUS_050','ORACLE_PLUS_100']]
prediction='SUPPORTED' if any(r['status']=='COMPLETE' and r['solutions']>2 for r in positive) else 'REFUTED_IN_COMPLETE_MATRIX' if all(r['status']=='COMPLETE' and r['solutions']==2 for r in positive) else 'UNRESOLVED_CENSORING'
dump(o/'summary.json',dict(status='execution_complete_caps_preserved',cases=summaries,P2_extra_words_enlarge_set=prediction,seconds=time.monotonic()-start,oracle_base_and_known_unitizer_supplied=True,not_native_or_language_selection=True))
