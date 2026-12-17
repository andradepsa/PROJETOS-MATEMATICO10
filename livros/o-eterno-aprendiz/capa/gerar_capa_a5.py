#!/usr/bin/env python3
"""Capas locais da nova edicao 7x10 de O Eterno Aprendiz (hipotese papel branco).
Frente: JPEG original embutido inteiro; recorte de exibicao (clip) mascara apenas
a faixa cinza uniforme de 13 px da imagem da Amazon. Nenhum detalhe da arte e
cortado, nada e redesenhado nem ampliado por software.
Texto de contracapa/lombada vetorial (LaTeX/TikZ), caixas medidas com as mesmas
fontes TTF via PIL e guardadas em medicoes-capa-a5.json.
"""
import json, math, random, subprocess, os
from PIL import Image, ImageDraw, ImageFont

BASE=os.path.dirname(os.path.abspath(__file__))
FRONT="/home/hatch/workspace/browser_downloads/node-session-0f7c24d8-9953-45d6-a996-414356269740/browser-download-20261215T053454.438918379Z-0-81NAT-BrodL.jpg"
MM=1/25.4; PAGES_FILE=782; PAGES=782  # KDP arredonda a contagem para par
ART_W,ART_H=1561,2498  # arte dentro da faixa cinza: x 13..1573, y 13..2510
NOTO="/usr/share/fonts/truetype/noto/"
FONTS={"disp":NOTO+"NotoSerifDisplay-SemiBold.ttf","dispR":NOTO+"NotoSerifDisplay-Regular.ttf",
 "serif":NOTO+"NotoSerif-Regular.ttf","italic":NOTO+"NotoSerif-Italic.ttf","semi":NOTO+"NotoSerif-SemiBold.ttf"}
TEXF={"disp":r"\fDisp","dispR":r"\fDispR","serif":r"\fSerif","italic":r"\fItalic","semi":r"\fSemi"}
_d=ImageDraw.Draw(Image.new("RGB",(10,10)))
def metrics(s,fk,pt):
    f=ImageFont.truetype(FONTS[fk],int(pt*4)); b=_d.textbbox((0,0),s,font=f,anchor="ls")
    return _d.textlength(s,font=f)/4/72, [v/4/72 for v in b]  # largura pol; bbox (x0,y0acima<0,x1,y1)
def wrap(s,fk,pt,maxw):
    lines=[];cur=""
    for w in s.split():
        t=(cur+" "+w).strip()
        if metrics(t,fk,pt)[0]<=maxw: cur=t
        else: lines.append(cur);cur=w
    if cur: lines.append(cur)
    return lines
def esc(s): return s.replace("&",r"\&").replace("%",r"\%").replace("#",r"\#")

class Cover:
    def __init__(s,name,W,H): s.name,s.W,s.H=name,W,H; s.tex=[]; s.boxes=[]
    def text(s,label,x,base,str_,fk,pt,color="cream",align="west"):
        w,b=metrics(str_,fk,pt)
        x0=x-w/2 if align=="center" else x
        s.boxes.append({"label":label,"text":str_,"font_pt":pt,
            "box_in":[round(x0+b[0],4),round(base-b[3],4),round(x0+b[2],4),round(base-b[1],4)]})
        anchor="base" if align=="center" else "base west"
        s.tex.append(rf"\node[anchor={anchor},inner sep=0,text={color}] at ({x:.4f}in,{base:.4f}in) {{{TEXF[fk]}\fontsize{{{pt}}}{{{pt*1.2:.1f}}}\selectfont {esc(str_)}}};")
        return w
    def elem(s,label,box): s.boxes.append({"label":label,"box_in":[round(v,4) for v in box]})

def stars(c,x0,x1,y0,y1,seed,n=260):
    r=random.Random(seed)
    for _ in range(n):
        x=r.uniform(x0,x1);y=r.uniform(y0,y1);rad=r.choice([.25,.35,.45,.7])
        col=r.choice(["gold!55!black","gold!80!black","cream!70!black","gold"])
        c.tex.append(rf"\fill[{col}] ({x:.3f}in,{y:.3f}in) circle ({rad}pt);")

