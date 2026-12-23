"""New saved TRAIN output scope; never invokes an old source/sampler worker."""
from pathlib import Path
import sys,time,json,gzip,hashlib,re
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,write,sha,check,readgz
from src.statistics import internal_echo as u
REG='data/metadata/E1175_preregistration.json';LIST='data/metadata/E1175_proposed_sources.json';OUT='results/E1175'

def sources_valid(sources):
    expected={f'results/E1137/v1/{v}/fold{f}/cohort_{rep}.json.gz' for v in ('ZL_EVA','IT_EVA') for f in range(5) for rep in range(39)}|{f'results/E1165/v1/{v}/frame.json.gz' for v in ('ZL_EVA','IT_EVA')}
    assert set(sources)==expected and all(re.fullmatch('[0-9a-f]{64}',h) for h in sources.values())
def authorize():
    reg=load(REG);assert reg['sources']==load(LIST)['sources'];sources_valid(reg['sources']);assert reg['passes_per_file']==dict(producer=1,auditor=1);check(reg['bindings']);return reg
class Reader:
    def __init__(self,phase,reg):
        assert phase in ('producer','auditor');sources_valid(reg['sources']);self.reg=reg;self.seen=set();self.total=0
        write(f'{OUT}/{phase}_all_sources_started.json',dict(study='E1175',phase=phase,source_list_sha256=sha(LIST),new_per_named_file_pass=1,source_count=392,unread_slots_retired_on_failure=True,old_scopes_unchanged=True))
    def read(self,p):
        if p not in self.reg['sources'] or p in self.seen:raise PermissionError('Unlisted or second new pass')
        self.seen.add(p);b=(R/p).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==self.reg['sources'][p]
        raw=gzip.decompress(b);assert len(raw)<=64*1024**2;self.total+=len(raw);assert self.total<=2*1024**3;return json.loads(raw)

def main(audit=False):
    start=time.monotonic();reg=authorize();phase='auditor' if audit else 'producer';reader=None;count=0
    if audit:check(load(f'{OUT}/production_freeze.json')['bindings'])
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())<128*1024**2,'Frozen phase/output cap'
    def output(p,x,z=False):
        if audit:assert json.loads(json.dumps(x))==(readgz(p) if z else load(p))
        else:write(p,x,z)
        budget()
    try:
        reader=Reader(phase,reg);split=load('data/metadata/folio_split.json');frames={};refs={};readies={};comparisons={}
        for vi,v in enumerate(('ZL_EVA','IT_EVA')):
            original=reader.read(f'results/E1165/v1/{v}/frame.json.gz');index={};loci=set();group_folds={}
            for r in original:
                identity=u.admit(r,split);i=r['source_index'];assert i not in index and r['locus'] not in loci;loci.add(r['locus']);assert r['group'] not in group_folds or group_folds[r['group']]==r['fold'];group_folds[r['group']]=r['fold'];index[i]=dict(identity=identity,original=r['line'],provenance=None)
            assert (len(index),len({r['identity']['group'] for r in index.values()}))==((682,43) if vi==0 else (1575,45))
            samples=[defaultdict(list) for _ in range(39)]
            for fold in range(5):
                wanted={i for i,r in index.items() if r['identity']['fold']==fold}
                for rep in range(39):
                    p=f'results/E1137/v1/{v}/fold{fold}/cohort_{rep}.json.gz';packet=reader.read(p)
                    assert (packet['configuration'],packet['fold'],packet['rep'],packet['seed'],packet['conditional_local_composition'])==(v,fold,rep,1137000+1000000*vi+1000*fold+rep,True)
                    seen=set()
                    for s in packet['records']:
                        i=s['source_index'];assert i in wanted and i not in seen;seen.add(i);row=index[i];assert all(s[k]==val for k,val in row['identity'].items());u.validate(row['original'],s['line'],audit)
                        provenance=dict(n_gaps=s['n_gaps'],old_bindings=s['bindings'])
                        if row['provenance'] is None:row['provenance']=provenance
                        else:assert row['provenance']==provenance
                        samples[rep][s['group']].append(dict(source_index=i,line=s['line']));count+=1
                    assert seen==wanted;del packet;budget()
                output(f'{OUT}/v1/{v}/fold{fold}_validated.json',dict(configuration=v,fold=fold,records=len(wanted),replicates=39,original_source_indices=sorted(wanted),conditional_counts_conserved=True))
                print(phase,v,'fold',fold,'validated',count,round(time.monotonic()-start,2),flush=True)
            cohort_stats=[u.cohort(g,audit) for g in samples];ready=u.support(cohort_stats);refs[v]=cohort_stats;readies[v]=ready
            frames[v]=index;output(f'{OUT}/v1/{v}/reference_echoes.json.gz',dict(cohorts=cohort_stats,readiness=ready,identities=[dict(**r['identity'],provenance=r['provenance']) for _,r in sorted(index.items())]),True);del samples
        assert count==88023 and len(reader.seen)==392
        if not all(s['ready'] for s in readies.values()):outcome='UNASSESSABLE_INTERNAL_ECHO_SUPPORT'
        else:
            for v,index in frames.items():
                gg=defaultdict(list)
                for _,r in sorted(index.items()):gg[r['identity']['group']].append(dict(source_index=r['identity']['source_index'],line=r['original']))
                observed=u.cohort(gg,audit);comparison=u.compare(observed,refs[v]);comparisons[v]=comparison;output(f'{OUT}/v1/{v}/observed_echoes.json',dict(observed=observed,comparison=comparison));print(phase,v,comparison,flush=True)
            outcome=u.decision(comparisons)
        summary=dict(outcome=outcome,configurations=comparisons,readiness=readies,old_C_C2_D_unchanged=True,new_fit_or_generation=False)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,named_sources=len(reader.seen),decoded_bytes=reader.total,surrogate_lines=count,original_lines=2257)
        if audit:assert summary==load(f'{OUT}/v1/summary.json');write(f'{OUT}/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{OUT}/v1/summary.json',summary);write(f'{OUT}/v1/complete.json',receipt);write(f'{OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/f'{OUT}/v1').rglob('*') if p.is_file()}))
        print('E1175',phase,outcome,flush=True)
    except BaseException as e:
        write(f'{OUT}/{phase}_original_failure.json',dict(type=type(e).__name__,message=str(e),original_partial=True,surrogate_lines=count,named_sources_read=[] if reader is None else sorted(reader.seen),unused_passes_retired=True));raise
if __name__=='__main__':main(audit='--audit' in sys.argv)
