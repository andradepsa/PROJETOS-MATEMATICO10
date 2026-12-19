#!/usr/bin/env python3
"""Gerador padrão Matemático 10: JSON pronto -> página HTML sem erro.
Uso: python3 gerar_pagina.py exemplos/probabilidade.json saida/probabilidade-no-enem.html
Validador embutido: reprova antes de gerar e confere HTML depois. Erro = exit 1, nada escrito.
"""
import json, re, sys, html
from pathlib import Path
from urllib.parse import urlparse, parse_qs

MATERIAS = ["Matemática","Português","Inglês","Química","Física","História","Geografia","Biologia","Filosofia","Sociologia","Literatura","Conhecimentos Gerais","Informática"]
SLUG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
BNCC = re.compile(r'^(EM13|EF\d{2})[A-Z]{2,3}\d{2,3}$')  # LP tem 2 letras: EM13LP01
EMAIL = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
ERROS=[]
def erro(m): ERROS.append(m)
def req(d,k,tipo=str):
    v=d.get(k)
    if v is None or (isinstance(v,str) and not v.strip()): erro(f"campo obrigatório vazio: {k}"); return None
    if not isinstance(v,tipo): erro(f"{k}: tipo errado, esperado {tipo.__name__}")
    return v

def validar(d):
    if not isinstance(d,dict): erro("JSON raiz deve ser objeto"); return
    for k in ["slug","titulo","descricao","materia","identificacao","bncc","introducao","formula","exemplos","erros_comuns","questoes","cta","trilhas","etapas"]:
        req(d,k, (list if k in("bncc","exemplos","erros_comuns","questoes","trilhas","etapas") else dict if k in("identificacao","cta") else str))
    if d.get("materia") not in MATERIAS: erro(f"materia fora das 13 da Central: {d.get('materia')}")
    if isinstance(d.get("slug"),str) and d["slug"] and not SLUG.match(d["slug"]): erro("slug inválido (minúsculas, hífen)")
    t=d.get("titulo","") if isinstance(d.get("titulo"),str) else ""
    if t and not t.endswith("| Matemático 10"): erro("titulo deve terminar '| Matemático 10'")
    if isinstance(d.get("descricao"),str) and d["descricao"] and not (50<=len(d["descricao"])<=170): erro("descricao SEO: 50-170 caracteres")
    def lista(k):
        v=d.get(k)
        return v if isinstance(v,list) else []
    def objeto(v): return v if isinstance(v,dict) else {}
    ident=objeto(d.get("identificacao"))
    for k in ["autor","email_equipe","fonte"]:
        if not str(ident.get(k,"")).strip(): erro(f"identificacao.{k} obrigatório")
    if ident.get("autor")!="Paulo Sérgio de Andrade": erro("identificacao.autor deve ser Paulo Sérgio de Andrade")
    if ident.get("email_equipe") and not EMAIL.match(str(ident["email_equipe"])): erro("identificacao.email_equipe inválido")
    for c in lista("bncc"):
        if not BNCC.match(str(c)): erro(f"BNCC inválido: {c}")
    if not lista("bncc"): erro("bncc: mínimo 1 código")
    if len(lista("exemplos"))<2: erro("exemplos: mínimo 2 resolvidos")
    for i,e in enumerate(lista("exemplos"),1):
        if not isinstance(e,dict): erro(f"exemplos[{i}] deve ser objeto"); continue
        for k in ["titulo","enunciado","solucao"]:
            if not str(e.get(k,"")).strip(): erro(f"exemplos[{i}].{k} vazio")
    if len(lista("questoes"))<3: erro("questoes: mínimo 3")
    for i,q in enumerate(lista("questoes"),1):
        if not isinstance(q,dict): erro(f"questoes[{i}] deve ser objeto"); continue
        for k in ["enunciado","gabarito"]:
            if not str(q.get(k,"")).strip(): erro(f"questoes[{i}].{k} vazio")
    if len(lista("erros_comuns"))<1: erro("erros_comuns: mínimo 1")
    for i,x in enumerate(lista("erros_comuns"),1):
        if not str(x).strip(): erro(f"erros_comuns[{i}] vazio")
    if len(lista("trilhas"))<1: erro("trilhas: mínimo 1")
    cta=objeto(d.get("cta"))
    u=urlparse(str(cta.get("url",""))); q=parse_qs(u.query)
    if u.scheme!="https" or not u.netloc: erro("cta.url deve ser https")
    for p in ["utm_source","utm_medium","utm_campaign"]:
        if not q.get(p): erro(f"cta.url sem {p}")
    if not str(cta.get("texto","")).strip(): erro("cta.texto vazio")
    for i,tr in enumerate(lista("trilhas"),1):
        if not isinstance(tr,dict): erro(f"trilhas[{i}] deve ser objeto"); continue
        if not str(tr.get("titulo","")).strip(): erro(f"trilhas[{i}].titulo vazio (slug cru proibido)")
        if SLUG.match(str(tr.get("titulo",""))): erro(f"trilhas[{i}].titulo é slug cru proibido")
        if not str(tr.get("url","")).startswith("https://www.matematico10.com.br/"): erro(f"trilhas[{i}].url fora do site")
    if True:  # etapas OBRIGATÓRIAS: sem 5 etapas/10 questões com alternativas, REPROVA
        ets=lista("etapas")
        if len(ets)!=5: erro("etapas: exatamente 5 (padrão trilha)")
        for i,et in enumerate(ets,1):
            if not isinstance(et,dict): erro(f"etapas[{i}] deve ser objeto"); continue
            for k in ["tag","objetivo","titulo","texto"]:
                if not str(et.get(k,"")).strip(): erro(f"etapas[{i}].{k} vazio")
            qs=et.get("questoes") if isinstance(et.get("questoes"),list) else []
            if len(qs)!=2: erro(f"etapas[{i}].questoes: exatamente 2")
            for j,q in enumerate(qs,1):
                if not isinstance(q,dict): erro(f"etapas[{i}].questoes[{j}] deve ser objeto"); continue
                ops=q.get("opcoes") if isinstance(q.get("opcoes"),list) else []
                if len(ops)!=3 or len(set(map(str,ops)))!=3 or not all(str(o).strip() for o in ops): erro(f"etapas[{i}].questoes[{j}].opcoes: 3 alternativas distintas e nao-vazias")
                if q.get("resposta") not in ops: erro(f"etapas[{i}].questoes[{j}].resposta fora das opções")
                for k in ["q","porque"]:
                    if not str(q.get(k,"")).strip(): erro(f"etapas[{i}].questoes[{j}].{k} vazio")
    # texto livre: sem slug cru, sem placeholder
    bruto=json.dumps(d,ensure_ascii=False)
    for p in ["[VALOR]","#LINK-","[SEU NOME]"]:
        if p.lower() in bruto.lower(): erro(f"placeholder proibido: {p}")
    # TODO só maiúsculo: "todo/todos" é português comum, não placeholder
    if re.search(r'\blorem\b', bruto, re.I) or re.search(r'\bTODO\b', bruto): erro("placeholder proibido: lorem/TODO")
    if re.search(r'trilha-[a-z0-9-]{8,}', bruto): erro("slug cru de trilha proibido no JSON")

