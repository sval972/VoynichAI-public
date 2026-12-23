"""Extract only the declared complete normal-production block; discard all weights."""
import json
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.E1494 import base

def extract(text):
    lines={int(m[1]):m[2] for m in re.finditer(r'^L(\d+): ?(.*)$',text,re.M)}
    assert all(i in lines for i in range(22,238))
    assert lines[22].strip()=='NormalWord:' and lines[234].strip()=='CH:'
    grammar={};spans={};name=None
    for i in range(22,238):
        line=lines[i].strip()
        header=re.fullmatch(r'([A-Z][A-Za-z0-9]*):',line)
        if header:
            name=header[1];assert name not in grammar
            grammar[name]=[];spans[name]=[i]
        elif re.match(r'^\d+\s',line):
            match=re.fullmatch(r'\d+\s+[0-9.]+\s+[0-9.]+\s+(\S+)',line)
            assert match and name is not None
            rhs=match[1];parts=rhs.split('.') if rhs!='.' else []
            assert all(re.fullmatch('[a-z]+|[A-Z][A-Za-z0-9]*',p) for p in parts)
            grammar[name].append(parts);spans[name].append(i)
    assert grammar and all(grammar.values()) and not {'Word','AbnormalWord','GroveWord'}&grammar.keys()
    seen=set();active=set();order=[]
    def visit(nt):
        assert nt in grammar and nt not in active
        if nt in seen:return
        active.add(nt)
        for rhs in grammar[nt]:
            for item in rhs:
                if item[0].isupper():visit(item)
        active.remove(nt);seen.add(nt);order.append(nt)
    visit('NormalWord');assert seen==set(grammar)
    limits={};ways={}
    for nt in order:
        lengths=[(sum(limits[p][0] if p[0].isupper() else len(p) for p in rhs),
                  sum(limits[p][1] if p[0].isupper() else len(p) for p in rhs)) for rhs in grammar[nt]]
        limits[nt]=[min(x[0] for x in lengths),max(x[1] for x in lengths)]
        ways[nt]=sum(__import__('math').prod(ways[p] if p[0].isupper() else 1 for p in rhs) for rhs in grammar[nt])
    return dict(root='NormalWord',rules=grammar,source_line_spans=spans,topological_order=order,
        length_bounds=limits,derivation_counts=ways,source_frequency_columns_used=False,
        lexical_exception_rules_used=False,interpretation='Conditional structural normal-word acceptor; retain all displayed alternatives regardless of source frequencies; eventual word law excludes epsilon explicitly')

def qualify():
    def fixture():
        lines={i:'' for i in range(22,238)}
        lines.update({22:'NormalWord:',23:'0 0.00000 0.00000 CH',234:'CH:',235:'19 1.00000 1.00000 a'})
        return '\n'.join(f'L{i}: {s}' for i,s in lines.items())
    text=fixture();g=extract(text)
    assert g['rules']=={'NormalWord':[['CH']],'CH':[['a']]} and g['length_bounds']['NormalWord']==[1,1]
    assert extract(text.replace('19 1.00000 1.00000','900 0.12345 0.54321'))['rules']==g['rules']
    for bad in (text.replace('L100:','M100:'),text.replace(' CH\n',' Missing\n'),text.replace(' a\n',' NormalWord\n'),
                text.replace(' a\n',' a..b\n'),text.replace('L25: ','L25: CH: ')):
        try:extract(bad)
        except AssertionError:pass
        else:raise AssertionError('Malformed/missing/cyclic production accepted')
    return dict(zero_frequency_retained=True,numeric_fields_not_used=True,source_span_required=True,
                missing_nonterminal_refused=True,cycle_refused=True,malformed_rhs_refused=True,duplicate_header_refused=True)

if __name__=='__main__':
    p='literature/raw/E1494/managed_tool_return_1.json';r=base.load(p)
    text='\n'.join(c['text'] for c in r['content'] if c['type']=='text')
    assert len(text.split())<6000
    result=extract(text);base.write('results/E1494/normal_structure.json',result)
    base.write('results/E1494/assessment_and_closure.json',dict(outcome='READY_CONDITIONAL_NORMAL_STRUCTURE',
        original_entity_present=False,managed_witness_path=p,managed_witness_sha256=base.sha(p),
        managed_return_words=len(text.split()),operative_source_lines=[22,237],whole_document_complete=False,
        normal_structure_complete=True,nonterminals=len(result['rules']),productions=sum(map(len,result['rules'].values())),
        normal_length_bounds=result['length_bounds']['NormalWord'],normal_derivation_count=result['derivation_counts']['NormalWord'],
        epsilon_possible=result['length_bounds']['NormalWord'][0]==0,root_and_dependencies_complete=True,
        caveat='Rendered witness only, author externally manuscript-fitted; not originalHTML or exact source probability reconstruction',
        quarantine='All AbnormalWord descendants/examples and all pooled numeric weights; no native features/fitting from them',
        budgets_remaining=dict(original_GET=0,managed_opens=0),unused_managed_continuations_retired=1,
        protected_or_local_manuscript_access=0,next='Compile a deterministic finite acceptor, compute exact base-law mass and compare a TRAIN-fitted escape mixture with the productive baseline under separate registration'))
    print({k:base.load('results/E1494/assessment_and_closure.json')[k] for k in ('outcome','nonterminals','productions','normal_length_bounds','normal_derivation_count')})
