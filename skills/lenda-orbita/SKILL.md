---
name: lenda-orbita
description: Dirige e anima lendas em 1ª pessoa, e a série em 2ª pessoa "Você nasceu como X", no estilo aprovado do Saci v6 (receita Órbita). Use ao criar, refazer ou julgar vídeo da Lenda Viva / Living Legend Tales, ao montar a prancheta de planos (fundo pintado + boneco em código), ao criar personagem, objeto ou cenário nesse estilo, ou quando pedirem "o estilo do Saci" ou "animação Órbita". Não serve para vídeo 3D nem para explainer de objeto.
---

# Lenda no estilo Órbita (Saci v6)

O estilo em uma frase: **cada pedaço da fala vira uma piada visual literal, com o personagem numa pose forte que
troca rápido e assenta com peso, dentro de um cenário pintado que tem perto, meio e longe, com luz dura.**

Aprovado pelo dono em 22/12/2026 ("agora sim, muito bom"). Medidas do vídeo aprovado, que são a régua:

| Medida | Referência | Saci v6 |
|---|---|---|
| Duração mediana do plano | 1,46 s | 1,24 s |
| Trocas de pose por segundo | 2,2 | 2,4 |
| Duração da troca | 83 ms | 100 ms |
| Cortes por minuto | 36 | 42 |

## Como dirigir (prancheta)

1. **Corte a fala em pedaços de 1 a 5 palavras.** Cada pedaço é um plano. 20 a 26 planos num vídeo de 30 a 40 s. Corte onde
   nasce uma imagem nova (substantivo ou verbo forte), nunca por contagem. Os trechos de uma batida, juntos, repetem a fala
   inteira, palavra por palavra, em PT e em EN. PT e EN são cortados na mesma ideia, mesmo que a ordem das palavras mude.
2. **Para cada pedaço, pergunte: "o que eu desenharia se o espectador estivesse sem som?"** Mostre a coisa dita, exagerada.
   "me alcança" = o perseguidor de cara no chão. "ganha um desejo" = chuva de moedas. "dele" (o chapéu) = a galinha usando.
   Personagem parado falando não é plano; no máximo 4 no vídeo, sempre em close, com troca de rosto.
3. **Pelo menos 3 piadas que a fala não conta** (a galinha com o chapéu, o ladrão sonhando, a pilha de gente tonta).
4. **Ação em dois tempos dentro do plano:** pose de preparo em `q: 0`, estalo na palavra forte (`q: 0.3` a `0.6`), às vezes
   uma reação no fim. O motor cuida do preparo, do arco do braço, do peso ao assentar e da respiração.
   60% dos planos ou mais têm troca de pose ou objeto agindo.
5. **Alterne o quadro:** `corpo` para ação, `medio` para dois personagens ou reação, `close` para rosto e segredo, `geral`
   para tamanho, multidão ou número. Nunca o mesmo fundo com o mesmo quadro em dois planos seguidos.
6. **Continuidade:** uma ação que dura 2 ou 3 planos fica no mesmo cenário (joga a peneira, tampa, some: tudo no rio).
   Mude de lugar quando a história muda. 6 a 10 cenários no vídeo, todos do lugar da lenda. Saci não anda entre pinheiros.
7. **Luz muda com o lugar:** noite roxa é a base; `lampiao` dentro de casa; `por_do_sol` e `dia` para quebrar a noite
   (2 a 4 planos claros no vídeo); `agua` no fundo do mar.
8. **O quadro 0 é a vitrine:** a pose de `q: 0` do plano 1 já é a mais estranha e aberta do herói, na situação que a abertura do dia
   pede. O último plano volta ao mesmo cenário e à mesma situação: o vídeo emenda.
9. **Número dito vira número na tela,** num plano só dele, com o rótulo curto. Sem rosto atrás (o texto cobre a parte de cima).
10. **Ninguém morre nem sangra.** Quem cai fica `caido` com efeito `tonto` (estrelas girando). Perseguidor desiste, foge ou é
    enganado. Sem símbolo de religião viva.

## Formato "Você nasceu como X" (2ª pessoa, 60 a 75 s)

Só vale quando o pedido traz a linha FORMATO 'VOCÊ NASCEU COMO X'. O resto deste guia continua valendo, com estas trocas:

