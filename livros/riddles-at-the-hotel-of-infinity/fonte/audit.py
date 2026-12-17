import json,re,itertools
from fractions import Fraction
from motor import props,STATES
cases=json.load(open('casos.json'))
def check(c):
 rooms=[Fraction(x) for x in c['values']]; G=c['guests']; O=c['objects']; L=c['rooms']; fns=[]
 for t in c['clues']:
  t=t.rstrip('.')
  m=re.match(r"(.+)'s room number is smaller than (.+)'s$",t)
  if m: g,h=G.index(m[1]),G.index(m[2]); fns.append(lambda a,b,g=g,h=h: rooms[a[g]]<rooms[a[h]]); continue
  m=re.match(r"(.+)'s room number is (.+)$",t)
  if m: g,pr=G.index(m[1]),m[2]; fns.append(lambda a,b,g=g,pr=pr: pr in props(rooms[a[g]],c['part'])); continue
  m=re.match(r"The room holding (.+) has a number that is (.+)$",t)
  if m: o,pr=O.index(m[1]),m[2]; fns.append(lambda a,b,o=o,pr=pr: pr in props(rooms[a[b.index(o)]],c['part'])); continue
  m=re.match(r"In the list of five rooms, (.+) and (.+) are (not )?neighbours$",t)
  if m:
   g,h,neg=G.index(m[1]),G.index(m[2]),bool(m[3]); fns.append(lambda a,b,g=g,h=h,neg=neg: (abs(a[g]-a[h])!=1) if neg else abs(a[g]-a[h])==1); continue
  m=re.match(r"(.+) is not in Room (.+)$",t)
  if m: g,x=G.index(m[1]),L.index(m[2]); fns.append(lambda a,b,g=g,x=x:a[g]!=x); continue
  m=re.match(r"(.+) is in Room (.+)$",t)
  if m: g,x=G.index(m[1]),L.index(m[2]); fns.append(lambda a,b,g=g,x=x:a[g]==x); continue
  m=re.match(r"(.+) does not have (.+)$",t)
  if m: g,o=G.index(m[1]),O.index(m[2]); fns.append(lambda a,b,g=g,o=o:b[g]!=o); continue
  m=re.match(r"(.+) has (.+)$",t)
  if m: g,o=G.index(m[1]),O.index(m[2]); fns.append(lambda a,b,g=g,o=o:b[g]==o); continue
  raise ValueError(t)
 sols=[s for s in STATES if all(f(*s) for f in fns)]
 return sols
if __name__=='__main__':
 ok=0
 for c in cases:
  s=check(c); assert len(s)==1 and list(s[0][0])==c['sol_r'] and list(s[0][1])==c['sol_o'],(c['n'],len(s)); ok+=1
 print(f"independent text solver: {ok}/{len(cases)} exactly one solution")
 print("titles",len({c['title'] for c in cases}),"clues",sum(len(c['clues']) for c in cases))
