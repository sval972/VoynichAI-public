from pathlib import Path
import sys,collections,itertools
sys.path.insert(0,str(Path.cwd()))
from src.corpus.author_line_manifest import compare_exact_ids,VIEWS
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['source_code_freeze','input_freeze']:verify_bindings(load('data/metadata/E677_'+n+'.json')['bindings'])
x=load('results/E677/v1/INPUT/source_inputs.json');comparison=compare_exact_ids(x['old_rows'],x['author_rows']);assert comparison['all_old_rows_retained'] and comparison['all_author_rows_retained'];rows=comparison['records'];splits={name:[r for r in x['author_rows'] if r['author_split_label']==name] for name in ['train','valid','test']};sets={name:{r['id_text'] for r in rs if r['id_valid']} for name,rs in splits.items()};pages={name:sorted({r['page_id'] for r in rs if r['id_valid']},key=int) for name,rs in splits.items()};intersections=[]
for a,b in itertools.combinations(splits,2):intersections.append(dict(a=a,b=b,id_intersection=sorted(sets[a]&sets[b]),page_intersection=sorted(set(pages[a])&set(pages[b]),key=int)))
dup={name:sorted(k for k,n in collections.Counter(r['id_text'] for r in rs if r['id_valid']).items() if n>1) for name,rs in splits.items()}
summary=dict(all_complete=True,old_rows=len(x['old_rows']),author_rows=len(x['author_rows']),union_id_rows=len(rows),invalid_author_rows=len(comparison['invalid_author_rows']),statuses=dict(collections.Counter(r['status'] for r in rows)),view_counts={v:dict(collections.Counter('EXACT' if r['views'][v]['equal'] else 'DIFFERENT' for r in rows if r['status']=='UNIQUE_PAIR')) for v in VIEWS},author_split_duplicate_ids=dup,author_page_id_sets=pages,author_split_intersections=intersections,no_image_truth_or_blind_split_claim=True,no_fuzzy_alignment_or_source_repair=True)
out=Path('results/E677/v1/COMPARISON');out.mkdir(exist_ok=False);savegz(out/'all_id_comparisons.jsonl.gz',rows);dump(out/'invalid_author_rows.json',comparison['invalid_author_rows']);dump(out/'summary.json',summary);print(summary)
