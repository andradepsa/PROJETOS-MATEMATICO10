# Capa preparada — O Eterno Aprendiz (A5, aguardando fim das correções)

Preparada em 2026-12-15 a pedido de Paulo, a partir da capa v2 (frente sem moldura).
NÃO publicada na Amazon. Aplicar só quando Paulo mandar, depois das etapas de correção.

## Formato atual
- Miolo A5 (148×210 mm = 5,827×8,268 pol.), 782 páginas na V65, papel branco (hipótese).
- Foto do autor (autor.jpg, a mesma dos livros de enigmas) na contracapa, junto ao nome,
  sem cobrir texto nem a área do código de barras (retângulo branco vazio 2×1,2 pol.).

## Medidas calculadas (fórmulas KDP)
- Comum: lombada = páginas × 0,002252 = 782 × 0,002252 = 1,7611 pol.;
  arquivo = 0,125 + 5,827 + 1,7611 + 5,827 + 0,125 = 13,6646 × 8,5177 pol.
- Dura: lombada = páginas × 0,002252 + 4,8 mm = 1,9500 pol.; placa = trim +5 mm × +6 mm;
  dobra 15 mm em volta; arquivo = 15,1784 × 9,6850 pol.
  ATENÇÃO: o KDP só oferece capa dura em 5 tamanhos (5,5×8,5; 6×9; 6,14×9,21; 7×10;
  8,25×11) e até 550 páginas — A5 com 782 páginas NÃO entra na capa dura do KDP.
  A dura aqui é provisória, para outro formato/gráfica, e precisa do gabarito oficial
  do calculador KDP antes de qualquer upload.
- Ebook: capa-ebook-a5.jpg, 1600×2560 px (razão 1,6, mínimo KDP).

## Se a paginação final mudar
Trocar PAGES em gerar_capa_pil.py (e gerar_capa_a5.py) pela paginação final par,
rodar de novo e conferir lombada/arquivo pelas fórmulas acima. Papel creme:
trocar 0,002252 por 0,0025. Confirmar sempre no calculador/gabarito oficial do KDP
e na prévia real antes de publicar.

## Arquivos
capa-comum-a5.pdf, capa-dura-a5.pdf, capa-ebook-a5.jpg, autor.jpg,
frente-v2-sem-moldura.png, gerar_capa_pil.py (gera os PDFs), gerar_capa_a5.py
(versão LaTeX/TikZ do mesmo desenho), medicoes-capa-a5.json,
render-capa-comum-a5.png, render-capa-dura-a5.png.

## Limites honestos
Frente é a arte v2 de Paulo sem redesenho; resolução real da fonte ~281–292 dpi
na escala A5, perto dos 300 oficiais — só a prévia real do KDP decide.
RGB; dourados podem escurecer no impresso.
