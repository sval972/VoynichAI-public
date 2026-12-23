from pathlib import Path
import sys,time,platform,os,shutil
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E384_manuscript_v07_prose import manuscript
reg=load('data/metadata/E384_preregistration.json');verify_bindings(reg['bindings']);assert platform.python_version()==reg['python'];start=time.perf_counter()
R=Path('results/E384/v1');P=Path('papers/component_cipher_controls/v0.7');assert not R.exists() and not P.exists();R.mkdir(parents=True);P.mkdir(parents=True)
rows=[]
for spec in reg['claims']:
    obj=load(spec['source'])
    def at(path):
        z=obj
        for p in path:z=z[p]
        return z
    value=at(spec['path']);op=spec['operation']
    if op=='length':value=len(value)
    elif op=='count_true':value=sum(r[spec['field']] is True for r in value)
    elif op=='sum_true':value=sum(value.values())
    elif op=='sum_paths':value=sum(at(p) for p in spec['paths'])
    elif op=='difference_paths':value=at(spec['paths'][0])-at(spec['paths'][1])
    else:assert op=='value'
    assert value==spec['expected'] and type(value)==type(spec['expected']),spec['id']
    rows.append(dict(**spec,value=value,source_sha256=sha(spec['source'])))
dump(R/'claims.json',rows);dump(R/'ledger_frozen_before_manuscript.json',dict(claims=len(rows),inherited_claims=746,sha256=sha(R/'claims.json'),retrospective_known_outcomes=True))
table='| ID | Exact value | Claim and scope | Sealed input |\n|---|---|---|---|\n'+'\n'.join('| '+c['id']+' | '+str(c['value'])+' | '+c['description']+' | ['+c['source']+'](../../../'+c['source']+') |' for c in rows)+'\n'
(P/'claim_table.md').write_text(table,encoding='utf8');(R/'claim_table.md').write_text(table,encoding='utf8')
(P/'manuscript.md').write_text(manuscript(rows),encoding='utf8')
(P/'readiness.md').write_text('Internal, unsubmitted and unpublished. Independent document/figure audit pending. No language/key/sounds/meanings established. Human authorship/responsibility, novelty, source redistribution, external replication and peer review unresolved. Historical original test-version gap remains.\n',encoding='utf8')
(P/'audit_status.md').write_text('Pending independent claim, inherited-definition, display/link and figure audit.\n',encoding='utf8')
figdir=P/'figures';figdir.mkdir();copies=[]
for old in sorted(Path('papers/component_cipher_controls/v0.6/figures').glob('*')):
    if old.is_file():
        out=figdir/old.name;shutil.copyfile(old,out);assert sha(old)==sha(out);copies.append(dict(source=old.as_posix(),copy=out.as_posix(),sha256=sha(out)))
dump(R/'inherited_figure_copy_receipts.json',copies)
by={c.get('key'):c for c in rows if c.get('key')};views=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];data=[]
for view in views:
    record=dict(view=view,values={})
    for kind,field in [('positive','cases'),('positive','complete_unique_true'),('positive','complete_ambiguous'),('omission','cases'),('omission','complete_no_match'),('omission','complete_unique_wrong'),('omission','complete_ambiguous')]:
        key='E377_'+view+'_'+kind+'_'+field;c=by[key];record['values'][kind+'_'+field]=dict(claim_id=c['id'],key=key,value=c['value'],source=c['source'],path=c['path'],source_sha256=c['source_sha256'])
    data.append(record)
