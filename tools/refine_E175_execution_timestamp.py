from pathlib import Path
p=Path('tools/run_E175_natural_corners.py');s=p.read_text(encoding='utf-8-sig');s=s.replace("started=time.perf_counter();freeze=", "started=time.perf_counter();started_utc=datetime.now(timezone.utc).isoformat();freeze=").replace("started_utc=freeze['created_utc']", "started_utc=started_utc");p.write_text(s,encoding='utf-8')
