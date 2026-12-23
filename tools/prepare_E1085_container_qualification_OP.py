from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
p=R/'tools/E1085_worker.py';t=p.read_text();needle="if fault=='disagreement'and common is not None:"
insert="""if fault=='valid_count_disagreement'and common is not None:
 private=__import__('copy').deepcopy(private);extra=__import__('copy').deepcopy(private['pages'][-1]);extra['physical_PDF_page']=common['page_count']+1;private['pages'].append(extra);common=dict(common,page_count=common['page_count']+1)
"""
assert needle in t;t=t.replace(needle,insert+needle);p.write_text(t,encoding='utf8',newline='\n')
for p in(R/'tools').glob('*E1085*.py'):ast.parse(p.read_text())
print('E1085 owned valid-count versus private-inventory fault controls prepared; zero source resolution or GET.')
