#!/usr/bin/env python3
"""Capa A5 preparada de O Eterno Aprendiz (782 pp., papel branco).
Frente v2 sem moldura + contracapa com foto do autor + lombada calculada.
Formulas KDP: comum lombada=paginas*0.002252, sangria 0.125;
dura lombada=paginas*0.002252+4.8mm, placa trim+5mm x +6mm, dobra 15mm.
Recalcular: trocar PAGES e rodar de novo."""
import random, textwrap
from PIL import Image, ImageDraw, ImageFont
DPI=300; PAGES=782; MM=1/25.4; TW,TH=148/25.4,210/25.4
NOTO="/usr/share/fonts/truetype/noto/"
F=lambda n,pt: ImageFont.truetype(NOTO+n,int(pt*DPI/72))
DISP="NotoSerifDisplay-SemiBold.ttf"; DISPR="NotoSerifDisplay-Regular.ttf"
SERIF="NotoSerif-Regular.ttf"; ITAL="NotoSerif-Italic.ttf"
INK=(3,3,5); GOLD=(196,154,82); GOLDL=(232,205,150); CREAM=(240,232,214)
def build(fmt):
    if fmt=="comum":
        bleed=.125; spine=PAGES*0.002252; W=bleed+TW+spine+TW+bleed; H=TH+2*bleed
        back=(bleed,bleed,bleed+TW,bleed+TH); sx0=bleed+TW; front=(sx0+spine,bleed,sx0+spine+TW,bleed+TH)
        m=.52; top=.58; bc_right=sx0-.30; bc_bottom=bleed+.30
    else:
        wrap=15*MM; bw,bh=TW+5*MM,TH+6*MM; spine=PAGES*0.002252+4.8*MM
        W=2*wrap+2*bw+spine; H=bh+2*wrap
        back=(wrap,wrap,wrap+bw,wrap+bh); sx0=wrap+bw; front=(sx0+spine,wrap,sx0+spine+bw,wrap+bh)
        m=.55; top=.62; bc_right=sx0-10*MM-.25; bc_bottom=.95
    sx1=sx0+spine
    im=Image.new("RGB",(round(W*DPI),round(H*DPI)),INK); d=ImageDraw.Draw(im)
    X=lambda x:x*DPI; Y=lambda y:(H-y)*DPI
    r=random.Random(7)
    for _ in range(500):
        x,y=r.uniform(0,sx1),r.uniform(0,H); rad=r.choice([.6,.8,1.1,1.6])
        d.ellipse([X(x)-rad,Y(y)-rad,X(x)+rad,Y(y)+rad],fill=r.choice([GOLD,CREAM,(120,95,50)]))
    bx0,by0,bx1,by1=back; tx0,tx1=bx0+m,bx1-m; cx=(tx0+tx1)/2; tw=tx1-tx0
    def text(x,y,s,fk,pt,col=CREAM,align="l"):
        f=F(fk,pt); w=d.textlength(s,font=f)/DPI
        xx=x-w/2 if align=="c" else x
        d.text((X(xx),Y(y)),s,font=f,fill=col,anchor="ls"); return w
    def wrap(s,fk,pt,maxw):
        f=F(fk,pt); lines=[];cur=""
        for w_ in s.split():
            t=(cur+" "+w_).strip()
            if d.textlength(t,font=f)/DPI<=maxw: cur=t
            else: lines.append(cur);cur=w_
        if cur: lines.append(cur)
        return lines
    y=by1-top
    text(cx,y,"SALA DE AULA INFINITA",DISPR,10,GOLD,"c"); y-=.48
    for ln in ["A vida inteira é","uma sala de aula."]:
        text(cx,y,ln,DISP,24,GOLDL,"c"); y-=.42
    y+=.10
    d.line([X(cx-.95),Y(y),X(cx-.12),Y(y)],fill=GOLD,width=3)
    d.line([X(cx+.12),Y(y),X(cx+.95),Y(y)],fill=GOLD,width=3)
    d.ellipse([X(cx)-5,Y(y)-5,X(cx)+5,Y(y)+5],fill=GOLD); y-=.36
    paras=["Aprender não termina com o diploma. Continua no trabalho, na família, nas perguntas que voltam em outra idade e no espanto diante do que parecia conhecido.",
     "Neste livro, matemática, ciência, filosofia, educação e autoconhecimento se encontram numa obra feita de versículos numerados e caminhos que se cruzam. O leitor pode seguir a ordem das dez partes, escolher uma das quatro trilhas de leitura ou abrir o livro no ponto em que a sua pergunta estiver."]
    for p in paras:
        for ln in wrap(p,SERIF,11,tw): text(tx0,y,ln,SERIF,11); y-=.24
        y-=.13
    y-=.14; text(tx0,y,"DENTRO DO LIVRO",DISP,11,GOLD); y-=.34
    for it in ["10 partes e 1.064 versículos numerados, capítulo a capítulo","2.681 referências cruzadas entre os temas","Quatro naipes, quatro trilhas de leitura","65 Convites à Prática","105 referências"]:
        d.ellipse([X(tx0+.02),Y(y+.09),X(tx0+.08),Y(y+.02)],fill=GOLD)
        for ln in wrap(it,SERIF,11,tw-.28): text(tx0+.28,y,ln,SERIF,11); y-=.24
        y-=.05
    y-=.18
    for ln in wrap("Um convite a continuar aprendendo, com rigor, curiosidade e atenção à própria vida.",ITAL,11,tw-.4):
        text(cx,y,ln,ITAL,11,GOLDL,"c"); y-=.23
    # foto do autor + nome, esquerda do codigo de barras
    pw,ph=1.02,1.02*1.333; px,py=tx0,by0+.30
    foto=Image.open("autor.jpg").convert("RGB").resize((round(pw*DPI),round(ph*DPI)))
    im.paste(foto,(round(X(px)),round(Y(py+ph))))
    d.rectangle([X(px),Y(py+ph),X(px+pw),Y(py)],outline=GOLD,width=3)
    ay=by0+.72
    text(tx0+pw+.22,ay+.55,"PAULO SÉRGIO",DISP,10.5,GOLDL)
    text(tx0+pw+.22,ay+.30,"DE ANDRADE",DISP,10.5,GOLDL)
    text(tx0+pw+.22,ay+.02,"Matemático, educador",SERIF,10)
    text(tx0+pw+.22,ay-.22,"e pesquisador",SERIF,10)
    d.rectangle([X(bc_right-2),Y(bc_bottom+1.2),X(bc_right),Y(bc_bottom)],fill=(255,255,255))
    # lombada
    scx=(sx0+sx1)/2
    d.ellipse([X(scx-.19),Y(by1-.43),X(scx+.19),Y(by1-.81)],outline=GOLD,width=3)
    s="O ETERNO APRENDIZ  ·  PAULO SÉRGIO DE ANDRADE"; f=F(DISP,17)
    twd=d.textlength(s,font=f)
    strip=Image.new("RGBA",(round(twd)+10,80),(0,0,0,0)); sd=ImageDraw.Draw(strip)
    sd.text((5,40),s,font=f,fill=GOLDL,anchor="lm")
    strip=strip.rotate(90,expand=True)
    im.paste(strip,(round(X(scx)-strip.width/2),round(Y((by0+by1)/2-.25)-strip.height/2)),strip)
    text(scx,by0+.42,"Φ",DISPR,16,GOLD,"c")
    # frente: arte v2 escalada 0.72, centrada no painel
    art=Image.open("frente-v2-sem-moldura.png").convert("RGB")
    aw,ah=round(8.5*.72*DPI),round(11.5*.72*DPI); art=art.resize((aw,ah))
    fcx,fcy=(front[0]+front[2])/2,(front[1]+front[3])/2
    im.paste(art,(round(X(fcx)-aw/2),round(Y(fcy)-ah/2)))
    im.save(f"capa-{fmt}-a5.pdf",resolution=DPI)
    im.resize((round(W*70),round(H*70))).save(f"render-capa-{fmt}-a5.png")
    print(fmt,round(W,4),round(H,4),"lombada",round(spine,4))
for fmt in ["comum","dura"]: build(fmt)
Image.open("frente-v2-sem-moldura.png").convert("RGB").crop((164,0,164+1797,2875)).resize((1600,2560)).save("capa-ebook-a5.jpg",quality=96,subsampling=0)
print("ebook 1600x2560")
