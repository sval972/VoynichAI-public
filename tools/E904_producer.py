"""Finite class-withdrawal arithmetic on retained F64 control scores."""
import math

def rank(labels, scores, truth, cutoff=1e-7):
    if type(labels) is not list or type(scores) is not list or not 2 <= len(labels) <= 8 or len(labels) != len(scores):
        raise ValueError('dimensions')
    if any(type(x) is not int for x in labels) or len(set(labels)) != len(labels) or type(truth) is not int:
        raise ValueError('label types/duplicates')
    if type(cutoff) not in [float, int] or not math.isfinite(cutoff) or not 0 <= cutoff <= 1:
        raise ValueError('cutoff')
    if any(type(x) not in [float, int] or not math.isfinite(x) or not -1 <= x <= 1 for x in scores):
        raise ValueError('finite cosine values')
    ordered = sorted(zip(labels, scores), key=lambda x: (-float(x[1]), x[0]))
    maximum, second = float(ordered[0][1]), float(ordered[1][1])
    unique = maximum != second
    margin = maximum - second
    selected = ordered[0][0] if unique else None
    accepted = unique and margin > cutoff
    return dict(remaining_labels=list(labels), remaining_scores=list(scores),
        ranked_labels=[x[0] for x in ordered], max_cosine=maximum, margin=margin,
        unique=unique, selected_label=selected, accepted=accepted,
        truth_in_menu=truth in labels, correct=accepted and selected == truth)

def separation(cases, metric):
    if metric not in ['max_cosine', 'margin']:
        raise ValueError('fixed confidence metrics only')
    known = [c for c in cases if c['rank']['truth_in_menu']]
    unknown = [c for c in cases if not c['rank']['truth_in_menu']]
    if not known or not unknown:
        raise ValueError('both conditions required')
    if any(type(c['rank'][metric]) not in [float, int] or not math.isfinite(c['rank'][metric]) for c in cases):
        raise ValueError('finite confidence')
    lower = min(c['rank'][metric] for c in known)
    upper = max(c['rank'][metric] for c in unknown)
    return dict(metric=metric, min_KNOWN=lower, max_UNKNOWN=upper, gap=lower-upper,
        retaining_all_known_rejecting_all_unknown_threshold_exists=upper < lower,
        known_min_case_ids=[c['case_id'] for c in known if c['rank'][metric] == lower],
        unknown_max_case_ids=[c['case_id'] for c in unknown if c['rank'][metric] == upper],
        no_threshold_adopted=True)

def analyze(document, config):
    labels = config['design']['plate_order']
    cutoff = config['primary_margin']
    if labels != [361, 362, 363, 364] or any(type(x) is not int for x in labels) or type(cutoff) is not float or cutoff != 1e-7:
        raise ValueError('unchanged class order and cutoff')
    value = document['value']
    if value['evaluation_complete'] is not True or value['technical_ready'] is not True:
        raise ValueError('completed prior control required')
    originals = value['baseline']['worker_checks']
    if type(originals) is not list or len(originals) != 2:
        raise ValueError('two original model roles')
    roles = []
    for original_index, original in enumerate(originals):
        rows = original['F64']['rows']
        if type(rows) is not list or len(rows) != 26:
            raise ValueError('original row count')
        first = rows[:8]
        baseline = []
        for i, row in enumerate(first):
            condition = 'RAW' if i < 4 else 'MASKED'
            truth = labels[i % 4]
            if row['recipe'] != 'PRIMARY' or row['condition'] != condition or type(row['plate']) is not int or row['plate'] != truth:
                raise ValueError('fixed primary row metadata')
            decision = rank(labels, row['scores'], truth, cutoff)
            if not decision['accepted'] or not decision['correct'] or row['unique'] is not True or row['correct'] is not True or row['top1_plate'] != truth:
                raise ValueError('full-menu baseline inconsistency')
            baseline.append(dict(source_row_index=i, source_truth=truth, condition=condition,
                full_menu_correct_and_accepted=True))
        cases = []
        for omitted in labels:
            keep = [j for j, label in enumerate(labels) if label != omitted]
            menu = [labels[j] for j in keep]
            for i, row in enumerate(first):
                scores = [row['scores'][j] for j in keep]
                decision = rank(menu, scores, row['plate'], cutoff)
                cases.append(dict(case_id=f'role{original_index}/omit{omitted}/row{i}',
                    original_model_role_index=original_index, omitted_label=omitted,
                    source_row_index=i, condition=row['condition'], source_truth=row['plate'],
                    truth_status='KNOWN' if decision['truth_in_menu'] else 'UNKNOWN', rank=decision))
        known = [c for c in cases if c['rank']['truth_in_menu']]
        unknown = [c for c in cases if not c['rank']['truth_in_menu']]
        counts = dict(cases=len(cases), KNOWN=len(known), UNKNOWN=len(unknown),
            known_correct=sum(c['rank']['correct'] for c in known),
            known_incorrect=sum(c['rank']['accepted'] and not c['rank']['correct'] for c in known),
            known_rejected=sum(not c['rank']['accepted'] for c in known),
            unknown_accepted=sum(c['rank']['accepted'] for c in unknown),
            unknown_rejected=sum(not c['rank']['accepted'] for c in unknown))
        if (len(cases), len(known), len(unknown)) != (32, 24, 8):
            raise ValueError('fixed case denominators')
        roles.append(dict(original_model_role_index=original_index, full_menu_baseline=baseline,
            cases=cases, counts=counts,
            confidence_gaps=[separation(cases, m) for m in ['max_cosine', 'margin']],
            at_least_one_unknown_accepted=counts['unknown_accepted'] > 0))
    return dict(roles=roles, prediction_pass=all(x['at_least_one_unknown_accepted'] for x in roles),
        original_margin=cutoff, class_order=labels, physical_images=4,
        no_new_model_inference_or_calibrated_threshold=True)
