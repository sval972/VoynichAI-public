from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
receipts=[]
for action in ['run','verify']:
    old=Path('tools')/(action+'_E599_training_words.py');new=Path('tools')/(action+'_E630_training_extension.py');assert not new.exists();text=old.read_text(encoding='utf8');text=text.replace('E599','E630')
    if action=='run':
        text+='''\nold=load('results/E609/v1/selection.json');new=load(out/'selection.json');assert new['selected_words'][:12]==old['selected_words'] and len(new['selected_words'])==36
for field in ['ranking','selection_ledger','membership','cohort_loci']:assert new[field]==old[field]
dump(out/'extension_identity.json',dict(old_prefix=old['selected_words'],new24=new['selected_words'][12:],total_ranked_types=36,total_with_original_six=42,ranking_unchanged=True,already_exposed_TRAIN_not_holdout=True))
'''
    else:
        needle='assert position==len(actual)==2*len(selected)';assert needle in text;prefix='''old=load('results/E609/v1/selection.json');new=load(out/'selection.json');assert selected[:12]==old['selected_words'] and len(selected)==36
for field in ['ranking','selection_ledger','membership','cohort_loci']:assert new[field]==old[field]
oldroutes=load('results/E609/v1/source_option_routes.json');assert [row for row in actual if row['word'] in old['selected_words']]==oldroutes
''';text=text.replace(needle,prefix+needle)
    new.write_text(text,encoding='utf8');receipts.append(dict(source=old.as_posix(),source_sha256=sha(old),derived=new.as_posix(),derived_sha256=sha(new),edits='Literal E599 to E630 rename; added exact E609 twelve-type prefix/ranking/route preservation assertions'))
p=Path('data/metadata/E630_source_derivation.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),receipts=receipts,original_scripts_unchanged=True))
