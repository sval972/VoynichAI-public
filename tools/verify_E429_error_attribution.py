from pathlib import Path
import sys,itertools,gzip,json,unicodedata,time
from fractions import Fraction
from collections import Counter,defaultdict
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E429_independent_graph import exhaustive,independent_graph
start=time.monotonic();p=load('data/metadata/E429_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E429/v1')
def inspect(z,a,b,expected):
    cost,total,edge=expected;assert z['reference']==a and z['predicted']==b and z['edit_distance']==cost and z['optimal_alignment_paths']==total;actual={};ops=defaultdict(Fraction)
    for e in z['events']:
        i,j,x,y,op=e['from_reference'],e['from_predicted'],e['to_reference'],e['to_predicted'],e['operation'];key=i,j,x,y,op;assert key not in actual;actual[key]=e['path_numerator'];assert e['path_denominator']==total
        ri=i if x>i else None;pi=j if y>j else None;assert e['reference_index']==ri and e['predicted_index']==pi and e['reference_label']==(a[ri] if ri is not None else None) and e['predicted_label']==(b[pi] if pi is not None else None);ops[op]+=Fraction(e['path_numerator'],total)
    assert actual==dict(edge)
    for op in ('match','substitute','delete','insert'):assert z['operation_expectations'][op]==rat(ops[op])
def rat(x):x=Fraction(x);return dict(numerator=x.numerator,denominator=x.denominator)
seq=[list(x) for n in range(4) for x in itertools.product((97,98),repeat=n)];grid=load(o/'qualification_grid.json');assert len(grid)==225;paths=0
for z,(a,b) in zip(grid,itertools.product(seq,repeat=2)):
    cost,total,edge,n=exhaustive(a,b);paths+=n;inspect(z,a,b,(cost,total,edge));assert independent_graph(a,b)==(cost,total,edge)
assert paths==6185
if '--qualification-only' in sys.argv:
    assert not (o/'qualification_validation.json').exists();dump(o/'qualification_validation.json',dict(status='pass',qualified_pairs=225,complete_small_paths=paths,verifier_sha256=sha(__file__),endpoint_values_not_accessed=True));print('Qualification audit passed');raise SystemExit(0)
frozen=load('data/metadata/E429_completed_producer_binding_v1.json');verify_bindings(frozen['bindings']);assert load(o/'qualification_validation.json')['verifier_sha256']==sha(__file__);assert not (o/'independent_audit.json').exists()
records=[json.loads(x) for x in gzip.decompress((o/'attributions.jsonl.gz').read_bytes()).decode('utf8').splitlines()];cases=load('results/E428/v1/case_manifest.json');raw=load('results/E402/v1/training_records.json');assert len(records)==len(cases)==96
counts=Counter();ops=defaultdict(Fraction);support=Counter();mass=defaultdict(Fraction);pairs=defaultdict(Fraction);timing=defaultdict(list);edges=0
for z,c in zip(records,cases):
    assert time.monotonic()-start<p['maximum_seconds'];r=raw[c['position']];g=c['kind'];a=r['target_codepoints'] if g=='source' else [];b=list(map(ord,c['prediction']));assert z['position']==c['position'] and z['row_index']==c['row_index']==r['row_index'] and z['id']==c['id'] and z['kind']==g and z['role']==c['role'];status=c['target_timing']['literal']['status'] if g=='source' else None;assert z['timing_status']==status
    cost,total,edge=independent_graph(a,b);inspect(z['attribution'],a,b,(cost,total,edge));assert cost==c['primary']['raw_errors'];edges+=len(edge);counts[g,'lines']+=1;counts[g,'reference_codepoints']+=len(a);counts[g,'predicted_codepoints']+=len(b);counts[g,'edit_errors']+=cost;counts[g,'ambiguous_alignments']+=total>1
    if g=='source':timing[status].append((r['row_index'],len(a),cost))
    for cp in a:support[g,'reference',cp]+=1
    for cp in b:support[g,'predicted',cp]+=1
    for (i,j,x,y,op),n in edge.items():
        w=Fraction(n,total);ops[g,op]+=w
        if x>i:mass[g,a[i],'substitute_out' if op=='substitute' else op]+=w
        if y>j and op in ('substitute','insert'):mass[g,b[j],'substitute_in' if op=='substitute' else op]+=w
        if op=='substitute':pairs[g,a[i],b[j]]+=w
