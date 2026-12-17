import random,json,itertools,math
from fractions import Fraction
R=random.Random(20261214)
NAMES="Ada Milo Vera Hugo Lina Otto Cora Felix Nadia Bruno Iris Theo Maya Silas Rosa Emil June Anton Petra Raul Sofia Nils Amara Leon Ines Casper Dina Yusuf Clara Boris Elif Marco Tova Renzo Lucia Omar Greta Ivan Sana Paulina Hugo2 Mina Elias Noa Tariq Bianca Sven Aisha Dario Livia Kenji Marta Felix2 Zara Ansel Iona Ruben Celia Mateus Freya Idris Alba Simon Yara Tomas Elin Rafael Noor Gustav Leda Enzo Mira Orin Talia Vasco Nina Anders Salma Bruno2 Heloisa Ciro Anouk Dmitri Lina2 Ezra Paloma Rune Soraya Tiago Uma Viktor Wren Xenia Yannis Zola Andre Bela Cid Dalia Eamon Flora Gino Hana Ivo Joana".replace('2','').split()
NAMES=list(dict.fromkeys(NAMES))
OBJECTS=["the brass key","a blue umbrella","the night ledger","a silver bell","a red scarf","the elevator token","a glass compass","the room-service tray","a green notebook","the lost spectacles","a porcelain teapot","the luggage tag","a moon-shaped brooch","the master timetable","a velvet glove","the corridor map","a tin of mints","the reception stamp","a striped suitcase","the spare fuse","a paper crane","the breakfast menu","a copper coin","the laundry list","a black fountain pen"]
INCIDENTS=["vanished during the midnight move","turned up in the wrong luggage","was left beside the elevator","disappeared between two bell rings","was swapped during a corridor shuffle","went missing after the last train","was hidden by a mix-up at reception","slipped from its tray in the dark","was carried off by mistake","failed to reach the front desk"]
TITLE_A="Midnight Velvet Brass Quiet Endless Crooked Silver Paper Velvet Last Hidden Patient Restless Gentle Narrow Curious".split()
TITLE_B="Bell Corridor Elevator Ledger Staircase Key Landing Lobby Suitcase Doorway Balcony Reception Hallway Window Arcade".split()
OPENINGS=[
"The night clerk found five doors ajar and one story that did not fit.",
"A bell rang once, although nobody admitted touching it.",
"The elevator stopped between floors and opened on a puzzle.",
"Five guests reached the desk with five different versions of the evening.",
"Rain drew lines on the windows while the ledger lost a page.",
"The corridor lights blinked, and every suitcase seemed to have moved.",
"A tray arrived warm, but the room on its card was empty.",
"The old porter swore the hallway had grown longer since supper.",
"Someone had polished the door numbers until they shone like coins.",
"A train whistle sounded far below, and five guests looked up at once.",
"The reception clock gained a minute and lost an explanation.",
"Five keys lay on the counter, none of them where it belonged.",
"A note under the bell asked for the truth before breakfast.",
"The hotel cat sat by the lift, watching the guests as if counting them.",
"Supper ended with an empty chair and a very full ledger.",
"A draught turned the register to a page nobody remembered writing.",
"The manager kept her pencil ready. In this hotel, order was evidence.",
"Five footprints crossed the carpet and stopped at five different doors.",
"A suitcase clicked open by itself, or so its owner claimed.",
"The night staff trusted numbers more than memories, and with reason."]
CLOSINGS=[
"Place every guest and every object. The ledger allows only one ending.",
"No guessing is needed. The clues close every other door.",
"Find the one arrangement that keeps every statement true.",
"The hotel is endless. This little window of it is exact.",
"Work from the numbers, and the corridor will give up its secret.",
"One arrangement fits. Every other arrangement breaks a clue.",
"Let the room numbers speak before the guests do.",
"The truth is finite here, even if the hallway is not.",
"Cross out the impossible until one night remains.",
"The desk wants names, rooms and objects, in that order."]

