import json,html,pathlib,base64,math
B=pathlib.Path(__file__).parent
C=json.load(open(B/'casos-1-60.json'))+json.load(open(B/'casos-61-120.json'))
T=json.load(open(B/'textos.json'))
assert len(C)==120
E=html.escape
def art(seed=0,w=520,h=400,dark='#222',mid='#777'):
 s=[f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
 # domino strip + abstract arcs, no numbers/spiral poster
 for r in range(4):
  y=50+r*82
  for c in range(6):
   x=45+c*74+((r%2)*18); vert=(r+c+seed)%3==0
   if vert: s.append(f'<rect x="{x}" y="{y-18}" width="34" height="70" rx="5" fill="none" stroke="{dark}" stroke-width="2.5"/><line x1="{x}" y1="{y+17}" x2="{x+34}" y2="{y+17}" stroke="{mid}" stroke-width="1.5"/>')
   else: s.append(f'<rect x="{x}" y="{y}" width="68" height="34" rx="5" fill="{"#ddd" if (r*2+c+seed)%5==0 else "none"}" stroke="{dark}" stroke-width="2.5"/><line x1="{x+34}" y1="{y}" x2="{x+34}" y2="{y+34}" stroke="{mid}" stroke-width="1.5"/>')
   s.append(f'<circle cx="{x+17}" cy="{y+17}" r="3.5" fill="{dark}"/>')
 for i,r in enumerate([55,90,130]):
  s.append(f'<path d="M {w//2-r} {h-28} A {r} {r} 0 0 1 {w//2+r} {h-28}" fill="none" stroke="{mid}" stroke-width="1.6"/>')
 s.append('</svg>');return ''.join(s)
CSS='''@page{size:7in 10in;margin:0}*{box-sizing:border-box}body{margin:0;font-family:"Noto Serif",Georgia,serif;color:#1c1c1c}
.page{width:7in;height:10in;position:relative;overflow:hidden;page-break-after:always;padding:.62in .55in 1.02in .75in}
.page.even{padding:.62in .75in 1.02in .55in}
.folio{position:absolute;bottom:.7in;left:0;right:0;text-align:center;font:10pt "Noto Sans";color:#555}
.kick{font:700 9.5pt "Noto Sans";letter-spacing:.2em;text-transform:uppercase;color:#555}
h1{font-size:32pt;line-height:1.1;margin:.15in 0}h2{font-size:22pt;line-height:1.14;margin:.1in 0 .16in}h3{font-size:13.5pt;margin:.16in 0 .06in}
p{font-size:11.5pt;line-height:1.52;margin:.085in 0}.small{font-size:10.5pt}.center{text-align:center}
.rule{border-top:2px solid #222;border-bottom:1px solid #888;height:5px;margin:.14in 0}
.data{border:1.5px solid #333;padding:.14in .18in;margin:.16in 0}.data p{font-size:11.5pt;margin:.06in 0}
table{border-collapse:collapse;width:100%}th,td{border:1.3px solid #333;padding:.06in;font-size:10.5pt}
.grid td{height:.62in}.grid th{background:#e7e7e7;font-family:"Noto Sans";font-size:9.5pt}
.notes div{border-bottom:1px solid #aaa;height:.36in}.art svg{width:100%;height:auto}
.src p{font-size:9.8pt;line-height:1.38;margin:.07in 0;padding-left:.18in;text-indent:-.18in}
'''
pages=[]
def pg(x,folio=True):pages.append((x,folio))
def textpage(kick,o):
 return f'<div class="kick">{kick}</div><h2>{E(o["title"])}</h2><div class="rule"></div>'+''.join(f'<p>{E(p)}</p>' for p in o['paragraphs'])
pg('<div class="center" style="margin-top:1.5in"><div class="kick">120 logic puzzles and one secret sequence</div><h1>The Hidden<br>Mathematics<br>of the Universe</h1><div class="art" style="width:3.2in;margin:.3in auto">'+art(1,520,400)+'</div><p style="font:700 13pt Noto Sans;letter-spacing:.1em">PAULO SÉRGIO DE ANDRADE</p></div>',False)
pg('<div style="margin-top:5.6in"><p class="small">The Hidden Mathematics of the Universe</p><p class="small">120 Logic Puzzles and One Secret Sequence</p><p class="small">Copyright © 2026 PAULO SÉRGIO DE ANDRADE</p><p class="small">Original cases, text and artwork created for this book with artificial intelligence under the author\'s direction. Every case was checked by computer from its printed facts: enumeration, recomputation, or discrete options with one survivor.</p><p class="small">Measured claims state their endpoints and tolerance. Myths are tried, never sold as facts.</p></div>',False)
pg('<div class="art" style="margin-top:1in">'+art(3,520,560)+'</div><p class="center"><i>One sequence. No name, until the end.</i></p>',False)
parts=[o['title'] for o in T['part_openers']]; starts=[14,56,98,140,182,224]
pg('<div class="kick">Contents</div><h2>What is in the register</h2><div class="rule"></div>'+''.join(f'<p>{E(a)} <span style="float:right">{b}</span></p>' for a,b in [('How to play',5),('The secret, declared',6),('Rules of measurement',7),('A training case',8),('A map of the six parts',11),('Your register',12)]+[(parts[i],starts[i]) for i in range(6)]+[('Hints',266),('Solutions',290),('The revelation',350),('The register, checked',388),('Sources',394),('About the author',398)]))
pg(textpage('How to play',T['how_to_play']));pg(textpage('The contract',T['secret_contract']));pg(textpage('Measurement',T['measurement_rules']))
ex=T['example']
def case_left(c,label):
 calc='<p class="kick">Calculator welcome</p>' if c.get('calc') else ''
 return f'<div class="kick">{label}</div><h2>{E(c["title"])}</h2><div class="rule"></div><p>{E(c["intro"])}</p><div class="data">'+''.join(f'<p>{E(d)}</p>' for d in c['data'])+f'</div><p><b>{E(c["question"])}</b></p>{calc}<h3 style="margin-top:.35in">First moves</h3><div class="notes">'+'<div></div>'*7+'</div>'
pg(case_left(ex,'A training case'))
pg('<div class="kick">Training case · Worksheet</div><h2>'+E(ex['title'])+'</h2><table class="grid"><tr><th>STEP</th><th>WORK</th><th>CHECK</th></tr>'+'<tr><td></td><td></td><td></td></tr>'*5+'</table><p style="margin-top:.2in"><b>Answer:</b> ________________________________</p><h3>Notes</h3><div class="notes">'+'<div></div>'*6+'</div>')
pg('<div class="kick">Training case</div><h2>How the lamps close</h2><div class="rule"></div><p><b>'+E(ex['answer'])+'.</b></p>'+''.join(f'<p>{E(p)}</p>' for p in ex['explanation']))
pg(textpage('The map',T['map']))
for a,b in [(1,15),(16,30)]:
 pg(f'<div class="kick">Your register</div><h2>Terms {a} to {b}</h2><p>Write each term only when a case has forced it. Keep discoveries below the table.</p><table class="grid"><tr><th>POSITION</th><th>TERM</th><th>WHERE YOU PROVED IT</th></tr>'+''.join(f'<tr><td>{n}</td><td></td><td></td></tr>' for n in range(a,b+1,2))+'</table><h3>Discoveries</h3><div class="notes">'+'<div></div>'*4+'</div>')
assert len(pages)==13,len(pages)
for pi,o in enumerate(T['part_openers'],1):
 pg(f'<div class="center" style="margin-top:1.1in"><div class="kick">Part {pi} of six</div><h1>{E(o["title"].split(": ",1)[-1])}</h1><div class="art" style="width:3.6in;margin:.3in auto">{art(pi+2,520,360)}</div></div>',False)
 pg(f'<div class="kick">{E(o["title"])}</div><h2>Twenty cases</h2><div class="rule"></div><p>{E(o["text"])}</p><p>Difficulty rises inside this part, then the next part lets you breathe.</p>')
 for c in [x for x in C if x['part']==pi]:
  pg(case_left(c,f'Case {c["n"]} · Part {pi}'))
  pg(f'<div class="kick">Case {c["n"]} · Worksheet</div><h2>{E(c["title"])}</h2><table class="grid"><tr><th>STEP</th><th>WORK</th><th>CHECK</th></tr>'+'<tr><td></td><td></td><td></td></tr>'*5+f'</table><p style="margin-top:.2in"><b>Answer:</b> ________________________________</p><h3>Notes</h3><div class="notes">'+'<div></div>'*6+'</div>')
assert len(pages)==265,len(pages)
for i in range(0,120,5):
 head='<div class="kick">Hints</div><h2>Cases %d to %d</h2><div class="rule"></div>'%(i+1,i+5)
 if i==0:head+='<p><i>A hint points. A solution read early can give the game away, so come here first.</i></p>'
 pg(head+''.join(f'<h3>Case {c["n"]}. {E(c["title"])}</h3><p>{E(c["hint"])}</p>' for c in C[i:i+5]))
for i in range(0,120,2):
 x='<div class="kick">Solutions</div>' if i%20==0 else ''
 for c in C[i:i+2]:x+=f'<h3>Case {c["n"]}. {E(c["title"])}</h3><p><b>{E(c["answer"])}.</b></p><p>{E(c["solution"])}</p><p class="small">Checked by {c["proof"]} from the printed facts.</p>'
 pg(x)
assert len(pages)==349,len(pages)
for r in T['revelation']:
 x='<div class="kick">The revelation</div>'
 if r.get('heading'):x+=f'<h2>{E(r["heading"])}</h2><div class="rule"></div>'
 x+=''.join(f'<p>{E(p)}</p>' for p in r['paragraphs'])
 pg(x)
# register checked + index 388-393
F=[1,1]
for i in range(28):F.append(F[-1]+F[-2])
for a in range(0,30,15):
 pg('<div class="kick">The register, checked</div><h2>Terms %d to %d</h2><table>'%(a+1,a+15)+''.join(f'<tr><td>{a+i+1}</td><td>{F[a+i]}</td></tr>' for i in range(15))+'</table>')
for i in range(0,120,30):
 pg('<div class="kick">Index of cases</div><h2>Cases %d to %d</h2>'%(i+1,i+30)+''.join(f'<p class="small" style="margin:.03in 0">{c["n"]}. {E(c["title"])}</p>' for c in C[i:i+30]))
src=T['sources']; per=(len(src)+3)//4
for i in range(4):pg('<div class="kick">Sources</div><h2>Where the facts came from</h2><div class="src">'+''.join(f'<p>{E(s)}</p>' for s in src[i*per:(i+1)*per])+'</div>')
photo=pathlib.Path.home()/'workspace/goals/riddles-at-the-hotel-of-infinity-livro-de-enigmas/hidden_files/autor.jpg'
img=''
if photo.exists():img=f'<img src="data:image/jpeg;base64,{base64.b64encode(photo.read_bytes()).decode()}" style="width:1.5in;float:left;margin:0 .25in .15in 0">'
pg('<div class="kick">About the author</div><h2>PAULO SÉRGIO DE ANDRADE</h2>'+img+''.join(f'<p>{E(p)}</p>' for p in (T['about_author'] if isinstance(T['about_author'],list) else [T['about_author']])))
pg('<div class="art" style="margin-top:.8in">'+art(9,520,560)+'</div><p class="center"><i>The register is yours now.</i></p>',False)
pg('<div class="center" style="margin-top:3in"><div class="kick">The Hidden Mathematics of the Universe</div><p>120 cases. One secret sequence.<br>Checked, measured, and named only at the end.</p></div>',False)
assert len(pages)==400,len(pages)
out='<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'
for i,(x,f) in enumerate(pages,1):
 out+=f'<section class="page{" even" if i%2==0 else ""}">{x}'+(f'<div class="folio">{i}</div>' if f else '')+'</section>'
open(B/'miolo.html','w').write(out);print(400)
