from pathlib import Path
p=Path('experiments/E169_execution_amendment_v2.md');s=p.read_text(encoding='utf-8-sig').replace('original96? fixtures remain90.','original fixtures remain90.');p.write_text(s,encoding='utf-8')
