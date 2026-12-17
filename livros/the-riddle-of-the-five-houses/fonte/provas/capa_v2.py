import sys,base64,json,subprocess,pathlib
sys.path.insert(0,'../arte')
from arte import street_svg,key_svg
photo=base64.b64encode(open('../arte/autor.jpg','rb').read()).decode()
CH='/home/hatch/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell'
def build(fmt,W,H,back,spine,front,inset,bc_right,bc_bottom):
 # panels: (x,y,w,h); spine x,w
 boxes=[]
 def box(name,panel,x,y,w,h,html,style=''):
  px,py,pw,ph=panel; g=(px+x,py+y,w,h)
  boxes.append({'name':name,'panel':panel,'global_in':[round(v,4) for v in g],'dist_panel_in':{'left':round(x,4),'right':round(pw-x-w,4),'top':round(y,4),'bottom':round(ph-y-h,4)}})
  return f'<div style="position:absolute;left:{g[0]}in;top:{g[1]}in;width:{w}in;height:{h}in;overflow:hidden;{style}">{html}</div>'
 sx,sw=spine
 els=[f'<div style="position:absolute;inset:0;background:#17263d"></div>',
      f'<div style="position:absolute;left:0;top:0;width:{sx}in;height:{H}in;background:#f3eee2"></div>',
      f'<div style="position:absolute;left:{sx}in;top:0;width:{sw}in;height:{H}in;background:#101b2c"></div>']
 # FRONT
 px,py,pw,ph=front; i=inset; cw=pw-2*i; y0=i
 els.append(box('front_kicker',front,i,y0+.08,cw,.32,'100 MURDER MYSTERY LOGIC PUZZLES','text-align:center;font:700 13pt Noto Sans;letter-spacing:.17em;color:#f4c95d'))
 els.append(box('front_title',front,i,y0+.5,cw,2.25,'THE RIDDLE<br>OF THE<br>FIVE HOUSES','text-align:center;font:600 48pt/1.04 Noto Serif,Georgia,serif;color:#f7efdc;letter-spacing:.01em'))
 ah=cw*.60
 els.append(box('front_art',front,i,y0+2.88,cw,ah,f'<div style="border:2px solid #c9a45c;height:100%">{street_svg(2,True,1000,600)}</div>',''))
 els.append(box('front_art_svg_fix',front,i,y0+2.88,.01,.01,'','display:none')); boxes.pop()
 y=y0+2.88+ah+.22
 els.append(box('front_tagline',front,i,y,cw,.4,'Five doors. Five residents. One killer.','text-align:center;font:italic 17pt Noto Serif,Georgia,serif;color:#f7efdc'))
 els.append(box('front_features',front,i,y+.52,cw,.32,'HINTS &nbsp;·&nbsp; COMPLETE SOLUTIONS &nbsp;·&nbsp; NO GUESSING','text-align:center;font:700 10.5pt Noto Sans;letter-spacing:.13em;color:#c9a45c'))
 els.append(box('front_author',front,i,ph-1.2,cw,.4,'PAULO SÉRGIO DE ANDRADE','text-align:center;font:700 16pt Noto Sans;letter-spacing:.11em;color:#f7efdc'))
 # BACK
 bx,by,bw,bh=back; cw=bw-2*i
 els.append(box('back_heading',back,i,i+.12,cw,1.05,'Every street is hiding<br>one exact truth.','font:600 28pt/1.12 Noto Serif,Georgia,serif;color:#17263d'))
 els.append(box('back_body',back,i,i+1.35,cw,4.05,'''<p>A baker who never lit the oven. A telescope aimed at a window. Five bells above five doors, and one still warm from a hand.</p><p>In <b>The Riddle of the Five Houses</b>, Inspector Vale gives you 100 cozy murder mysteries built from pure deduction. Place the residents, doors, drinks, keepsakes and companion animals. Cross out the impossible. When the grid is complete, the evidence names the killer.</p><ul><li>100 original cases, each checked for exactly one solution</li><li>Every case on facing pages, with a large grid and room for notes</li><li>Hints and complete solutions</li><li>Original engravings of the five houses</li><li>No guessing. No liars. No unfair tricks.</li></ul>''','font:13pt/1.45 Noto Serif,Georgia,serif;color:#1d2735'))
 els.append(box('back_bio',back,i,i+5.6,cw,1.55,f'<div style="display:flex;gap:.2in;align-items:center"><img src="data:image/jpeg;base64,{photo}" style="width:1.05in"><p style="font:12pt/1.4 \'Noto Serif\',Georgia,serif;color:#1d2735"><b>PAULO SÉRGIO DE ANDRADE</b> is a Brazilian mathematician, teacher and creator of Matemático 10.</p></div>',''))
 els.append(box('barcode_reserved',back,bw-bc_right-2,bh-bc_bottom-1.2,2,1.2,'','background:white'))
 # SPINE text: rotated via writing-mode, box inside spine with .1 margins each side
 sp=(sx,front[1],sw,front[3])
 els.append(box('spine_text',sp,.1,.6,sw-.2,front[3]-1.2,'THE RIDDLE OF THE FIVE HOUSES &nbsp;·&nbsp; PAULO SÉRGIO DE ANDRADE','writing-mode:vertical-rl;text-align:center;font:700 13pt Noto Sans;letter-spacing:.08em;color:#f7efdc'))
 html=f'<!doctype html><meta charset="utf-8"><style>@page{{size:{W}in {H}in;margin:0}}*{{box-sizing:border-box}}body{{margin:0}}svg{{width:100%;height:100%;display:block}}p{{margin:0 0 .16in}}ul{{margin:.1in 0;padding-left:.25in}}li{{margin:.07in 0}}</style><div style="position:relative;width:{W}in;height:{H}in;overflow:hidden">' + ''.join(els) + '</div>'
 pathlib.Path(f'capa-{fmt}-v2.html').write_text(html)
 subprocess.run([CH,'--headless','--disable-gpu','--no-sandbox','--no-pdf-header-footer',f'--print-to-pdf=capa-{fmt}-v2.pdf',f'capa-{fmt}-v2.html'],check=True,capture_output=True)
 return boxes

