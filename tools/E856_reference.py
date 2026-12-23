import json,hashlib
def compile(bundle):
 if bundle.get('prior_E853_P2')!='NOT_READY_OR_PARTIAL' or bundle.get('E854_P2')!='AT_LEAST_TWO_NEW_WINDOW_SOURCE_LINKED_CANDIDATES':raise ValueError('old gates')
 pairs=bundle['pairs'];spec={361:(9,12,'LYCIUM JAPONICUM. JAPANESE BOXTHORN.'),362:(15,18,'ERICA RETORTA. RECURVED HEATH.'),363:(24,21,'ROSA LUTEA. AUSTRIAN ROSE.'),364:(27,30,'VITEX NEGUNDO. FIVE-LEAVED CHASTE-TREE.')}
 if len(pairs)!=4 or tuple(p['plate_number'] for p in pairs)!=(361,362,363,364):raise ValueError('order/complete')
 output=[]
 for pair in pairs:
  plate=pair['plate_number'];image,name,heading=spec[plate]
  if type(plate)!=int or pair['illustration_PDF_page']!=image:raise ValueError('imagepage')
  for field,role,page in [('name_literal','PLANT_LABEL',name),('plate_id_on_image','PLATE_IDENTIFIER',image),('plate_id_by_name','PLATE_IDENTIFIER',name)]:
   r=pair[field]
   if set(r)!={'PDF_page','literal_index','text'} or type(r['PDF_page'])!=int or r['PDF_page']!=page or type(r['literal_index'])!=int:raise ValueError('reference')
   source=bundle['observations'][str(page)]
   if source['view_status']!='COMPLETE' or not 0<=r['literal_index']<len(source['visible_literals']):raise ValueError('complete literal')
   literal=source['visible_literals'][r['literal_index']]
   if literal!={'text':r['text'],'role':role,'confidence':'HIGH','basis':'PRINTED_PUBLICATION'}:raise ValueError('literal identity')
   if role=='PLANT_LABEL':
    if r['text']!=heading:raise ValueError('heading')
   else:
    runs=[];current=''
    for c in r['text']+' ':
     if c in '0123456789':current+=c
     elif current:runs.append(current);current=''
    if len(r['text'])>32 or len(runs)!=1 or int(runs[0])!=plate:raise ValueError('number')
  source=bundle['observations'][str(image)]
  if source['plate_or_plant_image_visible']!='YES' or source['plant_label_visible']!='NO':raise ValueError('caption')
  scope={9:'E853',15:'E853',24:'E854',27:'E854'}[image];frames=[x for x in bundle['frame_audits'][scope] if x['PDF_page']==image];path='results/'+scope+'/v1/work/pages/page-'+str(image).zfill(3)+'.png'
  if len(frames)!=1:raise ValueError('duplicate/missing frame')
  f=frames[0]
  if (f['path'],f['pixels'],f['mode'],f['full_frame'])!=(path,[732,1254],'RGB',True) or f['sha256']!=bundle['registered_source_hashes'].get(path):raise ValueError('hash/pixels')
  output.append(dict(plate=plate,image_PDF_page=image,image_path=path,image_sha256=f['sha256'],source_pixels=[732,1254],source_mode='RGB',source_heading=pair['name_literal'],source_plate_IDs={'plate_id_on_image':pair['plate_id_on_image'],'plate_id_by_name':pair['plate_id_by_name']},candidate_prompt='a botanical illustration of '+heading,source_quality={361:'MONOCHROME',362:'COLOUR',363:'COLOUR',364:'MIXED_BLACK_GRAYSCALE_FIDELITY_UNKNOWN'}[plate],same_frame_plant_name_caption='NO_IN_ORIGINAL_OBSERVATION',public_already_exposed_not_pristine=True))
 return dict(items=output,plate_order=[361,362,363,364],conditions={'RAW':4,'MASKED':4,'TEXT_ONLY':4,'BLANK':1},prospective_input_count=13,mask={'RGB':[255,255,255],'top_right':{'x0_floor_fraction':[65,100],'y1_ceil_fraction':[15,100]},'bottom':{'y0_floor_fraction':[87,100]},'halfopen':True,'source_aware_exploratory_before_model_scores':True,'possible_plant_pixel_loss_confound':True},primary_preprocessor={'name':'FIT_WITH_WHITE_PAD','size':224,'RGB':True,'resample':'PILLOW_BICUBIC','other_edge_round':'floor(numerator/denominator+0.5)','odd_padding_extra':'RIGHT_BOTTOM','divide_by':255,'mean':[0.48145466,0.4578275,0.40821073],'std':[0.26862954,0.26130258,0.27577711]},prospective_similarity={'embedding_L2_normalize':True,'metric':'COSINE','unique_top1_max_minus_second_must_exceed':'1e-7','primary_CPU_float32':True,'independent_reference_from_retained_embeddings':'FLOAT64','training':False},prospective_primary_gate='RAW4of4_AND_MASKED4of4_UNIQUE_TOP1_FIT_WITH_WHITE_PAD',no_prompt_class_image_crop_resolution_alias_threshold_rescue=True,secondary_MODEL_SUPPLIED_preprocessor='NOT_READY_UNTIL_DEPENDENCY_PINNED_RECIPE_FROZEN_BEFORE_SCORES',TEXT_ONLY_font_layout='NOT_READY_UNTIL_FROZEN_BEFORE_PIXEL_CREATION',model_revision='ce901ab3c6a913f9e9ef94ce6d27761069f4f01c',declared_unverified_weight={'bytes':598599013,'SHA256':'e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4'},remaining_readiness=['OPENCLIP_DEPENDENCY_RUNTIME_PIN','CPU_COMPATIBILITY_FINITE_NUMERICS','MODEL_SUPPLIED_PREPROCESSOR_RECIPE','TEXT_ONLY_FONT_LAYOUT','ACTUAL_WEIGHT_BYTES_CHECKSUM','SEPARATE_FROZEN_MODEL_EVALUATION_PROTOCOL'],scientific_limits=['ONE_BOOK_FOUR_PUBLIC_ALREADY_EXPOSED_IMAGES','NO_EXTERNAL_BOTANICAL_TRUTH','MODERN_TAXONOMY_UNKNOWN','PRETRAINING_OVERLAP_UNKNOWN','IMAGE364_FIDELITY_UNKNOWN','MASKING_MAY_REMOVE_PLANT_PIXELS','STRUCTURAL_FIT_NOT_TRANSLATION'],E853_original_negative_preserved=True,E854_explicitly_exploratory=True,no_runtime_weights_model_or_native_admission=True)
def canonical_hash(v):
 encoded=json.dumps(v,ensure_ascii=True,sort_keys=True,allow_nan=False,separators=(',',':')).encode('ascii');return hashlib.sha256(encoded).hexdigest()
