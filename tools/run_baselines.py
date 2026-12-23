"""Run corpus QA and TRAIN-only descriptive/permutation analyses; no holdout metrics."""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.baselines import fingerprint, position_test, effect_summary


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--permutations', type=int, default=9999)
    parser.add_argument('--bootstrap', type=int, default=2000)
    args = parser.parse_args()
    start = time.perf_counter()
    rows = [json.loads(line) for line in (ROOT / 'data/processed/loci.jsonl').read_text('utf-8').splitlines()]
    train = [r for r in rows if r['split'] == 'train']
    metadata = {'created_at': datetime.now(timezone.utc).isoformat(), 'python': platform.python_version(),
                'split': 'train', 'seed': 20260919, 'protocol': 'experiments/E002_line_position_protocol.md',
                'hashes': {p: sha(p) for p in ['src/corpus/ivtff.py', 'src/statistics/baselines.py',
                    'tools/run_baselines.py', 'data/metadata/folio_split.json', 'data/processed/loci.jsonl',
                    'experiments/E002_line_position_protocol.md']}}
    results = {'provenance': metadata, 'witnesses': {}}
    eligible = {}
    for source in ['ZL', 'IT']:
        selected = [r for r in train if r['source_id'] == source]
        eligible[source] = [r for r in selected if r['line_analysis_eligible']]
        coverage = {'train_loci': len(selected), 'eligible_train_lines': len(eligible[source]),
                    'excluded_reason_counts_disjoint_alphabetical_priority': dict(Counter(r['line_analysis_exclusions'][0] for r in selected if r['line_analysis_exclusions'])),
                    'excluded_reason_counts_overlapping': dict(Counter(reason for r in selected for reason in r['line_analysis_exclusions']))}
        coverage['train_page_missingness'] = {page: {'loci': sum(r['page'] == page for r in selected), 'eligible': sum(r['page'] == page for r in eligible[source])} for page in sorted({r['page'] for r in selected})}
        coverage['train_metadata_cross_tab'] = dict(Counter('|'.join(r['effective_variables'].get(k, 'unknown') for k in ['L', 'H', 'I']) for r in eligible[source]))
        print(f'{source}: {len(eligible[source])} eligible training lines; running {args.permutations} null permutations', flush=True)
        results['witnesses'][source] = {'coverage': coverage, 'fingerprint': fingerprint(eligible[source]),
             'position': position_test(eligible[source], args.permutations, bootstrap=args.bootstrap)}
    shared = set(r['locus_id'] for r in eligible['ZL']) & set(r['locus_id'] for r in eligible['IT'])
    results['matched_eligible_loci_sensitivity'] = {'count': len(shared), 'witnesses': {
        source: effect_summary([r for r in selected if r['locus_id'] in shared]) for source, selected in eligible.items()}}
    results['interpretation_limits'] = ['Discovery/pilot on training folios only; not a novel finding or decipherment.',
        'The witnesses are correlated readings of the same manuscript, not independent replications.',
        'Strict complete-line exclusions select a non-random subset; see coverage.',
        'A shuffle p-value tests within-line exchangeability only, not natural language versus cipher or generated text.',
        'EVA length counts encoding codepoints; segmentation robustness and layout-matched controls still needed.',
        'Folio bootstrap describes resampling stability, not a probability that the hypothesis is true.']
    results['elapsed_seconds'] = time.perf_counter() - start
    target = ROOT / 'results/E002_training_baselines.json'
    if args.permutations != 9999 or args.bootstrap != 2000:
        target = ROOT / 'results/E002_smoke_test.json'
    target.write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote {target.relative_to(ROOT)} in {results["elapsed_seconds"]:.2f}s', flush=True)
    for source, value in results['witnesses'].items():
        print(source, json.dumps(value['position']['endpoints'], indent=2))

if __name__ == '__main__':
    main()
