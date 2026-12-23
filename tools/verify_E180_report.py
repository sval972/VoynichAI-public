from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E180/v1');p=Path('reports/E180_TRAIN_PAGE_CACHE_REPORT.md');text=p.read_text(encoding='utf-8');s=load(O/'summary.json');t=load(O/'report_tables.json');v=load(O/'validation.json');assert v['status']=='pass';expected=dict(main=[],pooled=[],contrasts=[],subgroups=[])
for view,z in s['views'].items():
 b=z['scores']['M2P'];l=z['scores']['M2P_LEX'];c=z['scores']['M2P_PAGECACHE'];expected['main'].append([view,str(b['folio_groups']),str(b['pages']),str(b['tokens']),f"{b['folio_weighted_bits']:.6f}",f"{l['folio_weighted_bits']:.6f}",f"{c['folio_weighted_bits']:.6f}",f"{b['folio_weighted_bits']-c['folio_weighted_bits']:+.6f}"]);expected['pooled'].append([view,str(b['characters']),f"{b['character_weighted_bits']:.6f}",f"{l['character_weighted_bits']:.6f}",f"{c['character_weighted_bits']:.6f}",f"{b['character_weighted_bits']-c['character_weighted_bits']:+.6f}"])
 for q in z['contrasts']:expected['contrasts'].append([view,q['baseline'],f"{q['mean_folio_improvement_bits']:+.6f}",f"{q['fixed_score_folio_resampling_2_5_97_5'][0]:+.6f}",f"{q['fixed_score_folio_resampling_2_5_97_5'][1]:+.6f}"])
 a=load(O/view/'results.json')['subgroup_scores'];keys=sorted({(q['seen_earlier_on_page'],q['novel_to_fit'],q['missing_fitting_length']) for q in a})
 for key in keys:
  rows={q['model']:q for q in a if (q['seen_earlier_on_page'],q['novel_to_fit'],q['missing_fitting_length'])==key};b=rows['M2P'];c=rows['M2P_PAGECACHE'];expected['subgroups'].append([view,'repeat' if key[0] else 'first','novel' if key[1] else 'known','yes' if key[2] else 'no',str(b['tokens']),str(b['characters']),f"{b['bits_per_character']:.6f}",f"{c['bits_per_character']:.6f}",f"{b['nll_bits']-c['nll_bits']:+.6f}"])
assert t==expected
for rows in expected.values():
 for row in rows:assert text.count('| '+' | '.join(row)+' |')==1
assert [k for k,z in s['views'].items() if z['scores']['M2P_PAGECACHE']['character_weighted_bits']<z['scores']['M2P']['character_weighted_bits']]==['ZL_strict-v1'];assert [k for k,z in s['views'].items() if z['scores']['M2P_PAGECACHE']['folio_weighted_bits']<z['scores']['M2P_LEX']['folio_weighted_bits']]==['ZL_strict-v1'];assert all(z['scores']['M2P_PAGECACHE']['character_weighted_bits']>z['scores']['M2P_LEX']['character_weighted_bits'] for z in s['views'].values());assert '## Plain-language explanation' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
cells=sum(len(row)-sum(1 for x in row if x in s['views'] or x in ('M2P','first','repeat','novel','known','yes','no','M2P_LEX')) for rows in expected.values() for row in rows);dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=cells,table_rows=sum(len(z) for z in expected.values()),weighting_and_reference_claims_verified=True));print(load(O/'report_validation.json'))
