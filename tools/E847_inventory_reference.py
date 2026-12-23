"""Independent metadata interpretation/count check; not an independent paleographer."""
def verify(obs,value,pages,result):
 bypage={x['PDF_page']:x for x in obs if x['view_status']=='COMPLETE'};keys=[]
 for page in pages:
  for r in bypage.get(page,{}).get('figure_regions',[]):keys.extend((r['local_id'],x) for x in (r['printed_panel_labels'] or ['WHOLE_REGION']))
 assert [(x['region_id'],x['panel_id']) for x in value['panels']]==keys and len(set(keys))==len(keys)
 def literal(r):
  assert set(r)==set(['PDF_page','literal_index','text']) and type(r['PDF_page'])==int and type(r['literal_index'])==int and r['literal_index']>=0
  x=bypage[r['PDF_page']]['visible_literals'][r['literal_index']];assert x['text']==r['text'];return x
 rows=[]
 for panel in value['panels']:
  assert set(panel)==set(['region_id','panel_id','locators','annotation_label','annotation_unit','unit_support','source_frame_identity','association_note']) and isinstance(panel['association_note'],str) and 1<=len(panel['association_note'])<=1500
  levels=[]
  for l in panel['locators']:
   assert set(l)=={'reference','precision'} and l['precision'] in ('FOLIO_ONLY','FOLIO_AND_LOCUS_OR_ANNOTATION_ID');x=literal(l['reference']);assert x['role'] in ('PANEL_SOURCE_LABEL','FIGURE_CAPTION','OTHER')
   levels.append(l['precision'] if x['confidence']=='HIGH' else 'UNKNOWN')
  ann=panel['annotation_label'];has=False
  if ann is not None:x=literal(ann);assert x['role']=='ANNOTATION_LABEL';has=x['confidence']=='HIGH'
  assert panel['annotation_unit'] in ('GLYPH_INSTANCE','GRAPHIC_TYPE','STROKE','WORD','FOLIO','OTHER_OR_UNKNOWN')
  support=panel['unit_support']
  if panel['annotation_unit']!='OTHER_OR_UNKNOWN':assert support is not None and literal(support)['confidence']=='HIGH'
  elif support is not None:literal(support)
  frame=panel['source_frame_identity']
  if frame is not None:assert set(frame)=={'reference','identity_kind','identity_value'} and frame['identity_kind'] in ('RAW_SHA256','ASSET_ID') and isinstance(frame['identity_value'],str) and frame['identity_value'] and literal(frame['reference'])['confidence']=='HIGH'
  rows.append(dict(region_id=panel['region_id'],panel_id=panel['panel_id'],HIGH_source_locator=any(l!='UNKNOWN' for l in levels),HIGH_exact_locus='FOLIO_AND_LOCUS_OR_ANNOTATION_ID' in levels,HIGH_annotation_label=has,annotation_unit=panel['annotation_unit'],source_frame_identity_documented=frame is not None,source_frame_identity_independently_matched=False,local_split_role='NOT_RECONCILED_NO_ADOPTION'))
 counts=dict(declared_regions=len({k[0] for k in keys}),declared_labeled_panels_or_whole_regions=len(keys),panels_with_HIGH_source_locator=len([r for r in rows if r['HIGH_source_locator']]),panels_with_HIGH_exact_locus=len([r for r in rows if r['HIGH_exact_locus']]),panels_without_HIGH_exact_locus=len([r for r in rows if not r['HIGH_exact_locus']]),panels_with_HIGH_annotation_label=len([r for r in rows if r['HIGH_annotation_label']]),source_frame_identity_documented_panels=len([r for r in rows if r['source_frame_identity_documented']]))
 expected=dict(P1='SOURCE_BOUND_WINDOW_INVENTORY',P2=dict(scope='COMPLETE_FIXED_WINDOW' if list(bypage)==pages else 'PARTIAL_WINDOW_ONLY',counts=counts,predictions=dict(at_least_one_documented_annotation_label=counts['panels_with_HIGH_annotation_label']>0,at_least_one_example_without_exact_locus=counts['panels_without_HIGH_exact_locus']>0)),P3='NO_NATIVE_COMPUTATION_OR_FEATURE_ADOPTION',rows=rows,semantic_observers=1,inventory_and_source_semantics_not_independently_verified=True)
 assert result==expected;return True
