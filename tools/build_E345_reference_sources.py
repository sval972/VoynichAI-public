"""Preserve reference lineage while extending independently checked alphabets.

This only writes new source files; it performs no mathematics or corpus access.
"""
from pathlib import Path
root=Path.cwd()
out=root/'tools/E345_general_decimal_reference.py'
assert not out.exists()
source=(root/'tools/E343_decimal_MAP_reference.py').read_text(encoding='utf-8')
start=source.index('def d(');end=source.index('def background(')
body=source[start:end].replace("counts={r:{k:D(0) for k in labels} for r,labels in LABELS.items()}","counts={r:{k:D(0) for k in values} for r,values in rows.items()}")
assert 'LABELS' not in body
out.write_text('"""General-alphabet 80-digit linear forward/backward reference.\n\nDerived transparently from the independently qualified E343 reference; shares\nthe same mathematical equations, but imports no production model. Alphabet\ncounts follow supplied rows instead of the original binary LABELS constant.\n"""\nfrom decimal import Decimal as D\nfrom fractions import Fraction as F\n'+body,encoding='utf-8')
out=root/'tools/E345_general_path_enumeration.py';assert not out.exists()
source=(root/'tools/E342_enumeration_reference.py').read_text(encoding='utf-8');start=source.index('def enumerate_posterior');end=source.index('def bg(')
body=source[start:end].replace('for r,labels in LABELS.items()','for r,labels in rows.items()')
assert 'LABELS' not in body
out.write_text('"""General-alphabet exact recursive path oracle; E342 lineage.\n\nNo production imports, no pooled/natural inputs; STOP may ignore input tail.\n"""\nfrom fractions import Fraction as F\nfrom collections import Counter\n'+body,encoding='utf-8')
print('Two new generic references written; no outcomes computed')
