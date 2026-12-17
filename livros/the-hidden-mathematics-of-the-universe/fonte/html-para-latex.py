#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Converte o miolo em HTML de "The Hidden Mathematics of the Universe"
(Paulo Sérgio de Andrade) em LaTeX editável, página a página.

Uso:
    python3 html-para-latex.py [miolo.html] [saida.tex]

Sem argumentos, lê ../miolo.html e grava
./the-hidden-mathematics-of-the-universe-miolo.tex (relativo a este script).

Regras da conversão:
- Uma página do HTML (<section class="page">) vira uma página do LaTeX,
  separadas por \\clearpage. Nenhum texto é alterado, acrescentado ou cortado.
- Geometria, margens, fontes e tamanhos reproduzem o CSS do HTML original
  (7x10 pol; margem interna 0,75 pol, externa 0,55 pol, topo 0,62 pol,
  base 1,02 pol; Noto Serif / Noto Sans).
- Arte em SVG não é redesenhada nem inventada: no lugar dela entra um
  comentário "% ARTE ORIGINAL NO HTML/PDF" e um espaço vertical com a
  mesma altura que a arte ocupa no original.
- A foto do autor (imagem embutida em base64 no HTML) é extraída para
  autor.jpg ao lado do .tex e incluída com \\includegraphics.
- Compilar com XeLaTeX (ou LuaLaTeX): o texto usa Unicode direto
  (·, ×, √, ², ©, acentos) via fontspec.
