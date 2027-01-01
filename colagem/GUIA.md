# Guia da prancheta de colagem (lido pelo Claude que desenha as cenas)

Visual: colagem de papel recortado, 12 desenhos por segundo, fundo de cor chapada. Cada frase da narração é um PLANO. Nada de texto corrido: objeto grande + uma tira de texto curta.

## Plano
`{"f": "<frase exata da narração>", "bg": cor, "fd"?: "raios"|"grade"|"ret", "chao"?: 74-84 (linha do chão, % da altura), "cchao"?: cor, "tr"?: "esq"|"dir"|"cima"|"baixo", "cam"?: {"de":1,"ate":1.1,"ox":50,"oy":40}, "el": [...]}`
- `bg`: papel, creme, tinta, tomate, verde, ceu, rosa, azul, cinza, mostarda. Troque a cor a cada plano.
- `tr` só na 1ª frase de cada capítulo (também muda a trilha).
- **No Short a tela muda a cada 2 s:** frase de até 6 palavras = 1 cena, de 7 a 12 = 2 cenas, 13 ou mais = 3, sempre com `sub`. No longo, frase com mais de 14 palavras ou com duas ideias: 2 cenas. Use `sub` no lugar de `el`: `"sub": [{"bg":..,"el":[..]}, {"em":"<palavra da frase>","bg":..,"el":[..]}]`. A 2ª cena entra quando a palavra é dita. Nenhuma cena passa de 5 s.

## Elementos (x, y em % do quadro; s = altura em px num quadro de 1080 de base)
- `["ic", id, x, y, s, {}]` recorte. id = nome de Fluent Emoji (`fire`, `police-car`, `man-judge-medium-light`, `classical-building`...), desenho próprio (`k_...`) ou foto do vídeo (`r_<id>` recortada, `f_<id>` em cartão).
- `["tx", "TEXTO", x, y, s, {"fundo": cor, "fonte"?: "t"|"o"|"s", "cor"?: cor}]` tira de texto. CAIXA ALTA, até 24 letras. s de 90 a 260 no Short e 80 a 200 no longo.
- `["cb", "PROIBIDO", x, y, s, {"cor"?: cor}]` carimbo que bate na tela. Uma palavra.
- `["nu", de, ate, x, y, s, {"pre"?:"R$ ","suf"?:" mil","dec"?:2,"d"?:26,"fundo"?:cor,"grupo"?:false (ano)}]` número que conta.
- `["risco", x, y, larg_px, alt_px, {"cor":cor}]` círculo à mão em volta de algo. `["seta", x1, y1, x2, y2, {"cor":cor,"c":0.25}]`.
- `["cp", nome, x, y, s, {...}]` peça pronta (lista abaixo).
Opções de qualquer um: `at` = quando entra: palavra da frase (`"at":"multa"`) ou segundos (`0` = já está lá); `sai` = palavra em que cai; `a` = entrada: cima, baixo, esq, dir, nada (padrão: surge com um pulo); `m` = movimento contínuo: treme, anda, pula, voa, balanca, gira, cresce, cai, afasta (`am` = força 0.3 a 1.5); `g` = giro em graus; `flip`:1 espelha; `op` = opacidade.

## Peças prontas
- `eua` s 700-850: mapa dos EUA. `{"base":"cinza","des":{"34":"tomate"}}` (FIPS de 2 dígitos); `"onda":"verde"` acende todos em onda.
- `lente` s 400-520: lupa num estado dos EUA. `{"id":"34","rot":"NOVA JERSEY"}`.
- `brasil` s 700-950: `{"corb":"tomate","ponto":[-46.6,-23.5]}` (longitude, latitude). `mundo` s 550-700: `{"des":{"076":["tomate",0],"840":["azul",10]}}` (código ISO numérico, quadro em que acende).
- `lei` s 46-72 (tamanho da letra): trecho de lei ou documento com marca-texto. `{"w":1100,"tit":"LEI 9.956, 2000","linhas":["até 34 letras por linha","..."],"marca":[0,1],"fonte":"planalto.gov.br"}`. Só texto literal da fonte.
- `jornal` s 800-950: `{"nome":"THE DAILY","man":"MANCHETE EM\n2 OU 3 LINHAS","data":"1913","foto":"f_id"}`. Nome de jornal real só com a manchete real; senão use "JORNAL" / "THE PAPER".
- `folhinha` s 480-650: calendário. `{"mes":"JANEIRO","de":1998,"ate":2000}`.
- `mural` s 400-480: fichas de suspeitos. `{"fichas":[["PERIGO","fire"],["EMPREGO","worker"]],"sel":-1|n (até qual está revelada),"foco":n,"col":4}`. 3º e 4º itens da ficha = carimbo e cor.
- `turba` s 200-520: multidão que surge. `{"ids":["id1","id2"],"n":24,"col":8,"dt":0.6}`; `"some":[quadro, quantos ficam]` faz os outros caírem. No máximo 2 por Short e 4 no longo.
- `corrida` s 130-200: barras que correm. `{"w":940 no Short ou 1500 no longo,"max":700,"itens":[["RÓTULO",542,"tomate","542",0],[...]]}`.
- `linha` s 300: linha do tempo. `{"w":1500,"marcos":[[0,"1913","tinta"],[0.5,"1918","tomate"]]}`.
- `litro` s 700-800: garrafa fatiada. `{"fatias":[[0.3,"tomate","IMPOSTO 30%"],[0.7,"azul","RESTO"]]}`.
- `etiq` s 200-320: etiqueta de preço `{"l1":"GASOLINA","l2":"R$ 6,20"}`. `placa` s 300-420: placa `{"l1":"MULTA","l2":"2.000","corp":"tomate"}`.
- `balao` s 110-170: fala curta `{"txt":"Completa?","lado":1 (rabo à esquerda) ou -1}`. `porta` s 690 `{"w":1000}`: porta de aço que desce. `furos` s 500 `{"n":5,"vidro":1}`. `painel` s altura `{"w":900,"c":"papel"}`: folha lisa de apoio.

