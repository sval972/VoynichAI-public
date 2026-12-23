from pathlib import Path
p=Path('tools/run_E166_CAL_transport.py');s=p.read_text(encoding='utf-8-sig').replace('CAL_exposed=bool(acquired)','CAL_exposed=bool(acquirer.ledger[\'attempts\'])');p.write_text(s,encoding='utf-8');compile(s,str(p),'exec')
