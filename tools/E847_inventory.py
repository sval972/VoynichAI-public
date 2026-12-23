"""Source metadata only; no native glyph measurements or automatic feature admission."""
UNITS=['GLYPH_INSTANCE','GRAPHIC_TYPE','STROKE','WORD','FOLIO','OTHER_OR_UNKNOWN']
PRECISION=['FOLIO_ONLY','FOLIO_AND_LOCUS_OR_ANNOTATION_ID']
def analyze(obs,value,pages):
 assert set(value)=={'panels'} and type(value['panels'])is list
 complete={o['PDF_page']:o for o in obs if o['view_status']=='COMPLETE'};expected=[];regions={}
 for page in pages:
  if page not in complete:continue
  for region in complete[page]['figure_regions']:
   assert region['local_id'] not in regions;regions[region['local_id']]=dict(PDF_page=page,**region)
   expected.extend((region['local_id'],label) for label in region['printed_panel_labels'] or ['WHOLE_REGION'])
 def ref(item):
  assert set(item)=={'PDF_page','literal_index','text'} and type(item['PDF_page'])is int and item['PDF_page'] in complete and type(item['literal_index'])is int and item['literal_index']>=0
  lit=complete[item['PDF_page']]['visible_literals'][item['literal_index']];assert lit['text']==item['text'];return lit
 seen=[];rows=[]
 for p in value['panels']:
  assert set(p)=={'region_id','panel_id','locators','annotation_label','annotation_unit','unit_support','source_frame_identity','association_note'}
  key=(p['region_id'],p['panel_id']);assert key in expected and key not in seen;seen.append(key);assert p['annotation_unit'] in UNITS and type(p['association_note'])is str and 1<=len(p['association_note'])<=1500 and type(p['locators'])is list
  exact=False;located=False
  for loc in p['locators']:
   assert set(loc)=={'reference','precision'} and loc['precision'] in PRECISION;l=ref(loc['reference']);assert l['role'] in ['PANEL_SOURCE_LABEL','FIGURE_CAPTION','OTHER']
   located |= l['confidence']=='HIGH';exact |= l['confidence']=='HIGH' and loc['precision']=='FOLIO_AND_LOCUS_OR_ANNOTATION_ID'
  annotated=False
  if p['annotation_label'] is not None:label=ref(p['annotation_label']);assert label['role']=='ANNOTATION_LABEL';annotated=label['confidence']=='HIGH'
  if p['annotation_unit']!='OTHER_OR_UNKNOWN':assert p['unit_support'] is not None and ref(p['unit_support'])['confidence']=='HIGH'
  elif p['unit_support'] is not None:ref(p['unit_support'])
  frame=p['source_frame_identity']
  if frame is not None:
   assert set(frame)=={'reference','identity_kind','identity_value'} and frame['identity_kind'] in ['RAW_SHA256','ASSET_ID'] and type(frame['identity_value'])is str and frame['identity_value'] and ref(frame['reference'])['confidence']=='HIGH'
  rows.append(dict(region_id=key[0],panel_id=key[1],HIGH_source_locator=bool(located),HIGH_exact_locus=bool(exact),HIGH_annotation_label=annotated,annotation_unit=p['annotation_unit'],source_frame_identity_documented=frame is not None,source_frame_identity_independently_matched=False,local_split_role='NOT_RECONCILED_NO_ADOPTION'))
 assert seen==expected
 counts=dict(declared_regions=len(regions),declared_labeled_panels_or_whole_regions=len(rows),panels_with_HIGH_source_locator=sum(r['HIGH_source_locator'] for r in rows),panels_with_HIGH_exact_locus=sum(r['HIGH_exact_locus'] for r in rows),panels_without_HIGH_exact_locus=sum(not r['HIGH_exact_locus'] for r in rows),panels_with_HIGH_annotation_label=sum(r['HIGH_annotation_label'] for r in rows),source_frame_identity_documented_panels=sum(r['source_frame_identity_documented'] for r in rows))
 return dict(P1='SOURCE_BOUND_WINDOW_INVENTORY',P2=dict(scope='COMPLETE_FIXED_WINDOW' if list(complete)==pages else 'PARTIAL_WINDOW_ONLY',counts=counts,predictions=dict(at_least_one_documented_annotation_label=counts['panels_with_HIGH_annotation_label']>0,at_least_one_example_without_exact_locus=counts['panels_without_HIGH_exact_locus']>0)),P3='NO_NATIVE_COMPUTATION_OR_FEATURE_ADOPTION',rows=rows,semantic_observers=1,inventory_and_source_semantics_not_independently_verified=True)
