"""E096 saved-result export. No tokenization, decoding or new corpus statistics."""
import sys,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E096/v1';assert not out.exists();out.mkdir(parents=True);ev=[];tables={}
def select(id,path,selector):
 x=load(path)
 for k in selector:x=x[k]
 ev.append(dict(id=id,path=path,source_sha256=sha(path),selector=selector,value=x));return x
def row(id,path,conditions,field):
 a=load(path);ix=[i for i,r in enumerate(a) if all(r.get(k)==v for k,v in conditions.items())];assert len(ix)==1
 return select(id,path,[ix[0],field])
def table(key,headers,rows):
 tables[key]='| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)
rows=[]
for lang in ['LA','EN']:
 for arm in ['BIBLE','PREFIX','BALANCED']:
  path=f'results/E089/v1/{lang}/summary.json' if arm=='BALANCED' else 'results/E088/v1/summary.json';cond=dict(language=lang,arm='NEW' if arm=='PREFIX' else arm,repetition=0)
  vals=[row('domain_'+lang+'_'+arm+'_'+k,path,cond,k) for k in ['n','target_present','bigram_correct','bigram_wrong','bigram_abstained','net_gain']]
  rows.append([lang+' '+arm,str(vals[0]),str(vals[1]),'/'.join(map(str,vals[2:5])),str(vals[5])])
table('domain',['Control/model','Words','Truth in vocabulary','Correct / wrong / empty','Context gain'],rows)
rows=[]
for lang in ['LA','EN']:
 for arm in ['PREFIX','BALANCED','BIBLE']:
  vals=[row('position_'+lang+'_'+arm+'_'+pos,f'results/E090/v1/{lang}/summary.json',dict(arm=arm,position=pos),'bigram_correct') for pos in ['PREFIX','MIDDLE','TAIL']]
  n=row('position_'+lang+'_'+arm+'_n',f'results/E090/v1/{lang}/summary.json',dict(arm=arm,position='PREFIX'),'n');rows.append([lang+' '+arm,n]+vals)
table('position',['Control/model','Words per position','Beginning','Middle','End'],rows)
rows=[]
for lang in ['LA','EN']:
 for pos in ['PREFIX','MIDDLE','TAIL']:
  p='results/E093/v1/summary.json';c=dict(language=lang,position=pos);g=row('order_'+lang+'_'+pos+'_groups',p,c,'groups');a=row('order_'+lang+'_'+pos+'_unrestricted',p,c,'unrestricted_beats_all');b=row('order_'+lang+'_'+pos+'_length',p,c,'length_conditioned_beats_all');rows.append([lang+' '+pos,g,a,b])
table('order',['Control/position','Groups','Unrestricted: best rank','Same-length: best rank'],rows)
rows=[]
for ix,label in [(3,'IT EVA'),(19,'ZL EVA')]:
 p=f'results/E095/v1/configuration_{ix:02}.json';n=select('final_'+label+'_n',p,['denominators','tokens']);a=select('final_'+label+'_profile',p,['mechanisms','MISSING_ALLOWED','coordinate_maxima']);joint=select('final_'+label+'_joint',p,['mechanisms','MISSING_ALLOWED','joint_envelope_sets']);assert joint==[]
 rows.append([label,n,' / '.join(map(str,a)),f'{100*a[1]/n:.3f}%'])
for k,label in [('HE_BIBLE_FIT','Hebrew Bible'),('HE_INTRODUCTION','Hebrew introduction')]:
 p='results/E095/v1/summary.json';n=select('final_'+k+'_n',p,['controls',k,'words']);a=[select('final_'+k+'_'+str(i),p,['controls',k,'ranked',i,'count']) for i in range(5)];rows.append([label,n,' / '.join(map(str,a)),f'{100*a[1]/n:.3f}%'])
table('final',['View/source','Words','Ranked counts: 1 / 2 / 3 / 4 / 5','Second / words'],rows)
for key in ['counterexample','uncertainty']:
 tables['legacy_'+key]=load('results/E080/v1/tables.json')[key]
 for e in load('results/E080/v1/numeric_evidence.json'):
  if (key=='counterexample' and e['id'].startswith('counter_')) or (key=='uncertainty' and (e['id'].startswith('pool_') or e['id'].startswith('unc_'))):ev.append(e)
# Exact aggregate arithmetic is limited to previously saved group-comparison counts.
a=select('abstention_comparisons','results/E092/v1/abstention_summary.json',[])
counts={k:sum(r['comparisons'].get(k,0) for r in a) for k in ['greater','lower','equal']}
dump(out/'derived.json',dict(abstention=counts,arithmetic='Sum greater/lower/equal fields over all saved language/model/position rows; percentages in final table are 100*rank2_count/words.'))
dump(out/'numeric_evidence.json',ev);dump(out/'tables.json',tables)
dump(out/'export.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),exporter_sha256=sha(__file__),numeric_selectors=len(ev),tables=len(tables),prior_unique_hash_checks=len(prior_checks()),new_corpus_computation=False))
print('exported',len(ev),'selectors',len(tables),'tables',counts)
