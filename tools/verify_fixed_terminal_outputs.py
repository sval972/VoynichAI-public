"""E040 independent reconstruction from all_lines; no runner import."""
import sys,gzip,json,hashlib,subprocess
from pathlib import Path
from fractions import Fraction
from collections import defaultdict,Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E040/v1';prior=prior_checks();r=load(out/'results.json');reg=load('data/metadata/E040_preregistration.json')
assert sha(reg['protocol'])==reg['sha256']==r['protocol_sha256'];assert reg['frozen_utc']<r['created_utc'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert sha('tools/analyze_fixed_terminal_outputs.py')==r['runner_sha256'];assert sha(out/'words.jsonl.gz')==r['word_ledger_sha256']
with gzip.open(out/'words.jsonl.gz','rt',encoding='utf-8') as f:stored=[json.loads(x) for x in f]
expected=[];checks=0
for s in r['summaries']:
 seed=s['seed'];base=ROOT/f'results/E026/v1/primary_{seed}';lines=(base/'all_lines.txt').read_text().splitlines()[1:];assert len(lines)==1199
 p=(base/'generated_only.txt').relative_to(ROOT).as_posix();assert sha(p)==reg['inputs'][p];assert lines==(ROOT/p).read_text().splitlines()
 rows=[]
 for n,line in enumerate(lines,1):
  words=line.split()
  for j,word in enumerate(words):rows.append(dict(seed=seed,line=n,index=j+1,line_words=len(words),word=word,ending=word[-1],position='last' if j==len(words)-1 else 'nonlast'))
 expected.extend(rows);assert len(rows)==s['total_words'];assert {str(k):v for k,v in Counter(len(x.split()) for x in lines).items()}==s['line_word_histogram']
 for panel in s['panels']:
  code=panel['panel'];minline=3 if code in 'AB' else 1;minword=2 if code in 'BD' else 1;selected=[x for x in rows if x['line_words']>=minline and len(x['word'])>=minword];assert panel['retained_words']==len(selected) and panel['excluded_words']==len(rows)-len(selected);assert panel['eligible_lines']==sum(len(x.split())>=minline for x in lines)
  tables={p:Counter(x['ending'] for x in selected if x['position']==p) for p in ['last','nonlast']}
  def rate(a,b):return str(Fraction(a,b)) if b else None
  for pos,counts in tables.items():
   v=panel['positions'][pos];total=sum(counts.values());pair=counts['r']+counts['m'];assert v==dict(words=total,endings=dict(counts),pair=pair,m_share=rate(counts['m'],pair),ending_rates={e:rate(c,total) for e,c in counts.items()});checks+=len(counts)
  L,N=tables['last'],tables['nonlast'];ld=L['r']+L['m'];nd=N['r']+N['m'];effect=Fraction(L['m'],ld)-Fraction(N['m'],nd) if ld and nd else None
  assert panel['delta']==(str(effect) if effect is not None else None);assert panel['prediction']==('unassessable' if effect is None else 'positive' if effect>0 else 'failed')
  assert panel['nonlast_fraction_by_ending']=={e:rate(N[e],N[e]+L[e]) for e in set(L)|set(N)}
assert expected==stored
p=subprocess.run([sys.executable,'tools/test_fixed_terminal_outputs.py'],cwd=ROOT,text=True,capture_output=True);log=p.stdout+p.stderr;(out/'scientific_tests.log').write_text(log,encoding='utf-8');assert p.returncode==0,log
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),word_rows=len(stored),panels=8,ending_cells=checks,scientific_tests=6,verifier_sha256=sha('tools/verify_fixed_terminal_outputs.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)
