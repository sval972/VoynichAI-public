"""Create a NEW runner from the qualified dispatch/guard; never edit old scopes."""
import ast
from pathlib import Path

R=Path(__file__).resolve().parents[1]
source=(R/'tools/internal_template_runner.py').read_text(encoding='utf8')
changes={
 "'results/E2233/producer.json.gz':'a9b104d563c73b1d0c5a9c5042d682177a5f4afe700ffff0b5a2e8f279d13bf8'":
 "'results/E2234/producer.json.gz':'5a4fee145311ce2cf71ce8d10e284f37d1d24df53cec35ae938f6ae3d73b96c2'",
 "'results/E2233/producer_models.json.gz':'3ba82d35d608e093d2e463a7a0ff9b3386846703b2edd699667c70ea20d65460'":
 "'results/E2234/producer_models.json.gz':'6b22eb582443409cb9981017c5c9edcc27a74253eaf33843fa2e2a98f3ada785'",
 'OWNED_INVENTED_INTERNAL_TEMPLATE_IDENTITY':'OWNED_INVENTED_PRODUCTIVE_PROFILE_HURDLE',
 'DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY':'DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE',
 '20261121_internal_template/owned':'20261121_profile_hurdle/owned',
 'from tools import internal_template_study as study':'from tools import productive_profile_study as study',
 'new_alpha_scalars':'new_profile_priors',
 "metadata={resolved(args.spec)}":"metadata={resolved(args.spec),resolved(spec['class_definition'])}",
 "            parameters=[]\n":"            parameters=[]\n            class_path=spec['class_definition']\n            assert digest(class_path)==spec['bindings'][class_path]\n            journal.write(encode(dict(path=class_path,sha256=spec['bindings'][class_path],role='CAPTURED_TRAIN_PROFILE_CLASSGROUP_DEFINITION')));journal.flush()\n            classes=load(class_path)\n",
 "budget,checkpoint,seal,save_cohort)":"budget,checkpoint,seal,save_cohort,class_definition=classes)",
 "owned_source_file_admissions=len(consumed) if args.owned else 0,":"owned_source_file_admissions=len(consumed) if args.owned else 0,\n            captured_class_definition_reads=1,"
}
for old,new in changes.items():
    assert old in source,old
    source=source.replace(old,new)
needle="    return sources,out,out_path,order\n"
assert needle in source
source=source.replace(needle,"""    class_path=resolved(spec['class_definition'])
    assert class_path in {resolved(p) for p in spec['bindings']}
    if owned:
        assert class_path.is_relative_to(owned_root)
    else:
        assert spec['class_definition']=='results/preparation/20261121_profile_hurdle/classgroup_definition.json'
        assert spec['bindings'][spec['class_definition']]=='812017be416b09d4f54c3eb675991635c5cc97ba5087a236af699e9d64f38c30'
    return sources,out,out_path,order
""")
ast.parse(source)
with (R/'tools/productive_profile_runner.py').open('x',encoding='utf8') as f:f.write(source)
print('NEW_RUNNER_CREATED; old runner unchanged; no manuscript body reads')
