"""Literal rows/equations/counts/refutations; no filter/compiler/search import."""
from pathlib import Path
import sys,time,collections,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read,certificate
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.finite_support_refutation_verifier import verify_refutation
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','input_freeze','input_audit_freeze','control_output_freeze']:verify_bindings(load('data/metadata/E650_'+n+'.json')['bindings'])
check_guard('E650_WORD_INFORMATION_CONTROLS');base=Path('results/E650/v1');out=base/'CONTROLS';s=load(out/'summary.json');assert s['halt'] is None
truth={x['case_id']:x for x in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};arms={x['case_id']:{a['arm_id']:a for a in x['arms']} for x in read(base/'INPUT/arms_without_answers.jsonl.gz')};paths={Path(p).stem.split('.')[0]:p for p in load(base/'INPUT/summary.json')['case_paths']};start=time.monotonic();current=None;c=None;answers={};counts={};rawcounts={};proofs=0
for path in s['query_paths']:
    d,=read(path);cid=d['case_id'];aid=d['arm_id'];qid=cid+'_'+aid;assert qid not in answers and d['no_teacher_key_lengths_or_raw_choice']
    if current!=cid:c,=read(paths[cid]);current=cid
    spec=c['spec'];t=truth[cid];a=arms[cid][aid];assert d['anchors']==a['anchors'];hints=dict(a['anchors']);indices=[];groups=[]
    for gi,table in enumerate(c['tables']):
        wanted=[i for i,row in enumerate(table['rows']) if gi not in hints or any(wi==hints[gi] for ri,wi in row['supports'])];indices.append(wanted);groups.append([table['rows'][i]['bindings'] for i in wanted])
    assert list(map(len,groups))==d['retained_row_counts'];r=d['result'];status=r['status'];rawcounts.setdefault(aid,collections.Counter())[status]+=1
    answer=dict(case_id=cid,arm_id=aid,status=status,view=t['view'],style=t['style'],k=t['k'],teacher_equations_reproduced=None,observed_teacher_units=None,anchor_raw_options=None,refutation_verification=None,solver_seconds=r['seconds'],nodes=r['nodes'],states=r['states'])
    if status=='POSSIBLE':
        w=r['witness'];key=dict(w['bindings']);cert=certificate(key,spec);assert len(key)==len(w['bindings']) and cert['full_completion_count']==w['full_completion_count'] and cert['unassigned_units']==w['unassigned_units'] and len(w['chosen_input_row_indices'])==42
        anchor_raws=[]
        for gi,i in enumerate(w['chosen_input_row_indices']):
            assert type(i) is int and 0<=i<len(groups[gi]);row=c['tables'][gi]['rows'][indices[gi][i]];rk=dict(row['bindings']);assert all(key.get(u)==v for u,v in rk.items())
            supports=[(ri,wi) for ri,wi in row['supports'] if gi not in hints or wi==hints[gi]];assert supports
            for ri,wi in supports:
                word=spec['plaintext_words'][wi];assert set(word)==set(rk) and ''.join(rk[u] for u in word)==spec['observed_option_groups'][gi][ri]
            if gi in hints:
                raw=''.join(key[u] for u in spec['plaintext_words'][hints[gi]]);assert raw in spec['observed_option_groups'][gi]
                anchor_raws.append(dict(group=gi,word_index=hints[gi],matches_true_raw=raw==t['true_raws'][gi],support_raw_indices=sorted({ri for ri,wi in supports})))
        full=dict(key);free=[atom for atom in spec['atom_alphabet'] if atom not in set(full.values())];unused=[u for u in spec['unit_inventory'] if u not in full];assert len(free)>=len(unused);full.update(zip(unused,free));assert certificate(full,spec)['full_completion_count']==1
        for gi,wi in hints.items():assert ''.join(full[u] for u in spec['plaintext_words'][wi]) in spec['observed_option_groups'][gi]
        teacher=dict(t['actual_key']);observed={u for word in t['intended_words'] for u in word};equal=sum(key.get(u)==teacher[u] for u in observed);unbound=sum(u not in key for u in observed)
        agree=[all(u in key for u in word) and ''.join(key[u] for u in word)==raw for word,raw in zip(t['intended_words'],t['true_raws'])]
        answer.update(teacher_equations_reproduced=sum(agree),observed_teacher_units=dict(equal=equal,different=len(observed)-equal-unbound,unbound=unbound,total=len(observed)),anchor_raw_options=anchor_raws)
    elif status=='IMPOSSIBLE':
        assert aid=='A4';v=verify_refutation(spec['unit_inventory'],spec['atom_alphabet'],groups,r['refutation'],max_codeword_length=spec['max_codeword_length'],max_seconds=30);answer['refutation_verification']=v
        if v['status']=='INVALID':raise ValueError('Invalid wrong-anchor refutation')
        if v['status']=='VERIFIED':proofs+=1
        else:answer['status']='UNKNOWN_UNVERIFIED_NEGATIVE'
    else:assert status=='UNKNOWN_CENSORED' and r['stop_reason']
    counts.setdefault(aid,collections.Counter())[answer['status']]+=1;answers[qid]=answer;assert time.monotonic()-start<1200
assert len(answers)==s['processed'] and {a:dict(v) for a,v in rawcounts.items()}==s['counts']
joint=[cid for cid in truth if cid+'_A0' in answers and cid+'_A3' in answers];bp=sum(answers[c+'_A0']['status']=='POSSIBLE' for c in joint);ap=sum(answers[c+'_A3']['status']=='POSSIBLE' for c in joint);complete=len(joint)==32
dump(out/'audited_answers.json',answers);dump(out/'independent_control_audit.json',dict(status='pass_literal_word_anchor_equations_and_proofs',all_complete=True,queries=len(answers),planned=s['planned'],counts=counts,verified_negative_proofs=proofs,joint_A0_A3_cases=len(joint),baseline_positives=bp,four_identity_positives=ap,prediction_P2=('PASS' if ap>bp else 'FAIL') if complete else ('PARTIAL_PASS' if ap>bp else 'PARTIAL_FAIL'),full_joint_coverage=complete,first_witness_only=True,no_native_search_authorized=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',queries=len(answers),counts=counts))
