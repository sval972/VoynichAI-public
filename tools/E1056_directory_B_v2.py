"""MuPDF complete catalog name-tree metadata; iterative, never payload/page APIs."""
def inspect(path,spec):
 import pymupdf
 from pymupdf import mupdf
 with pymupdf.open(path)as doc:
  if not doc.is_pdf or doc.is_encrypted or doc.is_repaired:raise ValueError('PDF/encryption/repair contract')
  pdf=pymupdf._as_pdf_document(doc);trailer=mupdf.pdf_trailer(pdf)
  def get(obj,key):return mupdf.pdf_dict_gets(obj,key)
  root=get(trailer,'Root');names=get(root,'Names');state='NO_NAMES';entries=[];seen_keys=set();seen_refs=set();nodes=0
  if not mupdf.pdf_is_null(names):
   if not mupdf.pdf_is_dict(names):raise ValueError('Names dictionary')
   tree=get(names,'EmbeddedFiles');state='NO_EMBEDDED_FILES'
   if not mupdf.pdf_is_null(tree):
    state='PRESENT';stack=[(tree,0)]
    while stack:
     node,depth=stack.pop()
     if depth>spec['depth_cap']:raise ValueError('name-tree depth')
     if mupdf.pdf_is_indirect(node):
      ref=(mupdf.pdf_to_num(node),mupdf.pdf_to_gen(node))
      if ref in seen_refs:raise ValueError('cyclic/reused indirect node')
      seen_refs.add(ref)
     nodes+=1
     if nodes>spec['node_cap']or not mupdf.pdf_is_dict(node):raise ValueError('node count/type')
     kids=get(node,'Kids');leaf=get(node,'Names');has_kids=not mupdf.pdf_is_null(kids);has_leaf=not mupdf.pdf_is_null(leaf)
     if has_kids and has_leaf:raise ValueError('ambiguous node')
     if has_kids:
      if not mupdf.pdf_is_array(kids):raise ValueError('Kids array')
      for j in reversed(range(mupdf.pdf_array_len(kids))):stack.append((mupdf.pdf_array_get(kids,j),depth+1))
     elif has_leaf:
      if not mupdf.pdf_is_array(leaf)or mupdf.pdf_array_len(leaf)%2:raise ValueError('Names array pairs')
      for j in range(0,mupdf.pdf_array_len(leaf),2):
       key=mupdf.pdf_array_get(leaf,j)
       if not mupdf.pdf_is_string(key):raise ValueError('name string')
       text=mupdf.pdf_to_text_string(key)
       if type(text)is not str or not 1<=len(text)<=spec['key_char_cap']:raise ValueError('key type/length')
       if any(ord(c)<32 or ord(c)>126 for c in text):raise ValueError('printable ASCII key')
       if text in seen_keys or len(entries)>=spec['entry_cap']:raise ValueError('duplicate/entry cap')
       seen_keys.add(text);entries.append(dict(ordinal=len(entries),key=text))
 return dict(common=dict(entries=entries,named_entry_count=len(entries),zero_named_entries=len(entries)==0),engine_witness=dict(engine='MuPDF_low_level_metadata_v2',catalog_state=state,name_tree_nodes=nodes,automatic_repair_flag=False,attachment_get_calls=0,page_API_calls=0,PDF_key_raw_bytes_NOT_INDEPENDENTLY_EXPOSED=True))