# Padrão EXATO dos links de Paulo (2026-12-19): projetos/B/trilha-numeros-fracoes-e-razao
# e projetos/B/trilhas-matematica — mesma casca trilhas-v2 (#k10bar, k10.css, main 860px,
# step/quiz, rodapé simples). NÃO é a casca do guia ENEM (navbar/hero/footer-grid).
CSS='/*padrao:trilhas-v2*/body{background:var(--k10-bg);color:var(--k10-text);font-family:var(--k10-font);margin:0;line-height:1.65}main{max-width:860px;margin:0 auto;padding:28px 20px 70px}h1{font-size:2rem;line-height:1.2;margin:.4em 0}h2{font-size:1.35rem;margin:0 0 .4em}a{color:var(--k10-gold);font-weight:600}a:focus-visible,.busca:focus-visible,button:focus-visible,select:focus-visible{outline:3px solid var(--k10-gold);outline-offset:2px}#k10bar{position:sticky;top:0;z-index:100;display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:56px;box-sizing:border-box;padding:0 16px;background:var(--k10-bg);border-bottom:1px solid var(--k10-border)}#k10bar .kl{display:flex;align-items:center;gap:2px;overflow-x:auto;scrollbar-width:none}#k10bar .kl::-webkit-scrollbar{display:none}#k10bar .kl a{display:inline-flex;align-items:center;min-height:44px;padding:6px 9px;border-radius:9px;text-decoration:none;white-space:nowrap;font-size:.92rem}#k10bar .kb{display:flex;align-items:center;gap:8px;color:var(--k10-text);text-decoration:none;font-weight:800;font-size:14px;white-space:nowrap}#k10bar .kb b{color:var(--k10-gold)}#k10bar .dot{width:9px;height:9px;border-radius:3px;background:var(--k10-gold);flex:none}.paginacao{margin:18px 0 8px}.paginacao label{font-weight:700;display:block;margin-bottom:6px}.paginacao output{display:block;color:var(--k10-gold);font-weight:700;margin-top:10px}.botoes{display:flex;justify-content:space-between;gap:12px;margin:18px 0}.botoes button{background:var(--k10-card);color:var(--k10-gold);font:inherit;cursor:pointer;margin:0}.botoes button:disabled{opacity:.4;cursor:default}#temas li[hidden]{display:none}.lead{color:var(--k10-text-muted);font-size:1.05rem}.tag{color:var(--k10-gold);font-weight:700;font-size:.82rem;letter-spacing:.06em;text-transform:uppercase}.step{background:var(--k10-card);border:1px solid var(--k10-border);border-radius:var(--k10-radius);padding:22px;margin:18px 0}.start,.ver-todos{display:inline-flex;align-items:center;min-height:44px;box-sizing:border-box;font-weight:700;border-radius:10px;padding:12px 22px;text-decoration:none;margin:8px 8px 8px 0}.start{background:var(--k10-green);color:#062b00}.ver-todos{border:1px solid var(--k10-border);padding:8px 18px}.busca{width:100%;box-sizing:border-box;min-height:44px;border-radius:10px;border:1px solid var(--k10-border);background:var(--k10-card);color:var(--k10-text);padding:10px 14px;font:inherit}.bar{background:var(--k10-border);border-radius:999px;height:10px;overflow:hidden}.bar i{display:block;height:100%;background:var(--k10-green)}.oculto{display:none}footer{color:var(--k10-text-muted);font-size:.9rem;margin-top:36px}body{background:var(--k10-bg);color:var(--k10-text);font-family:var(--k10-font);margin:0;line-height:1.65} main{max-width:860px;margin:0 auto;padding:28px 20px 70px} h1{font-size:2rem;line-height:1.2;margin:.4em 0} h2{font-size:1.35rem;margin:0 0 .4em} .lead{color:var(--k10-text-muted);font-size:1.05rem} .progress-wrap{background:var(--k10-card);border:1px solid var(--k10-border);border-radius:var(--k10-radius);padding:16px 20px;margin:24px 0} .bar{height:12px;background:#0b0e17;border-radius:8px;overflow:hidden} .bar>i{display:block;height:100%;width:0;background:var(--k10-green);transition:width .4s} .step{background:var(--k10-card);border:1px solid var(--k10-border);border-radius:var(--k10-radius);padding:22px;margin:18px 0} .step .tag{color:var(--k10-gold);font-weight:700;font-size:.82rem;letter-spacing:.06em;text-transform:uppercase} .formula{background:var(--k10-gold-dim);border-radius:10px;padding:12px 16px;font-weight:600;margin:12px 0} .q{margin:18px 0 6px;font-weight:600} .opts{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0} .opts button{min-height:44px;background:#0b0e17;color:var(--k10-text);border:1px solid var(--k10-border);border-radius:10px;padding:10px 18px;font:inherit;font-weight:600;cursor:pointer} .opts button:hover{border-color:var(--k10-gold)} .opts button:focus-visible,a:focus-visible{outline:3px solid var(--k10-gold);outline-offset:2px} .obj{color:var(--k10-text-muted);margin:.2em 0 1em} .opts button.ok{background:var(--k10-green);color:#062b00;border-color:var(--k10-green)} .opts button.no{background:var(--k10-red);color:#2b0500;border-color:var(--k10-red)} .fb{display:none;border-radius:10px;padding:12px 16px;margin:10px 0} .fb.show{display:block} .fb.good{background:rgba(88,204,2,.14)} .fb.bad{background:rgba(255,90,71,.14)} .done{color:var(--k10-green);font-weight:700} .links a{color:var(--k10-gold)} footer{color:var(--k10-text-muted);font-size:.9rem;margin-top:36px} .graph{display:block;margin:12px auto;max-width:100%;height:auto;background:#0b0e17;border-radius:10px} .start{display:inline-flex;align-items:center;min-height:44px;box-sizing:border-box;background:var(--k10-green);color:#062b00;font-weight:700;border-radius:10px;padding:12px 22px;text-decoration:none;margin:8px 0} .start:focus-visible{outline:3px solid var(--k10-gold);outline-offset:2px} .next{background:rgba(88,204,2,.14);border-radius:10px;padding:14px 18px;margin:16px 0}'
NAV='<nav id="k10bar" aria-label="Menus do Matemático 10"><a class="kb" href="../../"><span class="dot" aria-hidden="true"></span>MATEMÁTICO&nbsp;<b>10</b></a><div class="kl"><a href="./">📚 Central de Estudos</a><a href="trilhas">🗂️ Todas as trilhas</a><a href="organograma">🧭 Mapa</a><a href="../../V%C3%ADdeosK10">▶️ Videoteca</a></div></nav>'
RODAPE='<footer>Central de Estudos — Matemático 10 · Trilhas guiadas nas 13 disciplinas. Conteúdo original do Prof. Paulo Sérgio de Andrade, com apoio de IA na organização e conferência.</footer>'
SCRIPT_PROGRESSO='\n(function(){\n  var KEY=\'central-trilha-numeros-fracoes-e-razao-v1\';\n  var state={}; try{state=JSON.parse(localStorage.getItem(KEY)||\'{}\')}catch(e){}\n  var quizzes=[].slice.call(document.querySelectorAll(\'.quiz\'));\n  function update(){\n    var done=quizzes.filter(function(q){return state[q.dataset.q]}).length;\n    var pct=Math.round(done/quizzes.length*100);\n    document.getElementById(\'pct\').textContent=pct+\'% (\'+done+\' de \'+quizzes.length+\')\';\n    document.getElementById(\'fill\').style.width=pct+\'%\';var pb=document.getElementById(\'progressbar\');if(pb)pb.setAttribute(\'aria-valuenow\',pct);\n    document.getElementById(\'msg\').innerHTML = pct===100 ? \'<span class="done">Trilha concluída. Parabéns! Veja todas as trilhas no índice.</span>\' : \'\';\n  }\n  quizzes.forEach(function(q){\n    var fb=q.querySelector(\'.fb\');\n    q.querySelectorAll(\'button\').forEach(function(b){\n      if(state[q.dataset.q] && b.textContent===q.dataset.answer){b.classList.add(\'ok\');fb.className=\'fb show good\';fb.textContent=\'Certo! \'+q.dataset.why;}\n      b.addEventListener(\'click\',function(){\n        if(b.textContent===q.dataset.answer){\n          b.classList.add(\'ok\');fb.className=\'fb show good\';fb.textContent=\'Certo! \'+q.dataset.why;\n          state[q.dataset.q]=1;try{localStorage.setItem(KEY,JSON.stringify(state))}catch(e){}\n        }else{\n          b.classList.add(\'no\');fb.className=\'fb show bad\';\n          fb.textContent=\'Ainda não. Releia a etapa e tente de novo — errar aqui faz parte do estudo.\';\n        }\n        update();\n      });\n    });\n  });\n  update();\n})();\n'

