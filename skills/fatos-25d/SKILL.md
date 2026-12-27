---
name: fatos-25d
description: Dirige Shorts de fatos (Scale Shock Facts, Map Twist, Price Time Machine, Mind Bugs) no motor 2.5D da fábrica, a receita Órbita das lendas levada para explainers. Use ao montar a prancheta de planos (cenário pintado + apresentador em código) de um canal de fatos, ao julgar esse visual ou ao criar cenário, objeto ou apresentador nesse estilo.
---

# Fatos no motor 2.5D (receita Órbita)

O estilo em uma frase: **cada pedaço da fala vira uma imagem literal, com o apresentador do canal numa pose forte que
troca rápido e assenta, ao lado do objeto do assunto, dentro de um cenário pintado que tem perto, meio e longe.**

É a mesma régua do Saci v6 aprovado pelo dono (22/12/2026): plano mediano de 1,2 a 1,5 s, 2 trocas de pose por segundo,
cortes secos. A diferença: aqui quem fala é o narrador do canal e o **apresentador (id `host`) é a cara dele**. Ele não
conta a própria história: ele vive o fato (mede, viaja, cruza a fronteira, cai na armadilha da mente).

## Como dirigir (prancheta)

1. **Corte a fala de cada cena em pedaços de 1 a 6 palavras** (o plano 1 tem no máximo 4: o quadro 0 troca rápido). Cada pedaço é um plano. 16 a 26 planos num vídeo de 30 a 45 s.
   Corte onde nasce uma imagem nova (substantivo ou verbo forte, número). Os trechos de uma cena, juntos, repetem a fala
   inteira, palavra por palavra.
2. **Para cada pedaço, pergunte: "o que eu desenharia se o espectador estivesse sem som?"** Mostre a coisa dita, exagerada.
   "a million seconds" = o relógio gigante caindo do céu e o host olhando para cima. "front door" = a porta enorme com
   metade de cada cor. Personagem parado falando não é plano; no máximo 4 no vídeo, em `close`, com troca de rosto.
3. **O quadro 0 é a vitrine:** o plano 1 já mostra O OBJETO EXATO do assunto (a palavra-chave), grande (`tam` 1.6 a 3), e o
   host reagindo a ele na pose mais estranha. Nada de cenário vazio. O último plano volta ao mesmo cenário e à mesma
   situação: o vídeo emenda no começo. No plano 1 nada de câmera `chicote` ou `afasta` (borra o quadro 0).
4. **Pelo menos 3 piadas que a fala não conta** (o host tentando medir com a régua pequena, o carrinho que envelhece, o
   holofote que só segue ele). Uma gag do canal que se repete 2 ou 3 vezes com variação é o que fica na cabeça.
5. **Ação em dois tempos dentro do plano:** pose de preparo em `q: 0`, estalo na palavra forte (`q: 0.3` a `0.6`), às vezes
   uma reação no fim. 60% dos planos ou mais têm troca de pose ou objeto agindo (`cai`, `surge`, `cresce`, `cruza_dir`...).
6. **Alterne o quadro:** `corpo` para ação, `medio` para reação ou dois personagens, `close` para rosto, `geral` para tamanho,
   multidão ou distância. Nunca o mesmo cenário com o mesmo quadro em dois planos seguidos. 4 ou 5 cenários no vídeo.
7. **Número dito vira número na tela,** num plano só dele (`numero`), com o rótulo curto que diz de onde ele vem. Sem rosto
   atrás: no plano do número o host fica de fora ou em `geral`. Escreva o número igual ao que a fala diz (31,700 / 23%).
8. **O host aparece em pelo menos 55% dos planos.** Os outros mostram o objeto agindo, o número ou a gente do fato (`extras`).
9. **Nada de violência, morte ou bandeira de país desenhada como caricatura.** Pessoas reais famosas não aparecem.

## O cenário é um lugar, não papel de parede

Cada canal tem 5 cenários pintados em código (lista no pedido, com o que tem em cada um). Use o eixo `prof`
(0 = junto da câmera, 0.9 = quase no horizonte): ele encolhe a figura, sobe o pé e tinge com o ar da distância.

