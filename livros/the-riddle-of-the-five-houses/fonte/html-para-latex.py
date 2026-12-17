#!/usr/bin/env python3
"""Converte o miolo HTML de 'The Riddle of the Five Houses' em LaTeX editável.

Fonte:  ../provas/miolo.html  (300 <section class="page">, 7x10 pol)
Saída:  the-riddle-of-the-five-houses-miolo.tex  (XeLaTeX, fontspec)

Uma página do HTML = uma página do LaTeX (\\clearpage entre elas, fólio e
supressão de fólio preservados). Arte SVG não é inventada nem redesenhada:
cada ocorrência vira um comentário "% ARTE ORIGINAL NO HTML/PDF: ..." e um
\\vspace da altura aproximada da arte, para manter a paginação. A foto do
autor é referenciada como fonte/arte/autor-pb.jpg (caminho na pasta do livro
no GitHub: livros/the-riddle-of-the-five-houses/), protegida por
\\IfFileExists para o .tex compilar mesmo sem a foto ao lado.

Uso:  python3 html-para-latex.py [miolo.html] [saida.tex]
Sem argumentos, usa os caminhos relativos a este script.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_HTML = HERE.parent / "provas" / "miolo.html"
DEFAULT_TEX = HERE / "the-riddle-of-the-five-houses-miolo.tex"

VOID = {"br", "img", "meta", "link", "hr", "input"}


class Node:
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []  # Node | str

    @property
    def classes(self):
        return self.attrs.get("class", "").split()

    def text(self):
        out = []
        for c in self.children:
            out.append(c if isinstance(c, str) else c.text())
        return "".join(out)


class DomParser(HTMLParser):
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


# ---------------------------------------------------------------- escaping
_ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "☐": r"{\checkboxfont ☐}",
}


def esc(text):
    return "".join(_ESCAPES.get(c, c) for c in text)


def collapse(text):
    return re.sub(r"\s+", " ", text)


# ------------------------------------------------------------------- inline
def inline(node, ctx):
    """Renderiza o conteúdo inline de um nó (texto, b, i, span, br)."""
    parts = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(esc(collapse(child)))
        elif child.tag == "br":
            parts.append(r"\\")
        elif child.tag == "b":
            parts.append(r"\textbf{" + inline(child, ctx).strip() + "}")
        elif child.tag in ("i", "em"):
            parts.append(r"\textit{" + inline(child, ctx).strip() + "}")
        elif child.tag == "span":
            if "answer" in ctx.get("parent_classes", []):
                width = "0.6in" if "short" in child.classes else "2.2in"
                parts.append(r"\answerblank{" + width + "}")
            else:
                parts.append(inline(child, ctx))
        elif child.tag == "svg":
            parts.append(art_comment(child, ctx))
        elif child.tag == "img":
            parts.append(author_photo(child))
        else:
            parts.append(inline(child, ctx))
    return collapse("".join(parts)).replace(" \\\\", r"\\").strip()


def art_comment(svg, ctx):
    """Comentário + espaço reservado; a arte em si fica fora (não inventar)."""
    label = svg.attrs.get("aria-label", "arte sem legenda no HTML")
    height = ctx.get("art_height", "0.95in")
    return (f"% ARTE ORIGINAL NO HTML/PDF: {label} (SVG omitido; "
            f"repor a arte neste ponto)\n\\vspace*{{{height}}}\n")


def author_photo(img):
    return (
        "% ARTE ORIGINAL NO HTML/PDF: foto do autor (autor-pb.jpg)\n"
        "\\begin{wrapfigure}{l}{1.65in}\n"
        "  \\vspace*{-0.12in}\n"
        "  \\IfFileExists{fonte/arte/autor-pb.jpg}"
        "{\\includegraphics[width=1.65in]{fonte/arte/autor-pb.jpg}}"
        "{\\fbox{\\parbox[c][2.2in][c]{1.55in}{\\centering\\small foto do autor}}}\n"
        "\\end{wrapfigure}\n"
    )


# -------------------------------------------------------------------- block
# Tamanhos por densidade (espelham o CSS: .dense1/.dense2 encolhem o caso).
DENSE = {
    0: dict(body="11.5/16.7", parskip="6pt", vin="0.56in", evidence="11/14.9",
            clue="10.5/13.7", clue_sep="3pt", h2="20.5/23"),
    1: dict(body="11.2/15.7", parskip="5pt", vin="0.47in", evidence="11/14.9",
            clue="10.3/13.0", clue_sep="2.3pt", h2="20.5/23"),
    2: dict(body="11/15.0", parskip="4.5pt", vin="0.41in", evidence="10.5/14.2",
            clue="10.1/12.4", clue_sep="2pt", h2="19.5/21.8"),
}


def fontsize(spec):
    size, lead = spec.split("/")
    return rf"\fontsize{{{size}}}{{{lead}}}\selectfont "


def render_children(node, ctx):
    out = []
    for child in node.children:
        if isinstance(child, str):
            if child.strip():
                out.append(esc(collapse(child).strip()) + "\n")
        else:
            out.append(render_block(child, ctx))
    return "".join(out)


def render_block(node, ctx):
    tag, cls = node.tag, node.classes
    ctx = dict(ctx)
    ctx["parent_classes"] = cls

    if tag in ("head", "style", "title", "meta"):
        return ""
    if tag == "svg":
        return art_comment(node, ctx) + "\n"
    if tag == "img":
        return author_photo(node) + "\n"
    if tag == "h1":
        return r"\booktitle{" + inline(node, ctx) + "}\n\n"
    if tag == "h2":
        size, lead = DENSE[ctx["dense"]]["h2"].split("/")
        extra = r"\vspace{0.02in}" if "sheet" in cls else ""
        return (r"\chaptertitle{" + size + "}{" + lead + "}{"
                + inline(node, ctx) + "}" + extra + "\n\n")
    if tag == "h3":
        return r"\sectionlabel{" + esc(collapse(node.text()).strip().upper()) + "}\n\n"
    if tag == "ol":
        return render_list(node, ctx)
    if tag == "table":
        return render_table(node, ctx)
    if tag == "p":
        return render_paragraph(node, ctx)
    if tag == "div":
        return render_div(node, ctx)
    if tag in ("section", "body", "html"):
        return render_children(node, ctx)
    # qualquer outra coisa: desce nos filhos
    return render_children(node, ctx)


def render_paragraph(node, ctx):
    cls = node.classes
    text = inline(node, ctx)
    if not text:
        return ""
    if "lead" in cls:
        return "{\\fontsize{14}{19}\\selectfont " + text + "\\par}\n\n"
    if "caption" in cls:
        return "{\\centering\\itshape " + text + "\\par}\n\n"
    if "author" in cls:
        return ("{\\sffamily\\bfseries\\fontsize{13}{16}\\selectfont"
                "\\addfontfeature{LetterSpace=12} " + text + "\\par}\n\n")
    if "sig" in cls:
        return "{\\itshape\\fontsize{16}{20}\\selectfont " + text + "\\par}\n\n"
    if "chain" in cls:
        return "{\\fontsize{10}{13.5}\\selectfont " + text + "\\par}\n\n"
    if ctx.get("in_lists"):
        return "{\\fontsize{10}{13}\\selectfont " + text + "\\par}\n\n"
    if ctx.get("in_record"):
        return "{\\fontsize{9.5}{12.5}\\selectfont " + text + "\\par}\n\n"
    return text + "\n\n"


def render_list(node, ctx):
    cls = node.classes
    if "clues" in cls:
        d = DENSE[ctx["dense"]]
        font, sep = d["clue"], d["clue_sep"]
    else:  # .big
        font, sep = "10.5/13.7", "5.8pt"
    lines = [r"\begin{enumerate}[leftmargin=0.32in,labelsep=0.08in,"
             f"itemsep={sep},topsep=2pt,parsep=0pt]"]
    lines.append("{" + fontsize(font))
    for li in node.children:
        if isinstance(li, Node) and li.tag == "li":
            lines.append(r"\item " + inline(li, ctx))
    lines.append("}")
    lines.append(r"\end{enumerate}")
    return "\n".join(lines) + "\n\n"


def render_table(node, ctx):
    cls = node.classes
    small = "small" in cls
    if small:
        row_h, font = "0.34in", "8.5/10.5"
    elif ctx.get("sheet") == 5:
        row_h, font = "0.63in", "9.5/11.5"
    else:
        row_h, font = "0.72in", "9.5/11.5"
    half = float(row_h[:-2]) / 2
    strut = rf"\rule[-{half:.3f}in]{{0pt}}{{{row_h}}}"
    rows = [c for c in node.children if isinstance(c, Node) and c.tag == "tr"]
    out = [r"{\sffamily" + fontsize(font) + r"\setlength{\tabcolsep}{3pt}"]
    out.append(r"\begin{tabular}{|C{0.88in}|C{0.88in}|C{0.88in}|C{0.88in}"
               r"|C{0.88in}|C{0.88in}|}")
    out.append(r"\hline")
    for r_i, tr in enumerate(rows):
        cells = [c for c in tr.children
                 if isinstance(c, Node) and c.tag in ("th", "td")]
        rendered = []
        for c_i, cell in enumerate(cells):
            content = inline(cell, ctx)
            if cell.tag == "th":
                content = r"\textbf{" + content + "}" if content else ""
                if c_i == 0 and r_i > 0:
                    content = r"\cellcolor{gray!15}" + content
            if c_i == 0:
                strut_here = strut if r_i > 0 else r"\rule[-0.13in]{0pt}{0.30in}"
                if content.startswith(r"\cellcolor"):
                    head, _, rest = content.partition("}")
                    content = head + "}" + strut_here + rest
                else:
                    content = strut_here + content
            rendered.append(content)
        prefix = r"\rowcolor{gray!20} " if r_i == 0 else ""
        out.append(prefix + " & ".join(rendered) + r" \\ \hline")
    out.append(r"\end{tabular}}")
    return "\n".join(out) + "\n\n"


def render_cards(node, ctx):
    cards = [c for c in node.children if isinstance(c, Node) and c.tag == "p"]
    out = []
    for i in range(0, len(cards), 2):
        pair = cards[i:i + 2]
        cells = []
        for card in pair:
            cells.append(
                "\\begin{minipage}[t]{0.485\\textwidth}\n"
                "\\begin{cardbox}\n" + inline(card, ctx) + "\n"
                "\\end{cardbox}\n\\end{minipage}")
        out.append("\\noindent " + "\\hfill\n".join(cells) + "\n\n\\vspace{0.14in}\n\n")
    return "".join(out)


def render_record(node, ctx):
    items = [c for c in node.children if isinstance(c, Node) and c.tag == "p"]
    half = (len(items) + 1) // 2
    ctx = dict(ctx, in_record=True)
    cols = []
    for group in (items[:half], items[half:]):
        body = "".join(render_paragraph(p, ctx) for p in group)
        cols.append("\\begin{minipage}[t]{0.485\\textwidth}\n"
                    "\\setlength{\\parskip}{4pt}\n" + body
                    + "\\end{minipage}")
    return "\\noindent " + "\\hfill\n".join(cols) + "\n\n"


def render_div(node, ctx):
    cls = node.classes
    ctx = dict(ctx, parent_classes=cls)

    if "folio" in cls:
        return ""  # fólio vai pelo rodapé (fancyhdr), número da página
    if "inner" in cls:
        return render_children(node, ctx)
    if "kicker" in cls:
        return (r"\kicker{" + esc(collapse(node.text()).strip().upper())
                + "}\n\n")
    if "vin" in cls:
        ctx["art_height"] = DENSE[ctx["dense"]]["vin"]
        return render_children(node, ctx)
    if "frontis" in cls:
        ctx["art_height"] = "2.9in"  # svg 1000x520 em ~5.6in de largura
        return "\\vspace*{1.4in}\n" + render_children(node, ctx)
    if "evidence" in cls:
        d = DENSE[ctx["dense"]]
        return ("\\begin{evidencebox}\n{" + fontsize(d["evidence"])
                + inline(node, ctx) + "}\n\\end{evidencebox}\n\n")
    if "toc" in cls:
        out = []
        for p in node.children:
            if isinstance(p, Node) and p.tag == "p":
                spans = [c for c in p.children
                         if isinstance(c, Node) and c.tag == "span"]
                page_no = spans[0].text().strip() if spans else ""
                title = "".join(
                    c if isinstance(c, str) else ("" if c.tag == "span" else c.text())
                    for c in p.children)
                out.append(r"\tocline{" + esc(collapse(title).strip())
                           + "}{" + esc(page_no) + "}\n")
        return "".join(out) + "\n"
    if "cards" in cls:
        return render_cards(node, ctx)
    if "record" in cls:
        return render_record(node, ctx)
    if "hint" in cls:
        out = []
        for child in node.children:
            if isinstance(child, Node) and child.tag == "b":
                out.append(r"\noindent\textbf{" + inline(child, ctx) + "}\n\n")
            elif isinstance(child, Node):
                out.append(render_block(child, ctx))
        out.append("\\noindent\\rule{\\textwidth}{0.4pt}\n\n\\vspace{0.06in}\n\n")
        return "".join(out)
    if "sol" in cls:
        return render_children(node, ctx) + "\\vspace{0.18in}\n\n"
    if "lists" in cls:
        ctx["in_lists"] = True
        return ("{\\setlength{\\parskip}{3pt}\n"
                + render_children(node, ctx) + "}\n\n")
    if "answer" in cls:
        return ("{\\fontsize{13}{16}\\selectfont " + inline(node, ctx)
                + "\\par}\n\n\\vspace{0.08in}\n\n")
    if "notes" in cls:
        count = sum(1 for c in node.children
                    if isinstance(c, Node) and c.tag == "i")
        return "\\noteline\n" * count + "\n"
    if "line" in cls:
        return ("\\begin{center}\\rule{4in}{0.8pt}\\end{center}\n\n")
    if "copyright" in cls:
        return ("\\vspace*{5.8in}\n{\\fontsize{10}{13.5}\\selectfont\n"
                + render_children(node, ctx) + "}\n\n")
    if "center" in cls:
        top = {"half": "2.2in", "title": "1.1in", "part": "2in",
               "colophon": "2.6in"}.get(
                   next((c for c in cls if c in
                         ("half", "title", "part", "colophon")), ""), "1.5in")
        return ("\\vspace*{" + top + "}\n{\\centering\n"
                + render_children(node, ctx) + "\\par}\n\n")
    # case / sheet4 / sheet5 / dense*: só ajustam o contexto
    if "dense1" in cls:
        ctx["dense"] = 1
    if "dense2" in cls:
        ctx["dense"] = 2
    if "sheet4" in cls:
        ctx["sheet"] = 4
    if "sheet5" in cls:
        ctx["sheet"] = 5
    if "case" in cls or "dense1" in cls or "dense2" in cls:
        d = DENSE[ctx["dense"]]
        return ("{" + fontsize(d["body"]) + "\n"
                + render_children(node, ctx) + "}\n\n")
    return render_children(node, ctx)


# ------------------------------------------------------------------ preamble
PREAMBLE = r"""% The Riddle of the Five Houses -- miolo editável em LaTeX
% Paulo Sérgio de Andrade
%
% Gerado de provas/miolo.html por html-para-latex.py (não editar o gerador
% para corrigir texto: edite este .tex; o conversor é só a origem).
% Compilar com XeLaTeX (testado; LuaLaTeX não resolveu "Noto Serif" neste
% ambiente):  xelatex the-riddle-of-the-five-houses-miolo.tex
% Formato 7x10 pol, margens do HTML original (interna 0.65in, externa 0.55in,
% topo 0.45in, base 0.42in). Uma página do HTML = uma página aqui.
% Arte SVG do HTML não foi redesenhada: cada ocorrência está marcada com
% "% ARTE ORIGINAL NO HTML/PDF" e um \vspace da altura aproximada.
% Foto do autor: fonte/arte/autor-pb.jpg (relativo a esta pasta no GitHub).
\documentclass[11pt,twoside]{article}
\usepackage[paperwidth=7in,paperheight=10in,inner=0.65in,outer=0.55in,
            top=0.45in,bottom=0.42in,footskip=0.25in]{geometry}
