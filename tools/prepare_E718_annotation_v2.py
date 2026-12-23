from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/annotate_E718_caption_relations.py');text=old.read_text(encoding='utf8')
start=text.index('lines={};last=-1');end=text.index('# Fix all full-caption',start)
text=text[:start]+'''lines={};last=-1
markers=list(re.finditer(r'(?<!\\w)L(\\d+): ',text))
for i,m in enumerate(markers):
    n=int(m[1])
    if n<last:break
    end=markers[i+1].start() if i+1<len(markers) else len(text)
    content=text[m.end():end].rstrip()
    assert n not in lines;lines[n]=dict(start=m.end(),end=m.end()+len(content),text=content);last=n
assert set(lines)==set(range(436))
'''+text[end:]
text=text.replace("tools/annotate_E718_caption_relations.py'","tools/annotate_E718_caption_relations_v2.py'")
dest=Path('tools/annotate_E718_caption_relations_v2.py');assert not dest.exists();dest.write_text(text,encoding='utf8')
dump(Path('logs/E718_annotation_v1_failure.json'),dict(kind='Source-format assumption failure before annotation output',original_code_sha256=sha(old),physical_line_markers=358,declared_source_lines=436,reason='Managed source combines some L-number markers on one physical line; source-number markers are not physical newlines.',annotation_outputs_written=False,repair='v2 parses source-number markers and retains exact codepoint offsets; no scientific annotation selection or rule changed.'))
