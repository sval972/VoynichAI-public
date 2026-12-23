"""Literal Unicode-codepoint diagnostics; uniform alignments are not posteriors."""
import unicodedata
from collections import Counter,defaultdict
from fractions import Fraction

OPS=('match','substitute','delete','insert')
CLASSES=('mark','whitespace','punctuation','letter','number','other')
def category(cp):
    c=chr(cp);u=unicodedata.category(c)
    return 'mark' if u.startswith('M') else 'whitespace' if c.isspace() else 'punctuation' if u.startswith('P') else 'letter' if u.startswith('L') else 'number' if u.startswith('N') else 'other'
def ratio(v):
    f=Fraction(v);return dict(numerator=f.numerator,denominator=f.denominator)
def value(v):return Fraction(v['numerator'],v['denominator'])
def summarize(records):
    supports=Counter();weights=defaultdict(Fraction);pairs=defaultdict(Fraction);groups={}
    for r in records:
        a=r['attribution'];g=r['kind'];q=groups.setdefault(g,dict(lines=0,reference_codepoints=0,predicted_codepoints=0,edit_errors=0,ambiguous_alignments=0,operation_expectations={k:Fraction(0) for k in OPS}))
        q['lines']+=1;q['reference_codepoints']+=len(a['reference']);q['predicted_codepoints']+=len(a['predicted']);q['edit_errors']+=a['edit_distance'];q['ambiguous_alignments']+=a['optimal_alignment_paths']>1
        for side in ['reference','predicted']:
            for cp in a[side]:supports[g,side,cp]+=1
        for e in a['events']:
            w=Fraction(e['path_numerator'],e['path_denominator']);op=e['operation'];q['operation_expectations'][op]+=w
            ref=e['reference_label'];pred=e['predicted_label']
            if ref is not None:weights[g,ref,'substitute_out' if op=='substitute' else op]+=w
            if pred is not None and op in ('substitute','insert'):weights[g,pred,'substitute_in' if op=='substitute' else op]+=w
            if op=='substitute':pairs[g,ref,pred]+=w
    rows=[];cats=[]
    for g,q in sorted(groups.items()):
        z=q['operation_expectations'];assert z['delete']+z['substitute']+z['insert']==q['edit_errors'];assert z['match']+z['delete']+z['substitute']==q['reference_codepoints'];assert z['match']+z['insert']+z['substitute']==q['predicted_codepoints']
        q['operation_expectations']={k:ratio(v) for k,v in z.items()}
        cps=sorted({cp for group,side,cp in supports if group==g})
        for cp in cps:rows.append(dict(kind=g,codepoint=cp,character=chr(cp),unicode_category=unicodedata.category(chr(cp)),diagnostic_class=category(cp),reference_support=supports[g,'reference',cp],predicted_support=supports[g,'predicted',cp],**{op:ratio(weights[g,cp,op]) for op in ['match','substitute_out','substitute_in','delete','insert']}))
        for cat in CLASSES:
            selected=[cp for cp in cps if category(cp)==cat];support=sum(supports[g,'reference',cp] for cp in selected);w={op:sum((weights[g,cp,op] for cp in selected),Fraction(0)) for op in ['match','substitute_out','substitute_in','delete','insert']};error=w['delete']+w['substitute_out']
            cats.append(dict(kind=g,diagnostic_class=cat,reference_support=support,predicted_support=sum(supports[g,'predicted',cp] for cp in selected),**{op:ratio(v) for op,v in w.items()},reference_error_rate=ratio(error/support) if support else None))
    return dict(unicode_version=unicodedata.unidata_version,groups=groups,codepoints=rows,categories=cats,substitution_pairs=[dict(kind=g,reference_codepoint=a,predicted_codepoint=b,expected_substitutions=ratio(v)) for (g,a,b),v in sorted(pairs.items())],uniform_alignment_means_not_physical_probabilities=True)
def comparisons(records,summary):
    source=[r for r in records if r['kind']=='source'];subsets={}
    for status in ['FEASIBLE','TIMING_INFEASIBLE']:
        rows=[r for r in source if r['timing_status']==status];n=sum(len(r['attribution']['reference']) for r in rows);e=sum(r['attribution']['edit_distance'] for r in rows);subsets[status]=dict(lines=len(rows),row_indices=[r['row_index'] for r in rows],reference_codepoints=n,errors=e,CER=ratio(Fraction(e,n)) if n else None)
    cats={z['diagnostic_class']:z for z in summary['categories'] if z['kind']=='source'};ops={k:value(v) for k,v in summary['groups']['source']['operation_expectations'].items()}
    h1=ops['delete']>max(ops['substitute'],ops['insert']);h2=value(cats['mark']['reference_error_rate'])>value(cats['letter']['reference_error_rate']) if cats['mark']['reference_error_rate'] and cats['letter']['reference_error_rate'] else None
    h3=value(subsets['TIMING_INFEASIBLE']['CER'])>=2*value(subsets['FEASIBLE']['CER']) if subsets['TIMING_INFEASIBLE']['CER'] and subsets['FEASIBLE']['CER'] else None
    return dict(timing_subsets=subsets,predictions={'H1_omissions_dominant':'PASS' if h1 else 'FAIL','H2_marks_higher_reference_error_rate':'NOT_EVALUABLE' if h2 is None else 'PASS' if h2 else 'FAIL','H3_timing_infeasible_twice_CER':'NOT_EVALUABLE' if h3 is None else 'PASS' if h3 else 'FAIL'},exploratory_after_E428_aggregate_metrics=True,all32_primary_retained=True)
