from pathlib import Path
p=Path('tools/record_research_checkpoint_v6.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace('Native physical split:47train/28validation/26test. E128exposed18permitted native validation groups;', 'Native physical split: 47 training / 28 validation / 26 test. E128 exposed 18 permitted native validation groups;').replace('Final26native test groups','Final 26 native test groups').replace('Arabicbook2is exposed','Arabic book2 is exposed').replace('External E159documentary cohort/exposure ledger is separate:4FIT/2CAL/2FINAL_GROUPS/59UNSELECTED_CLOSED.', 'External E159 documentary cohort/exposure ledger is separate: 4 FIT / 2 CAL / 2 FINAL_GROUPS / 59 UNSELECTED_CLOSED.').replace('$50/monthtarget','$50/month target')
p.write_text(s,encoding='utf-8')