"""

import base64
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"br", "img", "meta", "link", "hr", "input",
        "rect", "line", "circle", "path", "ellipse", "polyline", "polygon"}

TEXTWIDTH_IN = 5.7  # 7 - 0,75 (interna) - 0,55 (externa)


class Node:
    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []  # Node ou str

    @property
    def classes(self):
        return self.attrs.get("class", "").split()

    def style(self):
        out = {}
        for part in self.attrs.get("style", "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                out[k.strip()] = v.strip()
        return out

    def find_all(self, tag):
        found = []
        for c in self.children:
            if isinstance(c, Node):
                if c.tag == tag:
                    found.append(c)
                found.extend(c.find_all(tag))
        return found


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


# ---------------------------------------------------------------- texto inline

_ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "<": r"\textless{}", ">": r"\textgreater{}",
}


def escape(text):
    return "".join(_ESCAPES.get(c, c) for c in text)


def inline(children, warnings):
    """Renderiza o conteúdo inline (texto, <b>, <i>, <br>, <span>)."""
    parts = []
    for c in children:
        if isinstance(c, str):
            parts.append(escape(re.sub(r"\s+", " ", c)))
        elif c.tag == "b":
            parts.append(r"\textbf{" + inline(c.children, warnings).strip() + "}")
        elif c.tag == "i":
            parts.append(r"\textit{" + inline(c.children, warnings).strip() + "}")
        elif c.tag == "br":
            parts.append(r"\\")
        elif c.tag == "span":
            if "float:right" in c.attrs.get("style", "").replace(" ", ""):
                parts.append(r"\hfill " + inline(c.children, warnings).strip())
            else:
                parts.append(inline(c.children, warnings))
        else:
            warnings.append(f"inline inesperado: <{c.tag}>")
            parts.append(inline(c.children, warnings))
    return "".join(parts).strip()


# ---------------------------------------------------------------- blocos

class Converter:
    def __init__(self, out_dir):
        self.out_dir = out_dir
        self.warnings = []
        self.art_count = 0
        self.photo_saved = None

    def margin_top(self, node):
        v = node.style().get("margin-top", "")
        m = re.match(r"([\d.]+)in", v)
        return float(m.group(1)) if m else None

    def blocks(self, children, page_no, first=False):
        """Renderiza uma lista de nós de bloco; devolve lista de linhas."""
        lines = []
        for c in children:
            if isinstance(c, str):
                if c.strip():
                    self.warnings.append(
                        f"pág. {page_no}: texto solto fora de bloco: {c.strip()[:60]!r}")
                continue
            lines.extend(self.block(c, page_no, first=first and not lines))
            lines.append("")
        while lines and lines[-1] == "":
            lines.pop()
        return lines

    def block(self, node, page_no, first=False):
        tag, cls = node.tag, node.classes
        warn = self.warnings

        if tag == "div" and "folio" in cls:
            return []  # fólio é o rodapé automático (fancyhdr); conferido à parte

        if tag == "div" and "kick" in cls or tag == "p" and "kick" in cls:
            return [r"\kick{" + inline(node.children, warn) + "}"]

        if tag == "div" and "rule" in cls:
            return [r"\bookrule"]

        if tag == "div" and "data" in cls:
            inner = self.blocks(node.children, page_no)
            return [r"\begin{databox}"] + inner + [r"\end{databox}"]

        if tag == "div" and "notes" in cls:
            n = sum(1 for c in node.children if isinstance(c, Node))
            return [rf"\noteslines{{{n}}}"]

        if tag == "div" and "art" in cls:
            return self.art(node, page_no, first)

        if tag == "div" and "src" in cls:
            lines = [r"{\parskip=0.07in"]
            for c in node.children:
                if isinstance(c, Node) and c.tag == "p":
                    lines.append(r"\srcpar{" + inline(c.children, warn) + "}")
                elif isinstance(c, Node):
                    lines.extend(self.block(c, page_no))
            lines.append(r"\par}")
            return lines

        if tag == "div" and "center" in cls:
            lines = []
            mt = self.margin_top(node)
            if mt:
                lines.append(rf"\vspace*{{{mt}in}}")
            lines.append(r"{\centering")
            lines.extend(self.blocks(node.children, page_no))
            lines.append(r"\par}")
            return lines

        if tag == "div":  # div simples (ex.: bloco do copyright, com margin-top)
            lines = []
            mt = self.margin_top(node)
            if mt:
                lines.append(rf"\vspace*{{{mt}in}}" if first
                             else rf"\vspace{{{mt}in}}")
            lines.extend(self.blocks(node.children, page_no))
            return lines

        if tag in ("h1", "h2", "h3"):
            cmd = {"h1": r"\bookhone", "h2": r"\bookhtwo", "h3": r"\bookhthree"}[tag]
            lines = []
            mt = self.margin_top(node)
            default = {"h1": 0.15, "h2": 0.10, "h3": 0.16}[tag]
            if mt and mt > default:
                lines.append(rf"\vspace{{{mt - default:.3f}in}}")
            lines.append(cmd + "{" + inline(node.children, warn) + "}")
            return lines

        if tag == "p":
            text = inline(node.children, warn)
            style = node.style()
            if "13pt" in style.get("font", ""):
                return [r"\authorname{" + text + "}"]
            if style.get("margin", "").replace(" ", "") == ".03in0":
                return [r"\indexpar{" + text + "}"]
            lines = []
            mt = self.margin_top(node)
            if mt:  # margem do parágrafo (0,085 pol) já vem do \parskip
                lines.append(rf"\vspace{{{max(mt - 0.085, 0):.3f}in}}")
            if "small" in cls:
                lines.append(r"\smallpar{" + text + "}")
            elif "center" in cls:
                lines.append(r"{\centering " + text + r"\par}")
            else:
                lines.append(text)
            return lines

        if tag == "table":
            return self.table(node, page_no)

        if tag == "img":
            return self.image(node, page_no)

        warn.append(f"pág. {page_no}: bloco inesperado <{tag} class={cls}>")
        return self.blocks(node.children, page_no)

    def art(self, node, page_no, first):
        """Arte SVG: comentário + espaço vertical da mesma altura. Nada inventado."""
        self.art_count += 1
        style = node.style()
        width = TEXTWIDTH_IN
        m = re.match(r"([\d.]+)in", style.get("width", ""))
        if m:
            width = float(m.group(1))
        height = width  # reserva; recalculada pelo viewBox abaixo
        svgs = node.find_all("svg")
        viewbox = svgs[0].attrs.get("viewbox", "") if svgs else ""
        vb = viewbox.split()
        if len(vb) == 4:
            height = width * float(vb[3]) / float(vb[2])
        top = bottom = 0.0
        if "margin" in style:  # ex.: ".3in auto"
            m = re.match(r"([\d.]+)in", style["margin"])
            if m:
                top = bottom = float(m.group(1))
        mt = self.margin_top(node)
        if mt:
            top = mt
        lines = [
            f"% ARTE ORIGINAL NO HTML/PDF (página {page_no}): desenho em SVG "
            f"(viewBox {viewbox}), {width:.2f} pol de largura por "
            f"{height:.2f} pol de altura no original.",
            "% Espaço vertical reservado abaixo com a mesma altura; "
            "substituir pela arte final ao fechar o livro.",
        ]
        if top:
            # \parskip (0,085 pol) já separa do bloco anterior
            extra = top if first else max(top - 0.085, 0)
            lines.append(rf"\vspace*{{{extra:.3f}in}}" if first
                         else rf"\vspace{{{extra:.3f}in}}")
        lines.append(rf"\noindent\rule{{0pt}}{{{height:.3f}in}}\par")
        if bottom:
            lines.append(rf"\vspace{{{max(bottom - 0.085, 0):.3f}in}}")
        return lines

    def image(self, node, page_no):
        """Foto do autor: extrai o JPEG embutido e inclui flutuando à esquerda."""
        src = node.attrs.get("src", "")
        m = re.match(r"data:image/(\w+);base64,(.+)", src, re.S)
        if not m:
            self.warnings.append(f"pág. {page_no}: <img> sem data URI: {src[:60]}")
            return [f"% IMAGEM ORIGINAL NO HTML/PDF (página {page_no}): "
                    "não embutida; inserir manualmente."]
        ext = "jpg" if m.group(1) == "jpeg" else m.group(1)
        name = f"autor.{ext}"
        (self.out_dir / name).write_bytes(base64.b64decode(m.group(2)))
        self.photo_saved = name
        width = 1.5
        wm = re.match(r"([\d.]+)in", node.style().get("width", ""))
        if wm:
            width = float(wm.group(1))
        return [
            f"% Foto do autor extraída do HTML original (página {page_no}); "
            f"arquivo {name}, ao lado deste .tex.",
            rf"\begin{{wrapfigure}}{{l}}{{{width}in}}",
            rf"\includegraphics[width={width}in]{{{name}}}",
            r"\end{wrapfigure}",
        ]

    def table(self, node, page_no):
        grid = "grid" in node.classes
        rows = []
        for tr in node.find_all("tr"):
            cells = [c for c in tr.children
                     if isinstance(c, Node) and c.tag in ("th", "td")]
            rows.append(cells)
        ncols = max(len(r) for r in rows)
        if not grid and ncols == 2:
            # Registro conferido: no original a primeira coluna é mais
            # estreita (cerca de 40% da largura).
            spec = r"|>{\hsize=0.8\hsize}X|>{\hsize=1.2\hsize}X|"
        else:
            spec = "|" + "X|" * ncols
        stretch = "1.0" if grid else "1.65"
        lines = [
            r"{\fontsize{10.5}{12.6}\selectfont\setlength{\tabcolsep}{0.06in}"
            rf"\renewcommand{{\arraystretch}}{{{stretch}}}",
            rf"\begin{{tabularx}}{{\textwidth}}{{{spec}}}",
            r"\hline",
        ]
        for cells in rows:
            rendered = []
            for j, cell in enumerate(cells):
                text = inline(cell.children, self.warnings)
                if cell.tag == "th":
                    text = r"\thcell{" + text + "}"
                elif grid and j == 0:
                    text = r"\gridstrut " + text
                rendered.append(text)
            if cells and cells[0].tag == "th":
                lines.append(r"\rowcolor{headerbg}")
            lines.append(" & ".join(rendered) + r" \\")
            lines.append(r"\hline")
        lines.append(r"\end{tabularx}\par}")
        return lines

    def page(self, section, page_no):
        folio = None
        for div in section.find_all("div"):
            if "folio" in div.classes:
                folio = inline(div.children, self.warnings)
        lines = [f"% ===== Página {page_no} ====="]
        # Grades com mais de 6 linhas (páginas do registro): no original o
        # conteúdo invade a margem inferior e a última linha pautada fica
        # sobre o fólio; aqui a página é alongada para caber igual, sem
        # vazar para a página seguinte.
        for table in section.find_all("table"):
            if "grid" in table.classes and len(table.find_all("tr")) > 6:
                lines.append(r"\enlargethispage{0.45in} % como no original, "
                             "o conteúdo invade a margem inferior")
                break
        if folio is None:
            lines.append(r"\thispagestyle{empty} % página sem fólio no original")
        elif folio != str(page_no):
            self.warnings.append(
                f"pág. {page_no}: fólio do HTML é {folio!r}, diferente do "
                "número da página; o rodapé automático mostrará o número real")
        lines.extend(self.blocks(section.children, page_no, first=True))
        return lines


PREAMBLE = r"""% The Hidden Mathematics of the Universe -- miolo editável em LaTeX
% Paulo Sérgio de Andrade
%
% Gerado de miolo.html pelo conversor html-para-latex.py (ao lado deste
% arquivo). Uma página do HTML = uma página aqui, separadas por \clearpage;
% o texto é o do original, sem acréscimo nem corte.
%
% Compilar com XeLaTeX (ou LuaLaTeX), por exemplo:
%     xelatex the-hidden-mathematics-of-the-universe-miolo.tex
% Fontes: Noto Serif e Noto Sans (as do original). O sinal de raiz usa
% DejaVu Serif como reserva, porque a Noto Serif não tem esse glifo.
%
% Arte: os desenhos em SVG do original NÃO foram redesenhados. Onde eles
% estão, há um comentário "% ARTE ORIGINAL NO HTML/PDF" e um espaço
% vertical com a mesma altura da arte. A foto do autor foi extraída do
% HTML para autor.jpg, ao lado deste arquivo.
%
% Geometria e estilos reproduzem o CSS do HTML: 7x10 pol, margem interna
% 0,75 pol, externa 0,55 pol, topo 0,62 pol, base 1,02 pol; corpo
% 11,5/17,48 pt; kickers em Noto Sans negrito 9,5 pt, caixa alta,
% espaçamento de letras 0,2 em, cinza; títulos 32/22/13,5 pt.