def gerar(d):
    e=lambda s: html.escape(str(s))
    canonical=f"https://www.matematico10.com.br/projetos/B/{d['slug']}"
    titulo_curto=d['titulo'].split('|')[0].strip()
    tema=titulo_curto.split(':')[0].replace(' no ENEM','').strip()
    bncc=", ".join(d["bncc"])
    corpo=[f'<p class="tag" style="color:var(--k10-gold);font-weight:700">CENTRAL DE ESTUDOS · {e(d["materia"].upper())} · BNCC: {e(bncc)}</p>',
      f'<h1>{e(tema)} passo a passo</h1>',f'<p class="lead">{e(d["descricao"])}</p>',
      '<p><a class="start" href="#e1">Começar a etapa 1 ↓</a></p>',
      '<div class="progress-wrap"><strong>Seu progresso: <span id="pct">0%</span></strong> <span id="msg"></span>'
      '<div class="bar" style="margin-top:10px" role="progressbar" aria-label="Progresso da trilha" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" id="progressbar"><i id="fill"></i></div></div>']
    n=0
    for i,et in enumerate(d["etapas"],1):
        corpo.append(f'<section class="step" id="e{i}"><p class="tag">Etapa {i} de 5 · {e(et["tag"])}</p>'
          f'<p class="obj">Objetivo: {e(et["objetivo"])}</p><h2>{e(et["titulo"])}</h2><p>{e(et["texto"])}</p>')
        if et.get("formula"): corpo.append(f'<div class="formula">{e(et["formula"])}</div>')
        for q in et["questoes"]:
            n+=1; opts="".join(f"<button>{e(o)}</button>" for o in q["opcoes"])
            corpo.append(f'<div class="quiz" data-q="e{i}q{n}" data-answer="{e(q["resposta"])}" data-why="{e(q["porque"])}">'
              f'<p class="q">{n}) {e(q["q"])}</p><div class="opts">{opts}</div><div class="fb" aria-live="polite"></div></div>')
        corpo.append('</section>')
    cta_texto=d['cta']['texto'] if d['cta']['texto'].rstrip().endswith('→') else d['cta']['texto']+' →'
    corpo.append(f'<section class="step"><p class="tag">Continue estudando</p><h2>Rota 10 — Treino ENEM</h2>'
      f'<p><a class="start" href="{e(d["cta"]["url"])}" rel="noopener">{e(cta_texto)}</a></p></section>')
    ident=d["identificacao"]
    corpo.append(f'<section class="step"><p class="tag">Fontes e rigor</p><h2>De onde vem esta trilha</h2>'
      f'<p>Autor: {e(ident["autor"])} · Equipe: {e(ident["email_equipe"])} · Fonte: {e(ident["fonte"])} · BNCC: {e(bncc)}. '
      'Fonte e licença: texto e questões originais do Matemático 10, com apoio de IA declarado; '
      'vídeos e fontes externas pertencem aos seus autores e são apenas linkados, sem cópia.</p></section>')
    def href(u):
        path=urlparse(u).path
        return "./" if path in("/projetos/B/","/projetos/B") else path[len("/projetos/B/"):] if path.startswith("/projetos/B/") else u
    links=" · ".join(f'<a href="{e(href(t["url"]))}">{e(t["titulo"])}</a>' for t in d["trilhas"])
    corpo.append(f'<p class="links">{links} · <a href="trilhas">Todas as trilhas</a> · '
      '<a href="./">Central de Estudos</a> · <a href="organograma">Mapa das trilhas</a></p>')
    script=SCRIPT_PROGRESSO.replace('central-trilha-numeros-fracoes-e-razao-v1',f"central-{d['slug']}-v1")
    return ("<!DOCTYPE html><html lang=\"pt-BR\"><head><meta charset=\"UTF-8\">"
      "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">"
      f"<title>{e(d['titulo'])}</title><meta name=\"description\" content=\"{e(d['descricao'])}\">"
      f"<link rel=\"canonical\" href=\"{canonical}\">"
      f"<meta property=\"og:title\" content=\"{e(d['titulo'])}\">"
      f"<meta property=\"og:description\" content=\"{e(d['descricao'])}\">"
      "<meta property=\"og:type\" content=\"website\">"
      "<link rel=\"stylesheet\" href=\"../../assets/k10.css\">"
      f"<style>{CSS}</style></head><body data-padrao=\"trilhas-v2\">{NAV}<main>"
      + "".join(corpo) + RODAPE + f"</main><script>{script}</script></body></html>")

