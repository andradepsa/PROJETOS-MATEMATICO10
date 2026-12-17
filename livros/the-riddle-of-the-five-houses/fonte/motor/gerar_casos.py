import json,random
from concurrent.futures import ProcessPoolExecutor
from dados import *
from motor import generate,solutions
def make(n):
 # n 0 tutorial, 1..100 cases
 idx=n; title,street,victim,hook=CASES[idx]
 tier=1 if n<=20 else 2 if n<=50 else 3 if n<=80 else 4
 ncats=4 if tier<=2 else 5
 rng=random.Random(7000+n)
 names=rng.sample(NAMES,5)
 cats=[("Resident",names),("Door",DOORS[n%4][:]),("Drink",DRINKS[(n//2)%4][:]),("Keepsake",OBJECTS[n%10][:])]
 if ncats==5:cats.append(("Companion",ANIMALS[n%4][:]))
 for _,v in cats[1:]:rng.shuffle(v)
 killer_pos=rng.randrange(5)
 target,clues,types=generate(20000+n*17,ncats,tier,killer_pos=killer_pos)
 def item_at(c,p):return cats[c][1][[i for i,x in enumerate(target[c]) if x==p][0]]
 grid=[[item_at(c,p) for p in range(5)] for c in range(ncats)]
 return dict(n=n,title=title,street=street,victim=victim,hook=hook,tier=tier,cats=cats,target=target,clues=clues,types=types,killer_pos=killer_pos,killer=grid[0][killer_pos],object=grid[3][killer_pos],grid=grid)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as e: cases=list(e.map(make,range(101)))
 json.dump(cases,open('casos.json','w'),ensure_ascii=False,indent=1)
 print(len(cases),[(c['n'],len(c['clues']),c['types']) for c in cases[::25]])
