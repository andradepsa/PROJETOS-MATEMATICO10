import itertools, random, json
PERMS=list(itertools.permutations(range(5)))
# assignment[cat][item]=position ; clue=(type,catA,itemA,catB,itemB/value)
def holds(clue,a):
 t,ca,ia,cb,ib=clue
 if ca not in a: return True
 pa=a[ca][ia]
 if t=='fixed': return pa==ib
 if cb not in a: return True
 pb=a[cb][ib]
 return {'same':pa==pb,'next':abs(pa-pb)==1,'immleft':pa+1==pb,'left':pa<pb}[t]
def solutions(ncats,clues,limit=2,exclude=None):
 out=[]; a={}
 # order categories by clue involvement
 order=sorted(range(ncats),key=lambda c:-sum(c in (x[1],x[3]) for x in clues))
 def rec(k):
  if len(out)>=limit:return
  if k==ncats:
   s=tuple(a[c] for c in range(ncats))
   if s!=exclude: out.append(s)
   return
  c=order[k]
  for p in PERMS:
   a[c]=p
   if all(holds(x,a) for x in clues if c in (x[1],x[3])): rec(k+1)
   del a[c]
   if len(out)>=limit:return
 rec(0); return out
def pool(target,rng,tier,killer_cat=3):
 n=len(target); clues=[]
 def pos(c,i):return target[c][i]
 for c in range(n):
  for i in range(5): clues.append(('fixed',c,i,-1,pos(c,i)))
 for ca in range(n):
  for cb in range(n):
   if ca==cb: continue
   for ia in range(5):
    for ib in range(5):
     pa,pb=pos(ca,ia),pos(cb,ib)
     if pa==pb and ca<cb: clues.append(('same',ca,ia,cb,ib))
     if abs(pa-pb)==1 and (ca,ia)<(cb,ib): clues.append(('next',ca,ia,cb,ib))
     if pa+1==pb: clues.append(('immleft',ca,ia,cb,ib))
     if pa<pb: clues.append(('left',ca,ia,cb,ib))
 # forbid direct resident-keepsake same for killer (resident item at killer pos handled by caller via banned)
 rng.shuffle(clues)
 w={'fixed':0,'same':1,'immleft':2,'next':3,'left':4} if tier<=2 else {'next':0,'immleft':1,'left':2,'same':3,'fixed':4}
 clues.sort(key=lambda x:w[x[0]]+rng.random()*1.6)
 return clues
def generate(seed,ncats,tier,banned_same=None,killer_pos=None):
 rng=random.Random(seed)
 target=tuple(tuple(rng.sample(range(5),5)) for _ in range(ncats))
 if killer_pos is not None:
  ri=[i for i,p in enumerate(target[0]) if p==killer_pos][0]; oi=[i for i,p in enumerate(target[3]) if p==killer_pos][0]
  banned_same={(0,ri),(3,oi)}
 clues_pool=pool(target,rng,tier)
 if banned_same:
  clues_pool=[c for c in clues_pool if not(c[0]=='same' and { (c[1],c[2]),(c[3],c[4])}==banned_same)]
 # seed: a few anchors
 clues=[]
 seeds=[c for c in clues_pool if c[0]=='fixed'][:2 if tier<4 else 1]
 clues+=seeds
 while True:
  alt=solutions(ncats,clues,limit=1,exclude=target)
  if not alt: break
  alt=alt[0]; ad={c:alt[c] for c in range(ncats)}
  cand=[c for c in clues_pool if c not in clues and not holds(c,ad)]
  if not cand: raise RuntimeError('no distinguishing clue')
  props={1:{'fixed':.25,'same':.35,'next':.15,'immleft':.15,'left':.10},2:{'fixed':.15,'same':.30,'next':.20,'immleft':.20,'left':.15},3:{'fixed':.08,'same':.22,'next':.30,'immleft':.20,'left':.20},4:{'fixed':.05,'same':.15,'next':.35,'immleft':.20,'left':.25}}[tier]
  counts={t:sum(c[0]==t for c in clues) for t in props}
  cand.sort(key=lambda c:(counts[c[0]]+1)/props[c[0]])
  clues.append(cand[0])
 # prune redundant (keep support in tier1)
 keep_extra=2 if tier==1 else 0; removed=0
 for c in list(clues):
  trial=[x for x in clues if x!=c]
  if len(solutions(ncats,trial,2))==1:
   if keep_extra>0 and c[0] in ('fixed','same'): keep_extra-=1; continue
   clues=trial; removed+=1
 assert solutions(ncats,clues,2)==[target]
 rng.shuffle(clues)
 types={}
 for c in clues:types[c[0]]=types.get(c[0],0)+1
 return target,clues,types
if __name__=='__main__':
 for tier,n in [(1,4),(2,4),(3,5),(4,5)]:
  t,c,ty=generate(100+tier,n,tier); print(tier,len(c),ty)
