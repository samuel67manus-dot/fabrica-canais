# Fábrica dos canais (nuvem)

Cria, analisa e posta os Shorts dos canais sozinha, sem o PC. Roda no GitHub Actions (grátis)
e usa a central de métricas na Cloudflare para os números e para as contas.

## Fluxo diário

| Hora (SP) | O que roda | Onde |
|---|---|---|
| 08:30 | rotina do Claude Duet escreve os roteiros de amanhã e depois e grava no D1 | Claude Duet (créditos do plano) |
| 09:05 / 09:15 | central coleta YouTube e TikTok | Cloudflare (já existe) |
| 10:00 | `analisar` → `produzir` (vídeo de amanhã) → agenda no YouTube com `publishAt` | GitHub Actions |
| 18:45 | manda o vídeo de hoje ao TikTok (a API do TikTok não agenda) | GitHub Actions |

Cada vídeo: roteiro em JSON escrito pela rotina do Claude Duet (com busca na web para checar fatos) e lido da
central; se não houver, ou se for reprovado, o Claude Code reescreve dentro do GitHub com o token do plano
(`CLAUDE_CODE_OAUTH_TOKEN`, gerado com `claude setup-token`) → checagem do roteiro em código → voz Kokoro (a mesma
`af_heart` do PC) → animação 2D em Remotion (`render/src/Short.tsx`) → checagem do vídeo (1080x1920,
duração, tela preta, imagem parada, silêncio, volume -14 LUFS) → juiz.

## Ciclo de até 3 voltas (fazer, julgar, identificar, melhorar)

Cada vídeo passa por até `FABRICA_ITERACOES` voltas (padrão 3). Erro de fato apontado pelo juiz não publica (o juiz não tem busca
na web: usa o conhecimento do modelo):

0. **Analisar os dados (antes de tudo):** a fábrica lê o resumo da central (views, retenção, tempo
   assistido, engajamento por vídeo e plataforma), cruza com o que ela mesma produziu (nota do juiz, problemas
   apontados) e, 1 vez por semana, pesquisa as tendências do nicho. Isso vira um "brief de dados" curto que entra
   no pedido do roteiro e no juiz. Plataforma com todos os vídeos em 0 conta como dado real (não está entregando),
   não como falta de coleta. Análise com mais de 20 h é refeita antes de produzir. O que muda no brief fica em
   `estado/evolucao-<canal>.jsonl`, e o brief usado vai no `meta.json` de cada vídeo.
1. **Fazer:** o roteiro é escrito com as skills de roteiro do canal carregadas no prompt (`skills/`).
2. **Portões de código (barato):** regras do roteiro, duração da fala, nota de retenção calculada (mín. 6),
   render e checagem do vídeo (inclui imagem parada por mais de 2,5 s, o QA da claude-animated-shorts).
3. **Julgar e identificar:** o juiz (Claude Code, com as skills de julgamento) abre 12 quadros reais do MP4
   e devolve nota 0-10, problemas com o segundo e as correções.
4. **Melhorar:** os problemas viram o pedido da volta seguinte.

Para quando o juiz dá `FABRICA_NOTA_JUIZ` (padrão 8) ou mais. Se nenhuma volta chegar lá, fica o vídeo da
melhor volta, que segue para a agenda com a nota registrada. O `meta.json` guarda a nota de cada volta e as skills usadas.
Ver [skills/LEIA.md](skills/LEIA.md).

## O juiz aprende com os resultados (29/12/2026)

As regras do juiz têm versões em `fabrica/juiz_regras.json`. A v1 é o texto de 22/12, inteiro; cada versão nova soma poucas
regras a ela. Cada vídeo guarda a versão que o julgou (`juiz_versao`), e notas de versões diferentes não se comparam.
Tudo roda em `.github/workflows/juiz.yml`, com o código em `fabrica/juiz_aprende.py`:

- **Todo dia:** os quadros e o pedido de cada vídeo publicado vão para o ramo `juiz-referencias` (até 150 vídeos).
- **Domingo:** um leitor que não vê nota nem views preenche uma ficha por vídeo. O código compara a ficha com a retenção e
  escolhe no máximo uma mudança: aliviar regra que engana, reforçar a que ajuda ou promover uma tendência em teste.
