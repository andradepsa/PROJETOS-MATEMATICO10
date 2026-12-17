def hatch(x,y,w,h,n=10,vertical=False,op=.35):
 s=''
 for i in range(n):
  if vertical:s+=f'<line x1="{x+i*w/max(n-1,1):.1f}" y1="{y}" x2="{x+i*w/max(n-1,1)-6:.1f}" y2="{y+h}" stroke="#222" stroke-width="1" opacity="{op}"/>'
  else:s+=f'<line x1="{x}" y1="{y+i*h/max(n-1,1):.1f}" x2="{x+w}" y2="{y+i*h/max(n-1,1)-4:.1f}" stroke="#222" stroke-width="1" opacity="{op}"/>'
 return s
def house(x,y,w,h,i,color=False):
 cols=['#315f7d','#8c3b34','#c79a3b','#4d6b4f','#6b4a73']; body=cols[i%5] if color else ['#e7e7e7','#d8d8d8','#efefef','#d0d0d0','#e2e2e2'][i%5]
 roof='#26313d' if color else '#2b2b2b'; door=cols[(i+2)%5] if color else '#333'
 s=f'<g stroke="#1d1d1d" stroke-width="2.4" stroke-linejoin="round">'
 s+=f'<rect x="{x+w*.68}" y="{y-h*.18}" width="{w*.13}" height="{h*.28}" fill="#777"/>'
 s+=f'<path d="M{x-8} {y+8} L{x+w/2} {y-h*.28} L{x+w+8} {y+8} Z" fill="{roof}"/>'
 for k in range(7):s+=f'<path d="M{x+6+k*w/7:.0f} {y+4} L{x+w/2} {y-h*.25}" stroke="#fff" stroke-width="1" opacity=".28" fill="none"/>'
 s+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{body}"/>'
 s+=hatch(x+4,y+h*.55,w-8,h*.4,7,op=.16)
 # windows
 for wx in [.13,.62]:
  for wy in [.13,.42]:
   s+=f'<rect x="{x+w*wx}" y="{y+h*wy}" width="{w*.24}" height="{h*.2}" fill="{'#f4c95d' if color else '#d9d9d9'}" />'
   s+=f'<path d="M{x+w*(wx+.12)} {y+h*wy} V{y+h*(wy+.2)} M{x+w*wx} {y+h*(wy+.1)} H{x+w*(wx+.24)}" stroke-width="1.6"/>'
 s+=f'<path d="M{x+w*.4} {y+h} V{y+h*.7} Q{x+w*.5} {y+h*.62} {x+w*.6} {y+h*.7} V{y+h} Z" fill="{door}"/>'
 s+=f'<circle cx="{x+w*.565}" cy="{y+h*.86}" r="3" fill="{'#f4c95d' if color else '#ddd'}"/>'
 s+=f'<circle cx="{x+w/2}" cy="{y+h*.055}" r="{w*.09}" fill="#f4f4f4"/><text x="{x+w/2}" y="{y+h*.085}" text-anchor="middle" font-family="Georgia,serif" font-size="{w*.13}" stroke="none" fill="#222">{i+1}</text>'
 return s+'</g>'
def street_svg(variant=0,color=False,width=1000,height=520):
 sky='#17263d' if color else '#f2f2f2'; s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Five houses in a row at night">'
 s+=f'<rect width="{width}" height="{height}" fill="{sky}"/>'
 if color:
  import random; r=random.Random(variant)
  for _ in range(90):s+=f'<circle cx="{r.randrange(width)}" cy="{r.randrange(180)}" r="{r.choice([1,1.5,2])}" fill="#fff" opacity=".8"/>'
 else:s+=hatch(0,10,width,130,16,op=.12)
 s+=f'<circle cx="{width*.86}" cy="82" r="48" fill="{'#f2d58a' if color else '#e2e2e2'}" stroke="#222" stroke-width="2"/><circle cx="{width*.835}" cy="70" r="8" fill="{'#d9bd76' if color else '#c8c8c8'}"/><circle cx="{width*.89}" cy="98" r="6" fill="{'#d9bd76' if color else '#c8c8c8'}"/>'
 # trees
 for x in [35,width-45]:
  s+=f'<path d="M{x} {height-70} C{x-8} {height-180} {x+10} {height-230} {x} {height-300}" stroke="#222" stroke-width="9" fill="none"/>'
  for dx,dy in [(-55,-260),(55,-285),(-35,-330),(45,-350),(0,-390)]:s+=f'<path d="M{x} {height-270} Q{x+dx/2} {height+dy+30} {x+dx} {height+dy}" stroke="#222" stroke-width="4" fill="none"/>'
 hs=[285,330,300,345,290]; 
 if variant%2:hs=hs[::-1]
 for i in range(5):
  w=150; x=95+i*166; h=hs[i]*(height/520); y=height-72-h
  s+=house(x,y,w,h,i,color)
 # lamps, fence, street, cat
 for x in [78,500,922]:
  s+=f'<line x1="{x}" y1="{height-65}" x2="{x}" y2="{height-230}" stroke="#1d1d1d" stroke-width="5"/><circle cx="{x}" cy="{height-245}" r="17" fill="{'#f4c95d' if color else '#ddd'}" stroke="#222" stroke-width="2"/><path d="M{x-22} {height-258} L{x} {height-282} L{x+22} {height-258}" fill="#222"/>'
 s+=f'<rect x="0" y="{height-72}" width="{width}" height="72" fill="{"#243244" if color else "#cfc7b4"}"/>'
 for i in range(24):s+=f'<ellipse cx="{25+i*42}" cy="{height-35+(i%2)*18}" rx="19" ry="7" fill="none" stroke="#222" opacity=".35"/>'
 s+=f'<g fill="#1d1d1d"><ellipse cx="505" cy="{height-48}" rx="28" ry="12"/><circle cx="532" cy="{height-60}" r="11"/><path d="M525 {height-68} l-3 -13 l12 7 M538 {height-68} l5 -12 l5 13"/><path d="M480 {height-52} Q450 {height-80} 462 {height-105}" stroke="#1d1d1d" stroke-width="6" fill="none"/></g>'
 return s+'</svg>'
def vignette(i=0):
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 120" role="img" aria-label="Five small houses">' + ''.join(house(20+j*96,38+((j+i)%3)*5,72,72-((j+i)%3)*5,j) for j in range(5)) + '<line x1="5" y1="112" x2="495" y2="112" stroke="#222" stroke-width="2"/></svg>'
def key_svg():
 return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 120" role="img" aria-label="An old brass key"><g fill="none" stroke="#222" stroke-width="6"><circle cx="65" cy="60" r="38"/><circle cx="65" cy="60" r="22"/><path d="M100 60 H270 M225 60 V92 M258 60 V82"/></g><path d="M35 35 Q65 15 95 38 M30 85 Q65 105 100 82" fill="none" stroke="#222" stroke-width="2" opacity=".5"/></svg>'''
