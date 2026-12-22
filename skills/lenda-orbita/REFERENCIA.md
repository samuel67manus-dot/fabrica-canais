# Motor, cenários e conferência (quem edita o código)

## Arquivos

| O quê | Onde |
|---|---|
| Prancheta: esquema, validação, tempos | `fabrica/orbita.py` |
| Catálogo de cenários | `fabrica/orbita_fundos.json` + `render/public/fundos/orbita/*.jpg` (1296x2268) |
| Composição por dados | `render/src/orbita/Orbita.tsx` |
| Poses e rostos | `render/src/orbita/poses.ts` |
| Objetos prontos | `render/src/orbita/objetos.tsx` |
| Boneco (peças, sombra, roupa, cabeça) | `render/src/kit/Boneco.tsx` |
| Saci v6 feito à mão, o padrão-ouro | `render/src/LendaV6.tsx`, `render/src/saci/` |

Nome novo de pose, rosto ou objeto entra nos dois lados: no `.ts/.tsx` e na lista de `fabrica/orbita.py` (há teste para isso).

## Regras do boneco

- Sombra dura roxa cobre um terço da peça, do lado oposto à luz; fio creme do lado da luz. Vire com `v` negativo, nunca com
  `scale(-1)`, que inverte a luz.
- Curva do braço: esquerdo (1) com a mão embaixo, `b` positivo abre para fora; mão no alto, negativo. Direito (2) é o contrário.
- Troca de pose: recua 2 quadros, troca em 3, passa 9%, assenta. Fora disso a pose fica parada de propósito.
- Não desenhe mão encurtada vindo para a câmera: ficou ruim nas duas tentativas. Palma aberta erguida resolve.
- Poeira que passa de 0,3 s vira mancha.
- Câmera avança reto uns 2,6% por segundo; fundo, ator e frente em ritmos diferentes dão a profundidade.

## Cenário novo

A fábrica na nuvem não tem placa de vídeo. O cenário é pintado no PC do dono (Z-Image local, R$ 0), convertido e enviado ao repositório.

1. Prompt em inglês: lugar vazio, câmera baixa, **chão liso no terço de baixo**, detalhes só nas bordas, céu grande vazio.
   Nunca descreva rosto, corpo ou olhos: o modelo põe olho no chão. Diga o país e as plantas certas.
2. Gere, olhe um por um, descarte texto falso, gente e luz laranja na faixa da legenda.
3. JPG 1296x2268 em `render/public/fundos/orbita/` e uma linha no catálogo dizendo lugar, hora e se cabe a lua.

## Conferência

- Fatos: confirme ano e fonte antes de narrar. O v6 quase saiu com 1918 no lugar de 1917.
- Olhe a folha de quadros de todos os planos (0,1 / 0,5 / 0,95 de cada um), o quadro 0 e a emenda do fim com o começo.
- Meça: mediana do plano entre 1,1 e 1,7 s, nenhum acima de 2,8 s, volume em −14 LUFS.
- O padrão é o Saci v6 lado a lado, não "funciona".

## Fundo novo: ficha obrigatória

Todo fundo precisa de ficha em `render/src/orbita/cenarios.json` (horizonte, lado e cor da luz, recortes da frente). Acrescente o horizonte
em `render/cenarios.py`, rode `python cenarios.py` dentro de `render/` e confira. Sem ficha, o teste do vocabulário falha.
Tronco, coluna ou mesa perto da câmera pode virar recorte (`R` no mesmo arquivo): quem pisa atrás da base dele passa por trás.