def spiral(c,cx,cy,R,label):
    pts=[]
    for i in range(141):
        t=i/140*4.2*math.pi; rr=R*(i/140)**0.92
        pts.append(f"({cx+rr*math.cos(t):.3f}in,{cy+rr*math.sin(t):.3f}in)")
    c.tex.append(r"\draw[gold,line width=0.9pt] "+" -- ".join(pts)+";")
    c.tex.append(rf"\draw[gold!75!black,line width=0.5pt] ({cx}in,{cy}in) circle ({R*1.14:.3f}in);")
    c.tex.append(rf"\fill[gold] ({cx}in,{cy}in) circle (1.6pt);")
    c.elem(label,[cx-R*1.14,cy-R*1.14,cx+R*1.14,cy+R*1.14])

def build(fmt):
    if fmt=="capa-comum":
        bleed=.125; spine=PAGES*0.002252; TW,TH=148/25.4,210/25.4; W=bleed+TW+spine+TW+bleed; H=TH+2*bleed
        back=(bleed,bleed,bleed+TW,bleed+TH); sx0=bleed+TW; sx1=sx0+spine
        front=(sx1,bleed,sx1+TW,bleed+TH); m_out=m_spine=.52; top_in=.58; art_h=TH
        bc_right=sx0-.30; bc_bottom=bleed+.30
        geo=dict(bleed_in=bleed,spine_in=spine,trim_in=[TW,TH])
    else:
        wrap_=15*MM; TW,TH=148/25.4,210/25.4; bw=TW+5*MM; bh=TH+6*MM; spine=PAGES*0.002252+4.8*MM
        W=2*wrap_+2*bw+spine; H=bh+2*wrap_
        back=(wrap_,wrap_,wrap_+bw,wrap_+bh); sx0=wrap_+bw; sx1=sx0+spine
        front=(sx1,wrap_,sx1+bw,wrap_+bh); m_out=.55; m_spine=.88; top_in=.62; art_h=bh
        bc_right=sx0-10*MM-.25; bc_bottom=.95  # >=0,76 do pe do arquivo e >=0,25 da dobra
        geo=dict(wrap_in=wrap_,board_in=[bw,bh],hinge_in=10*MM,spine_in=spine,trim_in=[TW,TH],
                 nota="placa/lombada: constantes nao publicadas na pagina oficial; confirmar no calculador/gabarito KDP antes do upload")
    c=Cover(fmt,W,H)
    c.tex.append(rf"\fill[inkblack] (0,0) rectangle ({W:.4f}in,{H:.4f}in);")
    stars(c,0,sx1,0,H,7)  # fundo decorativo sangrando, so contracapa+lombada
    bx0,by0,bx1,by1=back; tx0=bx0+m_out; tx1=bx1-m_spine; cx=(tx0+tx1)/2; tw=tx1-tx0
    y=by1-top_in
    c.text("contracapa_rotulo",cx,y,"SALA DE AULA INFINITA","dispR",10,"gold","center"); y-=.48
    for ln in ["A vida inteira é","uma sala de aula."]:
        c.text("contracapa_titulo",cx,y,ln,"disp",24,"goldlight","center"); y-=.42
    y+=.10
    c.tex.append(rf"\draw[gold,line width=0.8pt] ({cx-.95:.3f}in,{y:.3f}in) -- ({cx-.12:.3f}in,{y:.3f}in);"
                 rf"\draw[gold,line width=0.8pt] ({cx+.12:.3f}in,{y:.3f}in) -- ({cx+.95:.3f}in,{y:.3f}in);"
                 rf"\fill[gold] ({cx:.3f}in,{y:.3f}in) circle (1.8pt);")
    c.elem("contracapa_filete",[cx-.95,y-.02,cx+.95,y+.02]); y-=.36
    paras=["Aprender não termina com o diploma. Continua no trabalho, na família, nas perguntas que voltam em outra idade e no espanto diante do que parecia conhecido.",
     "Neste livro, matemática, ciência, filosofia, educação e autoconhecimento se encontram numa obra feita de versículos numerados e caminhos que se cruzam. O leitor pode seguir a ordem das dez partes, escolher uma das quatro trilhas de leitura ou abrir o livro no ponto em que a sua pergunta estiver."]
    for p in paras:
        for ln in wrap(p,"serif",11,tw):
            c.text("contracapa_texto",tx0,y,ln,"serif",11,"cream"); y-=.24
        y-=.13
    y-=.14
    c.text("contracapa_lista_titulo",tx0,y,"DENTRO DO LIVRO","disp",11,"gold"); y-=.34
    items=["10 partes e 1.064 versículos numerados, capítulo a capítulo",
           "2.681 referências cruzadas entre os temas",
           "Quatro naipes, quatro trilhas de leitura",
           "65 Convites à Prática","105 referências"]
    for it in items:
        c.tex.append(rf"\fill[gold] ({tx0+.05:.3f}in,{y+.055:.3f}in) circle (1.7pt);")
        c.elem("contracapa_marcador",[tx0+.02,y+.02,tx0+.08,y+.09])
        for j,ln in enumerate(wrap(it,"serif",11,tw-.28)):
            c.text("contracapa_item",tx0+.28,y,ln,"serif",11,"cream"); y-=.24
        y-=.05
    y-=.18
    for ln in wrap("Um convite a continuar aprendendo, com rigor, curiosidade e atenção à própria vida.","italic",11,tw-.4):
        c.text("contracapa_fecho",cx,y,ln,"italic",11,"goldlight","center"); y-=.23
    # autor no pe, a esquerda do codigo de barras
    ay=by0+.72
    # foto do autor na contracapa, a esquerda do codigo de barras
    pw=1.02; ph=pw*1.333; px=tx0; py=by0+.30
    c.tex.append(rf"\node[anchor=south west,inner sep=0] at ({px:.4f}in,{py:.4f}in) {{\includegraphics[width={pw}in]{{autor.jpg}}}};")
    c.tex.append(rf"\draw[gold,line width=0.8pt] ({px:.4f}in,{py:.4f}in) rectangle ({px+pw:.4f}in,{py+ph:.4f}in);")
    c.elem("contracapa_foto_autor",[px,py,px+pw,py+ph])
    c.text("contracapa_autor",tx0+pw+.22,ay+.55,"PAULO SÉRGIO","disp",10.5,"goldlight")
    c.text("contracapa_autor",tx0+pw+.22,ay+.30,"DE ANDRADE","disp",10.5,"goldlight")
    c.text("contracapa_autor_legenda",tx0+pw+.22,ay+.02,"Matemático, educador","serif",10,"cream")
    c.text("contracapa_autor_legenda",tx0+pw+.22,ay-.22,"e pesquisador","serif",10,"cream")
    # codigo de barras: retangulo branco vazio 2 x 1,2
    bc=[bc_right-2.0,bc_bottom,bc_right,bc_bottom+1.2]
    c.tex.append(rf"\fill[white] ({bc[0]:.4f}in,{bc[1]:.4f}in) rectangle ({bc[2]:.4f}in,{bc[3]:.4f}in);")
    c.elem("codigo_de_barras_vazio",bc)
    # lombada
    scx=(sx0+sx1)/2; vis_y0,vis_y1=back[1],back[3]
    spiral(c,scx,vis_y1-.62,.17,"lombada_espiral")
    s_txt="O ETERNO APRENDIZ  ·  PAULO SÉRGIO DE ANDRADE"; pt=17
    w,b=metrics(s_txt,"disp",pt)
    cy=(vis_y0+vis_y1)/2-.25
    c.tex.append(rf"\node[rotate=90,anchor=base,inner sep=0,text=goldlight] at ({scx-(b[3]+b[1])/2:.4f}in,{cy:.4f}in) {{"
                 rf"\fDisp\fontsize{{{pt}}}{{23}}\selectfont {esc(s_txt)}}};")
    # caixa girada: largura = altura da caixa de texto, centrada na lombada
    th=b[3]-b[1]; c.elem("lombada_texto",[scx-th/2,cy-w/2,scx+th/2,cy+w/2])
    c.boxes[-1].update({"text":s_txt,"font_pt":pt})
    c.text("lombada_phi",scx,vis_y0+.42,"Φ","dispR",16,"gold","center")
    # frente v2: sem moldura, arte central ampliada, ceu preto continuo ate sangria/dobra
    fx0,fy0,fx1,fy1=front; art_w,art_h=8.5*0.72,11.5*0.72
    cx,cy=(fx0+fx1)/2,(fy0+fy1)/2; ax,ayy=cx-art_w/2,cy-art_h/2
    c.tex.append(rf"\begin{{scope}}\clip ({fx0:.4f}in,0) rectangle ({c.W:.4f}in,{c.H:.4f}in);"
                 rf"\node[anchor=south west,inner sep=0] at ({ax:.4f}in,{ayy:.4f}in) "
                 rf"{{\includegraphics[width=6.12in]{{frente-v2-sem-moldura.png}}}};\end{{scope}}")
    tl,tb=cx-148/25.4/2,cy-210/25.4/2
    def fbox(label,x0,x1,yt0,yt1):  # pol do trim, y medido do topo
        c.elem(label,[tl+x0*0.832,tb+210/25.4-yt1*0.827,tl+x1*0.832,tb+210/25.4-yt0*0.827])
    # caixas medidas nos pixels da fonte e mapeadas pelas camadas (ver gerar_frente_v2.py)
    fbox("frente_autor",1.275,5.719,0.563,1.118)
    fbox("frente_phi_esq",0.481,0.909,1.325,1.766)
    fbox("frente_phi_dir",6.092,6.482,1.360,1.740)
    fbox("frente_titulo",0.806,6.233,4.082,5.276)
    fbox("frente_pe_texto",1.166,5.665,8.625,9.713)
    geo.update({"arquivo_in":[round(W,4),round(H,4)],"contracapa_visivel_in":[round(v,4) for v in back],
      "lombada_x_in":[round(sx0,4),round(sx1,4)],"frente_visivel_in":[round(v,4) for v in front],
      "arte_frente_in":[round(art_w,4),round(art_h,4)],"arte_dpi_fonte":{"central":281,"topo":287,"pe":292,"nota":"master 250px/pol; dpi real da fonte por camada"},
      "codigo_de_barras_in":[round(v,4) for v in bc]})
    return c,geo

