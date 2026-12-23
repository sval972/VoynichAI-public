from pathlib import Path
s=Path('tools/verify_E165_weighted_empty.py').read_text(encoding='utf-8-sig');s=s.replace("from src.imaging.line_ctc_control import features", "from src.imaging.line_ctc_control import features\nfrom src.imaging.finer_bands import finer_features\nfrom PIL import Image");s=s.replace("results/E165/v1", "results/E169/v1").replace("data/metadata/E165_preregistration.json", "data/metadata/E169_preregistration.json").replace('Ran 79 tests','Ran 90 tests');a=s.index('alphabet=[None');b=s.index('rounds=load(',a)
prep='''alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};rows={};groups={};manifest=load(O/'training_manifest.json');mm=[];feature_archive=np.load(O/'features.npz');sourcefeatures=0;maxsource=0

def scalar_source(gray,mask,bands):
 a=gray.copy();a[~mask]=255;h,w=a.shape;width=max(1,round(w*32/h));view=np.array(Image.fromarray(a).resize((width,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255
 if width%2:ink=np.pad(ink,((0,0),(0,1)))
 T=ink.shape[1]//2;B=np.empty((T,bands));step=32//bands
 for t in range(T):
  for band in range(bands):B[t,band]=ink[step*band:step*(band+1),2*t:2*t+2].mean()
 X=np.ones((T,5*bands+1));X[:,:-1]=0
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,bands*j:bands*j+bands]=B[t+offset]
 return X,view

for source in load('results/E160/v1/acquired_sources.json'):
 group=source['source_id'];assert source['role']=='FIT';folder=Path('results/E160/v1')/group;old=np.load(folder/'features.npz');groups[group]=[]
 with Image.open(source['JPEG']['path']) as image:
  for c in load(folder/'line_contract.json'):
   if not c['evaluation_ready']:continue
   key=f'{group}:{c["index"]:03d}';gray=np.array(image.crop(c['source_raster_box']).convert('L'));mask=np.array(Image.open(c['mask_path']))==255;fkeys={kind:group+'__'+f'{c["index"]:03d}'+'__'+kind for kind in ('coarse','fine')};X={kind:feature_archive[fkeys[kind]] for kind in fkeys}
   for kind,bands in (('coarse',8),('fine',16)):
    expected,view=scalar_source(gray,mask,bands);d=float(np.max(np.abs(X[kind]-expected)));assert d<=5e-15;maxsource=max(maxsource,d);sourcefeatures+=1
   assert np.array_equal(X['coarse'],old[c['feature_key']]);recovered=np.ones_like(X['coarse'])
   for t in range(len(recovered)):
    for j in range(5):
     for band in range(8):recovered[t,8*j+band]=(X['fine'][t,16*j+2*band]+X['fine'][t,16*j+2*band+1])/2
   assert np.max(np.abs(recovered-X['coarse']))<=5e-15;rows[key]=dict(X=X,target=[mapping[k] for k in c['target_codepoints']],role=group);groups[group].append(key);mm.append(dict(key=key,source=group,index=c['index'],feature_keys=fkeys,target_codepoints=c['target_codepoints'],T=len(X['coarse']),role='FIT',source_box=c['source_raster_box'],source_view_sha256=hashlib.sha256(view.tobytes()).hexdigest()))
assert manifest==mm and len(rows)==92 and sourcefeatures==184 and len(feature_archive.files)==184;donors={k:v[(i+1)%len(v)] for g,v in groups.items() for i,k in enumerate(v)};pre=load(O/'preflight.json');assert pre['cyclic_donors']==donors and pre['groups']==groups and pre['all_groups_retained_despite_E160_gate_failure'] and pre['parameter_counts']=={'coarse':4574,'fine':4581} and not pre['source_labels_changed'];ex=load('data/metadata/E169_exposure.json');assert ex['all92readyrows_retained'] and ex['E160_original_data_gate_remains_failed'] and not ex['CAL_source_CONTENT_or_pixels_parsed'] and not ex['FINAL_unselected_author_test_native_exposed'] and not ex['new_source_members'] and not ex['source_labels_changed']
'''
s=s[:a]+prep+s[b:];s=s.replace('last_round=600+nround','last_round=nround').replace('<=200','<=600').replace("counts=Counter(load('results/E162/v2/sample_counts.json'))", "counts=Counter({k:0 for k in rows})");a=s.index('def scalar_features(gray):');b=s.index('def logits(X,p):',a)
init='''def scalar_features(gray,bands):return scalar_source(gray,np.ones_like(gray,bool),bands)[0]

def fresh(inputs,hidden):
 rng=np.random.default_rng(20261003);a=rng.normal(0,1/math.sqrt(inputs-1),(inputs,hidden));a[-1]=0;b=rng.normal(0,1/math.sqrt(hidden),(hidden+1,30));b[-1]=0;return dict(W1=a,W2=b)
base={'coarse':fresh(41,64),'fine':fresh(81,41)};arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');architecture={a:a.rsplit('_',1)[1] for a in arms};initial={'W1':None,'W2':None};P={a:{k:v.copy() for k,v in base[architecture[a]].items()} for a in arms};mom={a:{k:np.zeros_like(v) for k,v in P[a].items()} for a in arms};vel={a:{k:np.zeros_like(v) for k,v in P[a].items()} for a in arms};steps={a:0 for a in arms};cps=load(O/'checkpoint_manifest.json');checked=0;featureaudits=0;maxdiff=maxsource;started=time.perf_counter()

''';s=s[:a]+init+s[b:];s=s.replace('checkpoint(600)','checkpoint(0)').replace('rounds.index(q)+601','rounds.index(q)+1').replace("len(row['X'])", "len(row['X']['coarse'])");a=s.index(';mix,_=features(gray');b=s.index("  for kind in ('real','empty'):",a)
new=";mix={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]}\n  if n%97==0:\n   for kind,bands in (('coarse',8),('fine',16)):\n    d=float(np.max(np.abs(mix[kind]-scalar_features(gray,bands))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1\n"
s=s[:a]+new+s[b:];s=s.replace('ledger[n-19200]','ledger[n]');s=s.replace("X=row['X'] if kind=='real' else None", "X=None").replace("if kind=='empty':X=mix", "X=row['X'][architecture[a]] if kind=='real' else mix[architecture[a]]").replace("int(a[-1]) if kind=='empty' else 1", "4 if kind=='empty' else 1");a=s.index("freeze=load(O/'final_model_freeze.json')");b=s.index('for T in (40,80,160,320):',a)
s=s[:a]+"freeze=load(O/'final_model_freeze.json');assert freeze['fresh_initialization_seed']==20261003 and freeze['model_path']==cps[-1]['path'] and freeze['model_sha256']==cps[-1]['sha256'] and freeze['completed_rounds']==last_round and freeze['weight_updates_finished'] and not freeze['CAL_FINAL_author_test_native_exposed'];nulls={}\n"+s[b:]
s=s.replace("X,_=features(gray,np.ones_like(gray,dtype=bool));d=float(np.max(np.abs(X-scalar_features(gray))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1;nulls", "X={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]};nulls")
s=s.replace('165000+10000*T+A','169000+10000*T+A');a=s.index(" seed=169000+10000*T+A;");b=s.index("assert len(freshhashes-allhashes)==12",a)
s=s[:a]+''' seed=169000+10000*T+A;gray=raster(T,'Gaussian_noise',A,seed);X={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]};rh=hashlib.sha256(gray.tobytes()).hexdigest();freshhashes.add(rh);assert prospective[i]==dict(T=T,amplitude=A,seed=seed,raster_sha256=rh,features_sha256={kind:hashlib.sha256(X[kind].tobytes()).hexdigest() for kind in ('coarse','fine')});nulls[f'prospective_Gaussian:{T}:{A}']=dict(X=X,target=[],role='prospective_Gaussian_background')
for row in nulls.values():
 for kind,bands in (('coarse',8),('fine',16)):
  # Independently regenerate the construction from its exact index.
  parts=next(k.split(':') for k,z in nulls.items() if z is row);T=int(parts[1]);A=int(parts[-1]);family=parts[2] if parts[0]=='background' else 'Gaussian_noise';seed=156000+10000*T+100*families.index(family)+A if parts[0]=='background' else 169000+10000*T+A;gray=raster(T,family,A,seed);d=float(np.max(np.abs(row['X'][kind]-scalar_features(gray,bands))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
'''+s[b:];s=s.replace("log=logits(row['X'],P[z['arm']])[0]", "log=logits(row['X'][architecture[z['arm']]],P[z['arm']])[0]");a=s.index('full=last_round==800');s=s[:a]+'''full=last_round==600 and len(outputs)==1376;fit=full and all(m('paired_fine','beam32',g)['CER']<=.5 for g in groups);background_roles=('reused_letter_free_background','prospective_Gaussian_background');null=full and all(m('paired_fine',mode,g)['nonempty_outputs']==0 for mode in ('greedy','beam32') for g in background_roles);macro=load(O/'macro_metrics.json');assert len(macro)==8
for q in macro:
 val=float(np.mean([m(q['arm'],q['mode'],g)['CER'] for g in groups])) if full else None
 if val is None:assert q['source_macro_CER'] is None
 else:assert abs(q['source_macro_CER']-val)<1e-12
source_macro={a:next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32') for a in arms};practice=full and source_macro['paired_fine']<=source_macro['paired_coarse']-.02 and all(m('paired_fine','beam32',g)['CER']<m('mispaired_fine','beam32',g)['CER'] for g in groups);totals=load(O/'background_totals.json');assert len(totals)==8
for q in totals:assert q['nonempty_outputs']==sum(m(q['arm'],q['mode'],g)['nonempty_outputs'] for g in background_roles) and q['decoded_codepoints']==sum(m(q['arm'],q['mode'],g)['decoded_codepoints'] for g in background_roles)
s=load(O/'summary.json');assert s['full_budget_completed']==full and s['completed_rounds']==last_round and s['updates_per_arm']==64*last_round and s['total_updates']==sum(steps.values()) and s['outputs']==len(outputs) and s['primary_practice_prediction_pass']==practice and s['source_fit_prediction_pass']==fit and s['background_refusal_prediction_pass']==null and s['primary_engineering_prediction_pass']==(practice and fit and null);assert s['balanced_sample_counts']=={g:sum(counts[k] for k in keys) for g,keys in groups.items()} and not s['CAL_source_CONTENT_or_pixels_parsed'] and not s['FINAL_unselected_author_test_native_exposed'] and not s['source_glyph_truth_certified'] and not s['source_labels_changed'] and s['training_only'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=90,replayed_updates=sum(steps.values()),independently_reconstructed_sampling_rounds=nround,checkpoints_verified=checked,training_empty_rasters_verified=len(ledger),scalar_source_features_verified=sourcefeatures,scalar_empty_feature_checks=featureaudits,maximum_scalar_feature_difference=maxdiff,prospective_new_nonwhite_rasters=len(freshhashes-allhashes),outputs_verified=len(outputs),metrics_verified=48,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,prior_unique_hash_checks=len(prior),CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False));print(load(O/'validation.json'))
''';Path('tools/verify_E169_finer_bands.py').write_text(s,encoding='utf-8')
