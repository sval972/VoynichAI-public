"""Explicit nominal PDF caption-instruction channels, never visibility proof."""
def operation_channel(record):
    s=record['paint_state'];strings=[p for p in record['original_operator']['pieces'] if p['kind']=='STRING']
    if not strings or any(p.get('font_decoded_label') is None for p in strings):return 'OTHER_OR_UNQUALIFIED'
    if s.get('text_render_mode')!=0 or s.get('fill_alpha')!=1 or not s.get('transparency_qualified') or s.get('blend')!='Normal' or s.get('softmask') not in ['None','/None']:return 'OTHER_OR_UNQUALIFIED'
    fill=s.get('fill')
    if fill in [['GRAY',[0]],['RGB',[0,0,0]]]:return 'BLACK_FILL_INSTRUCTION'
    if fill in [['GRAY',[1]],['RGB',[1,1,1]]]:return 'WHITE_FILL_INSTRUCTION'
    return 'OTHER_OR_UNQUALIFIED'

def observe_cell(records,expected_label):
    allparts=[];black=[];white=[];unknown=[];classified=[];all_decoded=True
    for record in records:
        channel=operation_channel(record);pieces=[p for p in record['original_operator']['pieces'] if p['kind']=='STRING'];text=None if any(p.get('font_decoded_label') is None for p in pieces) else ''.join(p['font_decoded_label'] for p in pieces)
        if text is None:all_decoded=False
        else:allparts.append(text)
        if channel=='BLACK_FILL_INSTRUCTION':black.append(text)
        elif channel=='WHITE_FILL_INSTRUCTION':white.append(text)
        else:unknown.append(record['operation_index'])
        classified.append(dict(operation_index=record['operation_index'],channel=channel,font_decoded_text=text))
    alltext=''.join(allparts).strip() if all_decoded else None;blacktext=''.join(black).strip();whitetext=''.join(white).strip()
    def equal(a,b):return a is not None and b is not None and ''.join(a.split())==''.join(b.split())
    return dict(all_extracted_text=alltext,black_instruction_text=blacktext,white_instruction_text=whitetext,unqualified_operation_indices=unknown,classified_operations=classified,expected_frozen_label=expected_label,strict_all_text_matches=equal(alltext,expected_label),black_caption_matches=not unknown and equal(blacktext,expected_label),caption_policy='OPAQUE_NORMAL_GRAY0_OR_RGB000_FILL_ONLY',not_visibility_or_white_invisibility_proof=True)