- **Prova:** a mudança só vale depois de reler, junto com o juiz atual, vídeos publicados *depois* de ela ser escrita
  (60 pares comparáveis no mínimo, uns 10 dias de vídeos, uma decisão só). Precisa ordenar melhor a retenção e não piorar nas views.
- **Escala:** se a versão nova for mais generosa nos mesmos vídeos, a diferença vira desconto fixo. 8,5 não fica mais fácil.
- **Fora do alcance:** fatos, originalidade e, enquanto durar o teste A/B, os itens de gancho.
- **Tendências:** entram como pergunta da ficha, com fonte e 28 dias de prazo, sem mexer na nota. Promovida, é revista em 90 dias.

Voltar atrás: troque `ativa` em `juiz_regras.json`. Ver o texto de uma versão: `python -m fabrica.juiz_aprende instrucoes v1`.

## Duração por plataforma (regra de 19/12/2026)

"Os shorts podem ser curtos sempre, no tik tok, eles sao curtos ate os 10k". O YouTube recebe sempre a versão
curta (`duracao_alvo` do canal). Quando a conta do TikTok do canal passa de `limite_seguidores` (10 mil, lido da
central na análise), `produzir`/`ciclo` fazem também uma versão completa de `duracao_completa` (62-80 s, mínimo
`duracao_minima_completa`) em `saida/<canal>/<dia>/completa/`, e só o TikTok publica essa. Se a completa falhar,
o TikTok fica com a curta e o log avisa.

## Engajamento (mudança de 19/12/2026)

As views caíram nos 3 canais a partir dos Shorts de 16/12 (de 100-580 para 3-30 nas primeiras 40 h) e o TikTok
ficou todo em 0. O diagnóstico e as fontes estão em `canais-dark/engajamento/` na pasta do projeto. O que mudou aqui:

- Shorts curtos: 30-42 s (Tiny, Corte) e 42-55 s (Clean). O mínimo de 61 s (TikTok Creator Rewards) saiu: o
  programa pede 10 mil seguidores e os Shorts longos seguravam só 19-40 s.
- Gancho legível no quadro 0 (antes era um clarão branco) e a primeira palavra falada já é o fato.
- Final em loop: sem cartão de "siga"; os últimos 0,2 s (silêncio) congelam no quadro 0, então o último quadro é igual ao primeiro; o código exige uma
  palavra-chave do gancho no final.
- Estrutura de roteiro que gira por dia (`estruturas` no yaml) e visual próprio por canal (`visual`: fundo,
  caixa alta, legenda, barra de progresso).
- Título sem molde repetido (reprova se a 1ª palavra repete 2 dos últimos 5) e evita tema repetido entre canais (2 palavras em comum ou a mesma palavra longa).
- Horários separados por canal com variação de até ±15 min por dia (`jitter_min`).
- TikTok: modo direto não posta mais "só eu"; o padrão é rascunho (inbox), publicado por você no app.
- Medição: cada `analisar` guarda a foto das views (`estado/fotos-<canal>.jsonl`); `python -m fabrica medir`
  compara os Shorts novos (~40 h de vida) com a base de `estado/experimento.json` e o resultado entra no brief.

## Skills de redes sociais (19/12/2026, noite)

Plugin Social Media Skills (youtube-shorts, tiktok-script, hook-writer, short-form-video-script, hashtag-strategy,
youtube-publishing-and-metadata, viral-reverse-engineering, experimentation-and-ab-testing) aplicado em código:

- **Palavra-chave tripla:** `palavra_chave` no gancho, nos primeiros 40 caracteres do título, na 1ª linha da
  descrição e como 1ª tag (busca de Shorts e TikTok lê fala, tela e legenda).
- **5 ganchos, escolhe 1:** o roteiro traz `ganchos_alternativos` (4) e `mecanismo_gancho`; a promessa tem que ser paga.
- **Continuidade nos 6 s iniciais:** a 2ª cena mantém o objeto do gancho (89% dos explainers animados com 60M+
  views não cortam nos 6 s iniciais; estudo de 46 Shorts, cleancapture.co.uk, nov/2026).