- **Quem fala é um narrador que não aparece.** O herói é o espectador: ele vive a história. O rosto dele reage (`susto`,
  `admirado`, `maroto`, `esforco`, `desconfia`, `dorme`), nunca `fala`, `fala_malandro` nem `fala_bravo`.
- **O plano 1 é o nascimento:** o herói surge já com o corpo estranho à mostra (sai do ovo, do rio, da pedra, do pêssego) e
  descobre a si mesmo. Abra com o que a direção do dia pedir, mas nesta situação. O último plano volta a ela.
  É o quadro que o feed mostra: só o herói, inteiro e no centro (x 380 a 700), com o objeto do fato estranho grande na
  mão. Perseguição, segunda figura e plano geral ficam do plano 2 em diante.
- **36 a 54 planos**, 1 a 5 palavras cada. 9 a 14 cenários. Uma cena (mesmo lugar e hora) dura de 2 a 5 planos, depois muda.
  Dentro da cena, cada plano troca o enquadramento ou o objeto: 3 planos seguidos no mesmo fundo com o mesmo
  enquadramento contam como um só (regra 5 de `skills/metodo-viral-animado`). Nos 12 primeiros planos, 5 cenários ou mais.
- **Escada e colheita:** os 3 degraus da escada do roteiro têm o mesmo desenho, cada vez maior (1 cauda, 5, 9). O objeto
  plantado no começo aparece pequeno e sem destaque, e volta grande no último plano.
- **A vida tem fases, e cada fase tem a sua cara:** lugar, luz e companhia mudam quando a história muda de fase (nascer,
  o lugar e o poder, o primeiro humano, a virada, a fraqueza, o fim). Quem olha só os quadros percebe 5 ou 6 capítulos.
- **"Você" na tela:** mostre o que o herói vê e faz. "Seus pés" = close nos pés. "Um pescador te vê" = o pescador de frente,
  apontando para a câmera ou para o herói. Use `aponta_voce` no humano que fala de você, não no herói.
- **Gag de série:** a gag própria da lenda aparece 4 ou 5 vezes, cada vez maior. O teto por pose do herói sobe para 1 a cada 9 planos (4 a 6).
- Piadas que a fala não conta: pelo menos 5. Planos claros (`dia`, `por_do_sol`): 5 a 9.

## Formato "casa" (teste de 01/01/2027, 30 a 42 s, diálogo)

Só vale quando o pedido traz a linha FORMATO 'CASA'. O resto deste guia continua valendo, com estas trocas:

- **Quem fala é quem está na tela.** Só quem tem a batida usa rosto `fala*`; os outros reagem (`medo`, `susto`, `desconfia`, `serio`).
  Narrador: ninguém mexe a boca.
- **O quadro 0 é uma pegadinha visual:** uma cena de casa comum com UMA coisa impossível, grande e iluminada, que o texto do topo
  desmente. Nada mais compete com ela. Se a pegadinha não se entende sem som, o plano 1 está errado.
- **A criatura aparece aos poucos:** primeiro o sinal (a pegada, a sombra, a mão, a unha), depois uma parte do corpo no fundo
  (`prof` 0.5 ou mais, `atras`), e inteira só depois da metade. Inteira, ela é maior e mais estranha que tudo.
- **Medo em rosto de gente, não em sangue:** adulto que congela, criança que puxa a manga, silêncio antes da resposta.
- **Casa de verdade:** `quarto`, `varanda`, `cerca`, `terreiro`, `galinheiro`, `vila`, `redacao` (sala com mesa e lampião), `rio` e `mata` só se a
  história sai de casa. Lenda de fora usa os cenários do lugar dela. Móvel e louça que faltam: `desenhos`.
- **Piadas que a fala não conta:** 2 bastam, e secas. O susto vem antes da piada.
- **O último plano é o quadro 0 com o sentido trocado:** mesmo cenário, mesma criança, e o detalhe agora explicado (ou pior).

## Direção de hoje: por que este short não pode parecer com o de ontem

O pedido traz uma **direção do dia** (abertura, cor, câmeras e poses). Ela manda sobre qualquer costume deste guia e o código
reprova quem ignora. Além dela:

- **O jeito de se mexer é do personagem** (`jeito`, obrigatório pensar): gigante e bicho grande `pesado`; ladino `malandro`; medroso ou
  pequeno `nervoso`; deusa, sábio e sereia `sereno`; assombração `fantasma`; fera `bicho`. Figuras do mesmo vídeo têm jeitos diferentes.