- **Três distâncias por plano aberto:** algo perto, o host no meio, algo longe. Pelo menos 35% dos planos abertos têm
  alguém ou algo com `prof` de 0.3 a 0.7.
- **Entrar pelo fundo vale mais que entrar de lado:** `mov: vem` traz do fundo até a câmera, `mov: vai` leva embora.
  Um a três por vídeo, em plano de 1 s ou mais.
- **Objeto grande mora no cenário** (prédio, planeta, porta): `prof` 0.3 a 0.7 e `tam` 3 a 6. **Objeto pequeno tem dono ou
  chão:** na mão (`mao_dir`), pousado (`prof`), ou passando. Nada pequeno parado no ar ao lado da cabeça.
- **A ação usa o que está pintado:** a régua da parede, a linha da fronteira na estrada, o holofote do palco, o portal.
- A `luz` combina com a pintura: cenário de noite não leva `dia`.

## Ninguém cobre o apresentador

O juiz reprova rosto tapado. Objeto grande ou outra figura fica ao lado do host (dupla em x 320 e 770), mais longe (`prof`
maior que o dele) ou atrás (`atras: true`). Nada de régua, placa ou nota na frente do peito ou da cara dele.

## Bandeira de país

Bandeira que importa para o fato é `desenho` próprio com as faixas certas (Bélgica: 3 faixas em pé preto, amarelo e vermelho;
Holanda: 3 deitadas vermelho, branco e azul), grande e inteira na tela. A `bandeira` pronta é de uma cor só.

## Ninguém voa sem motivo

- Pé no chão é o padrão: `dy: 0`. Longe é `prof`, nunca `dy`. `salto` sobe e desce sozinho.
- Quem se desloca usa `anda_*`, `corre_*`, `entra_*`, `sai_*`, `vem` ou `vai`.

## Quadro e posição (tela 1080 x 1920)

- `x`: 540 centro; dupla em 320 e 770. Objeto em destaque sozinho: `tam` 2 a 3, em y 650 a 750, ou no chão com `prof`.
- **A legenda ocupa a faixa y 970 a 1090, no centro**, e o título do gancho fica no topo (y 200 a 420) no 1º plano:
  não ponha ali o objeto que importa.
- `coisas` com `mov: "voa_camera"` cresce até tomar a tela: bom para virada e para sair do plano.
- `fumaca` (cor livre) é sumiço, viagem e explosão; `cheiro` são fios de vapor (`tam` até 1).
- `efeitos`: `exclama` ou `interroga` ao lado da cabeça na ideia ou no susto (y 480); `impacto` só 1 ou 2 vezes no vídeo,
  na virada; `poeira` quando algo pesado cai (y 1660); `velocidade` em corrida.
- `quadro: medio/close` desfoca o fundo e mostra da cintura para cima: não ponha ação de pé ali.
- Objetos prontos do dia a dia: relogio, ampulheta, porta, bandeira (`cor` do país), carrinho, celular, camisa, dinheiro,
  moedas, ouro, predio, planeta, regua, lupa, globo, mapa, pino, cerebro, bolo, mamute, sofa, grafico, holofote, cartao,
  trofeu, lampada_ideia, além dos da lenda (livro, casa, arvore, barco, sol, nuvem, peixe, estrela, moeda, bau...).

## Rosto e pose

- `fala`, `fala_malandro` e `fala_bravo` mexem a boca com a voz: só no **host**, que é a voz do canal. Os outros reagem.
- `olha_x`/`olha_y` apontam para o que importa no plano. Contraste entre poses vizinhas: braços para baixo e depois para
  cima; encolhido e depois aberto. Cada pose do host em no máximo 3 planos.
- O jeito do host é fixo (vem no pedido). Os `extras` têm cor e cabeça bem diferentes do host e entre si.

## Desenho próprio (`desenhos`)

