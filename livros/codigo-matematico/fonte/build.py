#!/usr/bin/env python3
"""Codigo Matematico, de PAULO SERGIO DE ANDRADE - formatacao final (Frente 3).

Mesmo sistema de The Shop of Almosts: fonte unica (capitulos corrigidos em
Markdown) gerando duas saidas, sem acrescentar conteudo novo ao texto:
  1. manuscrito-final.md  (consolidado, sem marcadores de pagina do OCR)
  2. codigo-matematico.epub (EPUB 3 reflowavel, SEM capa embutida por
  decisao do Paulo de manter a capa atual, sumario clicavel)
  3. codigo-matematico.tex/.pdf (miolo impresso 6 x 9 pol, P&B, sem sangria)

Limpezas de formatacao aplicadas (registradas no relatorio de validacao):
  - marcacoes internas [VERIFICAR...] removidas das referencias (listadas);
  - os 2 travessoes das referencias viram dois-pontos (zero travessoes);
  - tipografia: aspas retas viram curvas, apostrofo curvo, $2:1$ vira 2:1.
Mantido [S. l.] (padrao ABNT).

Uso: python3 build.py [--font 11.5] [--leading 17.2]
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parents[1]
SRC = GOAL / "hidden_files/reconferencia-2026-12-14/capitulos"
COVER = GOAL / "files/capa/capa-ebook.jpg"
OUT = GOAL / "files/miolo-2026-12-14"
ASSETS = GOAL / "hidden_files/formatacao/assets"
TECTONIC = (GOAL.parent / "livro-de-romance-de-300-p-ginas-para-a-amazon"
            / "hidden_files/livro/formatacao/.tools/tectonic")
TECTONIC_BUNDLE = "https://data1.fullyjustified.net/tlextras-2022.0r0.tar"

TITLE = "Código Matemático"
AUTHOR_ELEGANT = "PAULO SÉRGIO DE ANDRADE"  # exato, tudo em maiusculas (ordem 2026-12-14)
AUTHOR_CAPS = "PAULO SÉRGIO DE ANDRADE"
PHRASE = "Estudos: um amor, uma vida, uma história"
LATTES = "7286865766488458"

removed_verificar = []   # (ref_num, texto removido)
dash_fixes = []          # (ref_num, antes, depois)


# --------------------------------------------------------------------------
# Leitura e limpeza da fonte
# --------------------------------------------------------------------------
def clean_ref(text, num):
    """Remove [VERIFICAR...] e travessoes de uma referencia, sem inventar dados."""
    orig = text
    for m in re.findall(r"\[VERIFICAR[^\]]*\]", text):
        removed_verificar.append((num, m))
    # "Acesso em: [VERIFICAR...]." some por inteiro (sem inventar data)
    text = re.sub(r"\s*Acesso em:\s*\[VERIFICAR[^\]]*\]\.?", "", text)
    # "p. [VERIFICAR...]" some com o "p." (sem inventar paginas)
    text = re.sub(r"\s*p\.\s*\[VERIFICAR[^\]]*\]", "", text)
    # demais casos: remove so a marcacao
    text = re.sub(r"\s*\[VERIFICAR[^\]]*\]", "", text)
    # conserta pontuacao residual da remocao
    text = re.sub(r",\s*\.", ".", text)
    text = re.sub(r":\s*\.", ".", text)
    text = re.sub(r"\s+\.", ".", text)
    text = re.sub(r"\.\s*\.", ".", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"\s+,", ",", text)
    text = text.strip()
    if "—" in text:
        fixed = text.replace(" — ", ": ")
        dash_fixes.append((num, orig, fixed))
        text = fixed
    return text


def typography(text):
    """Aspas/apostrofos curvos e reticencias. Nao altera palavras."""
    out, open_q = [], True
    for ch in text:
        if ch == '"':
            out.append("“" if open_q else "”")
            open_q = not open_q
        else:
            out.append(ch)
    text = "".join(out)
    text = re.sub(r"(?<=\w)'(?=\w)", "’", text)
    # [...] ABNT fica como esta
    return text


class Chapter:
    def __init__(self, path, index):
        raw = path.read_text(encoding="utf-8")
        raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)  # marcadores do OCR
        blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
        m = re.match(r"##\s+(.+)", blocks[0])
        if not m:
            raise ValueError(f"Cabecalho nao reconhecido em {path.name}")
        self.index = index                    # 1..17
        self.title = m.group(1).strip()
        self.is_refs = index == 17
        self.file_id = f"cap{index:02d}"
        self.paras = []
        for b in blocks[1:]:
            p = " ".join(ln.strip() for ln in b.splitlines())
            if self.is_refs:
                mm = re.match(r"(\d+)\.\s+(.*)", p)
                if not mm:
                    raise ValueError(f"Referencia sem numero: {p[:60]}")
                p = f"{mm.group(1)}. " + mm.group(2)  # texto liberado, sem limpeza
            p = typography(p)
            p = re.sub(r"\$([^$]+)\$", r"\1", p)   # $2:1$ -> 2:1
            self.paras.append(p)
        self.words = len(" ".join([self.title] + self.paras).split())


def load_chapters():
    files = sorted(SRC.glob("[0-9][0-9]-*.md"))
    assert len(files) == 17, f"Esperados 17 capitulos, achei {len(files)}"
    chapters = [Chapter(f, i + 1) for i, f in enumerate(files)]
    assert len(chapters[-1].paras) == 171, \
        f"Esperadas 171 referencias, achei {len(chapters[-1].paras)}"
    todo = "\n".join(c.title + "\n" + "\n".join(c.paras) for c in chapters)
    assert "—" not in todo and "–" not in todo and "[VERIFICAR" not in todo and "<!--" not in todo
    return chapters


# --------------------------------------------------------------------------
# Ornamento: motivo de circulos (identidade da capa)
# --------------------------------------------------------------------------
def make_ornaments():
    sys.path.insert(0, str(GOAL / "hidden_files/capa/pylibs"))
    from PIL import Image, ImageDraw
    ASSETS.mkdir(parents=True, exist_ok=True)
    # (cx, cy, r, largura do anel) em fracoes da largura; composicao em faixa
    circles = [
        (0.30, 0.52, 0.055, 0.010), (0.38, 0.40, 0.038, 0.008),
        (0.44, 0.58, 0.070, 0.012), (0.52, 0.42, 0.045, 0.009),
        (0.58, 0.60, 0.034, 0.007), (0.64, 0.46, 0.058, 0.011),
        (0.71, 0.58, 0.030, 0.007), (0.50, 0.55, 0.020, 0.006),
        (0.24, 0.62, 0.026, 0.006), (0.77, 0.44, 0.022, 0.006),
    ]
    dots = [(0.34, 0.68, 0.010), (0.60, 0.34, 0.009), (0.68, 0.68, 0.011),
            (0.46, 0.30, 0.008), (0.20, 0.48, 0.008), (0.81, 0.56, 0.009)]
    soft = [(43, 90, 160), (46, 140, 150), (201, 150, 58), (196, 102, 84),
            (90, 130, 190), (70, 160, 110), (150, 110, 170), (201, 150, 58),
            (46, 140, 150), (196, 102, 84)]
    grays = [70, 120, 55, 140, 100, 80, 150, 110, 130, 160]

    def render(name, color):
        W, H, S = 1600, 460, 3
        img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for i, (cx, cy, r, w) in enumerate(circles):
            col = soft[i] + (215,) if color else (grays[i],) * 3 + (255,)
            x, y, rr = cx * W * S, cy * H * S, r * W * S
            d.ellipse([x - rr, y - rr, x + rr, y + rr],
                      outline=col, width=int(w * W * S))
        for i, (cx, cy, r) in enumerate(dots):
            col = soft[(i + 3) % len(soft)] + (200,) if color else \
                (grays[(i + 4) % len(grays)],) * 3 + (255,)
            x, y, rr = cx * W * S, cy * H * S, r * W * S
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
        img = img.resize((W, H), Image.LANCZOS)
        img.save(ASSETS / name, optimize=True)

    render("ornamento-cor.png", True)
    render("ornamento-pb.png", False)


# --------------------------------------------------------------------------
# Conversao inline Markdown -> LaTeX / XHTML
# --------------------------------------------------------------------------
TOKEN = re.compile(
    r"(\*\*.+?\*\*|\*[^*]+?\*|https?://[^\s]+)")


def tex_escape(s):
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"),
                 ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
                 ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    return s


def to_tex(p):
    out = []
    for tok in TOKEN.split(p):
        if not tok:
            continue
        if tok.startswith("**"):
            out.append(r"\textbf{" + tex_escape(tok[2:-2]) + "}")
        elif tok.startswith("*"):
            out.append(r"\textit{" + tex_escape(tok[1:-1]) + "}")
        elif tok.startswith("http"):
            url, trail = tok, ""
            while url and url[-1] in ".,;":
                trail = url[-1] + trail
                url = url[:-1]
            out.append(r"\url{" + url + "}" + trail)
        else:
            out.append(tex_escape(tok))
    return "".join(out)


def to_xhtml(p):
    out = []
    for tok in TOKEN.split(p):
        if not tok:
            continue
        if tok.startswith("**"):
            out.append("<strong>" + html.escape(tok[2:-2]) + "</strong>")
        elif tok.startswith("*"):
            out.append("<em>" + html.escape(tok[1:-1]) + "</em>")
        elif tok.startswith("http"):
            url, trail = tok, ""
            while url and url[-1] in ".,;":
                trail = url[-1] + trail
                url = url[:-1]
            out.append(f'<a href="{html.escape(url, quote=True)}">'
                       f"{html.escape(url)}</a>{trail}")
        else:
            out.append(html.escape(tok))
    return "".join(out)


# --------------------------------------------------------------------------
# 1. Manuscrito consolidado
# --------------------------------------------------------------------------
def write_manuscript(chapters):
    lines = [
        "# Código Matemático",
        "",
        f"**Autor:** {AUTHOR_ELEGANT}",
        "**Edição:** 1ª edição",
        "",
        f"*{PHRASE}*",
        "",
        f"ID Lattes: {LATTES}",
        "",
        "## Sumário",
        "",
    ]
    for c in chapters:
        label = f"{c.index}. {c.title}" if not c.is_refs else c.title
        lines.append(f"- {label}")
    lines.append("")
    for c in chapters:
        lines.append(f"## {c.title}")
        lines.append("")
        for p in c.paras:
            lines.append(p)
            lines.append("")
    path = HERE / "manuscrito-final.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


# --------------------------------------------------------------------------
# 2. EPUB 3 reflowavel
# --------------------------------------------------------------------------
CSS = """
body { font-family: Georgia, "Times New Roman", serif; line-height: 1.55;
       margin: 5%; }
