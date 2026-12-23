"""Independent rational forward original/output DP; no reverse or source imports."""
from fractions import Fraction as F
def conditional_probability(word,observed,units,bound,rules,weights,background):
 n,m=len(word),len(observed);cells=[[F() for j in range(m+1)] for i in range(n+1)];cells[0][0]=F(1)
 for i in range(n):
  allowed=min(bound,n-i);mask=[r for r,(s,u) in enumerate(rules) if word.startswith(s,i)]
  den=F(1)+len(units)*allowed*background+sum((weights[r] for r in mask),F())
  for j in range(m):
   p=cells[i][j]
   if not p:continue
   if observed[j]==word[i]:cells[i+1][j+1]+=p/den
   for unit in units:
    if observed.startswith(unit,j):
     for k in range(1,allowed+1):cells[i+k][j+len(unit)]+=p*background/den
   for r in mask:
    spelling,unit=rules[r]
    if observed.startswith(unit,j):cells[i+len(spelling)][j+len(unit)]+=p*weights[r]/den
 return cells[n][m]
