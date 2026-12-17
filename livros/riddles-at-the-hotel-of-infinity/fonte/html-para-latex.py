#!/usr/bin/env python3
"""Converte o miolo HTML de "Riddles at the Hotel of Infinity" em LaTeX editável.

Fonte: ../miolo.html (246 <section class="page">, CSS 7x10 pol,
padding .58in .62in .8in). Saída: riddles-at-the-hotel-of-infinity-miolo.tex
ao lado deste script. Uma página do HTML = uma página do LaTeX (\\clearpage).

Arte SVG não é redesenhada nem inventada: cada SVG vira um comentário
"% ARTE ORIGINAL NO HTML/PDF" + \\vspace* com a altura que a arte ocupava
(largura do estilo x proporção do viewBox). A foto do autor é referenciada
como fonte/autor.jpg (layout do GitHub), com fallback para ../autor.jpg
(layout local) e, sem o arquivo, um espaço reservado comentado.

Compilar com XeLaTeX ou LuaLaTeX (fontspec, Noto Serif / Noto Sans):
    xelatex riddles-at-the-hotel-of-infinity-miolo.tex

Uso: python3 html-para-latex.py [miolo.html] [saida.tex]
Sem BeautifulSoup no ambiente: usa html.parser da biblioteca padrão.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

TEXTWIDTH_IN = 7.0 - 2 * 0.62  # 5.76 pol, do padding lateral do CSS
VOID = {"br", "img", "meta", "hr", "link", "input"}


class Node:
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []  # str | Node

    @property
    def classes(self):
        return self.attrs.get("class", "").split()

    @property
    def style(self):
        return self.attrs.get("style", "")


class DOM(HTMLParser):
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
        if self.stack[-1].tag in ("style", "script"):
            return
        self.stack[-1].children.append(data)


# ---------------------------------------------------------------- escape
_ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    # Noto Serif/Sans não têm U+2192; a seta matemática extrai como "→".
    "→": r"$\rightarrow$",
    "\xa0": r"\hspace{0.5em}",
}


def esc(text):
    return "".join(_ESCAPES.get(c, c) for c in text)


def style_in(style, prop):
    """Lê uma medida em polegadas de uma propriedade CSS inline."""
    m = re.search(rf"(?:^|;)\s*{prop}\s*:\s*([0-9.]+)in", style)
    return float(m.group(1)) if m else None


def margin_top_bottom(style):
    """(topo, base) em polegadas a partir de margin-top / margin shorthand."""
    top = style_in(style, "margin-top")
    bottom = style_in(style, "margin-bottom")
    m = re.search(r"(?:^|;)\s*margin\s*:\s*([^;]+)", style)
    if m:
        parts = m.group(1).split()
        vals = [float(p[:-2]) if p.endswith("in") else 0.0 for p in parts]
        if vals:
            if top is None:
                top = vals[0]
            if bottom is None:
                bottom = vals[2] if len(vals) >= 3 else vals[0]
    return top or 0.0, bottom or 0.0


def fmt_in(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") + "in"


# ---------------------------------------------------------------- inline
def inline(node):
    """Filhos de um nó como texto LaTeX inline."""
    out = []
    for child in node.children:
        if isinstance(child, str):
            out.append(esc(re.sub(r"\s+", " ", child)))
        elif child.tag == "b":
            out.append(r"\textbf{" + inline(child).strip() + "}")
        elif child.tag == "i":
            out.append(r"\textit{" + inline(child).strip() + "}")
        elif child.tag == "br":
            out.append(r"\\")
        elif child.tag == "span" and "tag" in child.classes:
            out.append(r"\roomtag{" + inline(child).strip() + r"}\hspace{0.05in}")
        elif child.tag == "span" and "float:right" in child.style.replace(" ", ""):
            out.append(r"\hfill " + inline(child).strip())
        elif child.tag == "span" and "small" in child.classes:
            out.append(r"{\smalltext " + inline(child).strip() + "}")
        elif child.tag == "svg":
            out.append("% ARTE ORIGINAL NO HTML/PDF (svg inline)\n")
        else:  # span/div genérico em contexto inline: só o conteúdo
            out.append(inline(child))
    text = "".join(out)
    text = re.sub(r" +", " ", text)
    text = text.replace(r"\\ ", r"\\").replace(r" \\", r"\\")
    return text


# ---------------------------------------------------------------- blocos
stats = {"svg": 0, "tabelas": 0, "tags": 0, "notas": 0}


def art_block(div):
    """Div que contém um SVG: comentário + altura reservada, sem inventar arte."""
    svg = next(c for c in div.children if isinstance(c, Node) and c.tag == "svg")
    stats["svg"] += 1
    vb = [float(v) for v in svg.attrs.get("viewbox", "0 0 1 1").split()]
    width = style_in(div.style, "width") or TEXTWIDTH_IN
    height = width * (vb[3] / vb[2]) if vb[2] else 0.0
    top, bottom = margin_top_bottom(div.style)
    lines = [
        f"% ARTE ORIGINAL NO HTML/PDF: svg viewBox=\"{svg.attrs.get('viewbox', '')}\""
        f" ocupando {fmt_in(width)} x {fmt_in(height)} nesta posição;"
        " redesenhar/inserir o vetor aqui.",
    ]
    if top:
        lines.append(rf"\vspace*{{{fmt_in(top)}}}")
    lines.append(rf"\vspace*{{{fmt_in(height)}}}")
    if bottom:
        lines.append(rf"\vspace*{{{fmt_in(bottom)}}}")
    return lines


def table_block(table):
    stats["tabelas"] += 1
    grid = "grid" in table.classes
    rows = []
    for tr in table.children:
        if not isinstance(tr, Node) or tr.tag != "tr":
            continue
        cells = [c for c in tr.children
                 if isinstance(c, Node) and c.tag in ("th", "td")]
        rows.append(cells)
    header = [inline(c).strip() for c in rows[0]] if rows else []
    if grid:
        spec = r"|>{\raggedright\arraybackslash}p{1.20in}" \
               r"|>{\raggedright\arraybackslash}p{1.80in}" \
               r"|>{\raggedright\arraybackslash}X|"
    elif header and header[0] == "Wing":  # tabela-mapa da p. 9
        spec = r"|>{\raggedright\arraybackslash}p{1.55in}" \
               r"|>{\raggedright\arraybackslash}p{1.95in}" \
               r"|>{\raggedright\arraybackslash}X|"
    else:  # tabelas de solução Room/Guest/Object
        spec = r"|>{\raggedright\arraybackslash}p{0.80in}" \
               r"|>{\raggedright\arraybackslash}p{1.35in}" \
               r"|>{\raggedright\arraybackslash}X|"
    lines = [r"{\tabletext{1}" if grid else r"{\tabletext{1.7}", rf"\begin{{tabularx}}{{\textwidth}}{{{spec}}}", r"\hline"]
    for r, cells in enumerate(rows):
        rendered = []
        for c in cells:
            txt = inline(c).strip()
            if c.tag == "th":
                txt = (r"\centering\arraybackslash\sffamily\bfseries\fontsize{9.5}{11}"
                       r"\selectfont\addfontfeature{LetterSpace=6}"
                       r"\rule[-0.10in]{0pt}{0.29in} " + txt
                       if grid else r"\centering\arraybackslash\bfseries " + txt)
            elif grid and not rendered:
                # altura da célula .grid td = .72in no CSS (border-box)
                txt = r"\rule[-0.48in]{0pt}{0.72in}" + txt
            rendered.append(txt)
        if r == 0 and grid:
            lines.append(r"\rowcolor[gray]{0.905}")
        lines.append(" & ".join(rendered) + r" \\ \hline")
    lines += [r"\end{tabularx}\par}"]
    return lines


def block(node, centered=False):
    """Um nó de bloco -> lista de linhas LaTeX."""
    tag, cls = node.tag, node.classes
    if tag == "div" and "kick" in cls:
        return [r"\kicker{" + inline(node).strip() + "}"]
    if tag == "div" and "rule" in cls:
        return [r"\bookrule"]
    if tag == "div" and "folio" in cls:
        return []  # fólio vira rodapé (fancyhdr), conferido em main()
    if tag == "div" and "notes" in cls:
        # sem parskip entre linhas pautadas: cada uma já tem .34in do CSS
        lines = [r"{\setlength{\parskip}{0pt}\setlength{\lineskip}{0pt}"]
        for child in node.children:
            if isinstance(child, Node) and child.tag == "div":
                stats["notas"] += 1
                lines.append(r"\noteline{" + inline(child).strip() + "}")
        lines.append(r"\par}")
        return lines
    if tag == "div" and any(isinstance(c, Node) and c.tag == "svg"
                            for c in node.children):
        return art_block(node)
    if tag == "div":
        top, _ = margin_top_bottom(node.style)
        lines = [rf"\vspace*{{{fmt_in(top)}}}"] if top else []
        inner_centered = centered or "center" in cls
        body = blocks(node, inner_centered)
        if "center" in cls and not centered:
            lines += [r"{\centering"] + body + [r"\par}"]
        else:
            lines += body
        return lines
    if tag == "h1":
        return [r"\booktitle{" + inline(node).strip() + "}"]
    if tag == "h2":
        return [r"\bookheading{" + inline(node).strip() + "}"]
    if tag == "h3":
        return [r"\booksubheading{" + inline(node).strip() + "}"]
    if tag == "p":
        top, _ = margin_top_bottom(node.style)
        top = max(0.0, top - 0.09)  # o parágrafo já soma parskip de 0.09in
        lines = [rf"\vspace*{{{fmt_in(top)}}}"] if top else []
        text = inline(node).strip()
        if "letter-spacing" in node.style:  # nome do autor, p. 3
            return lines + [r"\authorname{" + text + "}"]
        if "font-size:15pt" in node.style.replace(" ", ""):
            text = r"{\fontsize{15}{23}\selectfont " + text + r"\par}"
            return lines + [r"{\centering " + text + "}"] if "center" in cls \
                else lines + [text]
        if "small" in cls:
            text = r"{\smalltext " + text + r"\par}"
        else:
            text = text + r"\par"
        if "center" in cls and not centered:
            text = r"{\centering " + text + "}"
        return lines + [text]
    if tag == "ol":
        lines = [r"{\listtext\begin{enumerate}"
                 r"[leftmargin=0.28in,itemsep=0.08in,parsep=0pt,topsep=0.08in]"]
        for li in node.children:
            if isinstance(li, Node) and li.tag == "li":
                lines.append(r"\item " + inline(li).strip())
        lines.append(r"\end{enumerate}}")
        return lines
    if tag == "table":
        return table_block(node)
    if tag == "img":
        return [
            r"% Foto do autor: data URI no HTML; arquivo em fonte/autor.jpg"
            r" (GitHub) ou ../autor.jpg (local).",
            r"\begin{wrapfigure}{l}{1.55in}",
            r"\IfFileExists{fonte/autor.jpg}"
            r"{\includegraphics[width=1.55in]{fonte/autor.jpg}}"
            r"{\IfFileExists{../autor.jpg}"
            r"{\includegraphics[width=1.55in]{../autor.jpg}}"
            r"{\vspace*{2.10in}}}",
            r"\end{wrapfigure}",
        ]
    if tag == "svg":
        return art_block(node)
    return blocks(node, centered)


def blocks(node, centered=False):
    lines = []
    for child in node.children:
        if isinstance(child, str):
            if child.strip():
                lines.append(esc(re.sub(r"\s+", " ", child)).strip() + r"\par")
        else:
            lines += block(child, centered)
    return lines


PREAMBLE = r"""% Riddles at the Hotel of Infinity -- miolo editável em LaTeX
% Paulo Sérgio de Andrade
%
% Gerado por html-para-latex.py a partir de ../miolo.html (246 páginas,
% 7x10 pol). Não editar à mão sem registrar: regerar sobrescreve.
% Compilar com XeLaTeX ou LuaLaTeX (fontspec; Noto Serif / Noto Sans):
%     xelatex riddles-at-the-hotel-of-infinity-miolo.tex
%
% Uma página do HTML = uma página aqui (\clearpage ao fim de cada uma).
% Arte SVG não foi redesenhada: cada ocorrência é um comentário
% "% ARTE ORIGINAL NO HTML/PDF" + \vspace* com a altura original.
% Foto do autor: fonte/autor.jpg (GitHub) ou ../autor.jpg (local).
\documentclass[11pt]{article}
\usepackage[paperwidth=7in,paperheight=10in,
  top=0.58in,bottom=0.8in,left=0.62in,right=0.62in,footskip=0.25in]{geometry}
