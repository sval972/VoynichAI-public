"""Complete owned full-size qualification; original three payloads stay unopened."""
import sys,time,json,subprocess,ast
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1176_io as io
from tools.E1176_work import evaluate
from src.statistics import lexical_successor as p
from tools import lexical_successor_oracle as o
from src.statistics.continuous_line import ContinuousLine
OUT='results/E1176_v2_preparation'

def retained_v1(x):
    if isinstance(x,dict):return {k:retained_v1(v) for k,v in x.items() if k not in ('FULL','LEXICAL_over_FULL','outcome') and not k.startswith('full_filter_')}
    if isinstance(x,list):return [retained_v1(v) for v in x]
    return x

def form(i):
    gs=p.ALPHABET;digits=[];n=i
    for _ in range(3):digits.append(gs[n%25]);n//=25
    return (''.join(digits)+''.join(gs[(i+7*j)%25] for j in range(64)))[:1+i%64]

def owned():
    frames={};bundle={};allowed={};split={};folds={}
    for vi,(view,N,G,W) in enumerate((('ZL_EVA',682,43,5682),('IT_EVA',1575,45,14251))):
        rows=[]
        for i in range(N):
            K=64 if i==0 else (W-64)//(N-1)+(i-1<(W-64)%(N-1));ws=[form((17*i+31*j+11*vi)%400) for j in range(K)];g=f'OWNED_{view}_{i%G}';f=(i%G)%5;split[g]=dict(split='train',pages=['OWNED']);folds[g]=f
            rows.append(dict(source_index=i,locus=f'OWNED{i}',page='OWNED',group=g,fold=f,line=' '.join(ws),K=K,glyphs=sum(map(len,ws)),analysis_role='train'))
        assert sum(r['K'] for r in rows)==W and max(r['K'] for r in rows)==64;frames[view]=rows;bundle[view]=[];allowed[view]={}
        for f in range(5):
            fitting=[r for r in rows if r['fold']!=f];allowed[view][str(f)]=sorted({r['group'] for r in fitting});profiles={}
            for label,parity in [('A',0),('B',1)]:profiles[label]=ContinuousLine([r['line'] for r in fitting if r['source_index']%2==parity],p.ALPHABET).lm.snapshot()
            bundle[view].append(dict(fold=f,profiles=profiles,prior_A=.4 if f%2 else .6))
    return dict(frames=frames,bundle=bundle,fit_groups=allowed,split=split,folds=folds,owned_only=True)