- **Uma gag que só esta lenda tem**, repetida 3 vezes com variação (a casa que anda, o prato que derrama). É o que se lembra depois.
- Cada pose do herói aparece em no máximo 3 planos. Prefira o gesto que conta a ação (`rema`, `espreita`, `mao_orelha`, `chuta`,
  `danca`) à pose de exibição (`cintura`, `vitoria`).
- Número: o cenário dele é o lugar do fato (o navio, a aldeia, a biblioteca), com um objeto da história. Nada de livro caindo em mesa.
- Os planos de exemplo lá embaixo ensinam o **formato**. Não copie as piadas, os cenários nem a ordem deles.

## O cenário é um lugar, não papel de parede

O motor conhece o horizonte, a luz e os objetos de cada pintura. Use o eixo `prof` (0 = junto da câmera, 0.9 = quase no horizonte):
ele encolhe a figura, sobe o pé, tinge com o ar da distância e a esconde atrás do tronco ou da mesa. Não mexa em `dy` nem `tam` para isso.

- **Três distâncias por plano aberto:** algo perto, quem fala no meio, algo longe. Herói em `prof` 0 e a vítima em 0.5 atrás dele, ou o contrário.
  Pelo menos 40% dos planos abertos têm alguém ou algo com `prof` de 0.3 a 0.7.
- **Entrar pelo fundo vale mais que entrar de lado:** `mov: vem` traz do fundo até a câmera, `mov: vai` leva embora (`prof` diz até onde).
  Bom para ameaça chegando, fuga, viajante perdido. Um a três por vídeo, em plano de 1 s ou mais.
- **Objeto grande mora no cenário:** casa, árvore, barco usam `prof` de 0.4 a 0.7 e `tam` 4 a 6. Casa é maior que gente.
- **Objeto pequeno tem dono ou chão:** na mão (`mao_dir`), pousado (`prof`), ou passando. Nada parado no ar ao lado da cabeça.
- **A ação usa o que está pintado:** espiar de trás do tronco, falar atrás da mesa, sumir na rua. Se a mesma cena caberia em qualquer
  fundo, reescreva a `piada`.
- A `luz` combina com a pintura: lampião e janela acesa pedem `lampiao`.

## Ninguém voa sem motivo

- Pé no chão é o padrão: `dy: 0`. `dy` negativo só com algo embaixo (pedra, telhado, alguém caído) Longe é `prof`, nunca `dy`.
- `salto` e `voa` sobem e descem sozinhos, em arco; use com 0,5 s livre depois. Não use `dy` para pular.
- A fala diz "de manhã"? O cenário é de dia: `luz: dia` em fundo pintado de noite é reprovado.
- Quem se desloca usa `anda_*`, `corre_*`, `entra_*` ou `sai_*`: as pernas acompanham o caminho. `flutua` e `jeito: fantasma` são só para quem
  paira na lenda.

## Quadro e posição (tela 1080 x 1920)

- Chão do ator já vem certo por quadro. `x`: 540 centro; dupla em 320 e 770; gigante com outro em 280 e 820, em `corpo` (em `medio` o gigante tapa o outro). `dy` negativo só com apoio (veja acima).
- **A legenda ocupa a faixa y 970 a 1090, no centro.** Não ponha ali objeto pequeno, mão que importa nem janela laranja.
- Objeto pronto tem uns 300 px com `tam: 1`. Em destaque, sozinho: `tam` 2 a 3, em y 650. No chão: preencha `prof` e o motor acha o y (0 ao lado do herói). Na mão: `mao_dir`/`mao_esq`.
- `gira` com `prof` faz o objeto virar de costas em pé, aos pulinhos (casa, estátua); sem `prof`, roda no ar como moeda.
- Plano com `numero` fica em `parada` ou `aproxima`: o texto já ocupa a tela.
- `coisas` com `mov: "voa_camera"` cresce até tomar a tela: ótimo para arremesso e para sair do plano.
- `fumaca` é nuvem de bolas que sobe e se desfaz (cor livre): feitiço, chaminé e sumiço. Personagem que some: `fumaca` com `mov: "surge"` na frente dele, `tam` 2.3 a 3, y 1400, e ele fora do plano seguinte.
- `cheiro` são 3 fios ondulados: cheiro e vapor saindo de algo, `tam` até 1, nunca na frente de um corpo.
- `efeitos`: `poeira` na aterrissagem (y do chão, 1660), `impacto` (2 quadros em silhueta) no golpe mais forte do vídeo, só 1 ou
  2 vezes; `exclama` ao lado da cabeça na ideia ou no susto (y 480); `respingo` na água.