- **Hashtags de nicho:** 2 a 4, sem #fyp/#viral/#shorts; até 3 vão na descrição do YouTube; tags sem genéricas.
- **Legenda do TikTok:** `legenda_tiktok` + hashtags + aviso de voz sintética. No modo inbox a API não leva legenda:
  ela sai no log (`[tiktok] ... cole esta legenda`) e no estado (`tiktok.legenda`) para colar ao publicar.
- **Juiz com a escada de retenção:** notas `parar`, `segurar`, `angulo`, `loop`; geral no máximo 7 se `parar` < 7;
  regras tiradas dos virais (objeto no quadro 0, "você" no gancho, sem isca, ângulo novo, contraste plano x causa
  banal nos casos reais).
- **Teste A/B do gancho** (`ab` em `estado/experimento.json`, 21/12/2026 a 10/01/2027): braço A contradição/número x
  braço B cenário com "você". Sorteio por dia e canal antes do roteiro; `medir` compara views em ~40 h relativas à
  mediana do canal, com guarda de % assistido; decide com 6 em cada braço e efeito de 1,2x.

## Travas (nada sai sem você)

0. Os horários do GitHub só rodam com a variável do repositório `FABRICA_LIGADA` = `sim`.
1. `publicar: false` em cada `canais/*.yaml`.
2. Sem `--real`, todo envio vira ensaio.
3. Variável `PUBLICAR` do repositório diferente de `sim`.
4. Antes de subir no YouTube, confere que o token é do canal certo; se não for, para.
5. Canal com `aprovacao_humana: true` para em `aguardando_aprovacao` (hoje nenhum). Aprovar: Actions → fabrica
   → Run workflow → comando `aprovar`, canal, data do vídeo. O Clean Gateway (casos reais) não espera mais:
   exige 2 fontes diferentes por roteiro (`fontes_minimas`) e segue as regras do estilo (não nomear quem não foi condenado).

## Minissérie em ordem (Os Sem-Manual, 22/12)

Canal com `metodo: serie` não escreve roteiro: cada episódio é um arquivo `series/<canal>/epNN.json` já dirigido (falas,
planos, título, descrição) e o elenco é fixo (`elenco.json`). A rodada diária pega o menor número ainda não enviado, narra,
renderiza, checa e agenda (`fabrica/serie.py`). Fila vazia vira aviso no log, não falha. Não há juiz: o episódio é julgado
antes de entrar na fila. Para pôr mais um, grave o `epNN.json` e rode os testes. Desde 23/12 (`escrever_episodios: true` no yaml, sim do dono) a fábrica
escreve sozinha o próximo episódio quando a fila acaba: o Claude Code recebe os episódios anteriores, o elenco e o
vocabulário do render; o código confere estrutura, falas, trechos e cada valor (`serie.validar_episodio`) em até 3 voltas
antes de gravar o arquivo na fila (`series/` entra no commit do estado).

## Regra de corte e relatório semanal (24/12)

- **Regra de corte** (`fabrica/corte.py`, roda em todo `analisar`): canal com 30 Shorts de 40 h ou mais, 30 dias no ar
  e mediana dos 30 mais novos abaixo de 500 views gera alerta que propõe a pausa. Não pausa sozinha: quem pausa põe
  `ativo: false` no yaml. O alerta se repete a cada 7 dias enquanto durar. As views vêm de `estado/fotos-<canal>.jsonl`.
- **Canal sem medição**: canal que publica há mais de 3 dias e está sem foto nova há mais de 3 dias também gera alerta
  (a central parou de entregar os números; a regra de corte fica cega para ele).
- **Relatório semanal** (`fabrica/relatorio.py`, workflow `relatorio.yml`, segunda 08:17 SP): issue "Fábrica: semana até
  DD/MM/AAAA" com vídeos publicados, dias pulados, rodadas com falha, canais em alerta e filas que secam em 7 dias. A
  issue anterior é fechada. Não usa segredo nem o Claude.
- O repositório é público: alerta, log da regra, `estado/corte.json` e relatório não levam views, retenção nem inscritos.

## Comandos

```
python -m fabrica analisar
python -m fabrica.relatorio [--execucoes execucoes.json] [--hoje AAAA-MM-DD]
python -m fabrica produzir --canal tiny-big-facts --data amanha [--rascunho]
python -m fabrica publicar --canal tiny-big-facts --data amanha --plataforma youtube [--real]
python -m fabrica aprovar  --canal clean-gateway --data 2026-12-20
python -m fabrica ciclo --data amanha [--real]
python -m pytest -q tests
node central/teste/teste-fabrica.mjs
```

