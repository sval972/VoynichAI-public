def validate(c):
 for key,a in c.items():
  if key.startswith('E') and not key.endswith('_assessment'):assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended'] is True
 for key in ['E1011_outcome','E1012_outcome']:assert c[key]['prediction_pass'] is True and c[key]['secondary_prediction_pass'] is True
 a=c['E1013'];assert a['prediction_pass'] is True and a['secondary_prediction_pass'] is True and a['complete_ledgers_identical'] is True and a['projection']['optima'][0]['mask']==0 and a['projection']['optima'][0]['choices']==[[4,0]]
 assert c['E1014']['prediction_pass'] is False
 p=c['E1015']['projection'];assert p['role']=='EXTERNAL_CONTROL_FROZEN_MODEL_REPLICATION_DEVELOPMENT' and p['payload_read_permission']=='CLOSED' and p['disjoint_from_old8'] is True and p['later_model_predictions_not_executed'] is True
 a=c['E1016'];assert a['all_full_member_files_identical'] is True and a['native_terminal_output_files_intact'] is True and all(a['projection'][k]==0 for k in ['pixel_decodes','document_or_grammar_parses','geometry_or_scores'])
 a=c['E1017'];p=a['projection'];assert a['prediction_pass'] is None and a['secondary_prediction_pass'] is None and a['complete_format_ledgers_identical'] is True and a['all_required_sample_planes_identical'] is True and a['complete_score_group_ledgers_identical'] is None and p['all_formats_ready'] is True and p['mapping_status']=='UNSUPPORTED' and p['mapping_error']=='zero_axis'
 assert all(p[k] is None for k in ['positive_margins','nonpositive_margins','positive_recorded','nonpositive_recorded','minimum_margin','minimum_recorded','score_cells'])
 a=c['E1018'];assert a['prediction_pass'] is True and a['secondary_prediction_pass'] is True and a['complete_domain_ledgers_identical'] is True and a['no_scores_or_E1017_repair'] is True
 a=c['E1019'];assert a['prediction_pass'] is False and a['secondary_prediction_pass'] is True and a['projection']['common_collapsed_input'] is True and a['projection']['all_exact_analytic_identities'] is True and a['no_source_reads_or_E1017_repair'] is True
 for scope in ['E1020','E1021','E1022','E1023']:assert c[scope+'_outcome']['prediction_pass'] is None
 for scope in ['E1021','E1022','E1023']:
  a=c[scope+'_assessment'];assert a['documentary_window_available'] is False and all(v is None for v in a['support'].values()) and all(v is None for v in a['evidence'].values())
 a=c['extra_exposure'];assert a['additional_postseal_human_source_hunk_display'] is True and a['additional_display_status']=='TRUNCATED' and a['exact_original_additional_tool_return_retained'] is False and a['exact_additional_visible_or_omitted_scalar_count']=='UNKNOWN_NOT_RECORDED' and a['no_source_bytes_trimmed_or_changed'] is True
 n=c['absence'];assert n['original_scientific_predictions']==[None,None] and n['original_mapping_error']=='zero_axis'
 return True