- `quadro: medio/close` desfoca o fundo sozinho e mostra só da cintura para cima: não ponha ação de pé ali.
- `caido` só em `corpo` ou `geral`. `segura_alto` e `carrega` com o objeto em `mao_dir`.

## Rosto e pose

- `fala`, `fala_malandro` e `fala_bravo` mexem a boca com a voz: só no **herói**, porque é ele quem narra. Os outros reagem.
- `olha_x`/`olha_y` apontam para o que importa no plano (o objeto, o outro). Dois personagens se olham: um `vira` +, outro −.
- Contraste entre poses vizinhas: braços para baixo e depois para cima; encolhido e depois aberto. Pose parecida não estala.
- Herói debochado: `maroto`, `piscada`, `cintura`, `bracos_cruzados`. O outro: `susto`, `medo`, `esforco`, `assusta`.

## Elenco

- `heroi` com o visual da cultura de origem, reconhecível só pela silhueta (coisa na cabeça, roupa, porte). Cor da roupa
  contrasta com o roxo da noite e **com a pele**: vermelho, laranja, amarelo, verde-água, branco. Nada de roxo escuro no
  herói, nada de roupa verde em pele verde.
- **Monstro tem corpo de monstro:** `roupa: "pelo"` (peludo: `cor_roupa` é o pelo, `pele` é o rosto, `cor_detalhe` a barriga),
  `garras`, `boca_na_barriga`, `ciclope`, `orelhas_pontudas`, `chifres`. Túnica em monstro vira gente fantasiada.
- **Olho do herói é o olho do herói:** para mostrar o olhar dele, `close` no rosto. O objeto `olho` é de outro bicho.
- **Gigante segura coisa de gigante:** objeto na mão dele com `tam` 2 ou mais; tronco pequeno vira pirulito. Do lado, alguém ou algo pequeno para dar escala.
- **Hora do dia não pula:** planos seguidos da mesma ação ficam na mesma hora (noite segue noite). Cenário de pôr do sol (`estrada`, `savana`, `canion`) só em cena nova.
- **O rosto reage na hora da palavra:** quem "ouve" leva a mão ao ouvido já em `q: 0`; quem ameaça não sorri de lado.
- O `rotulo` do número diz de onde ele vem, nunca entrega a revelação que a fala ainda vai dar.
- Chapéu `palha` é o cônico da Ásia; no Brasil e nas Américas use `chapeu`. Cenário também é do lugar.
- Pele respeitosa e plausível para o povo da lenda. Sem caricatura.
- 1 a 3 figuras além dele, cada uma com cor e cabeça bem diferentes. A mesma figura mantém o visual no vídeo inteiro.

## Desenho próprio (`desenhos`)

Para o objeto que só existe nesta lenda (casa com pés de galinha, cavalo, harpa). Caixa de −200 a 200, centro em 0,0.

- 1ª peça: a silhueta inteira, grande e fechada. Depois 3 a 10 peças menores por cima (detalhe, olho, listra).
- Curvas com `C`, cantos com `L`, sempre fechando com `Z`. Contorno, sombra e fio de luz entram sozinhos: não desenhe sombra.
- Silhueta que se reconhece preenchida de preto. Se não dá, use objeto pronto.
- Exemplo (sino): `{"id":"sino","pecas":[{"d":"M -120 80 C -90 40 -100 -120 0 -140 C 100 -120 90 40 120 80 Z","cor":"#FFC93A"},{"d":"M -140 80 L 140 80 L 140 112 L -140 112 Z","cor":"#E8A52A"},{"d":"M -30 112 C -30 160 30 160 30 112 Z","cor":"#7A4A26"}]}`

## Planos de exemplo (Saci)