**Voz H (Corte das Coisas, 01/01/2027):** `voz_nova: {motor: voxcpm, voz: H}` no yaml do canal (`fabrica/voz_voxcpm.py`). Preparo de ~75 s e
9 a 13 min para narrar 35 s; as voltas seguintes só narram a fala que mudou. Falhou ou passou de 25 min: o vídeo sai na voz antiga e o log
diz `[voz] VoxCPM2 indisponível`. Desligar: `#` na frente da linha. Prova sem publicar nada: workflow `voz`.

Variáveis: `CLAUDE_CODE_OAUTH_TOKEN`, `FABRICA_SEGREDO`, `PUBLICAR`, `FABRICA_ROTEIRO` (padrão `central,claude-code`;
`api` liga a API paga, desligada), `FABRICA_MODELO_CC` (padrão `opus`),
`FABRICA_ITERACOES` (1 a 7, padrão 3), `FABRICA_NOTA_JUIZ` (padrão 8), `FABRICA_MODELO_JUIZ` (padrão o do Claude Code),
`FABRICA_VOZ=teste` (tom no lugar da voz, para testes), `FABRICA_CHROME` (Chrome local, opcional).

## O que o modelo decide e o que é código

- Modelo (créditos do plano Claude): escolher pautas novas, escrever o roteiro (com fontes) e julgar os quadros do vídeo.
- Código: todo o resto (validação, voz, animação, legendas, volume, checagens, nota, agenda, envio, análise).

## Divulgação de IA

A descrição leva o `rodape` do canal ("Synthetic voice…"). No YouTube, `containsSyntheticMedia` fica
`false` porque animação 2D não é conteúdo realista; mude no yaml se um vídeo mostrar algo que pareça real.
No TikTok, posts diretos vão com `is_aigc: true`.

## Disparo de reserva (22/12)

27/12: o ciclo também é marcado às 03:41 UTC (00:41 SP). De 23 a 27/12 o das 12:23 UTC começou só entre 17:46 e 18:53 UTC; de madrugada, mesmo atrasado, sai antes das 07:00 SP. O das 12:23 fica de reserva e não duplica nada.
O agendador do GitHub (schedule) atrasou 4 a 8 h e pulou rodadas marcadas na hora cheia. Os crons agora usam minutos
quebrados (12:23, 15:13, 18:07, 21:41, 22:37 UTC) e há uma reserva fora do GitHub: uma rotina agendada do Claude Duet
dispara `workflow_dispatch` (comando `ciclo` às 10:40 SP e `conferir` às 16:40 SP) só se a rodada do dia ainda não
começou. As duas são idempotentes: canal que já tem vídeo pronto ou enviado é pulado, então disparo em dobro não duplica post.

### 29/12/2026: a fábrica se recupera sozinha
- Mais horários de `ciclo` (03:41, 06:51, 09:17, 12:23 UTC) e de `conferir` (18:07, 22:37, 01:19 UTC). O job leve
  `plano` (`fabrica/plano.py`) olha o estado antes: se todos os canais no ar já têm o vídeo enviado, a rodada termina em
  ~1 min, sem gastar uso do Claude. Cada canal tenta no máximo 3 vezes por dia (`ciclo_tentativas`).
- Tempo da rodada dividido entre os canais (`fabrica/prazo.py`): cada canal guarda tempo para os seguintes, e o
  `ciclo` não refaz o vídeo de um canal já enviado. A nota mínima continua 8,5.
- Rodada dos 4 canais novos pausada até o motor novo entrar: para religar, devolva o cron `13 15 * * *`.

## Visual por canal (30/12/2026)

| Canal | Visual | Chave no yaml (`motor_25d`) |
|---|---|---|
| Lenda Viva, Living Legend Tales, Os Sem-Manual, Corte das Coisas | o de sempre (2.5D) | nenhuma |
| Tiny Big Facts | 2.5D; massinha escolhida, espera o teste | `motor: massinha` + `encomendas: true` liga |
| Map Twist, Scale Shock, Price Time Machine, Mind Bugs | maquete 3D, cada um com sua `cara` | `motor: maquete` (publicar segue false) |

