"""Build loss-preserving records, folio split, SQLite corpus, and Yale canvas inventory."""
from __future__ import annotations
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.corpus.ivtff import parse_ivtff, split_assignment


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def main():
    manifest = json.loads((ROOT / 'data/metadata/download_manifest.json').read_text('utf-8'))
    all_rows, inventory, groups = [], [], {}
    for source in ['ZL', 'IT', 'CD', 'FG', 'GC']:
        entry = manifest[source]
        blob = (ROOT / entry['local_path']).read_bytes()
        if hashlib.sha256(blob).hexdigest() != entry['sha256']:
            raise ValueError(f'Source hash mismatch: {source}')
        rows, summary = parse_ivtff(blob.decode('ascii'), source, entry['sha256'])
        all_rows.extend(rows)
        inventory.append(summary)
        for row in rows:
            groups.setdefault(row['folio_group'], set()).add(row['page'])
    splits = {g: {**split_assignment(g), 'pages': sorted(p)} for g, p in sorted(groups.items())}
    split_path = ROOT / 'data/metadata/folio_split.json'
    if split_path.exists() and json.loads(split_path.read_text('utf-8')) != splits:
        raise ValueError('Frozen split changed: create and document a new version, do not overwrite')
    dump(split_path, splits)
    output = ROOT / 'data/processed/loci.jsonl'
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('w', encoding='utf-8') as handle:
        for row in all_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + '\n')
    connection = sqlite3.connect(ROOT / 'data/processed/corpus.sqlite3')
    with connection:
        connection.execute('DROP TABLE IF EXISTS loci')
        connection.execute('CREATE TABLE loci (source_id TEXT, locus_id TEXT, transcriber TEXT NOT NULL, page TEXT, folio_group TEXT, split TEXT, alphabet TEXT, locus_type TEXT, eligible INTEGER, record_json TEXT, PRIMARY KEY (source_id, locus_id, transcriber))')
        connection.execute('DELETE FROM loci')
        connection.executemany('INSERT INTO loci VALUES (?,?,?,?,?,?,?,?,?,?)',
            [(r['source_id'], r['locus_id'], r['transcriber'] or '', r['page'], r['folio_group'], r['split'], r['alphabet'], r['locus_type'], int(r['line_analysis_eligible']), json.dumps(r)) for r in all_rows])
    connection.close()
    dump(ROOT / 'results/E001_corpus_inventory.json', {'sources': inventory, 'record_count': len(all_rows),
         'schema_version': '0.1', 'loci_jsonl_sha256': hashlib.sha256(output.read_bytes()).hexdigest(),
         'split_sha256': hashlib.sha256(split_path.read_bytes()).hexdigest(),
         'note': 'Counts are structural corpus QA only; statistical analyses are train-only.'})
    yale = json.loads((ROOT / manifest['YALE']['local_path']).read_text('utf-8'))
    canvases = []
    for index, canvas in enumerate(yale['items']):
        bodies = []
        for ap in canvas.get('items', []):
            for annotation in ap.get('items', []):
                body = annotation.get('body', {})
                bodies.extend(body if isinstance(body, list) else [body])
        canvases.append({'index': index, 'canvas_id': canvas['id'], 'label': canvas.get('label'),
                         'width': canvas.get('width'), 'height': canvas.get('height'), 'images': bodies})
    dump(ROOT / 'data/metadata/yale_canvases.json', {'manifest_url': manifest['YALE']['url'],
         'manifest_sha256': manifest['YALE']['sha256'], 'requiredStatement': yale.get('requiredStatement'),
         'rights': yale.get('rights'), 'canvases': canvases,
         'note': 'Canvas order and labels retained. No inferred folio-to-image join; manual validation still required.'})
    print(json.dumps({'sources': inventory, 'records': len(all_rows), 'folio_groups': len(groups), 'yale_canvases': len(canvases)}, indent=2))

if __name__ == '__main__':
    main()
