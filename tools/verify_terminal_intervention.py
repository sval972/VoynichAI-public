"""E042 independent raw-output/source/ratio reconstruction."""
import sys,json,gzip,hashlib,subprocess
from pathlib import Path
from collections import Counter
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E042/v1';m=load(out/'manifest.json');a=load(out/'analysis_v2.json');reg=load('data/metadata/E042_preregistration.json');prior=prior_checks()
assert m['status']=='run_complete';assert reg['frozen_utc']<m['created_utc']<a['created_utc'];assert sha(reg['protocol'])==reg['sha256']==m['protocol_sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert sha('tools/run_terminal_intervention.py')==m['runner_sha256'];assert sha('tools/analyze_terminal_intervention_v2.py')==a['analyzer_sha256']
for p,h in m['artifacts'].items():assert sha(p)==h,p
for p,h in load('results/E026/v1/manifest.json')['toolchain'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
old='        String newToken = Glyph.replaceLineFinalGlyph(lastToken);';replacements={'BASE':old,'IDENTITY':'        String newToken = lastToken; // E042 identity intervention','BLOCK_LR':'        String newToken = (lastToken.equals("ol") || lastToken.equals("or") || lastToken.equals("al") || lastToken.equals("ar")) ? lastToken : Glyph.replaceLineFinalGlyph(lastToken); // E042 same-length intervention'}
for variant,files in m['sources'].items():
 assert len(files)==30
 for f in files:
  assert sha(f['original'])==f['original_sha256'] and sha(f['adapted'])==f['adapted_sha256'];b=(ROOT/f['original']).read_bytes();c=(ROOT/f['adapted']).read_bytes()
  if Path(f['original']).name=='SelfCitationTextGenerator.java':assert b.count(old.encode())==1;assert c==b.replace(old.encode(),replacements[variant].encode())
  else:assert b==c
assert len(m['processes'])==12 and all(p['exit_code']==0 and p['seconds']<60 for p in m['processes']);assert len(m['runs'])==9
for run in m['runs']:
 d=out/run['name'];seed=run['seed'];raw=d/'generate/generated_text.txt';assert sha(raw)==run['raw_sha256'];assert raw.stat().st_size<=1000000;assert (d/'conf.properties').read_bytes()==(ROOT/f'results/E026/v1/primary_{seed}/conf.properties').read_bytes();rawlines=[x for x in raw.read_text().splitlines() if x and not x.startswith('#')];assert len(rawlines)==1200;assert rawlines[1:]==(d/'generated_only.txt').read_text().splitlines();assert sha(d/'generated_only.txt')==run['generated_only_sha256']
 if run['variant']=='BASE':assert sha(raw)==sha(f'results/E026/v1/primary_{seed}/generate/generated_text.txt')
 if run['replay']:assert sha(raw)==sha(out/(run['variant']+'_'+str(seed))/'generate/generated_text.txt')
 assert run['same_as_E026']==(sha(raw)==sha(f'results/E026/v1/primary_{seed}/generate/generated_text.txt'))
with gzip.open(out/'words_v2.jsonl.gz','rt',encoding='utf-8') as f:words=[json.loads(x) for x in f]
assert sha(out/'words_v2.jsonl.gz')==sha(out/'words.jsonl.gz');expected=[];base={};cells=0
for s in a['runs']:
 variant,seed=s['variant'],s['seed'];raw=out/(variant+'_'+str(seed))/'generate/generated_text.txt';lines=[x for x in raw.read_text().splitlines() if x and not x.startswith('#')][1:];rows=[]
 for n,line in enumerate(lines,1):
  spellings=line.split(' ');assert all(x and x.isascii() and x.isalpha() and x.islower() for x in spellings)
  for j,w in enumerate(spellings,1):rows.append(dict(seed=seed,line=n,index=j,line_words=len(spellings),word=w,ending=w[-1],position='last' if j==len(spellings) else 'nonlast',variant=variant))
 expected+=rows;assert len(rows)==s['words'];assert sum(x['ending']=='m' for x in rows)==s['m_words'];rate=Fraction(s['m_words'],len(rows));assert str(rate)==s['m_rate'];assert {str(k):v for k,v in Counter(len(x.split(' ')) for x in lines).items()}==s['line_word_histogram']
 if variant=='BASE':base[seed]=rate
 diff=(base[seed]-rate)/base[seed] if base[seed] else None;assert s['reduction_from_base']==(str(diff) if diff is not None else None)
 prediction='control' if variant=='BASE' else ('unassessable' if diff is None else 'passed' if diff>=Fraction(3,4) else 'failed') if variant=='IDENTITY' else 'passed' if rate<base[seed] else 'failed';assert s['prediction']==prediction
 for p in s['panels']:
  code=p['panel'];minline=3 if code in 'AB' else 1;minword=2 if code in 'BD' else 1;selected=[x for x in rows if x['line_words']>=minline and len(x['word'])>=minword];assert len(selected)==p['retained_words'];assert p['excluded_words']==len(rows)-len(selected);assert p['eligible_lines']==sum(len(x.split(' '))>=minline for x in lines)
  tables={pos:Counter(x['ending'] for x in selected if x['position']==pos) for pos in ['last','nonlast']}
  def f(n,d):return str(Fraction(n,d)) if d else None
  for pos,c in tables.items():
   total=sum(c.values());pair=c['r']+c['m'];assert p['positions'][pos]==dict(words=total,endings=dict(c),pair=pair,m_share=f(c['m'],pair),ending_rates={e:f(v,total) for e,v in c.items()});cells+=len(c)
  L,N=tables['last'],tables['nonlast'];ld=L['m']+L['r'];nd=N['m']+N['r'];delta=Fraction(L['m'],ld)-Fraction(N['m'],nd) if ld and nd else None;assert p['delta']==(str(delta) if delta is not None else None);assert p['prediction']==('unassessable' if delta is None else 'positive' if delta>0 else 'failed');assert p['nonlast_fraction_by_ending']=={e:f(N[e],N[e]+L[e]) for e in set(L)|set(N)}
 if variant=='BASE':assert s['panels']==next(x for x in load('results/E040/v1/results.json')['summaries'] if x['seed']==seed)['panels']
assert expected==words
oldanalysis=load(out/'analysis.json');assert len(oldanalysis['runs'])==len(a['runs'])
for oldrun,newrun in zip(oldanalysis['runs'],a['runs']):assert oldrun=={k:v for k,v in newrun.items() if k!='line_word_histogram'}
p=subprocess.run([sys.executable,'tools/test_terminal_intervention.py'],cwd=ROOT,capture_output=True,text=True);log=p.stdout+p.stderr;assert p.returncode==0,log;(out/'scientific_tests.log').write_text(log,encoding='utf-8')
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),raw_output_runs=9,baseline_E026_matches=3,deterministic_variant_replays=3,original_source_files_checked=90,word_rows=len(words),panels=24,ending_cells=cells,scientific_tests=7,initial_analysis_histogram_omission_preserved=True,verifier_sha256=sha('tools/verify_terminal_intervention.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)
