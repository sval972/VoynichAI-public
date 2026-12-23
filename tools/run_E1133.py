"""First fixed page/group all-length wholeword cache proper-group scoring."""
import sys,time,json,gzip,math,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1133_inputs import load,sha,verify,records,inputs,words,group_baselines,VIEWS
from src.statistics.wholeword_cache import WordKernel,AllLengthCache,bootstrap,decision
LN2=math.log(2);BYTES=0
def save(p,b):
    global BYTES
    with (R/p).open('xb') as f:f.write(b)
    if p.startswith('results/E1133/'):BYTES+=len(b)
def write(p,x):save(p,(json.dumps(x,indent=2)+'\n').encode())
def gzwrite(p,x):save(p,gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1133_preregistration.json');verify(reg)
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_wholeword_cache.py'));assert tests.wasSuccessful()
    paths=['src/statistics/wholeword_cache.py','tools/E1133_inputs.py','tools/E1133_word_oracle.py','tools/run_E1133.py','tools/audit_E1133.py','tests/test_wholeword_cache.py']
    write('data/metadata/E1133_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_wordcache_scores=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1133/v1';out.mkdir(parents=True,exist_ok=False);completed=0;nwords=0;active=None
    write('results/E1133/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),proper_complete_group_laws=True,count_law='EXACT E1129SHAREDWORD',alpha=20,newfit=False))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap';assert BYTES<reg['output_cap_bytes'],'32MiBcap'
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1133/v1/{view}';(R/folder).mkdir();rows=records(view,load('results/E1122/manifest.json'));baselines=group_baselines(view,rows);evaluated=[];maxline=0.;maxgroup=0.
            for fold in range(5):
                spec=inputs(view,fold,rows);kernel=WordKernel(spec['snapshot'])
                for group in (g for g,b in baselines.items() if b['original']['fold']==fold):
                    b=baselines[group];old=b['original'];gc=AllLengthCache();pcs={};ledger=[];base_terms=[];page_terms=[];group_terms=[];active=dict(configuration=view,fold=fold,group=group,word_records=ledger)
                    for r in b['rows']:
                        ws=words(r);terms,residual=kernel.line_words(ws);maxline=max(maxline,abs(residual));previous=None;pc=pcs.setdefault(r['page'],AllLengthCache())
                        for index,(w,base) in enumerate(zip(ws,terms)):
                            page=pc.score(w,base);broader=gc.score(w,base);ledger.append(dict(**{k:r[k] for k in ('source_index','locus','page','group','fold')},index=index,word=w,remaining_words=len(ws)-index,previous_last=previous,base_log_probability=base,PAGE_CACHE=page,GROUP_CACHE=broader,source_prediction_path=r['original_prediction_path'],source_evaluation_path=r['original_evaluation_path']))
                            base_terms.append(base);page_terms.append(page['cache_log_probability']);group_terms.append(broader['cache_log_probability']);pc.observe(w);gc.observe(w);previous=w[-1];nwords+=1
                    base=math.fsum(base_terms);residual=base-old['score']['conditional_character_log_probability'];maxgroup=max(maxgroup,abs(residual));assert abs(residual)<=1e-8
                    original=old['score']['full_group_log_probabilities']['SHARED'];lp=dict(CONT=original,PAGE_CACHE=original+math.fsum(page_terms)-base,GROUP_CACHE=original+math.fsum(group_terms)-base);assert all(v<=1e-9 for v in lp.values())
                    gains=dict(PAGE_over_CONT=(lp['PAGE_CACHE']-lp['CONT'])/LN2,PAGE_over_GROUP=(lp['PAGE_CACHE']-lp['GROUP_CACHE'])/LN2,GROUP_over_CONT=(lp['GROUP_CACHE']-lp['CONT'])/LN2)
                    result=dict(group=group,fold=fold,lines=old['lines'],glyphs=old['glyphs'],pages=len(pcs),original_group_path=b['path'],original_group_sha256=b['sha256'],model_bindings=spec['bindings'],base_conditional_log_probability=base,conditional_accounting_residual=residual,full_group_log_probabilities=lp,gains_bits=gains,gains_bits_per_glyph={c:v/old['glyphs'] for c,v in gains.items()},word_records=ledger,page_final_states={p:c.snapshot() for p,c in sorted(pcs.items())},group_final_state=gc.snapshot())
                    if len(pcs)==1:assert page_terms==group_terms
                    gzwrite(f'{folder}/group_{group}.json.gz',result);evaluated.append({k:v for k,v in result.items() if k not in ('word_records','page_final_states','group_final_state')});completed+=1;active=None;budget()
                print(view,fold,'groupscheckpointed',completed,round(time.monotonic()-start,2),flush=True)
            evaluated.sort(key=lambda r:r['group']);z=bootstrap(evaluated,1133000+vi);write(f'{folder}/bootstrap.json',z);summary=dict(configuration=view,summary=z['summary'],groups=evaluated,max_line_telescoping_residual=maxline,max_group_conditional_residual=maxgroup);write(f'{folder}/summary.json',summary);configs.append(summary)
        outcome=decision(configs);write('results/E1133/v1/summary.json',dict(outcome=outcome,proper_complete_group_laws=True,configurations=configs));write('results/E1133/v1/complete.json',dict(complete=True,outcome=outcome,groups=completed,words=nwords,seconds=time.monotonic()-start,output_bytes=BYTES));budget()
        write('results/E1133/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1133complete',outcome,completed,nwords,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:gzwrite('results/E1133/v1/original_active_partial.json.gz',active)
        write('results/E1133/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),completed_groups=completed,words=nwords,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
