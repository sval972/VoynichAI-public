from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
from hashlib import sha256
import csv,gzip,json,sys,time,shutil,os,math
sys.path.insert(0,str(Path.cwd()))
cache=Path('cache/matplotlib/E717');cache.mkdir(parents=True,exist_ok=True);os.environ['MPLCONFIGDIR']=str(cache.resolve())
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E717_claim_specs import specifications,evaluate,sources

def readgz(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]

def check_populations():
    source=readgz('results/E030/v1/records.jsonl.gz');summaries=load('results/E713/v1/summaries.json');joined=[]
    for witness in ('ZL','IT'):
        records={r['locus_id']:r for r in source if r['view']==witness+'|strict-v1'}
        with gzip.open('results/E010/v1/'+witness+'_strict-v1/locus_edges.jsonl.gz','rt',encoding='utf8') as f:
            old={}
            for line in f:
                r=json.loads(line)
                if r['model']!='observed':continue
                assert r['seed']==0;key=(r['representation'],r['locus_id']);assert key not in old;old[key]=r
        assert set(old)=={(rep,locus) for rep in ('EVA','STA') for locus in records}
        for rep in ('EVA','STA'):
            for locus,r in records.items():
                previous=old[rep,locus];assert r['split']=='train' and previous['folio_group']==r['folio_group']
                units=[list(t) for t in r['tokens']] if rep=='EVA' else r['units']
                assert previous['original_lengths']==[len(t) for t in r['tokens']]
                assert previous['left']==[u[-1] for u in units[:-1]] and previous['right']==[u[0] for u in units[1:]]
            with open('results/E010/v1/'+witness+'_strict-v1/summary.csv',encoding='utf8',newline='') as f:csvrows=list(csv.DictReader(f))
            c=next(r for r in csvrows if r['model']=='observed' and r['representation']==rep and r['seed']=='0')
            new=next(r for r in summaries if r['configuration']==witness+'|strict-v1|native|'+rep and r['mode']=='FREE')
            assert abs(float(c['raw_mi_bits'])-new['terms']['total']['observed'])<=1e-11
            joined.append(dict(witness=witness,representation=rep,loci=len(records),
                tokens=sum(len(r['tokens']) for r in records.values()),
                boundaries=sum(len(r['tokens'])-1 for r in records.values()),
                locus_id_sha256=sha256(('\n'.join(sorted(records))+'\n').encode()).hexdigest(),
                exact_group_lengths_and_endpoint_arrays=True,raw_MI_difference=float(c['raw_mi_bits'])-new['terms']['total']['observed']))
    return joined

