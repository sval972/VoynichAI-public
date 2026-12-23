"""E123 selective discovery audit; no holdout row enters the corpus parser."""
from pathlib import Path
from datetime import datetime,timezone
import re,sys
sys.path.insert(0,str(Path.cwd()))
from src.corpus.ivtff import parse_ivtff,PAGE,folio_group
from src.corpus.atomic_units import UnitMap
from tools.run_positional_inventory import dump,load,sha,prior_checks
def select_pages(text,allowed):
 header=text.splitlines()[0];assert header.startswith('#=IVTFF')
 groups={};positions={};active=None
 for n,line in enumerate(text.splitlines(),1):
  page=PAGE.match(line)
  if page:
   active=page[1] if page[1] in allowed else None
   if active:
    assert active not in groups;groups[active]=[header,line];positions[active]=[1,n]
  elif active:
   groups[active].append(line);positions[active].append(n)
 assert set(groups)==set(allowed)
 return {p:('\n'.join(lines)+'\n',positions[p]) for p,lines in groups.items()}
def pattern(units):
 seen={};return [seen.setdefault(x,len(seen)) for x in units]
def target_record(row,t,map):
 i=0 if t['position']=='first' else len(row['segments'])-1
 raw=row['segments'][i];neighbors=[]
 if i>0:neighbors.append(row['boundaries'][i-1])
 if i<len(row['boundaries']):neighbors.append(row['boundaries'][i])
 plain=bool(re.fullmatch('[a-z]+',raw));clear=plain and all(b=='certain' for b in neighbors) and not row['invalid_locus']
 r=dict(target=t['id'],reported=t['reported'],source_id=row['source_id'],page=row['page'],locus_id=row['locus_id'],locator=row['locator'],locus_type=row['locus_type'],segment_index=i,source_line_start=row['source_line_start'],source_line_end=row['source_line_end'],raw_source_lines=row['raw_source_lines'],full_segment=raw,neighbor_boundaries=neighbors,line_flags=row['flags'],inline_annotations=row['inline_annotations'],unannotated_lowercase=plain,clear_target=clear,reported_literal_match=raw==t['reported'].lower())
 if plain:
  units,spans=map.encode(raw);r.update(eva=list(raw),sta=units,sta_spans=spans)
  for name,seq in [('eva',list(raw)),('sta',units)]:
   suffix=seq[-4:];r[name+'_suffix4']=suffix;r[name+'_suffix4_pattern']=pattern(suffix);r[name+'_prefix']=seq[:-4] if len(seq)>=4 else [];r[name+'_alternating_suffix4']=clear and len(suffix)==4 and pattern(suffix)==[0,1,0,1]
 return r
def run():
 reg=load('data/metadata/E123_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 roles=load('data/metadata/folio_split.json')
 for p in reg['allowed_pages']:assert roles[folio_group(p)]['split']=='train'
 OUT=Path('results/E123/v1');assert not OUT.exists();OUT.mkdir(parents=True);ledger=[];targets=[]
 for source,raw,rule in [('ZL','data/raw/transcriptions/ZL3b-n.txt','data/raw/E008_sources/STA-Eva_def.bit'),('IT','data/raw/transcriptions/IT2a-n.txt','data/raw/E008_sources/STA-EvaT_def.bit')]:
  chosen=select_pages(Path(raw).read_text(encoding='utf-8-sig'),reg['allowed_pages']);mapping=UnitMap.read(rule)
  for page,(text,pos) in chosen.items():
   rows,_=parse_ivtff(text,source,sha(raw))
   for row in rows:
    row['source_line_start']=pos[row['source_line_start']-1];row['source_line_end']=pos[row['source_line_end']-1];assert row['split']=='train';ledger.append(row)
   for target in reg['targets']:
    if target['page']==page:
     hits=[r for r in rows if r['locus_number']==target['locus']];assert len(hits)==1;targets.append(target_record(hits[0],target,mapping))
 dump(OUT/'page_line_ledger.json',ledger);dump(OUT/'targets.json',targets);matched=[]
 for t in reg['targets']:
  pair=[r for r in targets if r['target']==t['id']];assert len(pair)==2
  if all(r.get('eva_alternating_suffix4',False) and r.get('sta_alternating_suffix4',False) for r in pair):matched.append(t['id'])
 dump(OUT/'decision.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),extractor_sha256=sha(__file__),prediction_pass=bool(matched),matched_targets=matched,target_records=len(targets),allowed_pages=reg['allowed_pages'],main_holdout_used=False,public_examples_are_discovery=True,complete_name_reading=False,botanical_identification=False,phonetic_mapping=False,final_sign_merge_accepted=False))
 for r in targets:print(r['source_id'],r['target'],r['locus_id'],r['full_segment'],r['clear_target'],r.get('eva_suffix4_pattern'),r.get('sta_suffix4_pattern'),flush=True)
if __name__=='__main__':run()

