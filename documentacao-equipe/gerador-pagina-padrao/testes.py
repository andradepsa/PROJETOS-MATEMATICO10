#!/usr/bin/env python3
"""Bateria rigorosa: 13 disciplinas boas + JSONs ruins. Erro tem que listar TODOS."""
import copy, json, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).parent
base=json.loads((ROOT/'exemplos/probabilidade.json').read_text())
MATERIAS=["Matemática","Português","Inglês","Química","Física","História","Geografia","Biologia","Filosofia","Sociologia","Literatura","Conhecimentos Gerais","Informática"]
BNCC={"Matemática":"EM13MAT310","Português":"EM13LP01","Inglês":"EM13LGG401","Química":"EM13CNT301","Física":"EM13CNT101","História":"EM13CHS101","Geografia":"EM13CHS201","Biologia":"EM13CNT201","Filosofia":"EM13CHS502","Sociologia":"EM13CHS402","Literatura":"EM13LP01","Conhecimentos Gerais":"EM13CHS101","Informática":"EM13MAT310"}
# nota: BNCC regex exige 3 letras; LP01 nao passa -> ajustado abaixo se preciso
fails=[]; total=0
def run(d, raw=None):
    with tempfile.TemporaryDirectory() as td:
        inp=Path(td)/'in.json'; out=Path(td)/'out.html'
        inp.write_text(raw if raw is not None else json.dumps(d,ensure_ascii=False))
        out.write_text('STALE')  # pagina velha nao pode sobrar em reprovado
        p=subprocess.run([sys.executable,str(ROOT/'gerar_pagina.py'),str(inp),str(out)],capture_output=True,text=True)
        html=out.read_text() if out.exists() else None
        return p.returncode,p.stdout+p.stderr,html
def check(nome,cond,det=''):
    global total; total+=1
    print(('OK  ' if cond else 'FALHA ')+nome+((' '+det) if not cond else ''))
    if not cond: fails.append(nome)

# 13 boas
for m in MATERIAS:
    d=copy.deepcopy(base); d['materia']=m; d['bncc']=[BNCC[m]]
    import unicodedata; d['slug']='teste-'+''.join(c for c in unicodedata.normalize('NFKD',m.lower()) if not unicodedata.combining(c)).replace(' ','-')
    rc,out,html=run(d)
    ok=rc==0 and html and 'STALE' not in html
    if ok:
        # validar HTML: links so dentro main, seo, bncc, cta utm, 1 h1
        after=html.split('</footer>')[1]
        ok=('<a ' not in after.split('<script>')[0] and all(x in html for x in ('data-padrao="trilhas-v2"','id="k10bar"','class="step"','class="quiz"')) and not any(x in html for x in ('class="navbar"','class="hero"','class="footer-grid"')) and html.count('<h1>')==1 and 'rel="canonical" href="https://www.matematico10.com.br/projetos/B/' in html
            and BNCC[m] in html and all(x in html for x in ('utm_source=','utm_medium=','utm_campaign='))
            and '<meta name="description"' in html and 'Paulo Sérgio de Andrade' in html)
    check(f'boa {m}',ok,out.strip()[:200])

# ruins: (nome, mutacao, min_erros_listados)
def mut(**kw):
    d=copy.deepcopy(base)
    for k,v in kw.items():
        if v is ...: d.pop(k,None)
        else: d[k]=v
    return d