Para o objeto que só existe neste assunto e não está na lista (uma camiseta com estampa, um cofrinho, um ticket).
Caixa de −200 a 200, centro em 0,0. 1ª peça: a silhueta inteira; depois 3 a 10 peças menores. Curvas com `C`, cantos com `L`,
sempre fechando com `Z`. Silhueta que se reconhece preenchida de preto.

## Planos de exemplo (formato; não copie piadas nem cenários)

```json
[
{"cena":1,"trecho":"You will never live","piada":"o relógio gigante cai do céu ao lado do Dr. Zoom, que pula de susto","fundo":"ss_salar","luz":"por_do_sol","quadro":"corpo","camera":"aproxima","atores":[{"fig":"host","x":330,"chaves":[{"q":0,"corpo":"pensa","rosto":"desconfia","vira":0.4,"olha_x":0.8},{"q":0.4,"corpo":"assusta","rosto":"susto","vira":0.5,"olha_x":0.9,"olha_y":-0.5}]}],"coisas":[{"obj":"relogio","x":760,"y":1300,"tam":2.6,"mov":"cai","q":0.2}],"efeitos":[{"tipo":"poeira","q":0.45,"x":760}],"sons":[{"nome":"numero","q":0.4}]},
{"cena":1,"trecho":"a trillion seconds.","piada":"o número explode na tela sobre a Lua","fundo":"ss_espaco","luz":"noite","quadro":"geral","camera":"parada","coisas":[{"obj":"ampulheta","x":540,"y":1500,"tam":1.4,"prof":0.4,"mov":"gira"}],"numero":{"texto":"31,700","rotulo":"years to count it"}},
{"cena":2,"trecho":"Start three timers","piada":"ele vem do fundo do laboratório carregando três relógios","fundo":"ss_laboratorio","luz":"lampiao","quadro":"corpo","camera":"orbita","atores":[{"fig":"host","x":540,"mov":"vem","prof":0.7,"mao_dir":"relogio","chaves":[{"q":0,"corpo":"carrega","rosto":"esforco","vira":0.2},{"q":0.7,"corpo":"segura_alto","rosto":"riso","vira":-0.2}]}]}
]
```

## Antes de devolver

- Trechos de cada cena, juntos, iguais à fala? Número na tela no plano em que é dito?
- Sem som, dá para entender o fato só pelas imagens, na ordem? O objeto do assunto está no quadro 0?
- Cada objeto citado na fala aparece no plano em que é dito? Algo pequeno no ar sem apoio?
- Quais planos têm alguém longe? Algum `vem` ou `vai`? A ação usa o cenário?
- Duas poses vizinhas iguais? Dois planos seguidos com o mesmo cenário e quadro? A direção do dia foi cumprida?
- Fim emenda no começo?

## Inteiro na tela e o gancho com uma voz só

- Objeto grande inteiro no quadro: com `tam` t, o centro fica entre 100+140·t e 980−140·t em x. O validador recusa objeto cortado na borda.
- Número curto: até 8 caracteres ("31,700", "11.5 DAYS"). Placa ou número maior que o apresentador só quando é o plano do número; nos planos que dizem "minúsculo", o objeto fica pequeno.
- O objeto do plano 1 mostra o que o TÍTULO do gancho diz (o título é o texto da 1ª cena). Título, fala e objeto contam a mesma coisa; nada de um terceiro objeto que disputa atenção.
- Comparação com lugar (campo, cidade, ilha): use o cenário inteiro e deixe-o visível; não cubra o lugar com objetos.

## País e gente (27/12)

- País é sempre `pais:<nome em inglês>` (ex.: `pais:Chile`, `pais:Belgium`): o motor desenha o contorno real do mapa (Natural Earth), pintado com `cor`. Nunca desenhe país em `desenhos`: o juiz leu o Chile feito à mão como "meia".
- Para dois países lado a lado, um em x 320 e outro em 770, cada um com a cor da sua bandeira.
- Multidão é o objeto `multidao` (pessoinhas com cabeça e corpo). Não desenhe gente em fileira à mão.
- O objeto do gancho mantém a mesma `cor` no vídeo todo: é o mesmo objeto para quem vê mudo.
- O apresentador fica ao lado do objeto do assunto, nunca na frente dele.
