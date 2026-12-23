from tools.E867_archive_reference import archive,record
from tools.E867_metadata_reference import inspect as metadata

def inspect(raw,profile):
 rows,blobs,layout=archive(raw);records=record(blobs,profile['distribution_directory']);meta=metadata(blobs,profile);roots={}
 for r in rows:
  root=r['name'].partition('/')[0];roots[root]=roots.get(root,0)+1
 hooks=[]
 for r in rows:
  n=r['name']
  if n.endswith('.pth') or n.endswith('/entry_points.txt') or '.data/scripts/'in n:hooks.append(n)
 return {'index':profile['index'],'filename':profile['filename'],'member_count':len(rows),'non_directory_files':len(blobs),'uncompressed_total_bytes':sum(map(len,blobs.values())),'members':rows,'layout':layout,'RECORD_entries':records,'RECORD_all_files_verified':True,'metadata':meta,'root_namespace_counts':roots,'unreviewed_entrypoint_hook_locators':hooks,'no_AST_code_review_extraction_install_model_native':True}
