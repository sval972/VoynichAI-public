from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
for role in ['A','B']:
 s=(R/('tools/E999_selector_'+role+'.py')).read_text(encoding='utf8')
 if role=='A':
  old=next(line for line in s.splitlines()if line.startswith('PATTERN='));s=s.replace(old,"PATTERN=re.compile(r'(?<![^\\s\"\\x27()\\[\\]{}<>`,])https://(?:www\\.)?unipen\\.org/(?:[A-Za-z0-9][A-Za-z0-9._~+/-]{0,239})?(?=$|[\\s\"\\x27()\\[\\]{}<>`,])')")
  s=s.replace("        if 'muscima'not in url.split('/',3)[3].lower():continue\n",'')
 else:
  s=s.replace("if host!='ufal.mff.cuni.cz':continue","if host not in ['unipen.org','www.unipen.org']:continue")
  s=s.replace("if start>=len(window)or window[start]not in alpha:continue","if start<len(window)and window[start]not in alpha and not(window[start].isspace()or window[start]in delimiters):continue")
  s=s.replace("  if 'muscima'not in window[start:end].lower():continue\n",'')
 ast.parse(s);(R/('tools/E1052_selector_'+role+'.py')).open('x',encoding='utf8',newline='\n').write(s)
