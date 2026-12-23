"""Independent source-table lookup/lexer and declarative generator audit.

No producer parser, lexer or generator imports. Not original Rust execution.
"""
from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys,json,re,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','code_v2_freeze','output_v2_freeze','audit_code_freeze']:
    verify_bindings(load('data/metadata/E730_'+n+'.json')['bindings'])
commit='8da2f90bee3ce1c07505fa432fc3729e3f7e02ea';root=Path('literature/raw/E729')/commit/'vidyut-lipi/src/autogen_schemes.rs'
text=root.read_text(encoding='utf8');lines=text.splitlines();constants={}
for i,s in enumerate(lines,1):
    if s.startswith('const '):
        left,right=s.split(' = ',1);key=left.split()[1].rstrip(':');constants[key]=dict(value=json.loads(right[:-1]),line=i)
tables={}
for name in ('IAST','SLP1'):
    start=next(i for i,s in enumerate(lines) if s.startswith('pub const '+name+':'))
    end=next(i for i in range(start+1,len(lines)) if lines[i]=='];');rr=[]
    for i in range(start+1,end):
        if not lines[i].strip():continue
        m=re.fullmatch(r'\s*\((.*?), (".*")\),\s*',lines[i]);assert m,lines[i]
        key=m[1] if not m[1].startswith('"') else None
        rr.append(dict(key=key,canonical=constants[key]['value'] if key else json.loads(m[1]),literal=json.loads(m[2]),line=i+1,table=name))
    tables[name]=rr
assert load('results/E730/v2/parsed_tables.json')==dict(constants=constants,tables=tables)
core='A AA I II U UU R RR L LL EE AI OO AU KA KHA GA GHA NGA CA CHA JA JHA NYA TTA TTHA DDA DDHA NNA TA THA DA DHA NA PA PHA BA BHA MA YA RA LA VA SHA SSA SA HA LLA ANUSVARA VISARGA'.split();markers=['CANDRABINDU','AVAGRAHA'];selected=set(core+markers)
mapping={};alias_rows=[];excluded=[];slp={}
for r in tables['SLP1']:
    if r['key'] in selected:slp.setdefault(r['key'],[]).append(r)
    else:excluded.append(dict(**r,reason='OUTSIDE_EXPLICIT_SOUND_OR_MARKER_KEYS'))
for r in tables['IAST']:
    if r['key'] not in selected:excluded.append(dict(**r,reason='OUTSIDE_EXPLICIT_SOUND_OR_MARKER_KEYS'));continue
    values={q['literal'] for q in slp[r['key']]};assert len(values)==1
    out=next(iter(values));assert len(out)==1 and out.isascii()
    rec=dict(**r,slp1=out,kind='SOUND' if r['key'] in core else 'MARKER',SLP1_source_rows=slp[r['key']]);alias_rows.append(rec)
    mapping.setdefault(r['literal'],[]).append(rec)
assert all(len({r['slp1'] for r in rr})==1 for rr in mapping.values())
ledger=load('results/E730/v2/mapping_ledger.json');assert ledger['sound_keys']==core and ledger['marker_keys']==markers and ledger['aliases']==alias_rows and ledger['excluded']==excluded
assert ledger['table_sha256']==hashlib.sha256(root.read_bytes()).hexdigest()

def lex(word):
    # Longest width first over direct dictionary lookup, independent of producer token sorting.
    pos=0;tokens=[];units=[]
    while pos<len(word):
        found=None
        for width in range(len(word)-pos,0,-1):
            candidate=word[pos:pos+width]
            if candidate in mapping:found=candidate;break
        if found is None:return dict(status='NOT_CONVERTIBLE',original=word,units=None,unknown_offset=pos,tokens=tokens,normalization='NONE')
        rr=mapping[found];out=rr[0]['slp1'];tokens.append(dict(start=pos,end=pos+len(found),literal=found,slp1=out,source_rows=[r['line'] for r in rr],kinds=sorted({r['kind'] for r in rr})))
        units.append(out);pos+=len(found)
    return dict(status='EXACT_LITERAL_CONVERSION',original=word,units=units,unknown_offset=None,tokens=tokens,normalization='NONE')

