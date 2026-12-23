from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/annotate_E718_caption_relations_v2.py');text=old.read_text(encoding='utf8')
a=text.index('    found=[]');b=text.index('    objects.append',a)
text=text[:a]+'''    found=[]
    phrases=list(re.finditer(r'labelled(?: with Latin)? (.*?)(?:,? (?:is|are|appears|depicts)\\b)',span))
    for name in names:
        candidates=[]
        for phrase in phrases:
            for m in re.finditer(re.escape(name),phrase[1]):candidates.append((phrase,m))
        assert len(candidates)==1,(fig,panel,name)
        phrase,m=candidates[0];offset=p['start']+phrase.start(1)+m.start()
        found.append(dict(verbatim=name,start=offset,end=offset+len(name)))
'''+text[b:]
text=text.replace("tools/annotate_E718_caption_relations_v2.py'","tools/annotate_E718_caption_relations_v3.py'")
dest=Path('tools/annotate_E718_caption_relations_v3.py');assert not dest.exists();dest.write_text(text,encoding='utf8')
dump(Path('logs/E718_annotation_v2_failure.json'),dict(kind='Literal-token context assertion before output',original_code_sha256=sha(old),reason='Citrus occurs both as quoted label and in author taxon Citrus medica within a panel; unqualified substring lookup is ambiguous.',annotation_outputs_written=False,repair='v3 binds literal strings only inside explicit labelled phrases; author taxa remain separate. No selected object/name was changed.'))