dump(figdir/'known_lexical_controls_data.json',dict(rows=data,positive_denominator_per_view=32,omission_denominator_per_view=192,constructed_shared_character_sets=True,no_native_rate_or_language_ranking=True,no_confidence_intervals=True))
def values(field):return [d['values'][field]['value'] for d in data]
plt.rcParams.update({'font.size':10,'svg.hashsalt':'E384_v07_fixed'})
fig,axes=plt.subplots(1,3,figsize=(13.2,6));x=list(range(4));labels=['Arabic\nview','English\nview','Hebrew\nview','Latin\nview'];green='#287e80';gold='#d6a347';gray='#a8b2bd';red='#ba4759'
u=values('positive_complete_unique_true');a=values('positive_complete_ambiguous')
axes[0].bar(x,u,color=green,label='Unique true');axes[0].bar(x,a,bottom=u,color=gold,label='Ambiguous')
for i,(z,w) in enumerate(zip(u,a)):axes[0].text(i,33,str(z)+' + '+str(w),ha='center',fontsize=10)
axes[0].set_ylim(0,36);axes[0].set_title('Positive sets: true key retained');axes[0].set_ylabel('Sets (32 per vocabulary)');axes[0].legend(loc='lower center',fontsize=9)
n=values('omission_complete_no_match');axes[1].bar(x,n,color=gray)
for i,z in enumerate(n):axes[1].text(i,z+3,str(z),ha='center')
axes[1].set_ylim(0,210);axes[1].set_title('Omissions: complete no-match');axes[1].set_ylabel('Runs (192 per vocabulary)')
w=values('omission_complete_unique_wrong');amb=values('omission_complete_ambiguous')
axes[2].bar([i-.18 for i in x],w,width=.34,color=red,label='Unique wrong');axes[2].bar([i+.18 for i in x],amb,width=.34,color=gold,label='Ambiguous')
for i,(z,t) in enumerate(zip(w,amb)):
    axes[2].text(i-.18,z+.12,str(z),ha='center');axes[2].text(i+.18,t+.12,str(t),ha='center')
axes[2].set_ylim(0,4.2);axes[2].set_yticks(range(5));axes[2].set_title('Omissions: surviving wrong fits');axes[2].set_ylabel('Runs (same 192 per vocabulary)');axes[2].legend(loc='upper right',fontsize=9)
for ax in axes:ax.set_xticks(x,labels);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
fig.suptitle('A unique dictionary fit can be wrong when the real word is missing',fontsize=15)
fig.text(.5,.035,'Deliberately shared-character controls; overlapping omission runs are not independent errors or native language scores.',ha='center',fontsize=10)
fig.tight_layout(rect=[0,.075,1,.925]);fig.savefig(figdir/'known_lexical_controls.png',dpi=150);fig.savefig(figdir/'known_lexical_controls.svg',metadata={'Date':None});plt.close(fig)
report=Path('reports/E384_INTERNAL_METHODS_V07_REPORT.md');assert not report.exists()
report.write_text(f'''# E384 — Internal methods edition v0.7
Retrospective synthesis with {len(rows)} exact claim bindings, including all746inherited v0.6definitions unchanged. [Manuscript](../papers/component_cipher_controls/v0.7/manuscript.md); [claim ledger](../papers/component_cipher_controls/v0.7/claim_table.md). Old editions/negative results/source uncertainties preserved. Independent document/figure audit pending; internal, unsubmitted and unpublished.

The edition connects physical computation failures, missing-vocabulary false uniqueness and the failed fixed native lexical family. It includes the E355original fixture-version gap and E383fresh defined-scope archive integrity check. No new corpus analysis, source image view, download, training, translation, publication or contact.

## Plain-language explanation

**Question.** What did this research round teach us about recognizing a reliable reading?

**Approach.** We bound every added claim to saved results, retained failed tests, and illustrated known dictionary controls using their original case counts.

**Findings.** A unique dictionary fit can be wrong. Our fixed simple substitution test fails on six selected manuscript spellings. Image methods can lose sign fragments, and available reference scans may omit needed lettering.

**Limitations.** This is an internal methods paper, not a decipherment or external review. Limited dictionaries and uncertain physical units prevent language conclusions; the historical test-version gap remains explicit.

**Next step.** Finish the independent document audit, then register a reader that preserves faint/detached material and qualifies on known sources before native use.
''',encoding='utf8')
assert time.perf_counter()-start<reg['build_seconds_cap'] and sum(p.stat().st_size for p in P.rglob('*') if p.is_file())<reg['artifact_cap_bytes']
dump(R/'summary.json',dict(status='draft_complete',claims=len(rows),inherited_claims=746,new_claims=len(rows)-746,figure_values=28,inherited_figures=len(copies),no_new_corpus_analysis=True,seconds=time.perf_counter()-start))
print(load(R/'summary.json'))
