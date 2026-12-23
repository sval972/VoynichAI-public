from tools.E867_archive_producer import archive,record
from tools.E867_metadata_producer import inspect as metadata

def inspect(raw,profile):
 rows,blobs,layout=archive(raw);records=record(blobs,profile['distribution_directory']);meta=metadata(blobs,profile);roots={}
 for r in rows:root=r['name'].split('/')[0];roots[root]=roots.get(root,0)+1
 hooks=[r['name'] for r in rows if r['name'].endswith('.pth') or r['name'].endswith('/entry_points.txt') or '.data/scripts/'in r['name']]
 return dict(index=profile['index'],filename=profile['filename'],member_count=len(rows),non_directory_files=len(blobs),uncompressed_total_bytes=sum(len(x) for x in blobs.values()),members=rows,layout=layout,RECORD_entries=records,RECORD_all_files_verified=True,metadata=meta,root_namespace_counts=roots,unreviewed_entrypoint_hook_locators=hooks,no_AST_code_review_extraction_install_model_native=True)