def check(c,geo,fmt):
    back=geo["contracapa_visivel_in"]; front=geo["frente_visivel_in"]; sx0,sx1=geo["lombada_x_in"]
    bc=geo["codigo_de_barras_in"]; out=[]
    for b in c.boxes:
        x0,y0,x1,y1=b["box_in"]; lab=b["label"]; d={}
        if lab.startswith("contracapa") or lab=="codigo_de_barras_vazio":
            d={"corte_externo":round(x0-back[0],3),"lombada":round(sx0-x1,3),
               "pe_visivel":round(y0-back[1],3),"topo_visivel":round(back[3]-y1,3)}
            if fmt=="capa-dura": d["dobra_10mm"]=round(sx0-10*MM-x1,3)
        elif lab.startswith("lombada"):
            d={"dobra_esquerda":round(x0-sx0,3),"dobra_direita":round(sx1-x1,3),
               "pe_visivel":round(y0-back[1],3),"topo_visivel":round(back[3]-y1,3)}
        else:
            d={"lombada":round(x0-sx1,3),"corte_externo":round(front[2]-x1,3),
               "pe_visivel":round(y0-front[1],3),"topo_visivel":round(front[3]-y1,3),
               "borda_arquivo_min":round(min(x0,y0,c.W-x1,c.H-y1),3)}
            if fmt=="capa-dura": d["dobra_10mm"]=round(x0-(sx1+10*MM),3)
        b2=dict(b); b2["distancias_in"]=d; out.append(b2)
        if lab!="codigo_de_barras_vazio":
            assert not (x0<bc[2] and x1>bc[0] and y0<bc[3] and y1>bc[1]), (fmt,lab,b)
    return out