def main():
    assert not (R/io.REG).exists() and not (R/io.OUT).exists() and not (R/OUT).exists()
    result=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','tests.test_lexical_successor','-v'],capture_output=True,text=True,encoding='utf8');(R/'logs/research_run_20261026/E1176_v2_scientific_checks.txt').write_text(result.stdout+result.stderr,encoding='utf8');assert result.returncode==0,result.stderr
    for path in ('tools/E1176_work.py','tools/E1176_io.py','src/statistics/lexical_successor.py','tools/lexical_successor_oracle.py'):ast.parse((R/path).read_text(encoding='utf8'))
    data=owned();io.write(f'{OUT}/owned_inputs.json.gz',data,True);timings={};sizes={}
    for phase,engine in [('producer',p),('auditor',o)]:
        start=time.monotonic();active=None
        def budget():assert time.monotonic()-start<900 and sum(q.stat().st_size for q in (R/OUT).rglob('*') if q.is_file())<128*1024**2,'Owned qualification cap'
        def output(path,x):
            io.near(retained_v1(x),retained_v1(io.readgz(f'results/E1176_preparation/{phase}/{path}')),'retained_v1.'+path)
            if phase=='auditor':io.near(x,io.readgz(f'{OUT}/producer/{path}'),path)
            io.write(f'{OUT}/{phase}/{path}',x,True);budget()
        def progress(x):
            nonlocal active
            active=x
        try:
            supports={v:io.validate_frame(rows,data['split'],data['folds'],p.ALPHABET) for v,rows in data['frames'].items()};output('source_support.json.gz',supports)
            summary=evaluate(data['frames'],data['bundle'],data['fit_groups'],engine,output,budget,progress);assert len(summary['configurations'])==2,'Full owned scoring must execute, not stop at support'
            output('summary.json.gz',summary);timings[phase]=time.monotonic()-start;sizes[phase]=sum(q.stat().st_size for q in (R/OUT/phase).rglob('*') if q.is_file());io.write(f'{OUT}/{phase}_complete.json',dict(seconds=timings[phase],owned_only=True,complete_run=True,compressed_outputs_bytes=sizes[phase]));print('E1176 owned',phase,'seconds',round(timings[phase],3),flush=True)
        except BaseException as ex:
            if active:io.write(f'{OUT}/{phase}_original_active_partial.json.gz',active,True)
            io.write(f'{OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),original_partial=True,owned_only=True,seconds=time.monotonic()-start));raise
    forecast={phase:1.5*(t+30) for phase,t in timings.items()};projected=max(sizes.values())*2+16*1024**2
    q=dict(study='E1176',version=2,scientific_checks=9,owned_fullsize=True,native_payload_reads_or_hashes=0,lines=2257,words=19933,groups=88,kernels=20,alphabet=list(p.ALPHABET),word_length_limit_exercised=max(len(w) for rr in data['frames'].values() for r in rr for w in r['line'].split(' ')),K_limit_exercised=64,complete_independent_scoring_comparison=True,old_v1_comparisons_word_records_filters_vectors_retained=True,strong_FULL_control_added_before_data=True,phase_seconds=timings,forecast_seconds=forecast,projected_output_bytes=projected,admission_seconds=750,hard_seconds=900,output_cap_bytes=128*1024**2,feasible=all(t<=750 for t in forecast.values()) and projected<=128*1024**2)
    io.write('data/metadata/E1176_v2_qualification.json',q)
    if not q['feasible']:print('E1176 PARKED_COST',q,flush=True);return
    code=['tools/prepare_E1176.py','tools/E1176_io.py','tools/E1176_work.py','src/statistics/lexical_successor.py','tools/lexical_successor_oracle.py','tests/test_lexical_successor.py','tools/E1171.py','src/statistics/wholeword_cache.py','tools/E1133_word_oracle.py','src/statistics/word_budget_sampling.py','src/statistics/eligible_line.py','src/statistics/productive_q_words.py','src/statistics/prequential_cache.py','src/statistics/continuous_line.py','tools/E1131_sampling_oracle.py','tools/E1124_line_oracle.py','tools/E1112_word_oracle.py']
    meta=['experiments/E1176_LEXICAL_SUCCESSOR_V2_PROTOCOL.md','experiments/E1176_LEXICAL_SUCCESSOR_PROTOCOL.md','experiments/20261101_CYCLE19_SUCCESSOR_DECISION.md','data/metadata/E1176_v2_qualification.json','data/metadata/E1176_v1_predata_retirement.json','data/metadata/E1176_model_source_history.json','data/metadata/E1176_ZL_frame_source_history.json','data/metadata/E1176_IT_frame_source_history.json','data/metadata/E1151_model_freeze.json','data/metadata/E1153_preregistration.json','data/metadata/folio_split.json','data/metadata/E005_development_folds.json','logs/research_run_20261026/E1176_v2_scientific_checks.txt']
    io.write(io.REG,dict(study='E1176',version=2,status='FROZEN_BEFORE_NATIVE_PAYLOAD_HASH_READ',sources=io.SOURCES,passes_per_file=dict(producer=1,auditor=1),fit_groups=io.load('data/metadata/E1153_preregistration.json')['fit_groups'],bindings={x:io.sha(x) for x in code+meta},old_scopes_unchanged=True,source_history='UNKNOWN/manual E1151/1153/1159/1165/1173/1174/1175reused-source closures reviewed; no first-use or pristine claim',hard_seconds=900,output_cap_bytes=128*1024**2))
    io.authorize();print('E1176 READY',q,flush=True)
if __name__=='__main__':main()