\documentclass[11pt,twoside,openany]{book}

\usepackage[paperwidth=7in,paperheight=10in,
            inner=0.75in,outer=0.55in,top=0.62in,bottom=1.02in,
            footskip=0.29in,headheight=0pt,headsep=0pt]{geometry}
\usepackage{fontspec}
\setmainfont{Noto Serif}
\setsansfont{Noto Sans}
\newfontfamily\fallbackfont{DejaVu Serif}
\usepackage{newunicodechar}
\newunicodechar{√}{{\fallbackfont √}}
\usepackage[table]{xcolor}
\definecolor{ink}{HTML}{1C1C1C}
\definecolor{gray}{HTML}{555555}
\definecolor{linegray}{HTML}{AAAAAA}
\definecolor{headerbg}{HTML}{E7E7E7}
\definecolor{boxborder}{HTML}{333333}
\usepackage{array}
\usepackage{tabularx}
\usepackage{mdframed}
\usepackage{graphicx}
\usepackage{wrapfig}
\usepackage{fancyhdr}

% Fólio: centrado, Noto Sans 10 pt, cinza, a 0,7 pol da base da página.
\pagestyle{fancy}
\fancyhf{}
\fancyfoot[C]{\sffamily\fontsize{10}{12}\selectfont\color{gray}\thepage}
\renewcommand{\headrulewidth}{0pt}

