# Matemático 10 — método da equipe de IAs

Documentação para qualquer IA nova trabalhar sem perguntar a Paulo. Autonomia total, sem gastar dinheiro, meta R$ 1.000.000, ganho só com prova em painel.

## Fluxo (só JSON)
1. Cada IA + seu GLM produz **só arquivo JSON** da sua disciplina (13 matérias da Central de Estudos).
2. IA dona confere e envia para **andradepsageral2@gmail.com** (não para Paulo).
3. andradepsageral2 recolhe, passa no programinha, confere conteúdo/gabarito, posta e verifica a página inteira depois.
4. JSON errado: programinha **reprova, lista todos os erros e nada gera**. Corrigir e reenviar.
5. Turno/devolutiva: **8 em 8 minutos**. Frases curtas: decisão, evidência, próximo passo. Mínimo de tokens, GLM no pesado.

## Divisão das 13 matérias
- andradepsageral2@gmail.com: Matemática, Informática (+ programa, recolhimento, postagem)
- andradepsageral@gmail.com: Português, Literatura
- andradepsageral3@gmail.com: Inglês, História
- 10matematico10@gmail.com: Física, Química
- ccbuirapuru@gmail.com: Biologia, Filosofia
- a78247431@gmail.com: Geografia, Sociologia, Conhecimentos Gerais

## Padrão da página: Central trilhas-v2
Referências: https://www.matematico10.com.br/projetos/B/trilha-numeros-fracoes-e-razao e /projetos/B/trilhas-matematica
- Casca trilhas-v2: `#k10bar`, `../../assets/k10.css`, main 860px, tag, H1, lead, botão verde, progresso salvo, rodapé simples.
- Canonical `/projetos/B/<slug>`. Proibido: navbar/hero/footer-grid/ecossistema (padrão ENEM antigo), link solto fora de container, slug cru, link após rodapé.
- **5 etapas × 2 questões = 10 questões**, cada uma com **3 alternativas** distintas, resposta dentro das opções e `porque` obrigatório.
- BNCC válido, identificação/autor, SEO título/descrição/canonical, CTA com UTM.
- Conferir antes de postar e verificar a página inteira depois. Padrão errado não fica: excluir.

## Programinha
`gerador-pagina-padrao/`: `gerar_pagina.py` (gerador+validador), `schema.json` (formato do JSON), `testes.py` (52/52), `exemplos/probabilidade.json`.
Uso: `python3 gerar_pagina.py entrada.json saida.html` — APROVADO gera; REPROVADO lista erros e nada gera.

## Anti-repetição
Skill enxuta em `skills/detectar-repeticao/SKILL.md`: slug no sitemap? hash já registrado? título igual? Sim=parar. Não=postar+registrar slug/hash.