ruins=[
 ('materia fora',mut(materia='Astrologia'),1),
 ('slug maiuscula',mut(slug='Probabilidade_NO_ENEM'),1),
 ('titulo sem sufixo',mut(titulo='Probabilidade'),1),
 ('descricao curta',mut(descricao='curta'),1),
 ('descricao longa',mut(descricao='x'*200),1),
 ('bncc vazio',mut(bncc=[]),1),
 ('bncc invalido',mut(bncc=['XYZ','123']),2),
 ('autor errado',mut(identificacao={'autor':'Outro','email_equipe':'a@b.com','fonte':'x'}),1),
 ('email invalido',mut(identificacao={'autor':'Paulo Sérgio de Andrade','email_equipe':'sem-arroba','fonte':'x'}),1),
 ('sem exemplos',mut(exemplos=[]),1),
 ('1 exemplo',mut(exemplos=base['exemplos'][:1]),1),
 ('exemplo vazio',mut(exemplos=[{'titulo':'','enunciado':'','solucao':''}]*2),6),
 ('sem questoes',mut(questoes=[]),1),
 ('questao sem gabarito',mut(questoes=[{'enunciado':'q','gabarito':''}]*3),3),
 ('cta sem utm',mut(cta={'texto':'Comprar','url':'https://go.hotmart.com/P108938350Y'}),3),
 ('cta http',mut(cta={'texto':'Comprar','url':'http://x.com/?utm_source=a&utm_medium=b&utm_campaign=c'}),1),
 ('cta texto vazio',mut(cta={'texto':'','url':base['cta']['url']}),1),
 ('trilha slug cru titulo',mut(trilhas=[{'titulo':'trilha-probabilidade-basica','url':'https://www.matematico10.com.br/projetos/B/'}]),1),
 ('trilha url fora',mut(trilhas=[{'titulo':'Probabilidade básica','url':'https://evil.com/x'}]),1),
 ('trilhas vazio',mut(trilhas=[]),1),
 ('erros_comuns vazio',mut(erros_comuns=[]),1),
 ('placeholder',mut(introducao='Texto [VALOR] e #LINK-COMPRA# e [SEU NOME] lorem'),3),
 ('campo faltando',mut(slug=...,titulo=...,materia=...),3),
 ('tipos errados',mut(bncc='EM13MAT310',exemplos='x',questoes=5,cta='x',identificacao='x',trilhas='x'),6),
 ('itens nao-objeto',mut(exemplos=['a','b'],questoes=['a','b','c'],trilhas=['a']),6),
 ('introducao vazia',mut(introducao='  '),1),
 ('formula vazia',mut(formula=''),1),
]
for nome,d,minimo in ruins:
    rc,out,html=run(d)
    n=out.count('\n -')
    check(f'ruim {nome}',rc!=0 and html is None and n>=minimo,f'rc={rc} erros={n} min={minimo} html={"sobrou" if html else "nao"} out={out.strip()[:300]}')

# multi-erro: tem que listar TODOS, nao so primeiro
d=mut(materia='Astrologia',slug='RUIM',titulo='Sem sufixo',descricao='curta',bncc=['XYZ'],
      exemplos=[],questoes=[],cta={'texto':'','url':'http://x.com'},
      trilhas=[{'titulo':'trilha-slug-cru-aqui','url':'https://evil.com'}],introducao='[VALOR]')
rc,out,html=run(d); n=out.count('\n -')
check('multi-erro lista todos',rc!=0 and html is None and n>=12,f'erros={n} out={out}')
print(out)

# JSON quebrado / raiz errada
for nome,raw in [('json quebrado','{oops'),('raiz lista','[1,2]'),('raiz texto','"oi"'),('vazio','')]:
    rc,out,html=run(None,raw=raw)
    check(nome,rc!=0 and html is None and 'Traceback' not in out,f'rc={rc} out={out.strip()[:200]}')

# etapas padrao trilha 5x2: boa gera 10 quiz com opcoes; ruim reprova listando
et=[{'tag':f'T{i}','objetivo':'o','titulo':f'E{i}','texto':'texto','formula':'f',
     'questoes':[{'q':f'q{i}{j}','opcoes':['a','b','c'],'resposta':'b','porque':'porque b'} for j in (1,2)]} for i in range(1,6)]
d=copy.deepcopy(base); d['etapas']=et; rc,out,html=run(d)
check('boa etapas 5x2',rc==0 and html and html.count('class="quiz"')==10 and html.count('<button>')==30,out.strip()[:200])
d=copy.deepcopy(base); d['etapas']=et[:4]; rc,out,html=run(d)
check('ruim etapas 4',rc!=0 and html is None and 'etapas' in out,out.strip()[:200])

# sem etapas / sem alternativas: REPROVA (ordem de Paulo)
for nome,d in [('sem etapas',mut(etapas=...)),('etapas vazia',mut(etapas=[])),
               ('questao sem opcoes',mut(etapas=[dict(e,questoes=[dict(q,opcoes=[]) for q in e['questoes']]) for e in et])),
               ('opcoes repetidas',mut(etapas=[dict(e,questoes=[dict(q,opcoes=['a','a','c'],resposta='a') for q in e['questoes']]) for e in et])),
               ('resposta fora opcoes',mut(etapas=[dict(e,questoes=[dict(q,resposta='zzz') for q in e['questoes']]) for e in et]))]:
    rc,out,html=run(d)
    check(f'ruim {nome}',rc!=0 and html is None and 'etapas' in out,out.strip()[:200])
print(f'\nTOTAL {total} testes, {total-len(fails)} ok, {len(fails)} falhas: {fails}')
sys.exit(1 if fails else 0)
