"""New E432 evaluation entrypoints derived from unchanged qualified E428."""
from pathlib import Path
def once(t,a,b):
    assert t.count(a)==1,(a,t.count(a));return t.replace(a,b,1)
p=Path('tools/run_E432_validation_reader.py');a=Path('tools/verify_E432_validation_reader.py');assert not p.exists() and not a.exists()
for source,dest in [('tools/run_E428_known_train_canary.py',p),('tools/verify_E428_known_train_canary.py',a)]:
    t=Path(source).read_text(encoding='utf8').replace('E428_preregistration','E432_preregistration').replace("Path('results/E428/v1')","Path('results/E432/prediction_v1')").replace('results/E402/v1/training_records.json','results/E432/source_v1/validation_records.json')
    t=once(t,"P=load('data/metadata/E432_preregistration.json');verify_bindings(P['bindings']);", "P=load('data/metadata/E432_preregistration.json');verify_bindings(P['bindings']);X=load('data/metadata/E432_extracted_binding_v1.json');verify_bindings(X['bindings']);assert load('results/E432/source_v1/independent_source_audit.json')['status']=='pass';")
    t=t.replace("ledger[r['row_index']]['role']=='TRAIN'","ledger[r['row_index']]['role']=='VAL'").replace("ledger[i]['role']=='TRAIN'","ledger[i]['role']=='VAL'")
    t=t.replace("'TRAIN' if kind=='source' else 'SYNTHETIC_TRAIN_BACKGROUND'","'VAL' if kind=='source' else 'SYNTHETIC_VAL_BACKGROUND'")
    t=t.replace("source_rows=32,cases=96","source_rows=5,cases=15").replace('len(outputs)==96','len(outputs)==15').replace('len(rows)==96','len(rows)==15').replace("==metrics['median']['valid_empty_decodes']==32","==metrics['median']['valid_empty_decodes']==5").replace('no_new_rows_or_Parquetdecode_or_manual_views','no_additional_rows_or_Parquetdecode_or_manual_views_during_prediction').replace('no_new_rows_or_Parquetdecode_manual_native_protected_exposure','no_additional_rows_Parquetdecode_manual_native_FINAL_exposure_during_prediction_audit').replace('no_native_or_protected_values=True','no_native_or_FINAL_values=True').replace('no_native_or_protected_evaluation=True','no_native_or_FINAL_evaluation=True')
    for old,new in [('K1','V1'),('K2','V2'),('K3','V3'),('K4','V4'),('K5','V5')]:t=t.replace(old,new)
    if dest==p:
        t=once(t,"from tools.E428_canary_metrics import score,aggregate,minimum","from tools.E428_canary_metrics import score,aggregate,minimum\nimport subprocess")
        t=once(t,"    import numpy as np", "    q=subprocess.run([sys.executable,'-m','unittest','tests.test_E432_validation_selection','tests.test_E428_canary_metrics'],capture_output=True,text=True);(R/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr\n    import numpy as np")
        t=once(t,"indices=load('results/E401/v1/pilot_row_selection.json')['row_indices']","indices=P['validation_indices']")
        t=once(t,'len(records)==32','len(records)==5')
    else:
        t=once(t,"assert len(rows)==15;ledger=", "assert len(rows)==15 and len(records)==5 and [r['row_index'] for r in records]==P['validation_indices'];ledger=")
        t=once(t,"assert row['position']==position and row['kind']==kind and row['row_index']==record['row_index'] and row['id']==record['id'];", "assert row['position']==position and row['kind']==kind and row['row_index']==record['row_index'] and row['id']==record['id'] and row['role']==('VAL' if kind=='source' else 'SYNTHETIC_VAL_BACKGROUND');")
        t=once(t,"R=Path('results/E432/prediction_v1');", "F=load('data/metadata/E432_completed_producer_binding_v1.json');verify_bindings(F['bindings']);R=Path('results/E432/prediction_v1');")
        t=once(t,"dump(R/'independent_audit.json'", "original=dict(np.load('results/E426/v1/loaded_parameters.npz',allow_pickle=False));assert all(np.array_equal(v.detach().cpu().numpy(),original[k]) for k,v in model.nn.state_dict().items());verify_bindings(F['bindings']);dump(R/'independent_audit.json'")
    dest.write_text(t,encoding='utf8')
print('Frozen E432 entrypoints prepared; original E428 unchanged')
