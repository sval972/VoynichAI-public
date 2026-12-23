"""Frozen TRAIN factor/score alignment; manifests do not reopen raw source bindings."""
from tools.E1124_inputs import load,gz,sha,IDENTITY
def permitted_binding(p):
    p=p.replace('\\','/')
    return (p.startswith(tuple(f'results/E{i}/' for i in (1120,1121,1122,1123,1124,1125,1126,1127))) or
        p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/'))) and '..' not in p.split('/') and ':' not in p
def verify(packet):
    for p,h in packet['bindings'].items():
        if not permitted_binding(p):raise ValueError('Unregistered raw/protected/outside binding refused: '+p)
        assert sha(p)==h,p
def line_inputs(view,fold,row):
    i=row['source_index'];base=f'results/E1120/v2/{view}/fold{fold}/line_{i}.json.gz';lm=f'results/E1121/v1/{view}/fold{fold}/line_{i}.json.gz'
    full=f'results/E1124/v1/{view}/fold{fold}/evaluation_{i}.json.gz';eligible=f'results/E1125/v1/{view}/fold{fold}/evaluation_{i}.json.gz'
    values={k:gz(p) for k,p in (('mix',base),('lm',lm),('full',full),('eligible',eligible))}
    for v in values.values():
        assert all(v[k]==row[k] for k in IDENTITY)
    for k in ('mix','lm','full'):assert values[k]['cuts']==list(row['cuts'])
    assert values['eligible']['actual_words']==len(row['cuts'])+1
    assert values['lm']['original_path']==base and values['lm']['original_sha256']==sha(base)
    assert values['eligible']['original_path']==full and values['eligible']['original_sha256']==sha(full)
    assert values['mix']['stream']==values['lm']['stream']==list(row['stream']) and values['mix']['n_words']==len(row['cuts'])+1
    values['bindings']={p:sha(p) for p in (base,lm,full,eligible)};return values