p { text-align: justify; text-indent: 1.5em; margin: 0; }
p.first { text-indent: 0; }
h1 { font-size: 1.55em; line-height: 1.25; text-align: center;
     font-weight: normal; margin: 0.4em 0 1.2em 0; }
.chapter-label { text-align: center; font-size: 0.8em; letter-spacing: 0.28em;
                 text-transform: uppercase; margin: 2.2em 0 0 0;
                 text-indent: 0; }
.ornament { text-align: center; margin: 0.6em 0 0 0; text-indent: 0; }
.ornament img { width: 62%; max-width: 22em; }
.title-page { text-align: center; margin-top: 18%; }
.title-page .author { font-size: 1.05em; letter-spacing: 0.14em; margin: 0;
                      text-indent: 0; text-align: center; }
.title-page .book-title { font-size: 2.1em; line-height: 1.2; margin: 0.7em 0;
                          text-indent: 0; text-align: center; }
.title-page .edition { font-style: italic; margin-top: 2.4em; text-indent: 0;
                       text-align: center; }
.phrase-page { text-align: center; margin-top: 30%; }
.phrase-page .phrase { font-style: italic; font-size: 1.25em; line-height: 1.5;
                       text-indent: 0; text-align: center; }
.phrase-page .who { margin-top: 2.6em; text-indent: 0; text-align: center; }
.phrase-page .lattes { margin-top: 0.5em; font-size: 0.9em; text-indent: 0;
                       text-align: center; }
