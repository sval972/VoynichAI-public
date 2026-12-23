"""Separate ranking/count/separability implementation; no producer import."""
import math

def rank(classes, values, correct_label, threshold=1e-7):
    if type(classes) != list or type(values) != list or len(classes) != len(values) or len(classes) < 2 or len(classes) > 8:
        raise ValueError('shape')
    if type(correct_label) != int or any(type(c) != int for c in classes) or len(set(classes)) != len(classes):
        raise ValueError('classes')
    if type(threshold) not in (int, float) or not math.isfinite(threshold) or threshold < 0 or threshold > 1:
        raise ValueError('threshold')
    for number in values:
        if type(number) not in (int, float) or not math.isfinite(number) or number < -1 or number > 1:
            raise ValueError('cosine')
    pending = list(range(len(classes)))
    order = []
    while pending:
        best = pending[0]
        for pos in pending[1:]:
            if float(values[pos]) > float(values[best]) or (float(values[pos]) == float(values[best]) and classes[pos] < classes[best]):
                best = pos
        order.append(best)
        pending.remove(best)
    highest = float(values[order[0]])
    runner = float(values[order[1]])
    one = sum(float(z) == highest for z in values) == 1
    delta = highest - runner
    winner = classes[order[0]] if one else None
    accept = one and delta > threshold
    present = correct_label in classes
    return {'remaining_labels': list(classes), 'remaining_scores': list(values),
        'ranked_labels': [classes[i] for i in order], 'max_cosine': highest, 'margin': delta,
        'unique': one, 'selected_label': winner, 'accepted': accept,
        'truth_in_menu': present, 'correct': accept and winner == correct_label}

def separation(records, name):
    if name not in ('max_cosine', 'margin'):
        raise ValueError('metric')
    positive, negative = [], []
    for item in records:
        score = item['rank'][name]
        if type(score) not in (int, float) or not math.isfinite(score):
            raise ValueError('confidence')
        if item['rank']['truth_in_menu']:
            positive.append((item['case_id'], score))
        else:
            negative.append((item['case_id'], score))
    if not positive or not negative:
        raise ValueError('missing class')
    pmin = min(score for _, score in positive)
    nmax = max(score for _, score in negative)
    exists = False
    # For strict acceptance a separating observed threshold can be maxUNKNOWN.
    # Enumerating all distinct observed values independently checks the finite claim.
    for t in {score for _, score in positive + negative}:
        if all(score > t for _, score in positive) and all(score <= t for _, score in negative):
            exists = True
    if exists != (nmax < pmin):
        raise AssertionError('finite threshold theorem mismatch')
    return {'metric': name, 'min_KNOWN': pmin, 'max_UNKNOWN': nmax, 'gap': pmin-nmax,
        'retaining_all_known_rejecting_all_unknown_threshold_exists': exists,
        'known_min_case_ids': [identity for identity, score in positive if score == pmin],
        'unknown_max_case_ids': [identity for identity, score in negative if score == nmax],
        'no_threshold_adopted': True}

def analyze(source, settings):
    columns = settings['design']['plate_order']
    cut = settings['primary_margin']
    if columns != [361, 362, 363, 364] or any(type(v) != int for v in columns) or type(cut) != float or cut != 1e-7:
        raise ValueError('original contract')
    payload = source['value']
    if payload['evaluation_complete'] is not True or payload['technical_ready'] is not True:
        raise ValueError('old readiness')
    workers = payload['baseline']['worker_checks']
    if type(workers) != list or len(workers) != 2:
        raise ValueError('role count')
    output = []
    for role in range(2):
        old = workers[role]['F64']['rows']
        if type(old) != list or len(old) != 26:
            raise ValueError('rows')
        checks = []
        for rowid in range(8):
            row = old[rowid]
            cond = ('RAW', 'MASKED')[rowid // 4]
            target = columns[rowid % 4]
            if row['recipe'] != 'PRIMARY' or row['condition'] != cond or type(row['plate']) != int or row['plate'] != target:
                raise ValueError('row binding')
            full = rank(columns, row['scores'], target, cut)
            if not (full['accepted'] and full['correct']) or row['unique'] is not True or row['correct'] is not True or row['top1_plate'] != target:
                raise ValueError('original correct winner')
            checks.append({'source_row_index': rowid, 'source_truth': target, 'condition': cond,
                'full_menu_correct_and_accepted': True})
        rows = []
        for removed in columns:
            for pos in range(8):
                row = old[pos]
                names, scores = [], []
                for j in range(4):
                    if columns[j] != removed:
                        names.append(columns[j]); scores.append(row['scores'][j])
                verdict = rank(names, scores, row['plate'], cut)
                rows.append({'case_id': f'role{role}/omit{removed}/row{pos}',
                    'original_model_role_index': role, 'omitted_label': removed,
                    'source_row_index': pos, 'condition': row['condition'], 'source_truth': row['plate'],
                    'truth_status': 'KNOWN' if row['plate'] != removed else 'UNKNOWN', 'rank': verdict})
        totals = dict(cases=0, KNOWN=0, UNKNOWN=0, known_correct=0, known_incorrect=0,
            known_rejected=0, unknown_accepted=0, unknown_rejected=0)
        for item in rows:
            totals['cases'] += 1
            r = item['rank']
            if item['truth_status'] == 'KNOWN':
                totals['KNOWN'] += 1
                totals['known_correct' if r['correct'] else 'known_incorrect' if r['accepted'] else 'known_rejected'] += 1
            else:
                totals['UNKNOWN'] += 1
                totals['unknown_accepted' if r['accepted'] else 'unknown_rejected'] += 1
        if (totals['cases'], totals['KNOWN'], totals['UNKNOWN']) != (32, 24, 8):
            raise ValueError('denominators')
        output.append({'original_model_role_index': role, 'full_menu_baseline': checks,
            'cases': rows, 'counts': totals,
            'confidence_gaps': [separation(rows, key) for key in ('max_cosine', 'margin')],
            'at_least_one_unknown_accepted': totals['unknown_accepted'] != 0})
    return {'roles': output, 'prediction_pass': all(r['at_least_one_unknown_accepted'] for r in output),
        'original_margin': cut, 'class_order': columns, 'physical_images': 4,
        'no_new_model_inference_or_calibrated_threshold': True}
