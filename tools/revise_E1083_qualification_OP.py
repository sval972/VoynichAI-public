from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def create(p,t):
    with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(t)
p=R/'tools/E1083_assessment.py';old=p.read_text();assert 'andu.hostname'in old;create('tools/E1083_assessment_failed_syntax_v1.py.txt',old);p.write_text(old.replace('andu.hostname','and u.hostname'),encoding='utf8',newline='\n')
p=R/'tools/E1083_lifecycle.py';old=p.read_text();create('tools/E1083_lifecycle_prequalification_v1.py',old);p.write_text(old.replace('OP_E1083_qualification_v1','OP_E1083_qualification_v2'),encoding='utf8',newline='\n')
t=(R/'tools/qualify_E1083.py').read_text().replace("root=io.BASE+'/qualification/v1'","root=io.BASE+'/qualification/v2'")
needle="paths=[p.relative_to(R).as_posix()"
extra="""for good in ['https://blissymbolics.org/fundamental-rules.pdf','https://www.blissymbolics.org/files/Fundamental_Rules.pdf']:
 v=dict(positive,selected_URL=good);assert assess(v,anchor+' '+good)['primary']is True;checks+=1
for bad in ['https://sub.blissymbolics.org/rules.pdf','https://www.blissymbolics.org/rules.pdf?download=1','https://www.blissymbolics.org/rules.pdf#p1','https://www.blissymbolics.org.evil.invalid/rules.pdf']:
 v=dict(positive,selected_URL=bad)
 try:assess(v,anchor+' '+bad);accepted=True
 except Exception:accepted=False
 assert not accepted;checks+=1
"""
assert needle in t;t=t.replace(needle,extra+needle);create('tools/qualify_E1083_v2.py',t)
for p in(R/'tools').glob('*E1083*.py'):ast.parse(p.read_text())
create('experiments/E1083_OWNED_SYNTAX_CORRECTION.md','''# E1083 — Owned host-predicate syntax correction before source

The first owned qualification ran its encoding/process fixtures then stopped
importing the new assessment: a generated exact-host predicate omitted the space
between Python and and u.hostname. No query/source stage occurred. Preserve the
original builder, qualification, failed guard and original assessment bytes as
E1083_assessment_failed_syntax_v1.py.txt. Correct only the token boundary, with
the same registered exact two allowed hosts. Fresh v2 has a separate fixture
namespace, explicit literal PDF positives and subdomain/query/fragment/lookalike
host negatives. All current Python syntax is checked before this new run.
The lifecycle requires v2 terminal guard0. No scientific rule or source changes.
''')
print('E1083 owned syntax defect preserved/corrected; fresh v2 qualifiers ready before sole query.')