nav ol, .toc ol { list-style: none; padding: 0; }
nav li, .toc li { margin: 0.55em 0; }
a { color: inherit; text-decoration: none; }
.refs p { text-align: left; text-indent: -1.6em; padding-left: 1.6em;
          margin: 0 0 0.65em 0; font-size: 0.92em; line-height: 1.45;
          word-wrap: break-word; }
.cover { text-align: center; margin: 0; padding: 0; }
.cover img { max-width: 100%; }
"""


def xhtml_page(title, body, extra=""):
    return f"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="pt-BR" xml:lang="pt-BR">
<head><title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/>{extra}</head>
<body>
{body}
</body>
</html>
"""


def build_epub(chapters):
    book_id = "urn:uuid:" + str(uuid.uuid5(
        uuid.NAMESPACE_URL, "codigo-matematico-paulo-sergio-de-andrade"))
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = []      # (id, href, media-type, properties)
    spine = []
    files = {}

    def add(id_, href, content, media="application/xhtml+xml", props="",
            in_spine=True, linear=True):
        files[f"OEBPS/{href}"] = content
        items.append((id_, href, media, props))
        if in_spine:
            spine.append((id_, linear))

    # SEM capa embutida: o Paulo decidiu manter a capa atual do livro.
    # O KPF original nao contem a capa; a capa existente sera mantida/
    # reaplicada no KDP pelo agente principal (download pelo menu do KDP).
    add("ornamento", "ornamento.png", (ASSETS / "ornamento-cor.png").read_bytes(),
        "image/png", in_spine=False)
    add("css", "style.css", CSS, "text/css", in_spine=False)
    add("titlepage", "title.xhtml", xhtml_page(TITLE, f"""
<div class="title-page">
<p class="author">{AUTHOR_ELEGANT}</p>
<p class="ornament"><img src="ornamento.png" alt=""/></p>
<p class="book-title">{TITLE.upper()}</p>
<p class="edition">1ª edição</p>
</div>"""))
    add("frase", "frase.xhtml", xhtml_page(TITLE, f"""
<div class="phrase-page">
<p class="phrase">{PHRASE}</p>
<p class="who">{AUTHOR_ELEGANT}</p>
<p class="lattes">ID Lattes<br/>{LATTES}</p>
</div>"""))

    toc_lis = "\n".join(
        f'<li><a href="{c.file_id}.xhtml">'
        f'{(str(c.index) + ". ") if not c.is_refs else ""}'
        f"{html.escape(c.title)}</a></li>" for c in chapters)
    nav_body = f"""
<nav epub:type="toc" id="toc">
<h1>Sumário</h1>
<ol>
{toc_lis}
</ol>
</nav>
<nav epub:type="landmarks" hidden="hidden">
<ol>
<li><a epub:type="toc" href="nav.xhtml">Sumário</a></li>
<li><a epub:type="bodymatter" href="cap01.xhtml">Início</a></li>
</ol>
</nav>"""
    add("nav", "nav.xhtml", xhtml_page("Sumário", nav_body), props="nav")

    for c in chapters:
        label = ("" if c.is_refs else
                 f'<p class="chapter-label">Capítulo {c.index}</p>')
        paras = []
        for i, p in enumerate(c.paras):
            cls = ' class="first"' if i == 0 and not c.is_refs else ""
            paras.append(f"<p{cls}>{to_xhtml(p)}</p>")
        cls = ' class="refs"' if c.is_refs else ""
        body = f"""
<section{cls}>
{label}
<p class="ornament"><img src="ornamento.png" alt=""/></p>
<h1>{html.escape(c.title)}</h1>
{chr(10).join(paras)}
</section>"""
        add(c.file_id, f"{c.file_id}.xhtml", xhtml_page(c.title, body))

    manifest = "\n".join(
        f'<item id="{i}" href="{h}" media-type="{m}"'
        + (f' properties="{p}"' if p else "") + "/>"
        for i, h, m, p in items)
    spine_xml = "\n".join(
        f'<itemref idref="{i}"' + ('' if lin else ' linear="no"') + "/>"
        for i, lin in spine)
    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid" version="3.0" xml:lang="pt-BR">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{book_id}</dc:identifier>
