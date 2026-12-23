def validate(s):
 if s['freeze_exists']is not True or s['freeze_guard_returncode']!=0 or type(s['freeze_guard_returncode'])is not int or s['freeze_guard_storage_events'] or s['freeze_guard_stop_reason']is not None:raise ValueError('completed cleanfreeze required')
 if type(s['freeze_sha256'])is not str or len(s['freeze_sha256'])!=64 or s['committed_freeze_sha256']!=s['freeze_sha256']:raise ValueError('committed exactrelease required')
 if not s['all_bindings_and_module_identities_verified'] or not s['freeze_guard_finished_before_gate'] or not s['run_absent'] or not s['permit_absent']:raise ValueError('release prerequisites/order/exclusivity')
 return True