def main():
    start=time.perf_counter();p=load('data/metadata/E717_preregistration.json');verify_bindings(p['bindings'])
    verify_bindings(load('data/metadata/E717_code_v2_freeze.json')['bindings'])
    out=Path('results/E717/v2');paper=Path('papers/boundary_prediction/v0.2')
    assert not out.exists() and not paper.exists();out.mkdir(parents=True);paper.mkdir(parents=True)
    dump(out/'build_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),retrospective=True,no_new_model_fit=True))
    joined=check_populations();dump(out/'cohort_join.json',joined)
    oldcells=load('results/E110/v1/cells.json');assert len(oldcells)==144
    claims=list(oldcells);tables=load('results/E110/v1/tables.json');newtables,narrative=specifications()
    def claim(identifier,spec):
        expr=spec['expression'];value=evaluate(expr);paths=sources(expr)
        assert all(path in p['bindings'] for path in paths)
        bindings={path:sha(path) for path in sorted(paths)}
        for path,h in bindings.items():assert p['bindings'][path]==h
        if spec['format']=='d':assert value==int(value);display=str(int(value))
        else:display=format(float(value),spec['format'])
        assert math.isfinite(float(value))
        result=dict(id=identifier,expression=expr,source_hashes=bindings,
            value=float(value) if isinstance(value,Fraction) else value,
            exact_fraction=dict(numerator=str(value.numerator),denominator=str(value.denominator)) if isinstance(value,Fraction) else None,
            display=display,format=spec['format'])
        claims.append(result);return result
    for tid,table in newtables.items():
        rows=[];ids=[]
        for row in table['rows']:
            values=[];rowids=[]
            for spec in row['columns']:
                c=claim(tid+':'+row['label']+':'+spec['key'],spec);values.append(c['display']);rowids.append(c['id'])
            rows.append([row['label'],*values]);ids.append(rowids)
        tables[tid]=dict(headers=table['headers'],rows=rows,claim_ids=ids)
    narr={n['id']:claim('N:'+n['id'],n) for n in narrative}
    assert len(claims)==493 and len(set(c['id'] for c in claims))==len(claims)
    dump(out/'claims.json',claims);dump(out/'tables.json',tables)
    md=Path('experiments/E717_manuscript_template_v02_build_v2.md').read_text(encoding='utf8')
    for tid in newtables:
        table=tables[tid];rendered='| '+' | '.join(table['headers'])+' |\n|'+ '|'.join(['---']*len(table['headers']))+'|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in table['rows'])
        assert md.count('{{'+tid+'}}')==1;md=md.replace('{{'+tid+'}}',rendered)
    for key,c in narr.items():assert md.count('{{N:'+key+'}}')==1;md=md.replace('{{N:'+key+'}}',c['display'])
    assert '{{' not in md
    shutil.copyfile('papers/boundary_prediction/v0.1/distance_diagnostic.png',paper/'distance_diagnostic.png')
    (paper/'manuscript.md').write_text(md,encoding='utf8')
    by={c['id']:c for c in claims};configs=load('results/E712/v1/configurations.json');points=[]
    fig,axes=plt.subplots(2,1,figsize=(12,7.6),sharex=True)
    colors={'FREE':'#cf7b20','FIXED_EDGE':'#168585'}
    for i,r in enumerate(configs):
        label=r['configuration'].replace('|strict-v1','').replace('|',' / ')
        for mode,offset in [('FREE',-.11),('FIXED_EDGE',.11)]:
            left='T6:'+label+':'+('free_excess_pp' if mode=='FREE' else 'fixed_excess_pp')
            right='T7:'+label+' / '+mode+':total_signed_excess'
            for panel,identifier in enumerate((left,right)):
                value=by[identifier]['value'];axes[panel].scatter(i+offset,value,color=colors[mode],s=48,label=mode if i==0 else None,zorder=3)
                points.append(dict(panel=panel,configuration=r['configuration'],mode=mode,x=i+offset,value=value,claim_id=identifier))
    axes[0].set_title('Coarse END/START meeting rate: observed minus exact reference expectation',fontsize=11)
    axes[0].set_ylabel('Percentage points')
    axes[1].set_title('Fine endpoint identity: observed total MI minus mean reference MI',fontsize=11)
    axes[1].set_ylabel('Bits per boundary')
    for ax in axes:
        ax.axhline(0,color='#555555',lw=.7);ax.grid(axis='y',alpha=.2);ax.set_ylim(bottom=-.04 if ax is axes[0] else -.003)
        ax.legend(loc='upper right',frameon=False,ncol=2)
    labels=['\n'.join(r['configuration'].replace('|strict-v1','').split('|')) for r in configs]
    axes[1].set_xticks(range(8),labels,fontsize=9)
    fig.suptitle('Same-word references separate coarse rates from fine ordering information',fontsize=13)
    fig.text(.5,.012,'Strict TRAIN views overlap. Source-bound point contrasts; no confidence intervals or causal explained fractions.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.05,1,.95]);fig.savefig(paper/'inventory_and_information_v1.png',dpi=160);plt.close(fig)
    dump(out/'figure_points.json',points)
    dump(out/'run_receipt.json',dict(all_complete=True,inherited_definitions=144,new_definitions=len(claims)-144,
        total_claims=len(claims),tables=len(tables),table_rows=sum(len(t['rows']) for t in tables.values()),
        new_figure_points=len(points),source_join_records=sum(r['loci'] for r in joined),
        matplotlib=matplotlib.__version__,seconds=time.perf_counter()-start,no_new_native_fit_or_holdout=True,
        retrospective_synthesis=True))
    assert time.perf_counter()-start<p['phase_seconds']
    assert sum(f.stat().st_size for parent in (out,paper) for f in parent.rglob('*') if f.is_file())<p['output_byte_cap']
    print(load(out/'run_receipt.json'))

if __name__=='__main__':main()
