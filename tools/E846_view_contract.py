def choose(rows,observations,intents,stopped):
 if stopped:raise ValueError('incomplete view closes window')
 for row in rows:
  page=row['PDF_page']
  if page in observations:
   if observations[page]['view_status']!='COMPLETE':raise ValueError('no next page after incomplete view')
   continue
  if page in intents:raise ValueError('pending original intent, no retry')
  return row
 return None
