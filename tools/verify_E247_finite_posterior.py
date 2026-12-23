from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from itertools import product
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks,readgz
from tools.run_E211_context_graph import serialize
O=Path('results/E247/v1');reg=load('data/metadata/E247_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_finite_cipher_posterior'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 26 tests' in q.stderr,(q.stdout,q.stderr)
names=('A','RENAMED_A','UNIFORM');alph='ab';codes={'a':{'0':F(1,2),'1':F(1,4),'00':F(1,4)},'b':{'0':F(1,2),'11':F(1,2)},'aa':{'00':F(1,2),'01':F(1,2)},'ab':{'0':F(1,4),'10':F(3,4)},'ba':{'1':F(1,3),'01':F(2,3)},'bb':{'11':F(1,2),'00':F(1,2)}}
mods={n:dict(start={'a':F(2,3) if n=='A' else F(1,3) if n=='RENAMED_A' else F(1,2),'b':F(1,3) if n=='A' else F(2,3) if n=='RENAMED_A' else F(1,2)},transition={a:{b:F(1,2) if n=='UNIFORM' else F(3,4) if a==b else F(1,4) for b in alph} for a in alph}) for n in names}
expected_contract=dict(models=mods,codes=codes,unary_probability=F(17,36),source_priors={m:F(1,4) for m in (*names,'BACKGROUND')},key_prior=[F(1,2),F(1,2)],lengths=[1,2,3,4],rates=['0','0.03','1'],cipher_alphabet='01',plain_alphabet='ab',background_character_lengths='uniform1..2L',background_characters_and_spaces='independentunbiased',refuse_threshold=F(3,4),family_support_background_threshold=F(1,4))
assert load('data/metadata/E247_model_contract_v1.json')==serialize(expected_contract)

def independent_generation(model,L,key,r):
    out={}
    def extend(remaining,h,text,obs,p):
        if not remaining:
            row=out.setdefault(obs,{});mass,best,bc,count=row.get(text,(F(0),F(0),0,0));row[text]=(mass+p,max(best,p),1 if p>best else bc+1 if p==best else bc,count+1);return
        for width in range(1,min(remaining,2)+1):
            component=F(1) if remaining==1 else F(17,36) if width==1 else F(19,36)
            for chars in product(alph,repeat=width):
                basis=''.join(chars);plain=''.join(alph[key[alph.index(c)]] for c in basis);cp=component;prev=h
                for c in plain:cp*=model['start'][c] if prev is None else model['transition'][prev][c];prev=c
                for glyph,cw in codes[basis].items():
                    if not obs:extend(remaining-width,prev,text+plain,(glyph,),p*cp*cw)
                    else:
                        if r<1:extend(remaining-width,prev,text+plain,obs+(glyph,),p*cp*cw*(1-r))
                        if r>0:extend(remaining-width,prev,text+plain,obs[:-1]+(obs[-1]+glyph,),p*cp*cw*r)
    extend(L,None,'',(),F(1));return out

def domain(L):
    for n in range(1,2*L+1):
        for b in range(1<<n):
            text=format(b,f'0{n}b')
            for cut in range(1<<(n-1)):
                positions=[0]+[j+1 for j in range(n-1) if (cut>>j)&1]+[n]
                yield tuple(text[a:z] for a,z in zip(positions,positions[1:]))

def independently_condition(d,obs,L):
    E={};joint=defaultdict(F);pathmax=F(0);paths=set();keyp={};locals=[]
    for m in names:
        masses=[]
        for ki in (0,1):
            t=d[m][ki].get(obs,{})
            z=sum((v[0] for v in t.values()),F(0));masses.append(z)
            if t:
                pb=max(v[1] for v in t.values());pm=max(v[0] for v in t.values());bp=sorted(s for s,v in t.items() if v[1]==pb);bs=sorted(s for s,v in t.items() if v[0]==pm)
                locals.append(dict(model=m,key_index=ki,likelihood=z,best_path_weight=pb,best_path_plaintexts=bp,largest_plaintext_mass=pm,mode_plaintexts=bs,path_and_string_modes_disjoint=set(bp).isdisjoint(bs)))
            for s,v in t.items():
                joint[s]+=v[0]/8
                if v[1]/8>pathmax:pathmax=v[1]/8;paths={s}
                elif v[1]/8==pathmax:paths.add(s)
        E[m]=(masses[0]+masses[1])/2;keyp[m]=[x/(masses[0]+masses[1]) for x in masses] if masses[0]+masses[1] else None
    n=sum(len(t) for t in obs);E['BACKGROUND']=F(1,L*2**(2*n));total=sum(E.values(),F(0))/4;post={m:E[m]/(4*total) for m in E};jf=sum(joint.values(),F(0));pp={s:joint[s]/jf for s in sorted(joint)} if jf else None
    bs=sorted(s for s in joint if joint[s]==max(joint.values()));decision='REFUSE' if 4*post['BACKGROUND']>=3 else 'FAMILY_SUPPORT' if 4*post['BACKGROUND']<=1 else 'AMBIGUOUS'
    assert sum(post.values(),F(0))==1 and E['A']==E['RENAMED_A'] and post['A']==post['RENAMED_A']
    for kp in keyp.values():assert kp is None or sum(kp,F(0))==1
    if pp:
        assert sum(pp.values(),F(0))==1 and len(bs)>=2
        for t,p in pp.items():assert pp[t.translate(str.maketrans('ab','ba'))]==p
    return dict(tokens=list(obs),evidence=E,marginal_probability=total,model_posterior=post,key_posterior_given_model=keyp,plaintext_posterior_given_family=pp,most_probable_plaintexts=bs,unique_plaintext_mode=len(bs)==1,best_hidden_path_plaintexts=sorted(paths),path_and_string_modes_disjoint=bool(jf) and set(bs).isdisjoint(paths),known_model_key_decisions=locals,decision=decision,family_posterior=1-post['BACKGROUND'],probability_scope='fully normalized finite toy with declared length, models, keys and background; no native or semantic probability')

normalization=[];counts=paths=case_index=0;case_metrics=[];witnesses=[]
for L in range(1,5):
    for rate in ('0','0.03','1'):
        d={m:[independent_generation(mods[m],L,k,F(rate)) for k in ((0,1),(1,0))] for m in names};saved=readgz(O/'latent'/f'{case_index:02d}.jsonl.gz');assert len(saved)==6
        for j,m in enumerate(names):
            for ki in (0,1):
                vals=d[m][ki];mass=sum((v[0] for row in vals.values() for v in row.values()),F(0));pc=sum(v[3] for row in vals.values() for v in row.values());assert mass==1;paths+=pc
                normalization.append(dict(case_index=case_index,model=m,key_index=ki,total_mass=serialize(mass),positive_hidden_paths=pc,observations=len(vals)))
                assert saved[j*2+ki]==dict(model=m,key_index=ki,observations=[dict(tokens=list(o),plaintext_rows=serialize(row)) for o,row in sorted(vals.items())])
        files=sorted((O/'units').glob(f'{case_index:02d}_*.jsonl.gz'));iterator=(r for f in files for r in readgz(f));weighted={m:{a:F(0) for a in ('REFUSE','FAMILY_SUPPORT','AMBIGUOUS')} for m in (*names,'BACKGROUND','PRIOR_MIXTURE')};path_string_disjoint=local_disjoint=family_supported=positive_family=0;case_rows=0
        for ri,obs in enumerate(domain(L)):
            expected=independently_condition(d,obs,L);row=next(iterator);expected.update(case_index=case_index,length=L,rate=rate,row_index=ri);assert row==serialize(expected),(case_index,ri)
            for m in (*names,'BACKGROUND'):weighted[m][expected['decision']]+=expected['evidence'][m]
            weighted['PRIOR_MIXTURE'][expected['decision']]+=expected['marginal_probability'];path_string_disjoint+=expected['path_and_string_modes_disjoint'];local_disjoint+=sum(z['path_and_string_modes_disjoint'] for z in expected['known_model_key_decisions']);family_supported+=expected['decision']=='FAMILY_SUPPORT';positive_family+=expected['plaintext_posterior_given_family'] is not None;counts+=1;case_rows+=1
            if L==1 and obs==('1',):
                a=sum(v[0] for v in d['A'][0][obs].values());b=sum(v[0] for v in d['RENAMED_A'][0][obs].values());assert (a,b,expected['evidence']['A'],expected['evidence']['RENAMED_A'])==(F(1,6),F(1,12),F(1,8),F(1,8));witnesses.append(dict(case_index=case_index,anchor=True,known_key_A=serialize(a),known_key_renamed=serialize(b)))
            if L==1 and obs==('0',):assert expected['model_posterior']['BACKGROUND']==F(1,7) and expected['decision']=='FAMILY_SUPPORT' and expected['evidence']['BACKGROUND']==F(1,4);witnesses.append(dict(case_index=case_index,false_support=True,background_probability=[1,4],posterior_background=[1,7]))
        assert next(iterator,None) is None and case_rows=={1:10,2:170,3:2730,4:43690}[L]
        for row in weighted.values():assert sum(row.values(),F(0))==1
        case_metrics.append(dict(case_index=case_index,length=L,rate=rate,observation_packets=case_rows,positive_family_packets=positive_family,family_support_packets=family_supported,conditional_decision_probabilities=serialize(weighted),background_false_family_support=serialize(weighted['BACKGROUND']['FAMILY_SUPPORT']),family_false_refusal={m:serialize(weighted[m]['REFUSE']) for m in names},joint_path_string_disjoint_packets=path_string_disjoint,known_model_key_path_string_disjoint_records=local_disjoint))
        dump(O/'audit_progress.json',dict(cases=case_index+1,independent_posterior_rows=counts,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True);case_index+=1
        if time.perf_counter()-begin>600:dump(O/'audit_incomplete.json',dict(cases=case_index,rows=counts,gates_not_scored=True));sys.exit(2)
assert counts==139800 and case_index==12 and len(normalization)==72 and len(witnesses)==6 and normalization==load(O/'normalization.json');assert paths==load(O/'execution.json')['positive_hidden_paths'];prior=prior_checks()
gates=dict(all72_family_generations_normalized=True,all12_background_distributions_normalized=True,all139800_posteriors_exact_and_normalized=True,label_renamed_models_indistinguishable_for_every_packet=True,all_positive_family_plaintext_modes_tied_under_label_flip=True,known_key_anchor_witness_exact=True,positive_background_false_support_witness_exact=True,all_threshold_tie_and_error_accounting_exact=True)
dump(O/'case_metrics.json',case_metrics);dump(O/'witnesses.json',witnesses);dump(O/'summary.json',dict(gates=gates,joint_probability_control_gate=all(gates.values()),cases=12,family_key_generations=72,posterior_rows=counts,positive_hidden_paths=paths,joint_path_string_disjoint_packets=sum(r['joint_path_string_disjoint_packets'] for r in case_metrics),known_model_key_path_string_disjoint_records=sum(r['known_model_key_path_string_disjoint_records'] for r in case_metrics),no_unique_joint_plaintext_mode=True,no_source_or_native=True,no_historical_refusal_threshold=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=26,independent_component_first_generations=72,independent_posterior_rows=counts,positive_hidden_paths=paths,all_saved_latent_numeric_tie_path_records_exact=True,all_probability_metrics_gates_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