aliases=sorted(mapping);queries=readgz('results/E730/v2/conversion_grid.jsonl.gz')
expected_order=[('SINGLE_ALIAS',[a]) for a in aliases]
for a,b in product(aliases,repeat=2):expected_order.extend([('SEPARATE_COMPONENT_PAIR',[a,b]),('WHOLE_CONCATENATED_PAIR',[a+b])])
assert [(r['kind'],r['input']) for r in queries]==expected_order
for r in queries:
    if r['kind']!='SEPARATE_COMPONENT_PAIR':answer=lex(r['input'][0])
    else:
        parts=[lex(s) for s in r['input']];good=all(p['units'] is not None for p in parts)
        answer=dict(status='EXACT_LITERAL_CONVERSION' if good else 'NOT_CONVERTIBLE',parts=parts,units=sum((p['units'] for p in parts),[]) if good else None,component_unit_lengths=[len(p['units']) if p['units'] is not None else None for p in parts],component_boundaries_preserved=True)
    assert answer==r['answer'],(r['kind'],r['input'])
for s in ['a\u0304','A','a🙂','a i','ṁ']:assert lex(s)['units'] is None
assert lex('oṃ')['units']==['o','M'] and lex('ai')['units']==['E'] and lex('kh')['units']==['K']

source=(Path('literature/raw/E728')/commit/'vidyut-sandhi/src/generator.rs').read_text(encoding='utf8');sourcelines=source.splitlines();digest=hashlib.sha256(source.encode('utf8')).hexdigest()
# Independent declarative emission domain in source call/loop order.
vowels=re.search(r'const AC: &str = "([^"]+)";',source)[1];consonants=re.search(r'const HAL: &str = "([^"]+)";',source)[1]
voiced='aAiIuUfFxXeEoOgGNjJYqQRdDnbBmyrlvh';nasal=set('NYRnm')
long=dict(zip('aAiIuUfFxXeEoO','AAIIUUFFXXeEoO'));semi=dict(zip('iIuUfFxX','yyvvrrll'))
def khar(v,s):return v+next((out for domain,out in [('cC','S'),('wW','z'),('tT','s')] if s in domain),'H')
expected=[]
def add(fn,f,s,w,b):expected.append((fn,f,s,w,b))
for f,s in product('aA',vowels):add('a_sandhi',f,s,next(o for group,o in [('aA','A'),('iI','e'),('uU','o'),('fF','ar'),('xX','al'),('eE','E'),('oO','O')] if s in group),'VOWEL_MATCH')
for f,s in product('iIuUfF',vowels):
    same=f.lower()==s.lower();add('ik_sandhi',f,s,long[s] if same else semi[f]+' '+s,'SAVARNA' if same else 'YAN')
for f in 'eEO':
    for s in vowels:
        if f=='e':w="e '" if s=='a' else 'a '+s;b='E_A' if s=='a' else 'E_OTHER'
        elif f=='E':w='A '+s;b='AI'
        else:w='Av '+s;b='AU'
        add('ec_sandhi',f,s,w,b)
for f in 'aiufx':add('ac_sandhi',f,'C',f+' cC','BEFORE_C')
for fn,f in [('as_sandhi','as'),('aas_sandhi','As')]:
    for s in vowels+consonants:
        if s in vowels:
            if f=='as':w="o '" if s=='a' else 'a '+s;b='VOWEL_A' if s=='a' else 'VOWEL_OTHER'
            else:w='A '+s;b='VOWEL'
        else:
            w=(('o' if f=='as' else 'A') if s in voiced else khar(f[0],s))+' '+s;b='VOICED' if s in voiced else 'KHAR'
        add(fn,f,s,w,b)
