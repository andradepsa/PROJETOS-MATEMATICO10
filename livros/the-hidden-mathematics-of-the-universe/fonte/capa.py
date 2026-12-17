import base64,json,subprocess,pathlib
B=pathlib.Path(__file__).parent
src=open(B/'construir.py').read(); exec(src[src.index('def art'):src.index('CSS=')])
# hotel/key/PH defined? PH after photo crop is before CSS but cases line removed chunk; ensure
PH=base64.b64encode(open(pathlib.Path.home()/'workspace/goals/riddles-at-the-hotel-of-infinity-livro-de-enigmas/hidden_files/autor.jpg','rb').read()).decode()
CH='/home/hatch/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell'
def build(fmt,W,H,back,spine,front,i,bc_r,bc_b):
 boxes=[]
 def box(name,panel,x,y,w,h,html,style=''):
  px,py,pw,ph=panel;g=(px+x,py+y,w,h)
  boxes.append({'name':name,'global_in':[round(v,4) for v in g],'dist_panel_in':{'left':round(x,4),'right':round(pw-x-w,4),'top':round(y,4),'bottom':round(ph-y-h,4)}})
  return f'<div style="position:absolute;left:{g[0]}in;top:{g[1]}in;width:{w}in;height:{h}in;overflow:hidden;{style}">{html}</div>'
 sx,sw=spine
 els=[f'<div style="position:absolute;inset:0;background:#17263f"></div>',f'<div style="position:absolute;left:0;top:0;width:{sx}in;height:{H}in;background:#f1e7d3"></div>',f'<div style="position:absolute;left:{sx}in;top:0;width:{sw}in;height:{H}in;background:#8a6a1f"></div>']
 px,py,pw,ph=front;cw=pw-2*i
 els.append(box('front_kicker',front,i,i+.05,cw,.32,'120 LOGIC PUZZLES · ONE SECRET SEQUENCE','text-align:center;font:700 12pt Noto Sans;letter-spacing:.14em;color:#e5b95c'))
 els.append(box('front_title',front,i,i+.42,cw,2.0,'THE HIDDEN<br>MATHEMATICS<br>OF THE UNIVERSE','text-align:center;font:600 43pt/1.05 Noto Serif,Georgia,serif;color:#f7efdc'))
 els.append(box('front_art',front,i+.75,i+2.5,cw-1.5,4.55,f'<div style="background:#f1e7d3;border:3px solid #e5b95c;height:100%">{art(4,520,620,"#17263f","#9a6a2f")}</div>'))
 els.append(box('front_tag',front,i,ph-i-1.28,cw,.4,'One sequence. No name, until the end.','text-align:center;font:italic 16pt Noto Serif;color:#f7efdc'))
 els.append(box('front_features',front,i,ph-i-.82,cw,.3,'HINTS · SOLUTIONS · THE REVELATION','text-align:center;font:700 10pt Noto Sans;letter-spacing:.1em;color:#e5b95c'))
 els.append(box('front_author',front,i,ph-i-.38,cw,.35,'PAULO SÉRGIO DE ANDRADE','text-align:center;font:700 15pt Noto Sans;letter-spacing:.1em;color:#f7efdc'))
 bx,by,bw,bh=back;cw=bw-2*i
 els.append(box('back_heading',back,i,i+.1,cw,1.0,'Discover it<br>yourself.','font:600 28pt/1.12 Noto Serif;color:#17263f'))
 els.append(box('back_body',back,i,i+1.3,cw,4.1,'<p>One sequence runs through this whole book, and its name is not printed until page 350. You are told the family it belongs to, fairly and in the open. The first three cases pin down the rule. The other 117 show you what it can do. Staircases and dominoes. Passwords and poems. Codes that know where their own words end. The last digits of enormous numbers, running in exact cycles. Sunflowers counted by the hundreds, exceptions included. Crystals that are ordered but never repeat. And then a trial: television screens, temples, paintings, logos, and stock charts, each famous claim measured with its tolerance fixed in advance. Every case takes two facing pages, one to read and one to write on, and every case has exactly one answer, checked by program against the printed facts. Hints, full solutions, and a final revelation with the true history are all inside. Bring a pencil. The discovery is yours.</p>','font:13pt/1.45 Noto Serif;color:#24302c'))
 els.append(box('back_bio',back,i,i+5.65,cw,1.45,f'<div style="display:flex;gap:.2in;align-items:center"><img src="data:image/jpeg;base64,{PH}" style="width:1in"><p style="font:12pt/1.4 Noto Serif"><b>PAULO SÉRGIO DE ANDRADE</b> is a Brazilian mathematician, teacher and creator of Matemático 10.</p></div>'))
 els.append(box('barcode',back,bw-bc_r-2,bh-bc_b-1.2,2,1.2,'','background:white'))
 sp=(sx,front[1],sw,front[3])
 els.append(box('spine_text',sp,.09,.6,sw-.18,front[3]-1.2,'THE HIDDEN MATHEMATICS OF THE UNIVERSE · PAULO SÉRGIO DE ANDRADE','writing-mode:vertical-rl;text-align:center;font:700 11.5pt Noto Sans;letter-spacing:.06em;color:#f7efdc'))
 html=f'<!doctype html><meta charset="utf-8"><style>@page{{size:{W}in {H}in;margin:0}}*{{box-sizing:border-box}}body{{margin:0}}svg{{width:100%;height:100%;display:block}}p{{margin:0 0 .16in}}ul{{margin:.1in 0;padding-left:.25in}}li{{margin:.07in 0}}</style><div style="position:relative;width:{W}in;height:{H}in;overflow:hidden">'+''.join(els)+'</div>'
 open(B/f'capa-{fmt}.html','w').write(html)
 subprocess.run([CH,'--headless','--disable-gpu','--no-sandbox','--no-pdf-header-footer',f'--print-to-pdf={B}/capa-{fmt}.pdf',str(B/f'capa-{fmt}.html')],check=True,capture_output=True)
 return boxes
sp=round(400*.002252,4); W=.125+7+sp+7+.125
pb=build('paperback-v1',W,10.25,(.125,.125,7,10),(.125+7,sp),(.125+7+sp,.125,7,10),.5,.45,.45)
mm=1/25.4;wrap=15*mm;bw=7+5*mm;bh=10+6*mm;hs=sp+4.8*mm;W2=2*wrap+2*bw+hs;H2=bh+2*wrap
hc=build('hardcover-pregabarito-v1',W2,H2,(wrap,wrap,bw,bh),(wrap+bw,hs),(wrap+bw+hs,wrap,bw,bh),.8,.55,.8)
out={'paperback':{'file_in':[round(W,4),10.25],'spine_in':sp,'basis':'KDP official formula opened 2026-12-14: B&W white 0.002252 in/page, bleed .125; real preview required','boxes':pb},
'hardcover_pregabarito':{'file_in':[round(W2,4),round(H2,4)],'spine_in':round(hs,4),'basis':'NOT official template; calculator inaccessible in prior check 2026-12-14; verify on Paulo screen','boxes':hc}}
for v in out.values(): v['min_text_dist_panel_in']=min(min(b['dist_panel_in'].values()) for b in v['boxes'] if b['name'] not in('spine_text','barcode'))
json.dump(out,open(B/'medicoes-capas-v1.json','w'),indent=1,ensure_ascii=False)
print(json.dumps({k:{a:b for a,b in v.items() if a!='boxes'} for k,v in out.items()},indent=1))
