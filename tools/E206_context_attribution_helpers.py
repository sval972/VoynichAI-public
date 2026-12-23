"""Frozen exact source/pooled comparison of E198 minimum-edit diagnostics."""
from fractions import Fraction
ARMS=('paired_near','mispaired_near','paired_wide','mispaired_wide')
MODES=('greedy','beam32')
SOURCES=('fit01','fit02','fit03','fit04')
OPS=('match','substitute','delete','insert')
def frac(z):return Fraction(z['numerator'],z['denominator'])
def wrap(x):return dict(numerator=x.numerator,denominator=x.denominator)
def comparisons(groups):
 if any(z['arm'] not in ARMS or z['mode'] not in MODES for z in groups):raise ValueError('registered arm/mode')
 def pooled(arm,mode,roles):
  rows=[z for z in groups if z['arm']==arm and z['mode']==mode and z['role'] in roles]
  if not rows or any(not any(z['role']==role for z in rows) for role in roles):raise ValueError('complete source support')
  return dict(arm=arm,mode=mode,roles=list(roles),lines=sum(z['lines'] for z in rows),reference_labels=sum(z['reference_labels'] for z in rows),predicted_labels=sum(z['predicted_labels'] for z in rows),edit_errors=sum(z['edit_errors'] for z in rows),ambiguous_alignments=sum(z['ambiguous_alignments'] for z in rows),operation_expectations={op:wrap(sum((frac(z['operation_expectations'][op]) for z in rows),Fraction(0))) for op in OPS})
 totals=[pooled(a,m,SOURCES) for a in ARMS for m in MODES];by_source=[]
 for source in SOURCES:
  near=pooled('paired_near','beam32',(source,));wide=pooled('paired_wide','beam32',(source,));assert near['reference_labels']==wide['reference_labels'] and near['lines']==wide['lines'];delta={op:wrap(frac(wide['operation_expectations'][op])-frac(near['operation_expectations'][op])) for op in OPS};by_source.append(dict(source=source,near=near,wide=wide,wide_minus_near_operations=delta,wide_minus_near_predicted_labels=wide['predicted_labels']-near['predicted_labels'],deletion_reduction=frac(wide['operation_expectations']['delete'])<frac(near['operation_expectations']['delete']),emitted_label_increase=wide['predicted_labels']>near['predicted_labels']))
 wide=next(z for z in totals if z['arm']=='paired_wide' and z['mode']=='beam32');ops=wide['operation_expectations'];pred=dict(deletion_reduction_each_source=all(z['deletion_reduction'] for z in by_source),emitted_labels_increase_each_source=all(z['emitted_label_increase'] for z in by_source),wide_pooled_omission_still_dominant=frac(ops['delete'])>max(frac(ops['substitute']),frac(ops['insert'])));return dict(pooled_all8configurations=totals,paired_beam_source_comparisons=by_source,predicates=pred,uniform_means_not_physical_posterior=True,adaptive_after_endpoint_metrics=True)
