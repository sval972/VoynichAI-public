"""ONE prospective owned workload/cost; no source or file-backed native model."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from math import fsum
import json,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1563 as study
from tools.E1519_cost import working_set
OUT=ROOT/'results/E1563/owned_cost';FIX=ROOT/'results/E1563/owned_fixture.json';REG=ROOT/'data/metadata/E1563_cost_registration.json'


def make_fixture():
    alphabet=tuple(study.base.ALPHABET);nonq=tuple(c for c in alphabet if c!='q');words=[]
    for i in range(4096):
        L=3+i%11;first='q' if i%5==0 else nonq[i%len(nonq)];body=[];x=i
        for j in range(L-1):body.append(alphabet[x%len(alphabet)]);x//=len(alphabet)
        words.append(first+''.join(body))
    assert len(set(words))==4096
    A=Counter({w:1+i%7 for i,w in enumerate(words) if i%3!=1});B=Counter({w:1+(i*3)%5 for i,w in enumerate(words) if i%3!=2});common=A+B;common.update({w:1 for i,w in enumerate(words) if i%4==0});Ns=[63,63]+[3+(7*i)%16 for i in range(30)];rows=[]
    for i,N in enumerate(Ns):
        ws=[]
        for j in range(N):
            w=words[(i*127+j*73)%len(words)]
            if j>=2 and j%7==5:w=ws[j-2]
            if j%11==4:
                c=alphabet[(alphabet.index(w[1])+1)%len(alphabet)];w=w[0]+c+w[2:]
            ws.append(w)
        if i==0:ws[:2]=['q','qa']
        rows.append(dict(source_index=i,group='owned'+str(i),words=ws))
    return dict(counts=dict(common),classes=dict(A=dict(A),B=dict(B)),prior='2/5',gate=.375,rows=rows,tailwords=sum(Ns),sum_N_squared=sum(N*N for N in Ns),native_geometry=dict(tailwords=17676,sum_N_squared=155568,modelsetups=10,cohorts=39),no_native_payload=True)


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8') as f:json.dump(obj,f,indent=2);f.write('\n')


def run():
    reg=json.loads(REG.read_text(encoding='utf8'));assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in reg['bindings'].items());assert not OUT.exists();OUT.mkdir();fixture=json.loads(FIX.read_text(encoding='utf8'));write(OUT/'intent.json',dict(source_payload_reads=0,fixture_sha256=sha256(FIX.read_bytes()).hexdigest(),registration_sha256=sha256(REG.read_bytes()).hexdigest(),one_producer_and_auditor_pass=True,no_rerun=True));outputs=[];receipts=[]
    for audit in (False,True):
        ph='auditor' if audit else 'producer';start=time.monotonic();peak=0;write(OUT/(ph+'_started.json'),dict(source_payload_reads=0,phase=ph))
        def budget():
            nonlocal peak
            assert time.monotonic()-start<180,'OWNED_PHASE_TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'OWNED_PHASE_MEMORY_CAP'
        try:
            t=time.monotonic();params=study.laws.build(Counter(fixture['counts']),{z:Counter(c) for z,c in fixture['classes'].items()},F(fixture['prior']),dict(unseen_gate=fixture['gate']),13,audit,budget);setup=time.monotonic()-t;records=[];groups={};maxmatched=0.
            t=time.monotonic()
            for row in fixture['rows']:
                budget();prefixes,receipt=study.laws.line(row['words'],params,audit);mask=[w not in fixture['counts'] for w in row['words']];study.accumulate(groups,row,mask,prefixes);records.append(dict(source_index=row['source_index'],prefixes=prefixes,receipt=receipt));maxmatched=max(maxmatched,receipt['max_pair_matched_prefix_log_error'])
            forecast=time.monotonic()-t;t=time.monotonic();summary=study.summarize(groups,1563000,audit);summary_time=time.monotonic()-t;draw=0.;measurement=0.;cohorts={m:{} for m in study.GENERATORS};hashes={m:sha256() for m in study.GENERATORS}
            for row in fixture['rows']:
                budget();t=time.monotonic();generated=study.generate(row,row['words'],params,1563000,0,0,audit);draw+=time.monotonic()-t;t=time.monotonic()
                for m,ws in generated.items():study.add_moments(cohorts[m],row['group'],study.measured(ws));hashes[m].update(study.encode([row['source_index'],ws]))
                measurement+=time.monotonic()-t
            result=json.loads(study.encode(dict(records=records,summary=summary,cohort_counts=cohorts,cohort_hashes={m:h.hexdigest() for m,h in hashes.items()},certificate=params['certificate'],max_matched_prefix_error=maxmatched)));assert len(study.encode(result))<=64*1024**2;budget();output='results/E1563/owned_cost/'+ph+'.json.gz';study.base.write(output,result,True);outputs.append(result)
            native=fixture['native_geometry'];forecast_native=1.5*(10*setup+native['sum_N_squared']/fixture['sum_N_squared']*forecast+39*native['tailwords']/fixture['tailwords']*draw+39*native['sum_N_squared']/fixture['sum_N_squared']*measurement+2*summary_time)
            receipt=dict(phase=ph,seconds=time.monotonic()-start,setup_seconds=setup,forecast_seconds=forecast,summary_seconds=summary_time,draw_seconds=draw,measurement_seconds=measurement,native_forecast_seconds=forecast_native,peak_working_set_bytes=peak,source_payload_reads=0,output_sha256=study.base.sha(output),admitted=forecast_native<=720 and peak<=768*1024**2);write(OUT/(ph+'_complete.json'),receipt);receipts.append(receipt);print(json.dumps(receipt),flush=True)
        except BaseException as e:write(OUT/(ph+'_original_failure.json'),dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,seconds=time.monotonic()-start,remaining_cost_and_native_passes_retired=True));raise
    delta=study.compare(*outputs);passed=all(r['admitted'] for r in receipts);result=dict(status='PASS' if passed else 'PARK_COST_ADMISSION',source_payload_reads=0,receipts=receipts,maximum_audit_delta=delta,remaining_cost_passes=0,no_native_payload=True);write(OUT/'complete.json',result);print(json.dumps(result),flush=True)


if __name__=='__main__':
    try:run()
    except BaseException as e:
        if OUT.exists() and not (OUT/'original_run_failure.json').exists():write(OUT/'original_run_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True,remaining_native_passes_retired=True))
        raise