def prime(n): return n>1 and all(n%d for d in range(2,int(n**.5)+1))
def label(v,part):
 if part==3: return f"{v.numerator}/{v.denominator}" if v.denominator>1 else str(v.numerator)
 if part==4: return f"{float(v):.3f}"
 return str(v.numerator)
def rooms_for(part,r):
 while True:
  if part==1: vals=sorted(r.sample(range(2,76),5)); vals=[Fraction(x) for x in vals]
  elif part==2:
   vals=sorted(r.sample(range(-36,0),2)+([0] if r.random()<.45 else [])+r.sample(range(2,42),5-2-(1 if r.random()<0 else 0)))
   vals=sorted(set(vals))
   if len(vals)!=5: continue
   vals=[Fraction(x) for x in vals]
  elif part==3:
   s=set()
   while len(s)<5:
    v=Fraction(r.randint(1,17),r.randint(2,9))
    if v.denominator>1 and v<5: s.add(v)
   vals=sorted(s)
  else:
   vals=sorted(Fraction(x,1000) for x in r.sample(range(37,982),5))
  if len(set(vals))==5: return vals

def props(v,part):
 p=[]
 if part in(1,2):
  n=v.numerator
  p += [('even',n%2==0),('odd',n%2!=0),('a multiple of 3',n%3==0),('a multiple of 5',n%5==0)]
  if part==1: p += [('prime',prime(n)),('below 20',n<20),('above 40',n>40),('a perfect square',int(n**.5)**2==n)]
  else: p += [('negative',n<0),('positive',n>0),('zero',n==0),('below -10',n<-10),('above 20',n>20)]
 elif part==3:
  p=[('less than 1',v<1),('greater than 1',v>1),('between 1 and 2',1<v<2),('greater than 2',v>2),
     ('written with an even denominator',v.denominator%2==0),('written with an odd denominator',v.denominator%2==1),
     ('written with a numerator above 7',v.numerator>7)]
 else:
  x=int(v*1000); d=[x//100,(x//10)%10,x%10]
  p=[('below 0.500',v<Fraction(1,2)),('above 0.500',v>Fraction(1,2)),('one with an even first decimal digit',d[0]%2==0),
     ('one with an odd first decimal digit',d[0]%2==1),('one with decimal digits adding to more than 12',sum(d)>12),
     ('one with decimal digits adding to less than 10',sum(d)<10),('one with a final digit above 6',d[2]>6)]
 return [a for a,b in p if b]

# states: room index per guest (perm), object index per guest (perm)
PERMS=list(itertools.permutations(range(5)))
STATES=[(a,b) for a in PERMS for b in PERMS]
def mask(fn):
 m=0
 for i,s in enumerate(STATES):
  if fn(*s): m|=1<<i
 return m

def make_case(n,part,r,used_titles):
 guests=r.sample(NAMES,5); objs=r.sample(OBJECTS,5); rooms=rooms_for(part,r)
 sol_r=tuple(r.sample(range(5),5)); sol_o=tuple(r.sample(range(5),5))
 target=r.randrange(5)
 clues=[] # text,mask,penalty,kind
 def add(t,fn,pen=0,kind='x'):
  if fn(sol_r,sol_o): clues.append((t,mask(fn),pen,kind))
 L=[label(v,part) for v in rooms]
 for g in range(5):
  for pr in props(rooms[sol_r[g]],part):
   add(f"{guests[g]}'s room number is {pr}.",lambda a,b,g=g,pr=pr: pr in props(rooms[a[g]],part),0,'prop')
  add(f"{guests[g]} is in Room {L[sol_r[g]]}.",lambda a,b,g=g: a[g]==sol_r[g],7,'direct')
  for x in range(5):
   if x!=sol_r[g]: add(f"{guests[g]} is not in Room {L[x]}.",lambda a,b,g=g,x=x: a[g]!=x,3,'not')
  add(f"{guests[g]} has {objs[sol_o[g]]}.",lambda a,b,g=g: b[g]==sol_o[g],6,'has')
 for g,h in itertools.combinations(range(5),2):
  lo,hi=(g,h) if rooms[sol_r[g]]<rooms[sol_r[h]] else (h,g)
  add(f"{guests[lo]}'s room number is smaller than {guests[hi]}'s.",lambda a,b,lo=lo,hi=hi: rooms[a[lo]]<rooms[a[hi]],0,'order')
  if abs(sol_r[g]-sol_r[h])==1:
   add(f"In the list of five rooms, {guests[g]} and {guests[h]} are neighbours.",lambda a,b,g=g,h=h: abs(a[g]-a[h])==1,0,'neigh')
  else:
   add(f"In the list of five rooms, {guests[g]} and {guests[h]} are not neighbours.",lambda a,b,g=g,h=h: abs(a[g]-a[h])!=1,2,'neigh')
 for o in range(5):
  holder=sol_o.index(o)
  for pr in props(rooms[sol_r[holder]],part):
   add(f"The room holding {objs[o]} has a number that is {pr}.",
       lambda a,b,o=o,pr=pr: pr in props(rooms[a[b.index(o)]],part),0,'oprop')
  for g in range(5):
   if g!=holder: add(f"{guests[g]} does not have {objs[o]}.",lambda a,b,g=g,o=o: b[g]!=o,3,'noto')
 # greedy unique, penalize direct
 cur=(1<<len(STATES))-1; chosen=[]; kinds={}
 pool=clues[:]; r.shuffle(pool)
 while bin(cur).count('1')>1:
  best=None
  for c in pool:
   if c in chosen: continue
   new=cur&c[1]; cnt=bin(new).count('1')
   if cnt==bin(cur).count('1') or cnt==0: continue
   score=cnt*(1+c[2]*.55+kinds.get(c[3],0)*.10)
   if best is None or score<best[0]: best=(score,c,new)
  _,c,cur=best; chosen.append(c); kinds[c[3]]=kinds.get(c[3],0)+1
 # prune redundant
 for c in chosen[:]:
  m=(1<<len(STATES))-1
  for d in chosen:
   if d is not c: m&=d[1]
  if bin(m).count('1')==1: chosen.remove(c)
 r.shuffle(chosen)
 while True:
  title=f"The {r.choice(TITLE_A)} {r.choice(TITLE_B)}"
  if title not in used_titles: used_titles.add(title); break
 holder=sol_o.index(target)
 hint=f"Start with {guests[holder]}: that guest's room number is {props(rooms[sol_r[holder]],part)[0]}, and the order clues do the rest."
 return dict(n=n,part=part,title=title,guests=guests,objects=objs,rooms=L,values=[str(v) for v in rooms],
  sol_r=list(sol_r),sol_o=list(sol_o),target=target,clues=[c[0] for c in chosen],hint=hint,
  opening=OPENINGS[(n*7+part)%len(OPENINGS)],incident=INCIDENTS[(n*3+part)%len(INCIDENTS)],
  closing=CLOSINGS[(n*5+part)%len(CLOSINGS)])

def verify(c):
 # re-derive by checking clue texts is hard; engine stores masks count during generation instead in main audit
 return True

if __name__=='__main__':
 used=set(); cases=[]
 # monkey check: regenerate masks not stored; make_case guarantees, but record count via chosen? We'll trust + independent text solver in audit.py
 for part in range(1,5):
  for i in range(20):
   n=len(cases)+1; cases.append(make_case(n,part,random.Random(9000+n*37),used)); print(n,len(cases[-1]['clues']))
 json.dump(cases,open('casos.json','w'),ensure_ascii=False,indent=1)
 print(len(cases),sum(len(c['clues']) for c in cases),min(len(c['clues']) for c in cases),max(len(c['clues']) for c in cases))