% Corpo do texto: 11,5 pt com entrelinha 1,52, sem recuo, parágrafos
% separados por 0,085 pol, alinhado à esquerda como no original.
\renewcommand{\normalsize}{\fontsize{11.5}{17.48}\selectfont}
\normalsize
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.085in}
\raggedright
\raggedbottom
\hyphenpenalty=10000
\exhyphenpenalty=10000
\widowpenalty=0
\clubpenalty=0
\setlength{\columnsep}{0.25in} % respiro ao lado da foto do autor
\setlength{\intextsep}{0pt}
\setlength{\arrayrulewidth}{1.3pt}

% Kicker (rótulo acima do título): Noto Sans negrito 9,5 pt, caixa alta,
% espaçamento de letras 0,2 em, cinza.
\newcommand{\kick}[1]{{\sffamily\bfseries\fontsize{9.5}{11.4}\selectfont
  \addfontfeatures{LetterSpace=20}\color{gray}\MakeUppercase{#1}\par}}

% Títulos (h1/h2/h3 do HTML). Os \vspace somados ao \parskip reproduzem
% as margens do CSS.
\newcommand{\bookhone}[1]{\par\vspace{0.065in}%
  {\bfseries\fontsize{32}{35.2}\selectfont #1\par}\vspace{0.065in}}
\newcommand{\bookhtwo}[1]{\par\vspace{0.015in}%
  {\bfseries\fontsize{22}{25.08}\selectfont #1\par}\vspace{0.075in}}
\newcommand{\bookhthree}[1]{\par\vspace{0.075in}%
  {\bfseries\fontsize{13.5}{16.2}\selectfont #1\par}}

% Nome do autor na página de rosto: Noto Sans negrito 13 pt, 0,1 em.
\newcommand{\authorname}[1]{{\sffamily\bfseries\fontsize{13}{15.6}\selectfont
  \addfontfeatures{LetterSpace=10}#1\par}}

% Régua dupla sob o título (.rule do HTML).
\newcommand{\bookrule}{\par\vspace{0.055in}%
  {\color{ink}\hrule height 2pt}\vspace{2.75pt}%
  {\color{gray}\hrule height 1pt}\vspace{0.055in}}

% Caixa de dados do caso (.data do HTML): moldura de 1,5 pt.
\newmdenv[linewidth=1.5pt,linecolor=boxborder,
  innertopmargin=0.17in,innerbottommargin=0.17in,
  innerleftmargin=0.18in,innerrightmargin=0.18in,
  skipabove=0.075in,skipbelow=0.075in,nobreak=true]{databox}

% Linhas pautadas para escrever (.notes do HTML): uma a cada 0,36 pol.
\newcommand{\noteslines}[1]{{\parskip=0pt\par
  \count255=#1\relax
  \loop\ifnum\count255>0
    \vspace{0.36in}{\color{linegray}\hrule height 0.5pt}%
    \advance\count255 by -1\relax
  \repeat\par}}

% Parágrafo menor (.small do HTML), 10,5 pt.
\newcommand{\smallpar}[1]{{\fontsize{10.5}{15.96}\selectfont #1\par}}

% Linha do índice de casos: menor e com respiro curto entre linhas.
\newcommand{\indexpar}[1]{\vspace{-0.055in}%
  {\fontsize{10.5}{15.96}\selectfont #1\par}}

% Referência da lista de fontes (.src do HTML): 9,8 pt, recuo pendurado.
\newcommand{\srcpar}[1]{{\fontsize{9.8}{13.52}\selectfont
  \hangindent=0.18in\hangafter=1 #1\par}}

% Cabeçalho de grade: Noto Sans negrito 9,5 pt, centrado, fundo cinza claro.
\newcommand{\thcell}[1]{{\sffamily\bfseries\fontsize{9.5}{11.4}\selectfont
  \centering\arraybackslash\rule[-0.06in]{0pt}{0.25in}#1\par}}

% Altura da linha da grade de trabalho: 0,62 pol, como no HTML.
\newcommand{\gridstrut}{\rule[-0.20in]{0pt}{0.62in}}

\title{The Hidden Mathematics of the Universe}
\author{Paulo Sérgio de Andrade}

\begin{document}
\color{ink}
"""

ENDING = r"""
\end{document}
"""


def main(argv):
    here = Path(__file__).resolve().parent
    src = Path(argv[1]) if len(argv) > 1 else here.parent / "miolo.html"
    dst = (Path(argv[2]) if len(argv) > 2
           else here / "the-hidden-mathematics-of-the-universe-miolo.tex")
    dst.parent.mkdir(parents=True, exist_ok=True)

    parser = TreeBuilder()
    parser.feed(src.read_text(encoding="utf-8"))
    sections = [s for s in parser.root.find_all("section") if "page" in s.classes]
    if not sections:
        sys.exit(f"nenhuma <section class=\"page\"> em {src}")

    conv = Converter(dst.parent)
    out = [PREAMBLE]
    for i, section in enumerate(sections, start=1):
        out.extend(conv.page(section, i))
        if i < len(sections):
            out.append(r"\clearpage")
        out.append("")
    out.append(ENDING)
    dst.write_text("\n".join(out), encoding="utf-8")

    print(f"{src} -> {dst}")
    print(f"páginas: {len(sections)}; artes SVG reservadas: {conv.art_count}; "
          f"foto: {conv.photo_saved or 'nenhuma'}")
    for w in conv.warnings:
        print("AVISO:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