```json
[
{"batida":1,"trecho_pt":"Eu tenho uma perna só","trecho_en":"I only have one leg","piada":"salta numa perna contra a lua e pousa todo orgulhoso","fundo":"morro","luz":"noite","quadro":"corpo","ceu":["estrelas","lua"],"moldura":true,"atores":[{"fig":"heroi","chaves":[{"q":0,"corpo":"cintura","rosto":"fala_malandro","vira":0.5,"olha_x":0.7},{"q":0.45,"corpo":"salto","rosto":"fala","vira":-0.3},{"q":0.62,"corpo":"agacha","rosto":"fala","vira":-0.3},{"q":0.8,"corpo":"cintura","rosto":"fala_malandro","vira":-0.45}]}],"efeitos":[{"tipo":"poeira","q":0.62}],"sons":[{"nome":"pop","q":0.45},{"nome":"passo","q":0.62}]},
{"batida":1,"trecho_pt":"e mesmo assim ninguém","trecho_en":"and still nobody","piada":"ele foge pulando, o homem corre atrás com a rede","fundo":"vila","luz":"lampiao","quadro":"corpo","camera":"segue_dir","atores":[{"fig":"viajante","x":230,"prof":0.35,"mov":"corre_dir","mao_dir":"peneira","chaves":[{"q":0,"corpo":"segura_dir","rosto":"grito","vira":0.6,"olha_x":0.8}]},{"fig":"heroi","x":760,"mov":"corre_dir","chaves":[{"q":0,"corpo":"vitoria","rosto":"maroto","vira":0.5,"olha_x":-0.9},{"q":0.5,"corpo":"vitoria","rosto":"gargalha","vira":0.5}]}],"efeitos":[{"tipo":"velocidade"}]},
{"batida":1,"trecho_pt":"me alcança.","trecho_en":"can catch me.","piada":"o homem de cara no chão, tonto; o Saci aponta e ri","fundo":"cerca","luz":"lampiao","quadro":"corpo","atores":[{"fig":"viajante","x":480,"dy":40,"caido":true,"costas":true,"chaves":[{"q":0,"corpo":"assusta","rosto":"medo"}]},{"fig":"heroi","x":720,"dy":-190,"tam":0.9,"chaves":[{"q":0,"corpo":"agacha","rosto":"susto","vira":-0.4,"olha_x":-0.7,"olha_y":0.8},{"q":0.4,"corpo":"aponta_esq","rosto":"gargalha","vira":-0.3}]}],"efeitos":[{"tipo":"poeira","y":1680},{"tipo":"tonto","x":860,"y":1560}],"sons":[{"nome":"passo","q":0}]},
{"batida":7,"trecho_pt":"no redemoinho,","trecho_en":"over the whirlwind,","piada":"a peneira cai e esmaga o redemoinho","fundo":"rio","luz":"noite","quadro":"corpo","ceu":["lua_canto"],"coisas":[{"obj":"redemoinho","x":540,"y":1500,"tam":1.7,"ate":0.5},{"obj":"peneira","x":540,"y":1560,"tam":1.7,"mov":"cai","q":0.35}],"efeitos":[{"tipo":"impacto","q":0.5},{"tipo":"poeira","q":0.55}],"sons":[{"nome":"numero","q":0.5}]},
{"batida":4,"trecho_pt":"Um viajante chega","trecho_en":"A traveler shows up","piada":"ele sai de trás da casa, lá no fundo, e vem até a câmera sem ver que ela o espia","fundo":"clareira","luz":"noite","quadro":"corpo","camera":"parada","atores":[{"fig":"viajante","x":430,"mov":"vem","prof":0.7,"mao_dir":"tocha","chaves":[{"q":0,"corpo":"espreita","rosto":"medo","vira":0.3},{"q":0.6,"corpo":"segura_alto","rosto":"susto","vira":-0.2}]}],"coisas":[{"obj":"casa","x":760,"y":1500,"tam":5,"prof":0.6}]}
]
```

## Antes de devolver

- Trechos de cada batida, juntos, iguais à fala (PT e EN)? Número só na batida que tem número?
- Sem som, dá para entender a história só pelas piadas, na ordem?
- Cada objeto citado na fala aparece no plano em que é dito?
- A direção do dia foi cumprida? Alguém ou algo no ar sem apoio?
- Quais planos têm alguém longe? Algum "vem" ou "vai"? A ação usa o cenário?
- Duas poses vizinhas iguais? Dois planos seguidos com o mesmo enquadramento? Troque.
- Fim emenda no começo?

Para mexer no motor, gerar cenário novo ou fazer um vídeo à mão, leia `REFERENCIA.md` nesta pasta.
