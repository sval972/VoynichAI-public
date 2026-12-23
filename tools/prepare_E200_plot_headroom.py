from pathlib import Path
p=Path('experiments/E200_language_synthesis_protocol_v1.md');t=p.read_text(encoding='utf-8-sig').replace('axes0–100','percentage ticks0–100 with110%labelheadroom');p.write_text(t,encoding='utf8')