# Paperback official formula: spine 300*.002252=.6756, bleed .125
sp=.6756; W=.125+7+sp+7+.125; H=10.25
pb=build('paperback',W,H,(.125,.125,7,10),(.125+7,sp),(.125+7+sp,.125,7,10),.5,.45,.45)
# Hardcover PRE-TEMPLATE (calculator interactive inaccessible): board trim+5mm x +6mm, spine +.189, wrap 15mm
mm=1/25.4; wrap=15*mm; bw=7+5*mm; bh=10+6*mm; hs=sp+4.8*mm; W2=2*wrap+2*bw+hs; H2=bh+2*wrap
hc=build('hardcover-pregabarito',W2,H2,(wrap,wrap,bw,bh),(wrap+bw,hs),(wrap+bw+hs,wrap,bw,bh),.8,.55,.8)
out={'paperback':{'file_in':[round(W,4),H],'spine_in':sp,'basis':'KDP official Create a Paperback Cover formula, accessed 2026-12-14: B&W white 0.002252 in/page, bleed 0.125','boxes':pb},
'hardcover_pregabarito':{'file_in':[round(W2,4),round(H2,4)],'spine_in':round(hs,4),'board_in':[round(bw,4),round(bh,4)],'wrap_in':round(wrap,4),'basis':'NOT official template: KDP calculator interactive/session expired 2026-12-14; third-party corroborated dimensions, verify in official calculator','boxes':hc}}
# checks
for k,v in out.items():
 v['min_text_dist_panel_in']=min(min(b['dist_panel_in'].values()) for b in v['boxes'] if b['name'] not in ('spine_text','barcode_reserved'))
 v['spine_text_margin_in']=.1
json.dump(out,open('medicoes-capas-v2.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({k:{a:b for a,b in v.items() if a!='boxes'} for k,v in out.items()},indent=1))
