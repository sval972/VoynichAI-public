from pathlib import Path
import sys,itertools,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E474_preregistration.json');f=load('data/metadata/E474_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E474_AFFIX_CAPACITY')
o=Path('results/E474/v1');assert not (o/'independent_affix_audit.json').exists()
rows=load(p['source_ledger']);r=load(o/'complete_affix_search.json')
qualified=[]
for i,v in enumerate(rows):
    good=(v['ZL_readiness']['plain'] and v['IT_readiness']['plain'] and v['ZL_literal']==v['IT_literal'])
    assert good==v['plain_equal']
    if good:qualified.append(v)
assert len(qualified)==99
names=sorted({v['page'] for v in qualified});assert names==r['panel_order']
options=[]
for name in names:
    strings=sorted({v['ZL_literal'] for v in qualified if v['page']==name});choices=[]
    first=strings[0]
    for plen in range(min(map(len,strings))):
        for slen in range(min(map(len,strings))-plen):
            prefix=first[:plen];suffix=first[len(first)-slen:] if slen else ''
            accepted=all(v[:plen]==prefix and (not slen or v[-slen:]==suffix) for v in strings)
            if not accepted:continue
            cores=[]
            for v in strings:
                core=v[plen:len(v)-slen if slen else len(v)]
                assert core and prefix+core+suffix==v;cores.append(core)
            assert len(set(cores))==len(strings)
            choices.append(dict(prefix=prefix,suffix=suffix,prefix_length=plen,
                                suffix_length=slen,cores=sorted(cores)))
    assert choices==r['panel_options'][name];options.append(choices)
total=math.prod(map(len,options));cap=p['independent_maximum_combinations'];count=0;minimum=None
for combination in itertools.islice(itertools.product(*options),cap):
    union=set()
    for choice in combination:union.update(choice['cores'])
    size=len(union);minimum=size if minimum is None else min(minimum,size);count+=1
complete=total<=cap
chosen=[opts[i] for opts,i in zip(options,r['witness_option_indices'])]
witness=set()
for v in chosen:witness.update(v['cores'])
assert len(witness)==r['valid_witness_upper_bound']
lower=max(len({v['ZL_literal'] for v in qualified if v['page']==name}) for name in names)
assert lower==r['unconditional_lower_bound'] and lower<=len(witness)
if complete and not r['search_censored']:assert minimum==r['complete_minimum']
if r['search_censored']:assert r['complete_minimum'] is None
for capacity in [12,13,30,31]:
    expected=('NOT_REFUTED_WITNESS' if len(witness)<=capacity else
              'REFUTED_LOWER_BOUND' if lower>capacity else
              'REFUTED_COMPLETE_SEARCH' if not r['search_censored'] else
              'UNKNOWN_CENSORED')
    assert r['capacity_status'][str(capacity)]==expected
assert 'Ran 9 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_affix_audit.json',dict(status='pass',panels=8,qualified=99,
 total_cartesian_combinations=total,combinations_enumerated=count,
 independent_enumeration_complete=complete,
 independent_minimum=minimum if complete else None,
 optimality_independently_replicated=complete and not r['search_censored'],
 literal_options_and_valid_witness_verified=True,no_calendar_values_assigned=True))
print(load(o/'independent_affix_audit.json'))