<dc:title>{TITLE}</dc:title>
<dc:creator id="creator">{AUTHOR_CAPS}</dc:creator>
<meta refines="#creator" property="role" scheme="marc:relators">aut</meta>
<dc:language>pt-BR</dc:language>
<dc:date>2024</dc:date>
<dc:subject>Educação matemática</dc:subject>
<meta property="dcterms:modified">{modified}</meta>
</metadata>
<manifest>
{manifest}
<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
</manifest>
<spine toc="ncx">
{spine_xml}
</spine>
</package>
"""
    nav_points = "\n".join(
        f'<navPoint id="np{c.index}" playOrder="{c.index}">'
        f"<navLabel><text>{html.escape(c.title)}</text></navLabel>"
        f'<content src="{c.file_id}.xhtml"/></navPoint>' for c in chapters)
    ncx = f"""<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
<head><meta name="dtb:uid" content="{book_id}"/></head>
<docTitle><text>{TITLE}</text></docTitle>
<navMap>
{nav_points}
</navMap>
</ncx>
"""
    container = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
"""
    path = OUT / "codigo-matematico-ebook.epub"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip",
                   compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, zipfile.ZIP_DEFLATED)
        for name, content in files.items():
            z.writestr(name, content, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/toc.ncx", ncx, zipfile.ZIP_DEFLATED)
    return path


# --------------------------------------------------------------------------
# 3. PDF impresso 6 x 9 (LaTeX/Tectonic, como no romance)
# --------------------------------------------------------------------------
def build_tex(chapters, font_pt, leading_pt):
    orn = (ASSETS / "ornamento-pb.png").as_posix()
    chap_tex = []
    for c in chapters:
        label = "" if c.is_refs else \
            rf"{{\small\spaced{{26}}{{\MakeUppercase{{Capítulo {c.index}}}}}\par}}" \
            "\n    \\vspace{0.10in}\n    "
        toc_entry = (rf"\numberline{{{c.index}}}{c.title}" if not c.is_refs
                     else c.title)
        if c.is_refs:
            body = ("{\\fontsize{10}{14}\\selectfont\\RaggedRight\n"
                    "\\setlength{\\parindent}{-1.6em}\\setlength{\\leftskip}{1.6em}\n"
                    "\\setlength{\\parskip}{0.45em}\n"
                    + "\\noindent\\hspace*{-1.6em}" + "\n\n".join(to_tex(p) for p in c.paras) + "\n\\par}\n")  # \par dentro do grupo: ultima ref. nao desloca
        else:
            body = "\n\n".join(
                ("\\noindent " if i == 0 else "") + to_tex(p)
                for i, p in enumerate(c.paras)) + "\n"
        chap_tex.append(rf"""
\clearpage
\thispagestyle{{chapterfirst}}
\addcontentsline{{toc}}{{chapter}}{{{toc_entry}}}
\markboth{{}}{{}}
\vspace*{{0.42in}}
\begin{{center}}
    \includegraphics[width=2.9in]{{{orn}}}\par
    \vspace{{0.16in}}
    {label}{{\fontsize{{21}}{{26}}\selectfont {tex_escape(c.title)}\par}}
    \vspace{{0.15in}}
    \rule{{0.85in}}{{0.6pt}}\par
\end{{center}}
\vspace{{0.20in}}
{body}""")

    tex = rf"""% {TITLE}, de {AUTHOR_CAPS}
% Gerado por build.py a partir dos capitulos corrigidos (fonte unica).
% Trim 6 x 9 in, interior preto e branco, papel madeira, sem sangria.
% Margens KDP: interna 0.75in, externa 0.55in; cabecalho dentro da area
% segura (topo do cabecalho a 0.36in da borda, acima do minimo de 0.29in).
\documentclass[11pt,openany,twoside]{{book}}

\usepackage{{iftex}}
\ifPDFTeX
  \usepackage[T1]{{fontenc}}
  \usepackage[utf8]{{inputenc}}
  \usepackage{{mathptmx}}
\else
  \usepackage{{fontspec}}
  \IfFontExistsTF{{texgyretermes-regular.otf}}{{%
    \setmainfont{{texgyretermes}}[Extension=.otf,UprightFont=*-regular,
      BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]%
  }}{{\setmainfont{{Liberation Serif}}}}
\fi
\usepackage[portuguese]{{babel}}
\usepackage{{microtype}}
\ifPDFTeX
  \newcommand{{\spaced}}[2]{{\textls[#1]{{#2}}}}
\else
  \newcommand{{\spaced}}[2]{{{{\addfontfeatures{{LetterSpace=#1}}#2}}}}
\fi
\usepackage{{graphicx}}
\usepackage{{fancyhdr}}
\usepackage{{ragged2e}}
\usepackage{{xurl}}
% SEM hyperref: sem links clicaveis nem anotacoes (2026-12-14)
\urlstyle{{same}}

\usepackage[paperwidth=6in,paperheight=9in,
  inner=0.75in,outer=0.55in,top=0.85in,bottom=0.70in,
  headheight=14pt,headsep=0.30in,footskip=0.27in]{{geometry}}

\linespread{{1.0}}
\setlength{{\parindent}}{{1.5em}}
\setlength{{\parskip}}{{0pt}}
\AtBeginDocument{{\fontsize{{{font_pt}}}{{{leading_pt}}}\selectfont}}
\widowpenalty=10000
\clubpenalty=10000
\emergencystretch=1.5em
\raggedbottom

\fancypagestyle{{bookbody}}{{%
  \fancyhf{{}}
  \fancyhead[CE]{{\fontsize{{8.5}}{{10}}\selectfont\spaced{{14}}{{\MakeUppercase{{{AUTHOR_ELEGANT}}}}}}}
  \fancyhead[CO]{{\fontsize{{8.5}}{{10}}\selectfont\spaced{{14}}{{\MakeUppercase{{{TITLE}}}}}}}
  \fancyfoot[C]{{\fontsize{{9.5}}{{11}}\selectfont\thepage}}
  \renewcommand{{\headrulewidth}}{{0pt}}}}
\fancypagestyle{{chapterfirst}}{{\fancyhf{{}}%
  \fancyfoot[C]{{\fontsize{{9.5}}{{11}}\selectfont\thepage}}%
  \renewcommand{{\headrulewidth}}{{0pt}}}}
\fancypagestyle{{frontmatter}}{{\fancyhf{{}}\renewcommand{{\headrulewidth}}{{0pt}}}}
\pagestyle{{bookbody}}

% sumario simples, sem negrito, com pontilhado
\makeatletter
\renewcommand{{\l@chapter}}[2]{{\@dottedtocline{{0}}{{0em}}{{1.9em}}{{#1}}{{#2}}}}
\renewcommand{{\@tocrmarg}}{{1.4em}}
\makeatother
\setcounter{{tocdepth}}{{0}}

\begin{{document}}
\pagestyle{{frontmatter}}

% ---------- folha de rosto (p. 1) ----------
\thispagestyle{{frontmatter}}
\vspace*{{1.35in}}
\begin{{center}}
  {{\large\spaced{{16}}{{{AUTHOR_ELEGANT}}}\par}}
  \vspace{{0.55in}}
  \includegraphics[width=3.4in]{{{orn}}}\par
  \vspace{{0.45in}}
  {{\fontsize{{30}}{{36}}\selectfont\spaced{{6}}{{\MakeUppercase{{{TITLE}}}}}\par}}
  \vspace{{1.15in}}
  {{\large\itshape 1ª edição\par}}
\end{{center}}
\clearpage

% ---------- p. 2 em branco (como no original) ----------
\thispagestyle{{frontmatter}}\null\clearpage

% ---------- pagina da frase / Lattes (p. 3) ----------
\thispagestyle{{frontmatter}}
\vspace*{{2.3in}}
\begin{{center}}
  {{\fontsize{{15}}{{21}}\selectfont\itshape {PHRASE}\par}}
  \vspace{{0.85in}}
  {{\large {AUTHOR_ELEGANT}\par}}
  \vspace{{0.35in}}
  {{\small\spaced{{18}}{{\MakeUppercase{{ID Lattes}}}}\par}}
  \vspace{{0.12in}}
  {{\large {LATTES}\par}}
\end{{center}}
\clearpage

% ---------- p. 4 em branco ----------
\thispagestyle{{frontmatter}}\null\clearpage

% ---------- sumario (p. 5) ----------
\thispagestyle{{frontmatter}}
\vspace*{{0.42in}}
\begin{{center}}
  \includegraphics[width=2.9in]{{{orn}}}\par
  \vspace{{0.16in}}
  {{\fontsize{{21}}{{26}}\selectfont Sumário\par}}
  \vspace{{0.15in}}
  \rule{{0.85in}}{{0.6pt}}\par
\end{{center}}
\vspace{{0.28in}}
{{\fontsize{{11}}{{16.5}}\selectfont\makeatletter\@starttoc{{toc}}\makeatother}}
\clearpage

% ---------- p. 6 em branco; capitulo 1 abre na p. 7, como no original ----------
\thispagestyle{{frontmatter}}\null
\pagestyle{{bookbody}}
{''.join(chap_tex)}
\end{{document}}
"""
    path = HERE / "codigo-matematico-miolo.tex"
    path.write_text(tex, encoding="utf-8")
    return path


def compile_pdf(tex_path):
    tectonic = shutil.which("tectonic") or str(TECTONIC)
    r = subprocess.run([tectonic, "-r", "3", "-w", TECTONIC_BUNDLE,
                        "--outdir", str(HERE), str(tex_path)],
                       capture_output=True, text=True)
    (HERE/"tectonic.log").write_text(r.stdout+"\n"+r.stderr,encoding="utf-8")
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:], file=sys.stderr)
        raise SystemExit("Tectonic falhou")
    pdf = HERE / "codigo-matematico-miolo.pdf"
    comum = OUT / "codigo-matematico-miolo-capa-comum.pdf"
    dura = OUT / "codigo-matematico-miolo-capa-dura.pdf"
    shutil.copy(pdf, comum)
    shutil.copy(pdf, dura)
    return comum


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", type=float, default=11.25)
    ap.add_argument("--leading", type=float, default=15.4)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    chapters = load_chapters()
    # ornamentos anteriores reaproveitados
    ms = write_manuscript(chapters)
    epub = build_epub(chapters)
    tex = build_tex(chapters, args.font, args.leading)
    pdf = compile_pdf(tex)
    words = sum(c.words for c in chapters)
    print(f"capitulos={len(chapters)} palavras={words}")
    print(f"[VERIFICAR] removidos: {len(removed_verificar)}")
    print(f"travessoes corrigidos: {len(dash_fixes)}")
    for p in (ms, epub, pdf):
        print(p, p.stat().st_size)
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                          text=True).stdout
    print("\n".join(l for l in info.splitlines()
                    if l.startswith(("Pages", "Page size"))))


if __name__ == "__main__":
    main()
