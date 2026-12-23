import re,json,hashlib
EXPECTED=[(361,9,12,'LYCIUM JAPONICUM. JAPANESE BOXTHORN.'),(362,15,18,'ERICA RETORTA. RECURVED HEATH.'),(363,24,21,'ROSA LUTEA. AUSTRIAN ROSE.'),(364,27,30,'VITEX NEGUNDO. FIVE-LEAVED CHASTE-TREE.')]
def compile(bundle):
 if bundle['prior_E853_P2']!='NOT_READY_OR_PARTIAL' or bundle['E854_P2']!='AT_LEAST_TWO_NEW_WINDOW_SOURCE_LINKED_CANDIDATES':raise ValueError('preserved prior gates')
 if len(bundle['pairs'])!=4 or [x['plate_number'] for x in bundle['pairs']]!=[361,362,363,364]:raise ValueError('allpairs exactorder')
 obs=bundle['observations'];items=[]
 def ref(value,role):
  if set(value)!=set(['PDF_page','literal_index','text']) or type(value['PDF_page'])is not int or type(value['literal_index'])is not int:raise ValueError('reference')
  row=obs[str(value['PDF_page'])]
  if row['view_status']!='COMPLETE' or not 0<=value['literal_index']<len(row['visible_literals']):raise ValueError('complete reference')
  x=row['visible_literals'][value['literal_index']]
  if x['text']!=value['text'] or x['role']!=role or x['confidence']!='HIGH' or x['basis']!='PRINTED_PUBLICATION':raise ValueError('HIGH printed exact literal')
  return x['text']
 for pair,(plate,image,name,text) in zip(bundle['pairs'],EXPECTED):
  if pair['plate_number']!=plate or pair['illustration_PDF_page']!=image or pair['name_literal']['PDF_page']!=name or ref(pair['name_literal'],'PLANT_LABEL')!=text:raise ValueError('identity')
  if pair['plate_id_on_image']['PDF_page']!=image or pair['plate_id_by_name']['PDF_page']!=name:raise ValueError('identifier pages')
  for k in ['plate_id_on_image','plate_id_by_name']:
   s=ref(pair[k],'PLATE_IDENTIFIER');digits=re.findall('[0-9]+',s)
   if len(s)>32 or len(digits)!=1 or int(digits[0])!=plate:raise ValueError('identifier')
  row=obs[str(image)]
  if row['plate_or_plant_image_visible']!='YES' or row['plant_label_visible']!='NO':raise ValueError('image caption observation')
  scope='E853' if image in [9,15] else 'E854';frames=[x for x in bundle['frame_audits'][scope] if x['PDF_page']==image]
  if len(frames)!=1:raise ValueError('one frame')
  f=frames[0];path=f'results/{scope}/v1/work/pages/page-{image:03}.png'
  if f['path']!=path or f['pixels']!=[732,1254] or f['mode']!='RGB' or f['full_frame']is not True or f['sha256']!=bundle['registered_source_hashes'].get(path):raise ValueError('frame identity')
  items.append(dict(plate=plate,image_PDF_page=image,image_path=path,image_sha256=f['sha256'],source_pixels=f['pixels'],source_mode=f['mode'],source_heading=pair['name_literal'],source_plate_IDs={k:pair[k] for k in ['plate_id_on_image','plate_id_by_name']},candidate_prompt='a botanical illustration of '+text,source_quality='MONOCHROME' if plate==361 else 'MIXED_BLACK_GRAYSCALE_FIDELITY_UNKNOWN' if plate==364 else 'COLOUR',same_frame_plant_name_caption='NO_IN_ORIGINAL_OBSERVATION',public_already_exposed_not_pristine=True))
 return dict(items=items,plate_order=[361,362,363,364],conditions=dict(RAW=4,MASKED=4,TEXT_ONLY=4,BLANK=1),prospective_input_count=13,mask=dict(RGB=[255,255,255],top_right=dict(x0_floor_fraction=[65,100],y1_ceil_fraction=[15,100]),bottom=dict(y0_floor_fraction=[87,100]),halfopen=True,source_aware_exploratory_before_model_scores=True,possible_plant_pixel_loss_confound=True),primary_preprocessor=dict(name='FIT_WITH_WHITE_PAD',size=224,RGB=True,resample='PILLOW_BICUBIC',other_edge_round='floor(numerator/denominator+0.5)',odd_padding_extra='RIGHT_BOTTOM',divide_by=255,mean=[0.48145466,0.4578275,0.40821073],std=[0.26862954,0.26130258,0.27577711]),prospective_similarity=dict(embedding_L2_normalize=True,metric='COSINE',unique_top1_max_minus_second_must_exceed='1e-7',primary_CPU_float32=True,independent_reference_from_retained_embeddings='FLOAT64',training=False),prospective_primary_gate='RAW4of4_AND_MASKED4of4_UNIQUE_TOP1_FIT_WITH_WHITE_PAD',no_prompt_class_image_crop_resolution_alias_threshold_rescue=True,secondary_MODEL_SUPPLIED_preprocessor='NOT_READY_UNTIL_DEPENDENCY_PINNED_RECIPE_FROZEN_BEFORE_SCORES',TEXT_ONLY_font_layout='NOT_READY_UNTIL_FROZEN_BEFORE_PIXEL_CREATION',model_revision='ce901ab3c6a913f9e9ef94ce6d27761069f4f01c',declared_unverified_weight=dict(bytes=598599013,SHA256='e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4'),remaining_readiness=['OPENCLIP_DEPENDENCY_RUNTIME_PIN','CPU_COMPATIBILITY_FINITE_NUMERICS','MODEL_SUPPLIED_PREPROCESSOR_RECIPE','TEXT_ONLY_FONT_LAYOUT','ACTUAL_WEIGHT_BYTES_CHECKSUM','SEPARATE_FROZEN_MODEL_EVALUATION_PROTOCOL'],scientific_limits=['ONE_BOOK_FOUR_PUBLIC_ALREADY_EXPOSED_IMAGES','NO_EXTERNAL_BOTANICAL_TRUTH','MODERN_TAXONOMY_UNKNOWN','PRETRAINING_OVERLAP_UNKNOWN','IMAGE364_FIDELITY_UNKNOWN','MASKING_MAY_REMOVE_PLANT_PIXELS','STRUCTURAL_FIT_NOT_TRANSLATION'],E853_original_negative_preserved=True,E854_explicitly_exploratory=True,no_runtime_weights_model_or_native_admission=True)
def canonical_hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')).hexdigest()