def conferir_html(h,d):
    """Validador pós-geração: casca trilhas-v2 dos links de Paulo ou reprova."""
    checks={
      "title": f"<title>{html.escape(d['titulo'])}</title>" in h,
      "canonical_B": f'rel="canonical" href="https://www.matematico10.com.br/projetos/B/{d["slug"]}"' in h,
      "um_h1": h.count("<h1>")==1,
      "cta_utm": all(p in h for p in ["utm_source=","utm_medium=","utm_campaign="]),
      "sem_casca_enem": not any(x in h for x in ['class="navbar"','class="hero"','class="footer-grid"','class="ecossistema"']),
      "casca_trilhas_v2": all(x in h for x in ['data-padrao="trilhas-v2"','id="k10bar"','../../assets/k10.css','class="step"','class="start"','Seu progresso:']),
      "sem_link_apos_footer": "<a " not in h.split("</footer>")[1].split("<script>")[0],
      "bncc_presente": all(c in h for c in d["bncc"]),
      "autor_presente": "Paulo Sérgio de Andrade" in h,
      "sections_fechadas": h.count("<section")==h.count("</section>"),
      "quiz_10_com_alternativas": h.count('class="quiz"')==10 and h.count('class="opts"')==10 and h.count("<button>")==30 and h.count("data-answer=")==10,
      "cinco_etapas": all(f'id="e{i}"' in h for i in range(1,6)) and h.count("Etapa ")>=5,
    }
    for k,ok in checks.items():
        if not ok: erro(f"HTML reprovado: {k}")
    return checks

def reprovar(rotulo,out):
    # pagina velha no destino nao pode sobrar p/ ser postada por engano
    if out.exists(): out.unlink()
    print(f"REPROVADO {rotulo} — nada gerado, {len(ERROS)} erro(s), todos listados:")
    [print(" -",x) for x in ERROS]; return 1

def main():
    if len(sys.argv)!=3: print(__doc__); return 2
    out=Path(sys.argv[2])
    try:
        d=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    except Exception as ex:
        erro(f"JSON ilegível: {ex}"); return reprovar("",out)
    validar(d)
    if ERROS: return reprovar("",out)
    h=gerar(d); checks=conferir_html(h,d)
    if ERROS: return reprovar("no HTML",out)
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(h,encoding="utf-8")
    print(f"APROVADO {out} ({len(h.encode())} bytes) checks={checks}")
    return 0
if __name__=="__main__": sys.exit(main())