- **Voltar ao visual antigo:** apague a linha `motor:` do yaml. Se o motor 3D falhar numa rodada, o vídeo sai no visual antigo sozinho, como já acontece hoje com o 2.5D.
- **Máquina:** `python -m fabrica.motores` diz o que a rodada usa; a rodada dos canais no 2.5D não baixa nem compila motor 3D.
- **Regras do dono:** os textos de `config.regra()` ficam em `regras_privadas/`, fora deste repositório. Sem eles, valem as regras de sempre.

## Canais de colagem (01/01/2027)

Quem Mandou Proibir (Brasil) e Uncle Sam Said No (EUA): por semana, 1 vídeo longo de 6,5 a 9 min e 3 Shorts do mesmo tema. Workflow
`colagem.yml`, código em `fabrica/colagem.py`, motor Remotion em `colagem/`. Ficam fora da rodada diária (`grupo: semanal`).

- Brasil é produzido na segunda (repete na quarta se faltou algo) e o longo sai no domingo; EUA na sexta (repete no domingo), longo na quarta.
- Ordem: roteiro com fontes, revisão de fatos, fotos livres do Commons, prancheta em JSON conferida em código, narração, um quadro por cena,
  revisor de imagem, juiz e só então o render. Abaixo de 8,5 não vai ao ar. A nota sai antes do render, que é a parte cara.
- Cada etapa fica no artefato da semana (14 dias); a rodada seguinte continua dali. Parou no limite do Claude: a próxima continua.
- Aprende sozinho: os defeitos que o juiz apontou ficam em `estado/colagem_licoes.json` e entram no pedido seguinte, junto com os dados do canal.
- `colagem/exemplos.bin`: pranchetas aprovadas, cifradas porque os pilotos ainda não estrearam. Trocar: rodar o workflow com `exemplos: sim`.
- Temas: `pautas/colagem-<canal>.txt`, um por linha, na ordem. Com 3 ou menos sobrando a fábrica avisa por issue.
- Testar sem publicar: workflow `colagem`, `publicar: nao`; `ate: roteiro` para só ver o texto.

## Encomenda de objetos (motor maquete, 30/12/2026)

Objeto do assunto que não está no catálogo 3D: a prancheta declara em `encomendas` (nome, descrição, tamanho em cm, o que mexe) e
`fabrica/oficina.py` pede a peça à IA (Claude Code do plano, a mesma porta do juiz), confere, mede e guarda.
- **Ligar:** `encomendas: true` dentro de `motor_25d` no yaml do canal (`motor: maquete` ou `massinha`). Sem a chave, nada muda.
- **Segurança:** o código da IA passa por uma lista do que pode, roda uma vez num processo sem segredo, sem arquivo, sem rede e com teto
  de tempo e memória (`maquete/encomenda.py --caixa`), e só devolve passos em JSON. O `cena.py` monta os passos; nunca roda o código.
- **Onde fica:** `estado/objetos/<nome>.json`, porque a rodada já grava `estado/` de volta. Para tirar uma peça feia, apague o arquivo.
- **Se não sair em 3 tentativas:** a prancheta é refeita sem ela; se era o objeto do quadro 0, a volta é reprovada com o motivo.
- **Ver as peças:** `python -m fabrica.oficina folha.png [nome ...]`.

## Abertura, variedade e curva de retenção (01/01/2027)

- **Quadro 0 cheio.** Nas lendas, 3 das 7 aberturas pediam tela vazia ou herói entrando depois. Agora o herói já está inteiro no quadro 0 e `orbita.validar` recusa entrada tardia dele no plano 1. Duas leituras às cegas do mesmo quadro: Arthur 1 → 6,5; Matinta 3 → 6,8.
- **Cenário e lado não se repetem.** O estado guarda `abre_em`; o motor 2.5D não abre nos 2 últimos cenários do canal e alterna o lado do apresentador por dia. Nota igual (7,5 → 7,8).
- **Repetições no relatório** (`fabrica/molde.py`): música igual entre canais, títulos que começam igual e cenário repetido.
- **Quem fica e onde sai** (`medir.passou`, `medir.onde_perde`): usa `views_engajadas`, `views_medidas` e a curva quando a central mandar; sem os campos, nada muda.
- **Fontes:** nos canais em português, "Sources:" nos outros.
