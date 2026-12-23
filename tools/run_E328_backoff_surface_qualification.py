from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E328_control_spec import ALPHABET,ALPHA,STRENGTH,ROLES,TOY,MAPPINGS
from src.statistics.backoff_canonical_surface_probability import BackoffCanonicalSurfaceModel as Model
from src.statistics.canonical_surface_probability import CanonicalSurfaceModel,transform
from tools.E282_process_memory import memory
T=time.perf_counter();reg=load('data/metadata/E328_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E328/v1');assert not R.exists();R.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E328_backoff_canonical_surface');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==16
dump(R/'fixtures.json',dict(tests=16,failures=0,errors=0,pass_=True));totals=dict(complete_words=0,surviving_prefixes=0,conditional_contexts=0,variants=0);finite=[]
for name,mapping in MAPPINGS.items():
    m=Model(name,ALPHABET,ALPHA,STRENGTH).fit(TOY);old=CanonicalSurfaceModel(name).fit(TOY);assert m.mapping==mapping
    snapshot=dict(name=name,raw_alphabet=ALPHABET,canonical_alphabet=m.alphabet,options=m.options,total_training_characters=m.total_training_characters,alpha=ALPHA,strength=STRENGTH,stop_lower_bound=m.stop_probability_lower_bound(),counts2=[dict(role=r,context=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(m.counts.items())],counts1=[dict(role=r,previous=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(m.first_counts.items())],counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(m.unigram_counts.items())],channel=[dict(role=r,piece=p,position=z,next=c,uncompressed=v.get(False,0),compressed=v.get(True,0)) for (r,p,z,c),v in sorted(m.channel.items())],pooled_channel=[dict(piece=p,uncompressed=v.get(False,0),compressed=v.get(True,0)) for p,v in sorted(m.pooled.items())])
    dump(R/f'{name}_model.json',encode(snapshot));context_rows=[];contexts=['^^']+['^'+c for c in m.alphabet]+[''.join(c) for c in product(m.alphabet,repeat=2)]
    for role in ROLES:
        for ctx in contexts:
            row=tuple(m.next_probability(role,ctx,c) for c in m.options);assert sum(row,F())==1 and row[-1]>=m.stop_probability_lower_bound();context_rows.append(dict(role=role,context=ctx,probabilities=row));totals['conditional_contexts']+=1
    savegz(R/f'{name}_contexts.jsonl.gz',encode(context_rows));words=[];prefixes=[]
    for role in ROLES:
        mass=F();survival=F()
        for n in range(4):
            for chars in product(m.alphabet,repeat=n):
                y=''.join(chars);canonical=m.canonical_probability(y,role);variants=[];vv=m.surface_variants(y,role);assert sum(p for _,p in vv)==1 and len({x for x,p in vv})==len(vv)
                for x,p in vv:
                    assert transform(x,m.mapping)[0]==y and m.surface_probability(x,role)==old.surface_probability(x,role)==(y,p)
                    joint=m.probability(x,role);assert joint==canonical*p;variants.append(dict(surface=x,channel_probability=p,total_probability=joint,E263_channel_probability=p));totals['variants']+=1
                words.append(dict(role=role,canonical=y,canonical_probability=canonical,variants=variants));mass+=canonical;totals['complete_words']+=1
        for chars in product(m.alphabet,repeat=4):
            y=''.join(chars);p=m.prefix_probability(y,role);survival+=p;prefixes.append(dict(role=role,prefix=y,probability=p));totals['surviving_prefixes']+=1
        assert mass+survival==1;finite.append(dict(name=name,role=role,complete_mass_through3=mass,surviving_prefix_mass_at4=survival,total=mass+survival))
    savegz(R/f'{name}_words.jsonl.gz',encode(words));savegz(R/f'{name}_prefixes.jsonl.gz',encode(prefixes));dump(R/'progress.json',dict(models_complete=list(MAPPINGS).index(name)+1,**totals,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert (totals['complete_words'],totals['surviving_prefixes'],totals['conditional_contexts'])==(1198,4640,254)
savegz(R/'finite_mass_checks.jsonl.gz',encode(finite));elapsed=time.perf_counter()-T;mem=memory();pred=dict(all1198_complete_4640_prefixes_counts_exact=True,all254_rows_10_mass_identities_channel_preimages_16_fixtures_valid=True,old_E263_channel_and_inputs_preserved=True,operational_300seconds_peak512MiB=elapsed<=300 and mem['peak_working_set_bytes']<512*2**20)
dump(R/'summary.json',dict(predictions=pred,joint_qualification_pass=all(pred.values()),**totals,finite_mass_identities=10,scientific_fixtures=16,seconds=elapsed,memory=mem,registration_sha256=sha('data/metadata/E328_preregistration.json'),no_native_scoring=True));print(dict(status='complete',**totals))
