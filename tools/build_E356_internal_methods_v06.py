from pathlib import Path
import sys,time,platform,os,json
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,dump,sha
from tools.E356_manuscript_v06_prose import manuscript
start=time.perf_counter();reg=load('data/metadata/E356_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['protocol_sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python']
R=Path('results/E356/v1');P=Path('papers/component_cipher_controls/v0.6');assert not R.exists() and not P.exists()
R.mkdir(parents=True);P.mkdir(parents=True);rows=[]
for c in reg['claims']:
    obj=load(c['source'])
    def get(path):
        z=obj
        for k in path:z=z[k]
        return z
    value=get(c['path']);op=c['operation']
    if op=='length':value=len(value)
    elif op=='count_true':value=sum(r[c['field']] is True for r in value)
    elif op=='sum_true':value=sum(value.values())
    elif op=='sum_paths':value=sum(get(p) for p in c['paths'])
    elif op=='difference_paths':value=get(c['paths'][0])-get(c['paths'][1])
    else:assert op=='value'
    assert value==c['expected'] and type(value)==type(c['expected']),c['id']
    rows.append(dict(**c,value=value,source_sha256=sha(c['source'])))
dump(R/'claims.json',rows)
table='| ID | Exact value | Claim and denominator | Sealed input |\n|---|---|---|---|\n'+'\n'.join(f'| {c["id"]} | {c["value"]} | {c["description"]} | [{c["source"]}](../../../{c["source"]}) |' for c in rows)+'\n'
(P/'claim_table.md').write_text(table,encoding='utf-8');(R/'claim_table.md').write_text(table,encoding='utf-8')
dump(R/'ledger_frozen_before_manuscript.json',dict(claims=len(rows),inherited_claims=508,ledger_sha256=sha(R/'claims.json'),retrospective_not_predictive=True))
(P/'manuscript.md').write_text(manuscript(rows),encoding='utf-8')
(P/'readiness.md').write_text('Internal, unsubmitted and unpublished. Independent arithmetic/document audit pending. Human authorship/responsibility, novelty, source redistribution rights, external replication and peer review unresolved. No language, cipher family, key, sounds or meanings established. Old editions and failures preserved.\n',encoding='utf-8')
(P/'audit_status.md').write_text('Pending independent exact claim and document audit. [Ledger](claim_table.md).\n',encoding='utf-8')
figdir=P/'figures';figdir.mkdir();bykey={c.get('key'):c for c in rows if 'key' in c}
data=[dict(key=k,claim_id=bykey[k]['id'],value=bykey[k]['value'],source=bykey[k]['source'],path=bykey[k]['path'],source_sha256=bykey[k]['source_sha256']) for k in reg['figure_claim_keys']]
dump(figdir/'native_fixed_contrasts_data.json',dict(values=data,x_axis=reg['figure_axis'],source='E346 sealed aggregates, no new statistics',no_confidence_intervals=True,positive_gain='lower predictive loss for LOCAL',not_decipherment=True))
plt.rcParams.update({'font.size':10,'axes.titlesize':12,'axes.labelsize':10,'svg.hashsalt':'E356_v06_fixed'})
fig,axes=plt.subplots(2,2,figsize=(11.5,7.8),sharex=True,sharey=True)
fitters=('HEURISTIC','STANDALONE_MAP','MIXTURE_MAP');labels=('Heuristic','Standalone MAP','Mixture MAP')
for row,(view,wlabel) in enumerate((('ZL_strict-v1','ZL witness'),('IT_strict-v1','IT witness'))):
    for col,(weighting,weightlabel) in enumerate((('POOLED','Token weighting'),('EQUAL_GROUP','Equal physical-group weighting'))):
        ax=axes[row,col];ax.axvline(0,color='#555555',linewidth=1);ax.grid(axis='x',color='#e0e0e0',linewidth=.7);ax.set_axisbelow(True)
        for target,offset,color,marker in (('ENDING',-.12,'#8b4a9b','o'),('POOL',.12,'#2474a6','s')):
            values=[bykey[f'E346_{view}_{f}_{weighting}_{target}']['value'] for f in fitters];ys=[i+offset for i in range(3)]
            ax.scatter(values,ys,color=color,marker=marker,s=52,label=f'Over {target}',zorder=3)
            for v,y in zip(values,ys):ax.annotate(f'{v:+.3f}',(v,y),xytext=(0,-14 if target=='ENDING' else 8),textcoords='offset points',ha='center',color=color,fontsize=9)
        ax.set_title(wlabel+' — '+weightlabel);ax.set_xlim(*reg['figure_axis']);ax.set_xticks([-.3,-.2,-.1,0,.05]);ax.set_yticks(range(3),labels);ax.set_ylim(2.55,-.55)
        if row==1:ax.set_xlabel('Gain in bits per original word (positive favors LOCAL)')
fig.suptitle('Fixed native contrast: all fitters remain worse than the ending model',fontsize=15,y=.98)
handles,leglabels=axes[0,0].get_legend_handles_labels();fig.legend(handles,leglabels,loc='lower center',bbox_to_anchor=(.5,.045),ncol=2,frameon=False)
fig.text(.5,.016,'Reused TRAIN groups; correlated witnesses; no confidence intervals or translation claims',ha='center',fontsize=10,color='#555555')
fig.tight_layout(rect=[0,.095,1,.94]);fig.savefig(figdir/'native_fixed_contrasts.png',dpi=160,metadata={'Description':'E346 fixed original TRAIN aggregate gains; no new corpus analysis'});fig.savefig(figdir/'native_fixed_contrasts.svg',metadata={'Date':None});plt.close(fig)
report=Path('reports/E356_INTERNAL_METHODS_V06_REPORT.md');assert not report.exists()
report.write_text(f'''# E356: internal methods edition v0.6

Retrospective synthesis of completed audited outcomes, with {len(rows)} exact claim bindings and all508 v0.5 definitions unchanged. Independent audit pending. [Manuscript](../papers/component_cipher_controls/v0.6/manuscript.md); [claim ledger](../papers/component_cipher_controls/v0.6/claim_table.md). Earlier editions, source errors and negative results remain preserved. No new corpus analysis, source download, manuscript image, training run, translation or publication.

The edition replaces the outdated next-native-study paragraph with the completed failed fixed copying contrast. It retains all fitters/witnesses/weightings, proper fitting limits, calendar-format correction failures, physical uncertainty and the explicitly corrected historical reference. The new static figure displays only exact E346 sealed aggregate claims. It is not a new test or an estimate of decipherment progress.

Internal, unsubmitted and unpublished. Human responsibility/authorship, novelty, redistribution rights, external replication and peer review remain unresolved. The paper does not establish a language, cipher family, key, sounds or meanings.

## Plain-language explanation

**Question.** What have the latest studies taught us about getting from patterns to a reliable reading?

**Approach.** Preserve the earlier paper, bind every added outcome to saved evidence and explain unsuccessful predictions and source-quality checks.

**Findings.** Better fitting did not make the manuscript copying predictor win. Labels and handwritten units remain unresolved. A historical alphabet is available, but our comparison reference contained errors and an uncertain ending.

**Limitations.** This is an internal methods record, not a translation or external review. Physical inspections were primed and all native pages remain training development material.

**Next step.** Complete the independent document/figure audit, then continue registered physical and prospective historical reading tests with explicit refusal and reliable references.
''',encoding='utf-8')
seconds=time.perf_counter()-start;assert seconds<=reg['build_seconds_cap']
dump(R/'summary.json',dict(status='draft_complete',claims=len(rows),inherited_claims=508,new_claims=len(rows)-508,figure_values=len(data),seconds=seconds,no_new_corpus_analysis=True,retrospective_editorial=True))
print(dict(status='drafted',claims=len(rows),figure_values=len(data),seconds=seconds))