PRE=r"""\documentclass{article}
\usepackage[paperwidth=%(W).4fin,paperheight=%(H).4fin,margin=0in]{geometry}
\usepackage{fontspec,graphicx,tikz,xcolor}
\definecolor{inkblack}{RGB}{3,3,5}\definecolor{gold}{RGB}{196,154,82}
\definecolor{goldlight}{RGB}{232,205,150}\definecolor{cream}{RGB}{240,232,214}
\newfontfamily\fDisp{NotoSerifDisplay-SemiBold.ttf}[Path=/usr/share/fonts/truetype/noto/]
\newfontfamily\fDispR{NotoSerifDisplay-Regular.ttf}[Path=/usr/share/fonts/truetype/noto/]
\newfontfamily\fSerif{NotoSerif-Regular.ttf}[Path=/usr/share/fonts/truetype/noto/]
\newfontfamily\fItalic{NotoSerif-Italic.ttf}[Path=/usr/share/fonts/truetype/noto/]
\newfontfamily\fSemi{NotoSerif-SemiBold.ttf}[Path=/usr/share/fonts/truetype/noto/]
\pagestyle{empty}\begin{document}\noindent
\begin{tikzpicture}[x=1in,y=1in]
\useasboundingbox (0,0) rectangle (%(W).4fin,%(H).4fin);
"""
if __name__=="__main__":
    pass # frente-original intacta
    allm={"paginas_miolo":PAGES_FILE,"paginas_calculo_kdp":PAGES,"papel_hipotese":"branco, tinta preta",
      "arte_original":{"arquivo":FRONT,"px":[1587,2525],"faixa_cinza_amazon_px":13,"arte_px":[ART_W,ART_H],
       "moldura_px":{"x":[42,1542],"y_topo":[32,2500]}},
      "creme_o_que_muda":{"lombada_comum_in":round(PAGES*0.0025,4),
       "arquivo_comum_in":[round(.25+2*148/25.4+PAGES*0.0025,4),210/25.4+.25],
       "lombada_dura_in":round(PAGES*0.0025+4.8*MM,4),
       "arquivo_dura_in":[round(2*15*MM+2*(148/25.4+5*MM)+PAGES*0.0025+4.8*MM,4),round(210/25.4+6*MM+30*MM,4)]}}
    for fmt in ["capa-comum","capa-dura"]:
        out=fmt+"-a5"
        c,geo=build(fmt); boxes=check(c,geo,fmt)
        allm[fmt]={"geometria":geo,"caixas":boxes}
        tex=(PRE%{"W":c.W,"H":c.H})+"\n".join(c.tex)+"\n\\end{tikzpicture}\\end{document}\n"
        open(f"{BASE}/{out}.tex","w").write(tex)
        r=subprocess.run(["xelatex","-interaction=nonstopmode","-halt-on-error",f"{out}.tex"],
                         cwd=BASE,capture_output=True,text=True)
        print(fmt,c.W,c.H,r.returncode)
        if r.returncode: print(r.stdout[-3000:]); raise SystemExit(1)
    # ebook: mesma arte, sem a faixa cinza, sem ampliar (1561x2498, razao 1,600)
    Image.open(f"{BASE}/frente-v2-sem-moldura.png").convert("RGB").crop((164,0,164+1797,2875)).resize((1600,2560)).save(
        f"{BASE}/capa-ebook-a5.jpg",quality=96,subsampling=0)
    json.dump(allm,open(f"{BASE}/medicoes-capa-a5.json","w"),indent=1,ensure_ascii=False)
    print("ok")
