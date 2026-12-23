from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,math
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.boundary_attribution import aggregate,unit_label
reg=load('data/metadata/E105_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
out=root/'results/E105/v1';assert not out.exists();t=subprocess.run([sys.executable,'-m','unittest','tests.test_boundary_attribution','-v'],capture_output=True,text=True,check=True);out.mkdir(parents=True);(out/'tests.txt').write_text(t.stdout+t.stderr,encoding='utf-8');allsummary={};alltops=[];labels={};maps=load('results/E008/v1/mapping_inventory.json')
for name,folder in zip(reg['source_names'],reg['source_folders']):
 source=out/name;source.mkdir();rows=[];pred=[p for p in readgz(folder+'/predictions.jsonl.gz') if p['budget']==512];scores=[s for s in readgz(folder+'/scores.jsonl.gz') if s['budget']==512];assert len(pred)==len(scores)==80;assert {(p['fold'],p['repetition']) for p in pred}=={(f,r) for f in range(5) for r in range(16)}
 for p,s in zip(pred,scores):
  assert (p['fold'],p['repetition'])==(s['fold'],s['repetition']);assert len(p['examples'])==len(p['predictions'])==192
  for e,q in zip(p['examples'],p['predictions']):
   g=q['bits']['CTX']-q['bits']['EDGE'];assert abs(g-math.log2(q['probabilities']['EDGE']/q['probabilities']['CTX']))<1e-12;rows.append(dict(source=name,fold=p['fold'],repetition=p['repetition'],window_index=e['window_index'],position=e['position'],x=e['x'],y=e['y'],c=e['c'],known_target=q['known_target'],probability_CTX=q['probabilities']['CTX'],probability_EDGE=q['probabilities']['EDGE'],gain=g))
 summary,cells,tops=aggregate(rows,name in ['IT_EVA','ZL_EVA']);assert abs(summary['ALL']['mean']-math.fsum(s['score']['gain']['CTX_minus_EDGE'] for s in scores)/80)<1e-11;known=sum(s['score']['known_boundaries'] for s in scores);expected=math.fsum(s['score']['known_bits']['CTX']-s['score']['known_bits']['EDGE'] for s in scores)/known;assert summary['KNOWN']['n']==known and abs(summary['KNOWN']['mean']-expected)<1e-11
 mapping={r['code']:r['spelling'] for r in maps[name.split('_')[0]]['scoped_rules']} if name.endswith('STA') else None;labels[name]=[unit_label(u,mapping) for u in sorted({r['x'] for r in rows}|{r['y'] for r in rows})];savegz(source/'occurrences.jsonl.gz',rows);dump(source/'cells.json',cells);dump(source/'tops.json',tops);dump(source/'summary.json',summary);allsummary[name]=summary;alltops.append(dict(source=name,tops=tops));print(name,summary['ALL'],flush=True)
dump(out/'summary.json',allsummary);dump(out/'unit_labels.json',labels);dump(out/'tops.json',alltops);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.relative_to(root).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}))
