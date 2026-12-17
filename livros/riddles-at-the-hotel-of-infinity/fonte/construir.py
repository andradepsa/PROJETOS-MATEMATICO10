import json,base64,html,random,pathlib
from PIL import Image
import motor
B=pathlib.Path(__file__).parent
cases=json.load(open(B/'casos.json'))
# author crop small
im=Image.open('/home/hatch/workspace/user/media_library/image/Generated_Image_August_29__2025_-_9_48PM.jpeg')
im.crop((40,0,600,760)).save(B/'autor.jpg',quality=88)
PH=base64.b64encode(open(B/'autor.jpg','rb').read()).decode()
def hotel(w=520,h=620,color='#222',accent='#777',doors=5,seed=0):
 s=[f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">']
 s.append(f'<path d="M70 {h-20} L150 70 L{w-150} 70 L{w-70} {h-20} Z" fill="none" stroke="{color}" stroke-width="3"/>')
 s.append(f'<path d="M130 70 L{w//2} 18 L{w-130} 70" fill="none" stroke="{color}" stroke-width="3"/><circle cx="{w//2}" cy="48" r="17" fill="none" stroke="{accent}" stroke-width="3"/><text x="{w//2}" y="56" text-anchor="middle" font-size="22" fill="{color}">∞</text>')
 for r in range(6):
  y=105+r*78; inset=42-r*3
  for c in range(doors):
   x=128+c*68
   lit=(r*3+c+seed)%4==0
   s.append(f'<rect x="{x}" y="{y}" width="48" height="62" rx="22" fill="{"#ddd" if lit else "none"}" stroke="{color}" stroke-width="2"/><line x1="{x+24}" y1="{y}" x2="{x+24}" y2="{y+62}" stroke="{accent}"/><circle cx="{x+38}" cy="{y+34}" r="3" fill="{color}"/>')
  s.append(f'<line x1="82" y1="{y+70}" x2="{w-82}" y2="{y+70}" stroke="{accent}"/>')
 s.append('</svg>'); return ''.join(s)
def key(color='#333'):
 return f'<svg viewBox="0 0 220 60"><circle cx="35" cy="30" r="22" fill="none" stroke="{color}" stroke-width="4"/><line x1="57" y1="30" x2="190" y2="30" stroke="{color}" stroke-width="5"/><path d="M160 30 v22 h18 v-22 M188 30 v16" fill="none" stroke="{color}" stroke-width="5"/></svg>'
CSS='''@page{size:7in 10in;margin:0}*{box-sizing:border-box}body{margin:0;font-family:"Noto Serif",Georgia,serif;color:#1c1c1c}
.page{width:7in;height:10in;position:relative;overflow:hidden;padding:.58in .62in .8in;page-break-after:always;background:white}
.folio{position:absolute;bottom:.45in;left:0;right:0;text-align:center;font:10pt "Noto Sans";color:#555}
.kick{font:700 9.5pt "Noto Sans";letter-spacing:.22em;text-transform:uppercase;color:#555}
h1{font-size:34pt;line-height:1.08;margin:.15in 0}h2{font-size:23pt;line-height:1.12;margin:.1in 0 .18in}h3{font-size:14pt;margin:.18in 0 .08in}
p{font-size:11.5pt;line-height:1.55;margin:.09in 0}.small{font-size:10.5pt}.center{text-align:center}
.rule{border-top:2px solid #222;border-bottom:1px solid #888;height:5px;margin:.16in 0}
ol{font-size:12.5pt;line-height:1.47;padding-left:.28in;margin:.08in 0}li{margin:.08in 0}
table{border-collapse:collapse;width:100%}th,td{border:1.4px solid #333;padding:.07in;font-size:10.5pt}
.grid td{height:.72in}.grid th{background:#e7e7e7;font-family:"Noto Sans";font-size:9.5pt;letter-spacing:.06em}
.notes div{border-bottom:1px solid #aaa;height:.34in}.art svg{width:100%;height:auto}
.tag{display:inline-block;border:1.5px solid #333;border-radius:20px;padding:.04in .12in;margin:.03in;font:10.5pt "Noto Sans"}
'''
pages=[]
def pg(x,folio=True): pages.append((x,folio))
# front 13
pg(f'<div class="center" style="margin-top:2.4in"><div class="kick">Riddles at the</div><h1>Hotel of<br>Infinity</h1><div style="width:2in;margin:.3in auto">{key()}</div></div>',False)
pg(f'<div class="art" style="margin-top:.2in">{hotel(seed=2)}</div><p class="center small"><i>Every room taken. Still, the desk rings the bell.</i></p>',False)
pg(f'<div class="center" style="margin-top:1in"><div class="kick">80 logic mysteries</div><h1>Riddles at the<br>Hotel of Infinity</h1><p><i>Natural numbers, integers, fractions, decimals,<br>and the guests no list can hold</i></p><div style="width:2.2in;margin:.35in auto">{key()}</div><p style="font:700 13pt Noto Sans;letter-spacing:.12em">PAULO SÉRGIO DE ANDRADE</p></div>',False)
pg('''<div style="margin-top:5.8in"><p class="small">Riddles at the Hotel of Infinity</p><p class="small">Copyright © 2026 PAULO SÉRGIO DE ANDRADE</p><p class="small">Original cases, text and artwork created for this book with artificial intelligence under the author's direction. Every case was checked by an exhaustive computer solver for exactly one solution.</p><p class="small">This is a work of fiction built around real mathematics. The hotel is imaginary. The number sets are not.</p></div>''',False)
pg('''<div class="kick">Contents</div><h2>The desk register</h2><div class="rule"></div>
<p>Welcome to a full hotel <span style="float:right">6</span></p><p>How to solve a case <span style="float:right">7</span></p><p>Two famous moves <span style="float:right">8</span></p><p>A map of the number sets <span style="float:right">9</span></p><p>A worked case <span style="float:right">10</span></p>
<p><b>I. The Counting Corridor</b> <span style="float:right">14</span></p><p><b>II. Below Zero</b> <span style="float:right">56</span></p><p><b>III. The Fraction Floors</b> <span style="float:right">98</span></p><p><b>IV. The Decimal Suites</b> <span style="float:right">140</span></p>
<p>Hints <span style="float:right">182</span></p><p>Complete solutions <span style="float:right">199</span></p><p>The guest no list can hold <span style="float:right">240</span></p>''')
pg('''<div class="kick">Welcome</div><h2>A full hotel, with room to spare</h2><div class="rule"></div>
<p>Imagine a hotel with a room for every counting number: 1, 2, 3, and on without end. Every room is taken. Then one more guest arrives.</p>
<p>In a finite hotel, the answer is no. Here, the manager asks each guest to move from room <i>n</i> to room <i>n</i> + 1. Nobody is turned out, because there is no last room. Room 1 becomes free.</p>
<p>David Hilbert used this picture in the 1920s to show how an infinite set can match a proper part of itself. This book turns that picture into eighty small mysteries. Each case shows a finite window of the hotel: five guests, five room numbers and five objects. The mathematics around the cases is real, and the limits are stated plainly.</p>
<p>You do not need a mathematics degree. You need a pencil, patience, and a dislike of guessing.</p>''')
pg('''<div class="kick">How to solve</div><h2>Five guests. One ending.</h2><div class="rule"></div>
<ol><li>Read the five room numbers first. Mark which are even, prime, negative, fractional or decimal, as the case requires.</li>
<li>Use the number clues to cross out rooms.</li><li>Add the order and neighbour clues. Neighbours means next to each other in the list of five rooms printed for that case.</li>
<li>Place the objects last, unless an object clue opens the case sooner.</li><li>Check every clue. Exactly one arrangement survives.</li></ol>
<p>Hints begin on page 182. Complete solutions begin on page 199. A hint points to a door. It does not open it for you.</p>''')
pg(f'''<div class="kick">Two famous moves</div><h2>Shift, then double</h2><div class="rule"></div>
<h3>One new guest</h3><p>Move every guest from <i>n</i> to <i>n</i> + 1. Room 1 opens.</p>
<p class="center" style="font-size:15pt">1 → 2 &nbsp; 2 → 3 &nbsp; 3 → 4 &nbsp; 4 → 5 &nbsp; ...</p>
<h3>Endlessly many new guests</h3><p>Move every guest from <i>n</i> to 2<i>n</i>. The old guests take the even rooms. Every odd room is free.</p>
<p class="center" style="font-size:15pt">1 → 2 &nbsp; 2 → 4 &nbsp; 3 → 6 &nbsp; 4 → 8 &nbsp; ...</p>
<p>These are not tricks with words. They are exact pairings. Nobody shares, nobody vanishes, and no room is used twice.</p><div style="width:3in;margin:.3in auto">{key()}</div>''')
pg('''<div class="kick">A map</div><h2>The number sets in this hotel</h2><div class="rule"></div>
<table><tr><th>Wing</th><th>Numbers</th><th>Can they be listed?</th></tr>
<tr><td>Counting Corridor</td><td>1, 2, 3, ...</td><td>Yes</td></tr>
<tr><td>Below Zero</td><td>..., -2, -1, 0, 1, 2, ...</td><td>Yes</td></tr>
<tr><td>Fraction Floors</td><td>fractions such as 3/4 and 7/5</td><td>Yes, by diagonals</td></tr>
<tr><td>Decimal Suites</td><td>finite decimal cards in each case</td><td>Each case, yes</td></tr>
<tr><td>All real numbers</td><td>every point on the number line</td><td>No</td></tr></table>
<p>That last line matters. This hotel can be renumbered in surprising ways, but no list of rooms 1, 2, 3, ... contains every real number. Cantor proved it. The end of the book shows why.</p>''')
ex=motor.make_case(0,1,random.Random(4242),set())
def case_left(c,label):
 return f'''<div class="kick">{label}</div><h2>{c['title']}</h2><div class="rule"></div>
<p>{c['opening']} Tonight, {c['objects'][c['target']]} {c['incident']}.</p>
<p><b>Rooms:</b> {''.join(f'<span class="tag">{x}</span>' for x in c['rooms'])}</p>
<p><b>Guests:</b> {', '.join(c['guests'])}.</p><p><b>Objects:</b> {', '.join(c['objects'])}.</p>
<ol>{''.join(f'<li>{html.escape(x)}</li>' for x in c['clues'])}</ol><p><i>{c['closing']}</i></p><div style=\"width:1.3in;margin:.14in auto 0\">{key()}</div>'''
def grid(c,solved=False):
 rows=''
 for i,r in enumerate(c['rooms']):
  g=c['sol_r'].index(i) if solved else None
  rows+=f"<tr><td><b>{r}</b></td><td>{c['guests'][g] if solved else ''}</td><td>{c['objects'][c['sol_o'][g]] if solved else ''}</td></tr>"
 return f'<table class="grid"><tr><th>ROOM</th><th>GUEST</th><th>OBJECT</th></tr>{rows}</table>'
pg(case_left(ex,'A worked case'))
holder=ex['sol_o'].index(ex['target'])
pg(f'''<div class="kick">Worked case</div><h2>How the ledger closes</h2>{grid(ex,True)}
<p>Begin with the number clues, since they cut the room list fastest. Then use order and neighbours to fix the guests. The object clues finish the last column.</p>
<p>Here, <b>{ex['guests'][holder]}</b> has {ex['objects'][ex['target']]}, in Room {ex['rooms'][ex['sol_r'][holder]]}. Check the table against every clue on the facing page. That final check is part of the pleasure.</p>''')
pg('''<div class="kick">Before you begin</div><h2>Notes from the night desk</h2><div class="rule"></div>
<p>Room numbers are compared as numbers, not as words. Room -12 is smaller than Room -3. Room 7/5 is greater than Room 4/3. Room 0.090 is smaller than Room 0.120.</p>
<p>A fraction is read in its printed, reduced form when a clue mentions its numerator or denominator.</p>
<p>The five rooms in a case are a window, not the whole hotel. Outside the window, the corridor goes on.</p>
<p>If a case resists, take the hint and return. The desk will still be open.</p>''')
pg(f'<div class="art" style="margin-top:.5in">{hotel(seed=5)}</div><p class="center"><i>The first corridor is waiting.</i></p>',False)
PARTS=[("I","The Counting Corridor","Rooms 1, 2, 3, and on","The counting numbers look simple until a full hotel makes room. In this wing the clues use parity, primes, squares and multiples. Behind the cases sits one exact idea: an endless list can shift and still be the same size."),
("II","Below Zero","A wing for the integers","The integers add zero and the negatives, yet they can still be listed: 0, 1, -1, 2, -2, and on. Our fictional basement uses those numbers as doors. Watch the order. Below zero, larger digits can mean smaller rooms."),
("III","The Fraction Floors","Between any two doors, another","Fractions crowd the number line. Between any two, there is another. Even so, the rationals can be listed by walking diagonals and skipping repeats. These cases use reduced fractions, so numerator and denominator clues mean exactly what they say."),
("IV","The Decimal Suites","Cards from a larger infinity","Each case here uses five finite decimal cards, so each puzzle has one exact answer. Do not mistake the cards for all real numbers. The reals are larger than any list, as the final pages show.")]
for pi,(num,title,sub,text) in enumerate(PARTS,1):
 pg(f'<div class="center" style="margin-top:1.2in"><div class="kick">Part {num}</div><h1>{title}</h1><p><i>{sub}</i></p><div class="art" style="width:3.4in;margin:.25in auto">{hotel(520,430,seed=pi)}</div></div>',False)
 pg(f'<div class="kick">Part {num}</div><h2>{title}</h2><div class="rule"></div><p>{text}</p><p>Twenty cases follow. Each one is a finite window, checked for exactly one solution.</p><div style="width:2.4in;margin:.5in auto">{key()}</div>')
 for c in [x for x in cases if x['part']==pi]:
  pg(case_left(c,f"Case {c['n']} · Part {num}"))
  pg(f'''<div class="kick">Case {c['n']} · Ledger</div><h2>{c['title']}</h2>{grid(c)}
<p style="margin-top:.18in"><b>Who has {c['objects'][c['target']]}?</b> ________________________________</p>
<h3>Notes</h3><div class="notes">{'<div></div>'*7}</div>''')
pg(f'<div class="center" style="margin-top:2in"><div class="kick">Hints</div><h1>A knock,<br>not an answer</h1><div style="width:2in;margin:.3in auto">{key()}</div></div>',False)
for i in range(0,80,5):
 pg('<div class="kick">Hints</div><h2>Cases %d to %d</h2><div class="rule"></div>'%(i+1,i+5)+''.join(f"<h3>Case {c['n']}. {c['title']}</h3><p>{c['hint']}</p>" for c in cases[i:i+5]))
pg(f'<div class="center" style="margin-top:2in"><div class="kick">Complete solutions</div><h1>The register,<br>opened</h1><div style="width:2in;margin:.3in auto">{key()}</div></div>',False)
for i in range(0,80,2):
 x=''
 for c in cases[i:i+2]:
  h=c['sol_o'].index(c['target'])
  rows=''.join(f"<tr><td>{r}</td><td>{c['guests'][c['sol_r'].index(j)]}</td><td>{c['objects'][c['sol_o'][c['sol_r'].index(j)]]}</td></tr>" for j,r in enumerate(c['rooms']))
  x+=f"<h3>Case {c['n']}. {c['title']}</h3><table><tr><th>Room</th><th>Guest</th><th>Object</th></tr>{rows}</table><p class='small'><b>{c['guests'][h]}</b> has {c['objects'][c['target']]}. This is the only arrangement satisfying every clue.</p>"
 pg(x)
pg('''<div class="kick">The limit</div><h2>The guest no list can hold</h2><div class="rule"></div>
<p>Suppose someone claims to have listed every real number between 0 and 1, one for each counting number. Write the list as endless decimals.</p>
<p>Now build a new decimal. Look at the first digit of the first number, the second digit of the second, the third of the third, and so on. Change each diagonal digit by a fixed safe rule, for example write 5 unless the diagonal digit is 5, in which case write 4.</p>
<p>The new number differs from the first listed number in the first place, from the second in the second place, and from every listed number somewhere. It was never on the list.</p>''')
pg('''<div class="kick">Cantor's diagonal</div><h2>Why the hotel stops</h2><div class="rule"></div>
<p>That is Cantor's diagonal argument. It does not say infinity is vague. It says infinities have sizes, and the reals are larger than the counting numbers.</p>
<p>The naturals, integers and rationals can be listed. The reals cannot. A hotel with rooms 1, 2, 3, ... is a picture of countable infinity, not of every infinity.</p>
<p>That is the honest end of the corridor: a door the hotel cannot number, and a proof that explains why.</p>''')
for a,b in [(1,40),(41,80)]:
 pg(f'<div class="kick">Detective register</div><h2>Cases {a} to {b}</h2><div class="notes">'+''.join(f'<div><span class="small">{n}.</span></div>' for n in range(a,b+1,2))+'</div><p class="small">Mark the cases you solved without a hint.</p>')
pg(f'''<div class="kick">About the author</div><h2>PAULO SÉRGIO DE ANDRADE</h2>
<img src="data:image/jpeg;base64,{PH}" style="width:1.55in;float:left;margin:0 .25in .15in 0">
<p>Paulo Sérgio de Andrade is a Brazilian mathematician, teacher and creator of Matemático 10. His work brings serious mathematics to readers who may have met it first as a locked door.</p>
<p>This book began with his idea: take the deduction of a logic mystery and join it to Hilbert's hotel and the number sets, without hiding where countable infinity ends.</p>''')
pg('''<div style="margin-top:4in"><div class="kick">Colophon</div><p>Set in Noto Serif and Noto Sans. Original vector artwork. Cases generated from their solutions and checked by exhaustive search: every printed case has exactly one arrangement satisfying all its clues.</p><p>Mathematical background: standard results on countable sets and Cantor's diagonal argument, presented in the author's own words for general readers.</p></div>''')
pg(f'<div class="art" style="margin-top:.4in">{hotel(seed=9)}</div><p class="center"><i>Room 1 is free. It always can be.</i></p>',False)
assert len(pages)==246,len(pages)
out='<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'
for i,(x,f) in enumerate(pages,1):
 out+=f'<section class="page">{x}'+(f'<div class="folio">{i}</div>' if f else '')+'</section>'
open(B/'miolo.html','w').write(out); print(len(pages),'pages')
