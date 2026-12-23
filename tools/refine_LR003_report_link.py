from pathlib import Path
p=Path('reports/LR003_TOPIC_AND_PASTICHE_ABSTRACT_SCREEN.md');s=p.read_text(encoding='utf-8-sig').replace('E007_METADATA_CONFOUNDING_REPORT.md','E007_METADATA_SUPPORT_REPORT.md');p.write_text(s,encoding='utf-8')
