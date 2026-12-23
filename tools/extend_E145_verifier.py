from pathlib import Path
p=Path('tools/verify_line_ctc_control.py');s=p.read_text(encoding='utf-8');s=s.replace("assert s['final']['paired']['development']['edit_errors']==329", """for role in ('fit','development'):
 subset=[z for z in initialouts if z['role']==role];n=sum(z['target_length'] for z in subset);e=sum(z['edit_errors'] for z in subset);metric=s['initial'][role];assert metric==load(O/'initial_metrics.json')[role] and metric['target_codepoints']==n and metric['edit_errors']==e and metric['CER']==e/n
for rec in epochs:
 if 'original_fit_metrics' not in rec:continue
 cp=next(c for c in checkpoints if c['epoch']==rec['epoch']);v=np.load(cp['path'])
 for arm in weights:
  errors=sum(distance(z['target'],predict(z['X'],v[arm+'_W'])) for z in fit);metric=rec['original_fit_metrics'][arm];assert metric['edit_errors']==errors and metric['CER']==errors/312
assert s['final']['paired']['development']['edit_errors']==329""");p.write_text(s,encoding='utf-8')
