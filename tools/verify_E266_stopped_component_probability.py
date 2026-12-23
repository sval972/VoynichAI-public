"""Literal original-kernel recursion; no production forward DP in the evidence oracle."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict,Counter
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz,prior_checks
from tools.E266_control_spec import PROFILES,BOOK,KEYS,RHOS,OBSERVATIONS,DUP_ROWS,DUP_BOOK,encode
from src.statistics.stopped_component_probability import StoppedComponentProbability as Model


def literal(rows,book,key,rho,observed):
    """Enumerate source EOS and terminal fallback separately, then collapse arity."""
    labels=dict(zip('ab',key)); theta=1-rho; complete=defaultdict(F)
    def descend(i,ctx,text,path,mass):
        if not mass:return
        if i==len(observed):complete[(text,path)]+=mass*rows[ctx]['$']
        for a in 'ab':
            pa=rows[ctx][a]
            words=book[labels[a]]
            for index,w in enumerate(words):
                if not observed.startswith(w,i):continue
                j=i+len(w);np=path+((a,index,w),);nt=text+a
                descend(j,a,nt,np,mass*pa*rho/len(words))
                if j==len(observed):complete[(nt,np)]+=mass*pa*theta*rows[a]['$']/len(words)
            for b in 'ab':
                words=book[labels[a]+labels[b]]
                for index,w in enumerate(words):
                    if observed.startswith(w,i):descend(i+len(w),b,text+a+b,path+((a+b,index,w),),mass*pa*theta*rows[a][b]/len(words))
    descend(0,'^','',(),F(1))
    complete={k:p for k,p in complete.items() if p}
    z=sum(complete.values(),F()); length=defaultdict(F); texts=defaultdict(F)
    for (text,path),p in complete.items():length[len(text)]+=p;texts[text]+=p
    best=min(complete,key=lambda k:(-complete[k],k)) if complete else None
    textmode=min(texts,key=lambda t:(-texts[t],t)) if texts else None
    return dict(evidence=z,positive_labelled_paths=len(complete),length_mass=dict(sorted(length.items())),length_posterior={l:p/z for l,p in sorted(length.items())} if z else {},viterbi_mass=complete[best] if best else F(),viterbi_text=best[0] if best else None,viterbi_path=best[1] if best else None),dict(texts),textmode


def independent_frontier(rows,rho,steps):
    active={'^':F(1)}; stopped=F();records=[];theta=1-rho
    for step in range(1,steps+1):
        nxt=defaultdict(F)
        for ctx,mass in active.items():
            stopped+=mass*rows[ctx]['$']
            for a in 'ab':
                pa=rows[ctx][a]
                nxt[a]+=mass*pa*rho
                stopped+=mass*pa*theta*rows[a]['$']
                for b in 'ab':nxt[b]+=mass*pa*theta*rows[a][b]
        active=nxt; survival=sum(active.values(),F()); assert stopped+survival==1
        records.append(dict(step=step,stopped=stopped,surviving=survival,combined=stopped+survival))
    return records


if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E266/v1');reg=load('data/metadata/E266_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_stopped_component_probability'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 31 tests' in q.stderr,(q.stdout,q.stderr)
    stored=readgz(o/'cases.jsonl.gz'); expected=[];diags=[];text_checks=paths=disagreements=0;lookup={}
    for rho in RHOS:
        for x in OBSERVATIONS:
            for label,rows in PROFILES.items():
                for key in KEYS:
                    result,texts,textmode=literal(rows,BOOK,key,rho,x)
                    row=dict(profile=label,key=key,rho=rho,observed=x,analysis=result);expected.append(encode(row));lookup[(rho,x,label,key)]=result
                    m=Model(rows,BOOK,rho,key)
                    for t,p in texts.items():assert m.joint_text_probability(x,t)==p;text_checks+=1
                    assert sum(texts.values(),F())==result['evidence']; assert all(len(t)<=2*len(x) for t in texts)
                    disagree=textmode!=result['viterbi_text'];disagreements+=disagree;paths+=result['positive_labelled_paths']
                    diags.append(encode(dict(profile=label,key=key,rho=rho,observed=x,text_mass=texts,whole_text_mode=textmode,labelled_path_mode=result['viterbi_text'],path_string_mode_disagreement=disagree)))
            dump(o/'audit_progress.json',dict(cases=len(expected),fixed_text_checks=text_checks,seconds=time.perf_counter()-begin))
            if time.perf_counter()-begin>600:savegz(o/'incomplete_independent_cases.jsonl.gz',expected);dump(o/'independent_incomplete.json',dict(gates_not_scored=True));sys.exit(2)
    assert expected==stored and len(expected)==558
    queries=[]
    for rho in RHOS:
        for x in OBSERVATIONS:
            total=sum((lookup[(rho,x,label,key)]['evidence'] for label in PROFILES for key in KEYS),F())
            entries=[dict(label=label,key=key,analysis=lookup[(rho,x,label,key)],posterior=lookup[(rho,x,label,key)]['evidence']/total) for label in PROFILES for key in KEYS]
            queries.append(encode(dict(observed=x,rho=rho,posterior=dict(marginal_evidence=total/6,entries=entries,supported=True))))
            assert sum(lookup[(rho,x,'A',key)]['evidence'] for key in KEYS)==sum(lookup[(rho,x,'RENAMED_A',key)]['evidence'] for key in KEYS)
    assert queries==readgz(o/'posterior_queries.jsonl.gz') and len(queries)==93
    kernel=load(o/'kernel_rows.json');assert len(kernel)==54
    for r in kernel:
        rho=F(*r['rho']);rows=PROFILES[r['profile']];ctx=r['context'];key=tuple(r['key']);labels=dict(zip('ab',key));entries=[['',None,'',None,rows[ctx]['$']]]
        for a in 'ab':
            words=BOOK[labels[a]]
            for i,w in enumerate(words):
                entries.extend([[w,a,a,i,rows[ctx][a]*rho/len(words)],[w,None,a,i,rows[ctx][a]*(1-rho)*rows[a]['$']/len(words)]])
            for b in 'ab':
                words=BOOK[labels[a]+labels[b]]
                for i,w in enumerate(words):entries.append([w,b,a+b,i,rows[ctx][a]*(1-rho)*rows[a][b]/len(words)])
        assert encode(entries)==r['kernel'] and sum(e[-1] for e in entries)==1 and r['mass']==[1,1]
    front=load(o/'frontier_mass.json');assert len(front)==18
    for r in front:assert encode(independent_frontier(PROFILES[r['profile']],F(*r['rho']),6))==r['rows']
    dup,texts,mode=literal(DUP_ROWS,DUP_BOOK,('a','b'),F(1),'xx')
    assert encode(dict(analysis=dup,text_masses={t:texts[t] for t in ('a','b')}))==load(o/'duplicate_diagnostic.json')
    assert dup['evidence']==F(4,25) and dup['positive_labelled_paths']==3 and dup['viterbi_text']=='b' and mode=='a' and texts['a']/dup['evidence']==F(5,8)
    savegz(o/'independent_text_diagnostics.jsonl.gz',diags)
    prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=31,known_model_key_rho_cases=558,unknown_model_key_queries=93,original_kernel_rows=54,stopped_surviving_frontiers=108,exact_positive_labelled_paths=paths,fixed_complete_text_mass_checks=text_checks,path_string_mode_disagreements=disagreements,all_evidence_paths_lengths_viterbi_text_masses_posteriors_exact=True,renamed_evidence_equal=True,duplicate_mode_disagreement=True,no_true_length_input_or_native_exposure=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