def cls(cp):
    char=chr(cp);cat=unicodedata.category(char)
    if cat[0]=='M':return 'mark'
    if char.isspace():return 'whitespace'
    return {'P':'punctuation','L':'letter','N':'number'}.get(cat[0],'other')
groups={};cp_rows=[];cat_rows=[]
for g in sorted(set(c['kind'] for c in cases)):
    groups[g]={k:counts[g,k] for k in ['lines','reference_codepoints','predicted_codepoints','edit_errors','ambiguous_alignments']};groups[g]['operation_expectations']={op:rat(ops[g,op]) for op in ['match','substitute','delete','insert']};assert ops[g,'delete']+ops[g,'substitute']+ops[g,'insert']==counts[g,'edit_errors'];assert ops[g,'match']+ops[g,'delete']+ops[g,'substitute']==counts[g,'reference_codepoints'];assert ops[g,'match']+ops[g,'insert']+ops[g,'substitute']==counts[g,'predicted_codepoints']
    cps=sorted({cp for group,side,cp in support if group==g})
    for cp in cps:cp_rows.append(dict(kind=g,codepoint=cp,character=chr(cp),unicode_category=unicodedata.category(chr(cp)),diagnostic_class=cls(cp),reference_support=support[g,'reference',cp],predicted_support=support[g,'predicted',cp],**{op:rat(mass[g,cp,op]) for op in ['match','substitute_out','substitute_in','delete','insert']}))
    for category in ['mark','whitespace','punctuation','letter','number','other']:
        targets=[z for z in cp_rows if z['kind']==g and z['diagnostic_class']==category];rs=sum(z['reference_support'] for z in targets);ps=sum(z['predicted_support'] for z in targets);w={op:sum((mass[g,z['codepoint'],op] for z in targets),Fraction(0)) for op in ['match','substitute_out','substitute_in','delete','insert']};cat_rows.append(dict(kind=g,diagnostic_class=category,reference_support=rs,predicted_support=ps,**{op:rat(v) for op,v in w.items()},reference_error_rate=rat((w['delete']+w['substitute_out'])/rs) if rs else None))
expected=dict(unicode_version=unicodedata.unidata_version,groups=groups,codepoints=cp_rows,categories=cat_rows,substitution_pairs=[dict(kind=g,reference_codepoint=a,predicted_codepoint=b,expected_substitutions=rat(v)) for (g,a,b),v in sorted(pairs.items())],uniform_alignment_means_not_physical_probabilities=True);assert load(o/'error_summary.json')==expected
subsets={};rates={}
for status in ['FEASIBLE','TIMING_INFEASIBLE']:
    rows=timing[status];n=sum(z[1] for z in rows);e=sum(z[2] for z in rows);rates[status]=Fraction(e,n) if n else None;subsets[status]=dict(lines=len(rows),row_indices=[z[0] for z in rows],reference_codepoints=n,errors=e,CER=rat(rates[status]) if n else None)
rates_class={z['diagnostic_class']:(Fraction(z['reference_error_rate']['numerator'],z['reference_error_rate']['denominator']) if z['reference_error_rate'] else None) for z in cat_rows if z['kind']=='source'}
h1=ops['source','delete']>max(ops['source','substitute'],ops['source','insert']);h2=rates_class['mark']>rates_class['letter'] if rates_class['mark'] is not None and rates_class['letter'] is not None else None;h3=rates['TIMING_INFEASIBLE']>=2*rates['FEASIBLE'] if all(v is not None for v in rates.values()) else None
pred={'H1_omissions_dominant':'PASS' if h1 else 'FAIL','H2_marks_higher_reference_error_rate':'NOT_EVALUABLE' if h2 is None else 'PASS' if h2 else 'FAIL','H3_timing_infeasible_twice_CER':'NOT_EVALUABLE' if h3 is None else 'PASS' if h3 else 'FAIL'};assert load(o/'comparisons.json')==dict(timing_subsets=subsets,predictions=pred,exploratory_after_E428_aggregate_metrics=True,all32_primary_retained=True)
verify_bindings(frozen['bindings']);dump(o/'independent_audit.json',dict(status='pass',A1='PASS_LITERAL_IDENTITIES',A2='PASS_INDEPENDENT_GRAPHS_AND_FRACTIONS',qualified_pairs=225,complete_small_paths=paths,endpoint_graphs=96,edge_multiplicities_checked=edges,predictions=pred,source=groups['source'],unicode_version=unicodedata.unidata_version,body_seconds=time.monotonic()-start,no_model_execution_new_corpus_native_or_protected_values=True));print(load(o/'independent_audit.json'))
