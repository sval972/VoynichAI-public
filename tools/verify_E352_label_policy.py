from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E352_stageB_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
def independent(r):
    assert r['split']=='train' and r['page'] in ('f71r','f71v','f72r1','f72r2','f72r3','f72v1','f72v2','f72v3')
    comments=True
    for c in r['inline_annotations']:
        pieces=c[1:].split(':') if c.startswith('!') else []
        good=len(pieces)==2 and pieces[0] in tuple(str(i) for i in range(1,13))+tuple('0'+str(i) for i in range(1,10)) and pieces[1] in tuple(str(i).zfill(2) for i in range(60))
        comments=comments and good
    plain=r['alphabet'] in ('Eva-','EvaT') and not r['invalid_locus'] and r['locator'] in ('@','+','*','=','&','~','/') and r['locus_type']=='Lz' and not r['flags'] and comments and bool(r['strict_tokens']) and all(b=='certain' for b in r['boundaries'])
    return plain,plain and len(r['strict_tokens'])==1 and not r['boundaries']
O=Path('results/E352/v1'); rows=load('results/E351/v1/selected_page_line_ledger.json'); old=load('results/E351/v1/paired_label_ledger.json'); pairs=load(O/'paired_label_ledger.json'); s=load(O/'summary.json'); by={(r['source_id'],r['locus_id']):r for r in rows}; oldby={p['locus_id']:p for p in old}; assert len(pairs)==len(oldby)==194
counts=collections.Counter(); pagecounts=collections.defaultdict(collections.Counter)
for p in pairs:
    z=by[('ZL',p['locus_id'])]; i=by[('IT',p['locus_id'])]; zp,zs=independent(z); ip,iss=independent(i); both=zp and ip; single=zs and iss; equal=z['text_without_comments']==i['text_without_comments']; previous=oldby[p['locus_id']]
    assert (p['both_plain'],p['both_single'],p['plain_equal'],p['literal_equal'])==(both,single,both and equal,equal)
    assert p['ZL_raw_text']==z['raw_text'] and p['IT_raw_text']==i['raw_text'] and p['ZL_literal']==z['text_without_comments'] and p['IT_literal']==i['text_without_comments']
    assert p['E351_original_both_clear_single']==previous['both_clear_single']==False and p['E351_original_clear_equal']==previous['clear_equal']==False
    for k,v in (('both_plain',both),('both_single',single),('plain_equal',both and equal)):
        counts[k]+=v; pagecounts[p['page']][k]+=v
    pagecounts[p['page']]['labels']+=1
for k,c in counts.items(): assert s[k]==c
for page,c in pagecounts.items():
    for k,v in c.items(): assert s['pages'][page][k]==v
for g,k,(a,d) in (('B1','both_plain',[9,10]),('B2','plain_equal',[4,5]),('B3','both_single',[4,5])): assert s['gates'][g]==('PASS' if counts[k]*d>=194*a else 'FAIL')
oldsummary=load('results/E351/v1/summary.json'); assert oldsummary['both_clear_single']==oldsummary['clear_equal']==0
dump(O/'independent_validation.json',dict(status='pass',label_pairs=194,raw_record_bindings=438,clock_predicate_independently_reimplemented=True,E351_failure_unchanged=True,no_source_merge_or_locus_concatenation=True))
print('E352 direct independent policy and original-ledger audit PASS')
