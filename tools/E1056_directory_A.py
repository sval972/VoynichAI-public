"""pypdf strict catalog/EmbeddedFiles name-tree only; never resolve file values."""
def inspect(path,spec):
 from pypdf import PdfReader
 from pypdf.generic import DictionaryObject,ArrayObject,IndirectObject,TextStringObject,ByteStringObject
 reader=PdfReader(path,strict=True)
 if reader.is_encrypted:raise ValueError('encrypted')
 root=reader.trailer['/Root'];names=root.get('/Names');state='NO_NAMES';raw_rows=[];common=[];visited=set();nodes=0
 def resolve(value):
  seen=set()
  while isinstance(value,IndirectObject):
   pair=(value.idnum,value.generation)
   if pair in seen or len(seen)>=16:raise ValueError('indirection cycle/cap')
   seen.add(pair);value=value.get_object()
  return value
 if names is not None:
  names=resolve(names)
  if not isinstance(names,DictionaryObject):raise ValueError('Names dictionary')
  tree=names.get('/EmbeddedFiles');state='NO_EMBEDDED_FILES'
  def visit(ref,depth):
   nonlocal nodes
   if depth>spec['depth_cap']:raise ValueError('name tree depth')
   marker=('indirect',ref.idnum,ref.generation)if isinstance(ref,IndirectObject)else('direct',id(ref))
   if marker in visited:raise ValueError('reused/cyclic tree node')
   visited.add(marker);nodes+=1
   if nodes>spec['node_cap']:raise ValueError('tree node cap')
   node=resolve(ref)
   if not isinstance(node,DictionaryObject):raise ValueError('tree node type')
   kids=node.get('/Kids');leaf=node.get('/Names')
   if kids is not None and leaf is not None:raise ValueError('ambiguous tree node')
   if kids is not None:
    kids=resolve(kids)
    if not isinstance(kids,ArrayObject):raise ValueError('Kids array')
    for child in kids:visit(child,depth+1)
   elif leaf is not None:
    leaf=resolve(leaf)
    if not isinstance(leaf,ArrayObject)or len(leaf)%2:raise ValueError('Names pairs')
    for j in range(0,len(leaf),2):
     key=resolve(leaf[j]);raw=None
     if isinstance(key,TextStringObject):
      text=str(key)
      try:raw=key.original_bytes
      except Exception:raw=None
     elif isinstance(key,ByteStringObject):raw=bytes(key);text=raw.decode('ascii','strict')
     else:raise ValueError('key string type')
     if not 1<=len(text)<=spec['key_char_cap']or any(not 32<=ord(c)<=126 for c in text):raise ValueError('key printable ASCII contract')
     if text in {r['key']for r in common}:raise ValueError('duplicate decoded key')
     if len(common)>=spec['entry_cap']:raise ValueError('entry cap')
     value=leaf[j+1];common.append(dict(ordinal=len(common),key=text));raw_rows.append(dict(ordinal=len(raw_rows),key=text,recoverable_original_PDF_string_hex=None if raw is None else raw.hex(),raw_string_recovery='NOT_RECOVERABLE'if raw is None else'EXACT_PARSER_RETAINED_BYTES',association_value_type=type(value).__name__,association_value_NOT_RESOLVED=True))
  if tree is not None:state='PRESENT';visit(tree,0)
 return dict(common=dict(entries=common,named_entry_count=len(common),zero_named_entries=len(common)==0),engine_witness=dict(engine='pypdf',catalog_state=state,name_tree_nodes=nodes,raw_key_rows=raw_rows,no_file_value_resolution=True,no_page_iteration=True))
