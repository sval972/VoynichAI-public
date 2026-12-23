"""Restricted sealed TRAIN/model input alignment for E1128."""
from tools.E1124_inputs import load,gz,sha,IDENTITY
def permitted_binding(p):
    p=p.replace('\\','/')
    return '..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1125,1126,1127,1128))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
def verify(packet):
    for p,h in packet['bindings'].items():
        if not permitted_binding(p):raise ValueError('Unregistered raw/protected/source binding refused: '+p)
        assert sha(p)==h,p
def baseline(view,fold,row):
    index=row['source_index'];fp=f'results/E1124/v1/{view}/fold{fold}/evaluation_{index}.json.gz';ep=f'results/E1125/v1/{view}/fold{fold}/evaluation_{index}.json.gz'
    f=gz(fp);e=gz(ep)
    assert all(f[k]==e[k]==row[k] for k in IDENTITY) and f['cuts']==list(row['cuts']) and e['actual_words']==len(row['cuts'])+1
    assert e['original_path']==fp and e['original_sha256']==sha(fp)
    assert abs(f['direct_continuous_full_log_probability']-f['score']['log_probabilities']['CONTINUOUS']['full'])<=1e-9
    return dict(full=f['direct_continuous_full_log_probability'],eligible_bits=e['score']['conditional_losses_bits']['CONTINUOUS'],bindings={p:sha(p) for p in (fp,ep)})
