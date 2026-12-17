import json,sys
sys.path.insert(0,'motor')
from motor import solutions
from concurrent.futures import ProcessPoolExecutor
C=json.load(open('motor/casos.json'))
def v(c):
 s=solutions(len(c['cats']),[tuple(x) for x in c['clues']],2)
 return c['n'],len(s),s[0]==tuple(tuple(x) for x in c['target']) if s else False
with ProcessPoolExecutor(4) as e:r=list(e.map(v,C))
print('cases',len(r),'unique',sum(x[1]==1 and x[2] for x in r),'fail',[x for x in r if not(x[1]==1 and x[2])])
print('clues',sum(len(c['clues']) for c in C[1:]),'min',min(len(c['clues']) for c in C[1:]),'max',max(len(c['clues']) for c in C[1:]))