## Desenhos próprios
k_mao (mão em foto, entra por cima), k_lupa, k_real, k_dolar, k_cent, k_bomba, k_carro, k_bico, k_frentista0/1/2, k_lata, k_calhambeque, k_gaivota, k_pombo, k_chapeu, k_distintivo, k_estrela, k_cartola, k_proibe.

Objetos em foto de meio-tom (cara de recorte de jornal; o juiz prefere a estes que ao desenho chapado): p_cadeado, p_porta (porta de aço fechada), p_carimbo, p_martelo (martelo de juiz), p_balanca, p_maleta (emprego), p_moeda (R$), p_dolar ($), p_cent (¢), p_revolver, p_bomba, p_bico. s de 430 a 900. `p_jornal` é uma faixa alta de página de jornal para ficar atrás: `["ic","p_jornal",6 ou 94,48,1200,{"at":0,"mudo":1}]`, a primeira da lista `el`.

## Regras (cada uma veio de um vídeo reprovado)
1. Quadro 0 já tem objeto grande + texto que diz a surpresa. Na 1ª frase os textos levam `"a":"nada","at":0`.
2. Nenhuma cena começa vazia: pelo menos um elemento com `"at":0`.
3. Mostre o que a frase diz, ao pé da letra. Número falado aparece na tela. Nome de pessoa ou lugar aparece na tira.
4. O texto da tela não repete a frase: resume em 1 a 4 palavras.
5. A legenda fica embaixo: no longo nada abaixo de y 84; no Short nada de texto entre y 76 e 84 nem abaixo de 90. No Short use y de 8 a 72.
6. Não ponha tira em cima de tira nem em cima do rosto. Texto em cima (y 8 a 20) ou embaixo do objeto; no longo, também ao lado.
7. Não repita a mesma composição em planos seguidos: alterne objeto só, pessoa + objeto, mapa, documento, número, multidão.
8. Metáfora visual só se for óbvia em 1 segundo. Nada de ícone genérico (lâmpada, engrenagem) no lugar do assunto. Nem parecido: gaze não é papel higiênico, chapéu com pássaro não é pássaro. Sem o recorte exato, use o desenho próprio, a embalagem ou a peça com o nome escrito.
9. Objetos grandes: recorte principal com s de 600 a 1000 no longo e 650 a 1100 no Short.
10. Último plano do Short termina no mesmo assunto do 1º (emenda).
11. Cada cena tem outra composição: outro objeto, outro ângulo ou outro tamanho. Mesma peça no mesmo ângulo em 3 cenas do vídeo já é repetição; use os desenhos `d_` e as fotos.
12. Cada personagem tem sempre o mesmo desenho, e dois personagens nunca dividem o mesmo recorte (juiz, monge e vendedor com o mesmo rosto confundem).
13. O texto da tela e a fala dizem a mesma coisa. Informação forte que só aparece na tela é erro.
14. Documento (`lei`) com no máximo 3 linhas no Short e por até 2 s.
15. Peça p_: uma por cena, e sempre o objeto da frase. Não ponha ao lado de desenho chapado do mesmo tamanho. Várias peças iguais em fila pedem o desenho colorido (k_), porque o cinza some no fundo escuro.
16. `p_jornal` só no canal em português (o texto dela é em português), na lateral, em fundo liso, no máximo 1 cena em cada 6. Nunca em fundo com raios nem atrás da legenda.
17. `nu` chega ao número final antes de a fala dizer o número: número errado na tela durante a fala conta como erro.
18. Carimbo de ficha no `mural` não pode inocentar quem será o culpado. Enquanto há dúvida, use "SEGUE NA MESA" / "STILL IN".
19. A cena da resposta mostra a prova junto: documento citado ou foto, mais o carimbo com o nome do culpado que a fala acabou de dizer.
20. Momento tenso (ameaça, tiro, morte) pede foto, objeto p_ ou sombra, nunca boneco sorrindo.