\usepackage{fontspec}
\setmainfont{Noto Serif}
\setsansfont{Noto Sans}
\usepackage[table]{xcolor}
\usepackage{graphicx}
\usepackage{tabularx}
\usepackage{array}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{wrapfig}

\definecolor{ink}{HTML}{1C1C1C}
\definecolor{gray55}{HTML}{555555}
\color{ink}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.09in} % margem de p no CSS (colapsada entre blocos)
\renewcommand{\baselinestretch}{1}
\emergencystretch=2em % evita linhas estourando a margem

% p: 11.5pt/1.55 | .small: 10.5pt | ol: 12.5pt/1.47 | td: 10.5pt
\newcommand{\bodytext}{\fontsize{11.5}{17.8}\selectfont}
\newcommand{\smalltext}{\fontsize{10.5}{16.3}\selectfont}
\newcommand{\listtext}{\fontsize{12.5}{18.4}\selectfont}
\newcommand{\tabletext}[1]{\fontsize{10.5}{14}\selectfont
  \setlength{\tabcolsep}{0.07in}\setlength{\arrayrulewidth}{1.05pt}
  \renewcommand{\arraystretch}{#1}}

% .kick: 9.5pt Noto Sans bold, letter-spacing .22em, uppercase, #555
\newcommand{\kicker}[1]{{\par\sffamily\bfseries\fontsize{9.5}{11}\selectfont
  \addfontfeature{LetterSpace=22}\color{gray55}\MakeUppercase{#1}\par}}
% h1: 34pt/1.08, margem .15in | h2: 23pt/1.12, .1/.18in | h3: 14pt, .18/.08in
% vspaces já descontam o parskip de 0.09in que o bloco seguinte soma,
% imitando o colapso de margens do CSS (h1 .15in, h2 .1/.18in, h3 .18/.08in)
\newcommand{\booktitle}[1]{{\par\vspace{0.06in}\bfseries
  \fontsize{34}{36.7}\selectfont #1\par\vspace{0.06in}}}
\newcommand{\bookheading}[1]{{\par\vspace{0.01in}\bfseries
  \fontsize{23}{25.8}\selectfont #1\par\vspace{0.09in}}}
\newcommand{\booksubheading}[1]{{\par\vspace{0.09in}\bfseries
  \fontsize{14}{17}\selectfont #1\par}}
% .rule: borda dupla (2px + 1px), margem .16in
\newcommand{\bookrule}{{\par\vspace{0.07in}\hrule height 1.5pt
  \vspace{3pt}\hrule height 0.75pt\vspace{0.07in}}}
% .tag: etiqueta de quarto (borda arredondada no CSS; aqui, caixa simples)
\newcommand{\roomtag}[1]{{\sffamily\fontsize{10.5}{13}\selectfont
  \setlength{\fboxsep}{4pt}\fbox{#1}}}
% nome do autor na folha de rosto: 13pt Noto Sans bold, letter-spacing .12em
\newcommand{\authorname}[1]{{\par\sffamily\bfseries\fontsize{13}{16}\selectfont
  \addfontfeature{LetterSpace=12}#1\par}}
% .notes div: linha pautada de .34in com borda inferior
\newcommand{\noteline}[1]{\par\noindent
  \begin{minipage}[b][0.34in][t]{\textwidth}\smalltext #1\strut\par\vfill
  \hrule height 0.75pt\end{minipage}\par}

% .folio: 10pt Noto Sans #555, centrado a .45in da base
\fancypagestyle{folio}{\fancyhf{}\renewcommand{\headrulewidth}{0pt}
  \fancyfoot[C]{\sffamily\fontsize{10}{12}\selectfont\color{gray55}\thepage}}
\pagestyle{folio}

\begin{document}
\bodytext
"""


def main():
    here = Path(__file__).resolve().parent
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / "miolo.html"
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else \
        here / "riddles-at-the-hotel-of-infinity-miolo.tex"
    dom = DOM()
    dom.feed(src.read_text(encoding="utf-8"))
    pages = []

    def collect(node):
        for c in node.children:
            if isinstance(c, Node):
                if c.tag == "section" and "page" in c.classes:
                    pages.append(c)
                else:
                    collect(c)
    collect(dom.root)
    stats["tags"] = src.read_text(encoding="utf-8").count('class="tag"')

    out = [PREAMBLE]
    for i, page in enumerate(pages, 1):
        folio = None
        for c in page.children:
            if isinstance(c, Node) and "folio" in c.classes:
                folio = inline(c).strip()
        if folio is not None and folio != str(i):
            raise SystemExit(f"fólio {folio} != página {i}; revisar conversor")
        out.append(f"% ===== Página {i} de {len(pages)} (HTML .page {i}) =====")
        if folio is None:
            out.append(r"\thispagestyle{empty}")
        out += blocks(page)
        if i < len(pages):
            out.append(r"\clearpage")
        out.append("")
    out.append(r"\end{document}")
    dst.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{dst}: {len(pages)} páginas, {stats['svg']} artes SVG comentadas, "
          f"{stats['tabelas']} tabelas, {stats['tags']} tags de quarto, "
          f"{stats['notas']} linhas de notas, {dst.stat().st_size} bytes")


if __name__ == "__main__":
    main()
