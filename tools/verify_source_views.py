"""Independent E087 source/group/character scanner and fit-only exposure audit."""
import sys,hashlib,unicodedata as ud,subprocess
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
OUT=ROOT/'results/E087/v1'
def expected_spans(s,lang):
 def char(i):
  c=s[i]
  if ud.category(c).startswith(('L','M')):return True
  return c in "'\u2019" and i>0 and i+1<len(s) and ud.category(s[i-1]).startswith(('L','M')) and ud.category(s[i+1]).startswith(('L','M'))
 out=[];a=0
 while a<len(s):
  kind=char(a);b=a+1
  while b<len(s) and char(b)==kind:b+=1
  row=dict(span_index=len(out),start=a,end=b,surface=s[a:b],kind='word' if kind else 'delimiter')
  if kind:
   target=s[a:b]
   if lang=='HE':target=''.join(c for c in target if not(ud.category(c)[0]=='M' and 'HEBREW' in ud.name(c,'')));valid=all(0x5d0<=ord(c)<=0x5ea for c in target)
   else:
    target=''.join(c for c in target.lower() if c not in "'\u2019")
    if lang=='LA':target=''.join({'æ':'ae','œ':'oe'}.get(c,c) for c in target)
    valid=all('a'<=c<='z' for c in target)
   reason='empty_after_mark_removal' if not target else None if valid else 'outside_fixed_alphabet'
   adjacent=(a>0 and s[a-1] in '-‐‑‒–—') or (b<len(s) and s[b] in '-‐‑‒–—');row.update(target=target,eligible=reason is None,reason=reason,hyphen_adjacent=bool(adjacent))
  out.append(row);a=b
 return out

def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E087_preregistration.json');frozen=load(OUT/'frozen.json');assert reg['frozen_utc']<frozen['created_utc']
 for p,h in {**reg['inputs'],**frozen['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
 groups=load(OUT/'groups.json');usage=readgz(OUT/'paragraph_usage.jsonl.gz');gmap={(r['language'],r['group']):r for r in groups};assert len(gmap)==len(groups)
 for lang,total,nfit,ncal in [('LA',36,22,7),('EN',326,196,65)]:
  chosen=[r['group'] for r in groups if r['language']==lang and r['usage']!='documentary'];assert len(chosen)==total;forced=['entry:006','entry:007'] if lang=='EN' else []
  ranked=sorted([g for g in chosen if g not in forced],key=lambda g:(hashlib.sha256(('E087|'+lang+'|'+g).encode()).hexdigest(),g));fits=set(forced+ranked[:nfit-len(forced)]);cals=set(ranked[nfit-len(forced):nfit-len(forced)+ncal])
  for g in chosen:assert gmap[lang,g]['usage']==('fit' if g in fits else 'calibration' if g in cals else 'evaluation')
 raw=(ROOT/'data/raw/E085_sources/culpeper.html').read_bytes().decode();heads=load('results/E085/v1/culpeper_structure.json')['headings']
 for g in [r for r in groups if r['language']=='EN']:
  i=int(g['group'].split(':')[1]);assert (g['byte_start'],g['byte_end'])==(len(raw[:heads[i]['char_start']].encode()),len(raw[:heads[i+1]['char_start']].encode()))
 count=0;wordcount=0;summary={};tokenids=set()
 for lang in ['LA','EN','HE']:
  source=readgz('results/E086/v1/'+lang+('/paragraphs.jsonl.gz' if lang=='HE' else '/nodes.jsonl.gz'));pmap={p['id']:p for p in source if lang=='HE' or p['tag']=='p'};uu={u['id']:u for u in usage if u['language']==lang};assert set(uu)==set(pmap)
  for pid,u in uu.items():
   p=pmap[pid]
   if lang=='LA':assert u['group']==p['book'] and u['usage']==gmap[lang,p['book']]['usage'] and u['annotation_ids']==p['annotation_ids']
   elif lang=='EN':
    matches=[g for g in groups if g['language']=='EN' and g['byte_start']<=p['byte_start']<g['byte_end']];assert len(matches)<=1;g=matches[0] if matches else None;assert u['group']==(g['group'] if g else None);assert u['usage']==(g['usage'] if g and p['role']=='herbal' else 'documentary')
   else:assert u['usage']=='descriptive' and u['json_pointer']==p['json_pointer']
   if lang!='HE':assert (u['byte_start'],u['byte_end'])==(p['byte_start'],p['byte_end'])
  started=load(OUT/lang/'started.json');assert started['created_utc']>frozen['created_utc'] and started['freeze_sha256']==sha(OUT/'frozen.json');rows=readgz(OUT/lang/'paragraph_spans.jsonl.gz');assert [r['paragraph_id'] for r in rows]==[p['id'] for p in source if p['id'] in uu and uu[p['id']]['usage'] in {'fit','descriptive'}]
  counts=Counter();chars=Counter();bygroup=Counter()
  for r in rows:
   p=pmap[r['paragraph_id']];u=uu[p['id']];assert r['usage'] in {'fit','descriptive'} and (r['usage'],r['group'])==(u['usage'],u['group']);assert r['paragraph_text_sha256']==hashlib.sha256(p['text'].encode()).hexdigest();expected=expected_spans(p['text'],lang)
   for s in expected:
    if s['kind']=='word':
     s['token_id']=lang+'|'+p['id']+'|'+str(s['span_index']);assert s['token_id'] not in tokenids;tokenids.add(s['token_id']);counts['word_spans']+=1;counts['eligible' if s['eligible'] else s['reason']]+=1;counts['hyphen_adjacent']+=s['hyphen_adjacent']
     if s['eligible']:chars.update(s['target']);bygroup[u['group']]+=1
   assert expected==r['spans'];count+=len(expected);wordcount+=sum(x['kind']=='word' for x in expected)
  s=load(OUT/lang/'summary.json');assert s['counts']==dict(counts) and s['eligible_characters']==dict(chars) and s['eligible_words_by_group']==dict(bygroup) and s['paragraphs']==len(rows) and not s['reserved_text_tokenized'];assert s['fit_budget_20000_ready']==(lang!='HE' and counts['eligible']>=20000);summary[lang]=dict(paragraphs=len(rows),word_spans=counts['word_spans'],eligible=counts['eligible'])
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_source_control_views'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0
 prior=len(prior_checks());dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=8,groups=len(groups),paragraph_usage_records=len(usage),spans=count,word_spans=wordcount,sources=summary,main_holdout_used=False));print('PASS',summary,'spans',count,'prior',prior,flush=True)
if __name__=='__main__':main()
