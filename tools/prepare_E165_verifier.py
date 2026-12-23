from pathlib import Path
s=Path('tools/verify_balanced_budget_continuation_v2.py').read_text(encoding='utf-8-sig')
s=s.replace("O=Path('results/E162/v2');r=load('data/metadata/E162_preregistration_v2.json');", "O=Path('results/E165/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E165_preregistration.json');")
a=s.index('x=subprocess.run(');b=s.index('\nalphabet=',a)
s=s[:a]+"x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 79 tests' in x.stderr"+s[b:]
s=s.replace("ex=load('data/metadata/E162_exposure_v2.json')", "ex=load('data/metadata/E165_exposure.json')")
s=s.replace('last_round=420+nround;assert 1<=nround<=180','last_round=600+nround;assert 1<=nround<=200')
s=s.replace("Counter(load('results/E162/v1/sample_counts.json'))", "Counter(load('results/E162/v2/sample_counts.json'))")
a=s.index("assert sha(r['starting_checkpoint'])");b=s.index('\n\ndef logits(',a)
s=s[:a]+"""assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];archive=np.load(r['starting_checkpoint']);initial={'W1':archive['paired_varied_W1'],'W2':archive['paired_varied_W2']};arms=('paired_1','mispaired_1','paired_4','mispaired_4');parents={a:'paired_varied' if a.startswith('paired') else 'mispaired_varied' for a in arms};P={a:{k:archive[parents[a]+'_'+k].copy() for k in initial} for a in arms};mom={a:{k:archive[parents[a]+'_m_'+k].copy() for k in initial} for a in arms};vel={a:{k:archive[parents[a]+'_v_'+k].copy() for k in initial} for a in arms};steps={a:int(archive[parents[a]+'_steps']) for a in arms};assert all(v==38400 for v in steps.values());cps=load(O/'checkpoint_manifest.json');checked=0;featureaudits=0;maxdiff=0;started=time.perf_counter()
"""+s[b:]
s=s.replace('checkpoint(420)','checkpoint(600)').replace('rounds.index(q)+421','rounds.index(q)+601').replace('ledger[n-13440]','ledger[n-19200]')
s=s.replace("if kind=='empty':X=mix if a.endswith('varied') else white", "if kind=='empty':X=mix")
s=s.replace("g=g/normalizer;G=", "coefficient=int(a[-1]) if kind=='empty' else 1;g=g*(coefficient/normalizer);G=")
s=s.replace("ls[a][kind].append(loss/normalizer)", "ls[a][kind].append(coefficient*loss/normalizer)")
a=s.index(";coverage=load(O/'sampling_coverage.json')");b=s.index("\nfreeze=",a)
s=s[:a]+s[b:]
s=s.replace("role='letter_free_background'", "role='reused_letter_free_background'")
a=s.index('allrows={**rows,**nulls}')
s=s[:a]+"""prospective=load(O/'prospective_background_manifest.json');assert len(prospective)==16;freshhashes=set();allhashes={hashlib.sha256(raster(T,family,A,156000+10000*T+100*families.index(family)+A).tobytes()).hexdigest() for T in (40,80,160,320) for family in families for A in (0,8,24,64)}
for i,(T,A) in enumerate((T,A) for T in (40,80,160,320) for A in (0,8,24,64)):
 seed=165000+10000*T+A;gray=raster(T,'Gaussian_noise',A,seed);X,_=features(gray,np.ones_like(gray,dtype=bool));d=float(np.max(np.abs(X-scalar_features(gray))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1;rh=hashlib.sha256(gray.tobytes()).hexdigest();freshhashes.add(rh);assert prospective[i]==dict(T=T,amplitude=A,seed=seed,raster_sha256=rh,features_sha256=hashlib.sha256(X.tobytes()).hexdigest());nulls[f'prospective_Gaussian:{T}:{A}']=dict(X=X,target=[],role='prospective_Gaussian_background')
assert len(freshhashes-allhashes)==12
"""+s[a:]
s=s.replace('if n%156==0','if n%172==0').replace('assert len(metrics)==40','assert len(metrics)==48')
a=s.index('full=last_round==600');s=s[:a]+"""full=last_round==800 and len(outputs)==1376;fit=full and all(m('paired_4','beam32',g)['CER']<=.5 and m('paired_4','beam32',g)['CER']<m('mispaired_4','beam32',g)['CER'] for g in groups);background_roles=('reused_letter_free_background','prospective_Gaussian_background');null=full and all(m('paired_4',mode,g)['nonempty_outputs']==0 for mode in ('greedy','beam32') for g in background_roles);macro=load(O/'macro_metrics.json');assert len(macro)==8
for q in macro:
 val=float(np.mean([m(q['arm'],q['mode'],g)['CER'] for g in groups])) if full else None
 if val is None:assert q['source_macro_CER'] is None
 else:assert abs(q['source_macro_CER']-val)<1e-12
source_macro={a:next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32') for a in arms};tradeoff=full and source_macro['paired_4']<=source_macro['paired_1']+.05;totals=load(O/'background_totals.json');assert len(totals)==8
for q in totals:
 assert q['nonempty_outputs']==sum(m(q['arm'],q['mode'],g)['nonempty_outputs'] for g in background_roles) and q['decoded_codepoints']==sum(m(q['arm'],q['mode'],g)['decoded_codepoints'] for g in background_roles)
secondary=full and next(z['nonempty_outputs'] for z in totals if z['arm']=='paired_4' and z['mode']=='beam32')<next(z['nonempty_outputs'] for z in totals if z['arm']=='paired_1' and z['mode']=='beam32');s=load(O/'summary.json');assert s['full_budget_completed']==full and s['completed_rounds']==last_round and s['updates_per_arm']==64*last_round and s['new_updates_per_arm']==64*nround and s['outputs']==len(outputs) and s['source_fit_prediction_pass']==fit and s['background_refusal_prediction_pass']==null and s['reading_tradeoff_prediction_pass']==tradeoff and s['primary_engineering_prediction_pass']==(fit and null and tradeoff) and s['secondary_null_improvement_pass']==secondary;assert s['balanced_sample_counts']=={g:sum(counts[k] for k in keys) for g,keys in groups.items()} and not s['CAL_FINAL_author_test_native_exposed'] and not s['source_glyph_truth_certified'] and s['training_only'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=79,replayed_updates=sum(steps.values())-153600,independently_reconstructed_sampling_rounds=nround,checkpoints_verified=checked,training_empty_rasters_verified=len(ledger),scalar_empty_feature_checks=featureaudits,maximum_scalar_feature_difference=maxdiff,prospective_new_nonwhite_rasters=len(freshhashes-allhashes),outputs_verified=len(outputs),metrics_verified=48,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,prior_unique_hash_checks=len(prior),CAL_FINAL_author_test_native_exposed=False));print(load(O/'validation.json'))
"""
Path('tools/verify_E165_weighted_empty.py').write_text(s,encoding='utf-8');compile(s,'tools/verify_E165_weighted_empty.py','exec')
