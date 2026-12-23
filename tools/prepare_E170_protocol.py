from pathlib import Path
p=Path('experiments/E170_design_brief.md');s=p.read_text(encoding='utf-8-sig').replace('(proposal)','').replace('Source-free tests cover','Thirty-three source-free tests cover');Path('experiments/E170_punctuation_contract_protocol_v1.md').write_text(s,encoding='utf-8')
