from pathlib import Path
p=Path('tools/run_balanced_budget_continuation_v2.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace('from src.imaging.nonlinear_ctc import objective_gradients','from src.imaging.weighted_empty_ctc import weighted_empty_objective')
s=s.replace("O=Path('results/E162/v2');r=load('data/metadata/E162_preregistration_v2.json');", "O=Path('results/E165/v1');r=load('data/metadata/E165_preregistration.json');assert not (O/'training_manifest.json').exists();")
s=s.replace('rounds=600,cumulative_updates_per_arm=38400,new_updates_per_arm=11520','rounds=800,cumulative_updates_per_arm=51200,new_updates_per_arm=12800')
a=s.index("arms=('paired_white'");b=s.index('\ndef checkpoint(',a)
s=s[:a]+"""arms=('paired_1','mispaired_1','paired_4','mispaired_4');assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];archive=np.load(r['starting_checkpoint']);parents={a:'paired_varied' if a.startswith('paired') else 'mispaired_varied' for a in arms};restored={a:restore_arm(archive,parents[a]) for a in arms};P={a:v[0] for a,v in restored.items()};opts={a:v[1] for a,v in restored.items()};assert all(o.steps==38400 for o in opts.values());sampler=BalancedCycles(groups)
for _ in range(600):sampler.next()
epochs=[];cps=[];counts=load('results/E162/v2/sample_counts.json');assert set(counts)==set(rows);(O/'checkpoints').mkdir();started=time.perf_counter();occurrence=19200
"""+s[b:]
s=s.replace('checkpoint(420);completed=420','checkpoint(600);completed=600').replace('range(421,601)','range(601,801)')
s=s.replace("X=row['features'] if kind=='real' else (mix if arm.endswith('varied') else white);", "X=row['features'] if kind=='real' else mix;")
s=s.replace('loss,g=objective_gradients(X,P[arm],target);','loss,g=weighted_empty_objective(X,P[arm],target,int(arm[-1]));')
s=s.replace("role='letter_free_background'","role='reused_letter_free_background'")
a=s.index('outputs=[];tasks=')
s=s[:a]+"""prospective=[]
for T in (40,80,160,320):
 for A in (0,8,24,64):
  seed=165000+10000*T+A;gray=np.clip(np.rint(np.random.default_rng(seed).normal(255-A,A,(32,2*T))),0,255).astype(np.uint8);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'prospective_Gaussian:{T}:{A}',role='prospective_Gaussian_background',features=X,target_labels=[]));prospective.append(dict(T=T,amplitude=A,seed=seed,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest(),features_sha256=hashlib.sha256(X.tobytes()).hexdigest()))
dump(O/'prospective_background_manifest.json',prospective)
"""+s[a:]
s=s.replace('len(outputs)%39==0','len(outputs)%43==0').replace('time.perf_counter()-evalstart>=600','time.perf_counter()-evalstart>=900')
a=s.index('metrics=[dict(')
s=s[:a]+"""metrics=[dict(arm=a,mode=m,role=role,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,role)])) for a in arms for m in ('greedy','beam32') for role in list(groups)+['reused_letter_free_background','prospective_Gaussian_background']];dump(O/'metrics.json',metrics);full=completed==800 and len(outputs)==len(tasks)
def metric(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
macro=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([metric(a,m,g)['CER'] for g in groups])) if full else None) for a in arms for m in ('greedy','beam32')];dump(O/'macro_metrics.json',macro)
def source_macro(a):return next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32')
background_roles=('reused_letter_free_background','prospective_Gaussian_background')
fitpass=full and all(metric('paired_4','beam32',g)['CER']<=.5 and metric('paired_4','beam32',g)['CER']<metric('mispaired_4','beam32',g)['CER'] for g in groups)
nullpass=full and all(metric('paired_4',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in background_roles)
tradeoff=full and source_macro('paired_4')<=source_macro('paired_1')+.05
contrasts=[dict(arm=a,mode=m,nonempty_outputs=sum(metric(a,m,g)['nonempty_outputs'] for g in background_roles),decoded_codepoints=sum(metric(a,m,g)['decoded_codepoints'] for g in background_roles)) for a in arms for m in ('greedy','beam32')];dump(O/'background_totals.json',contrasts)
secondary=full and next(z['nonempty_outputs'] for z in contrasts if z['arm']=='paired_4' and z['mode']=='beam32')<next(z['nonempty_outputs'] for z in contrasts if z['arm']=='paired_1' and z['mode']=='beam32')
summary=dict(full_budget_completed=full,completed_rounds=completed,updates_per_arm=opts[arms[0]].steps,new_updates_per_arm=opts[arms[0]].steps-38400,outputs=len(outputs),tasks=len(tasks),balanced_sample_counts={g:sum(counts[k] for k in v) for g,v in groups.items()},source_fit_prediction_pass=fitpass,background_refusal_prediction_pass=nullpass,reading_tradeoff_prediction_pass=tradeoff,primary_engineering_prediction_pass=fitpass and nullpass and tradeoff,secondary_null_improvement_pass=secondary,CAL_FINAL_author_test_native_exposed=False,source_glyph_truth_certified=False,training_only=True);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,evaluation_seconds=time.perf_counter()-evalstart,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
"""
Path('tools/run_E165_weighted_empty.py').write_text(s,encoding='utf-8')
compile(s,'tools/run_E165_weighted_empty.py','exec')
