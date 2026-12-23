from tools import E847_io as io
from tools.E839_contract_v3 import pixels,observation as previous
PAGES=list(range(9,15));ROLES=['FIGURE_CAPTION','PANEL_SOURCE_LABEL','ANNOTATION_LABEL','OTHER']
def schedule(pages,dpi):
 if type(pages)is not list or pages!=PAGES or any(type(x)is not int for x in pages) or type(dpi)is not int or dpi!=144:raise ValueError('fixed methods9–14at144dpi')
 return True
def aggregate(rows):
 total=sum(x['pixels'][0]*x['pixels'][1]*3 for x in rows)
 if total>64*1024**2:raise ValueError('RGB cap')
 return total
def observation(v,row):
 io.scalar(v)
 if not previous(v,row) or type(v.get('figure_regions'))is not list or type(v.get('public_native_or_model_examples'))is not list or any(type(x)is not str for x in v['public_native_or_model_examples']):return False
 if any(x['role'] not in ROLES or x.get('basis') not in ['FIGURE_CAPTION','VISIBLE_PANEL_LABEL','DIRECT_PROSE'] for x in v['visible_literals']):return False
 seen=set()
 for region in v['figure_regions']:
  if set(region)!={'local_id','printed_figure_number','continuation','printed_panel_labels','uncertain_graphical_grouping'} or type(region['local_id'])is not str or not region['local_id'].startswith(f"P{row['PDF_page']:02}-G") or region['local_id'] in seen:return False
  seen.add(region['local_id'])
  if region['printed_figure_number'] is not None and type(region['printed_figure_number'])is not int:return False
  if type(region['continuation'])is not bool or type(region['uncertain_graphical_grouping'])is not bool or type(region['printed_panel_labels'])is not list or any(type(s)is not str or not s for s in region['printed_panel_labels']) or len(set(region['printed_panel_labels']))!=len(region['printed_panel_labels']):return False
 return True