for f in [v+c for v in 'aAiIuUfFeEoO' for c in 'rs' if v+c not in ('as','As')]:
    for s in vowels+consonants:
        if s in vowels:w=f[0]+'r '+s;b='VOWEL'
        elif s not in voiced:w=khar(f[0],s)+' '+s;b='KHAR'
        else:w=(long[f[0]] if s=='r' else f[0]+'r')+' '+s;b='VOICED_R' if s=='r' else 'VOICED_OTHER'
        add('other_s_sandhi',f,s,w,b)
add('visarga_sandhi','s','','H','EMPTY_RIGHT')
for s in vowels:add('t_sandhi','t',s,'d '+s,'VOWEL')
for s,w,b in [('S','c C','SPECIAL_S'),('h','d D','SPECIAL_H')]+[(s,'n '+s,'NASAL') for s in 'NYRnm']:add('t_sandhi','t',s,w,b)
for s in 'gGcCjJwWqQdDbByrlv':add('t_sandhi','t',s,next((o for group,o in [('cC','c'),('jJ','j'),('wW','w'),('qQ','q'),('l','l')] if s in group),'d')+' '+s,'CONSONANT_MATCH')
for f,s in product(['an','in'],vowels):add('n_sandhi',f,s,f[0]+'nn '+s,'SHORT_VOWEL_N')
for s in consonants:
    w=next((o for group,o in [('jJS','Y'),('qQ','R'),('l','~l'),('cC','MS'),('wW','Mz'),('tT','Ms')] if s in group),None)
    if w is not None:add('n_sandhi','n',s,w+' '+s,'CONSONANT_MATCH')
for s,w,b in [('l','Ml l','NONNASAL_ENCODING_FALLBACK'),('S','c C','SPECIAL_S'),('h','d D','SPECIAL_H')]+[(s,'n '+s,'NASAL') for s in 'NYRnm']:add('n_sandhi','n',s,w,b)
for s in consonants:add('m_sandhi','m',s,'M '+s,'CONSONANT')
for f in 'kwp':
    for s in [c for c in consonants if c in voiced]:
        w=('NRm'['kwp'.index(f)] if s in nasal else 'gqb'['kwp'.index(f)])+' '+('GQB'['kwp'.index(f)] if s=='h' else s)
        add('other_cons_sandhi',f,s,w,'NASAL' if s in nasal else 'H' if s=='h' else 'OTHER_VOICED')
rows=readgz('results/E730/v2/generated_rules.jsonl.gz');assert len(rows)==len(expected)
for i,(r,e) in enumerate(zip(rows,expected)):
    fn,f,s,w,b=e;start=next(j+1 for j,line in enumerate(sourcelines) if line.startswith('fn '+fn+'('));end=next(j+1 for j in range(start,len(sourcelines)) if sourcelines[j]=='}')
    assert r==dict(id=f'V{i+1:06d}',ordinal=i,function=fn,source_lines=[start,end],branch=b,first=f,second=s,result_literal=w,result_ascii_spaceless=w.replace(' ',''),spacing_policy='LITERAL_PLUS_SEPARATE_ASCII_U0020_REMOVAL',source_commit=commit,source_sha256=digest),(i,e,r)
summary=load('results/E730/v2/summary.json');assert summary['conversion_queries']==len(queries) and summary['generated_rows']==len(rows) and summary['literal_aliases']==len(aliases)
assert load('results/E730/v2/scientific_tests.json')['all_complete']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,conversion_queries=len(queries),literal_aliases=len(aliases),generator_rows=len(rows),all_triples_order_traces_and_space_variants_checked=True,original_failed_fixture_retained=True,producer_components_imported=False,original_Rust_executed=False,corpus_queries=0,limits='Independent source-derived formulas and static anchors, same agent review; not original-runtime parity, full splitter behavior or linguistic validation.')
p=Path('results/E730/v2/independent_audit.json');assert not p.exists();dump(p,out);print(out)
