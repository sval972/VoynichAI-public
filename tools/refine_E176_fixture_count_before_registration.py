from pathlib import Path
p=Path('experiments/E176_source_free_protocol_v1.md');s=p.read_text(encoding='utf-8-sig').replace('143 unchanged fixtures','148 fixtures (143 existing plus five independent audit fixtures)');p.write_text(s,encoding='utf-8')