\usepackage{fontspec}
\setmainfont{Noto Serif}
\setsansfont{Noto Sans}
\newfontfamily\checkboxfont{Noto Sans Symbols2}
\usepackage[english]{babel}
\usepackage{graphicx}
\usepackage{wrapfig}
\usepackage{array}
\usepackage[table]{xcolor}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage[most]{tcolorbox}

\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\setlength{\topskip}{11pt}
\raggedbottom
\setlength{\emergencystretch}{2em}

\pagestyle{fancy}
\fancyhf{}
\fancyfoot[C]{\sffamily\fontsize{10}{12}\selectfont\color{black!65}\thepage}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}

\newcolumntype{C}[1]{>{\centering\arraybackslash}m{#1}}

\newcommand{\kicker}[1]{{\par\noindent\sffamily\bfseries
  \fontsize{9.5}{11.5}\selectfont\addfontfeature{LetterSpace=16}
  \color{black!70}#1\par}\vspace{0.04in}}
\newcommand{\booktitle}[1]{{\par\fontsize{38}{40}\selectfont #1\par}
  \vspace{0.18in}}
\newcommand{\chaptertitle}[3]{{\par\noindent\bfseries
  \fontsize{#1}{#2}\selectfont #3\par}\vspace{0.14in}}
\newcommand{\sectionlabel}[1]{{\par\noindent\sffamily\bfseries
  \fontsize{11}{13}\selectfont\addfontfeature{LetterSpace=8}
  #1\par}\vspace{0.06in}}
\newcommand{\tocline}[2]{\par\noindent #1 \dotfill #2\par\vspace{0.17in}}
\newcommand{\noteline}{\par\vspace{0.335in}\hrule height 0.4pt}
\newcommand{\answerblank}[1]{\rule[-2pt]{#1}{0.8pt}}

\newtcolorbox{evidencebox}{colback=gray!12,colframe=black,boxrule=0.8pt,
  arc=0pt,left=0.14in,right=0.14in,top=0.1in,bottom=0.1in,
  before skip=0.1in,after skip=0.12in}
\newtcolorbox{cardbox}{colback=gray!8,colframe=black!55,boxrule=0.5pt,
  arc=0pt,left=0.13in,right=0.13in,top=0.12in,bottom=0.12in,
  before skip=0pt,after skip=0pt}

\title{The Riddle of the Five Houses}
\author{PAULO SÉRGIO DE ANDRADE}

\begin{document}
\fontsize{11.5}{16.7}\selectfont
"""


def find_pages(node):
    pages = []
    for child in node.children:
        if isinstance(child, Node):
            if child.tag == "section" and "page" in child.classes:
                pages.append(child)
            else:
                pages.extend(find_pages(child))
    return pages


def page_density(page):
    text = " ".join(
        " ".join(n.classes) for n in walk(page))
    if "dense2" in text:
        return 2
    if "dense1" in text:
        return 1
    return 0


def walk(node):
    yield node
    for c in node.children:
        if isinstance(c, Node):
            yield from walk(c)


def convert(html_path, tex_path):
    parser = DomParser()
    parser.feed(Path(html_path).read_text(encoding="utf-8"))
    pages = find_pages(parser.root)
    if not pages:
        raise SystemExit("nenhuma <section class=\"page\"> encontrada")

    out = [PREAMBLE]
    for idx, page in enumerate(pages, 1):
        folio = next((n.text().strip() for n in walk(page)
                      if "folio" in n.classes), str(idx))
        nofolio = "nofolio" in page.classes
        dense = page_density(page)
        d = DENSE[dense]
        out.append(f"\n% ===== Página {folio} =====\n")
        out.append(rf"\setcounter{{page}}{{{folio}}}" + "\n")
        if nofolio:
            out.append(r"\thispagestyle{empty}" + "\n")
        out.append(rf"\setlength{{\parskip}}{{{d['parskip']}}}" + "\n")
        out.append(fontsize(d["body"]) + "\n")
        ctx = {"dense": dense, "sheet": None, "parent_classes": []}
        body = render_children(page, ctx)
        out.append(body)
        if idx < len(pages):
            out.append(r"\clearpage" + "\n")
    out.append("\n\\end{document}\n")
    Path(tex_path).write_text("".join(out), encoding="utf-8")
    return len(pages)


if __name__ == "__main__":
    html = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_HTML
    tex = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_TEX
    n = convert(html, tex)
    print(f"{n} páginas -> {tex}")
