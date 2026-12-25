# Skills da fábrica

O GitHub Actions não enxerga as skills instaladas no PC. Por isso cada skill que a fábrica usa
mora aqui, em `skills/<nome>/SKILL.md`, e o texto dela entra inteiro no prompt da etapa
(`fabrica/skills.py`). Cada vídeo grava no `meta.json` quais skills foram carregadas
(`skills_roteiro`, `skills_julgamento`) e quais faltaram (`skills_faltando`).

Se uma skill listada no `canais/*.yaml` não estiver aqui, o vídeo sai sem ela e o log mostra
`FALTANDO` com o nome; o `meta.json` também grava a falta.

| Skill | Etapa | Está aqui? | Para quê |
|---|---|---|---|
| humanizer | roteiro | sim (MIT) | fala e descrição sem cara de texto de IA |
| cartoon-3d-short (repositório claude-animated-shorts) | roteiro e julgamento | sim (MIT, sem os quadros .jpg) | fórmula de roteiro viral, regras de câmera viva e o QA |
| animation-principles | julgamento | sim (MIT) | princípios de animação para o juiz cobrar |
| metodo-viral-animado | roteiro e julgamento | sim (nossa, 24/12) | seis regras medidas em 7 Shorts animados de 0,5 a 36 mi de views: regra e risco na primeira frase, escada com contador, virada, planta e colhe, lugar novo por frase, fala de reação |
| lenda-orbita | prancheta da lenda (`fabrica/orbita.py`) | sim (nossa) | estilo do Saci v6 aprovado pelo dono: um plano por pedaço de fala, direção que muda todo dia e cenário com profundidade; não vai no yaml, entra sempre que o canal tem `visual: orbita-v6` |
| explainer-video | — | fora, de propósito | combinado: só para cenas de mapa, e a fábrica ainda não tem cena de mapa |
| remotion-best-practices | — | não usada em produção | serve para quem edita `render/src/Short.tsx`, não para cada vídeo |
| checagem-total | antes de ligar | não roda no Actions | rodar no PC sobre a fábrica antes de `FABRICA_LIGADA=sim` |

Para copiar do PC (pasta das skills do Claude Code, normalmente `%USERPROFILE%\.claude\skills`):
cada pasta inteira vai para `skills/<nome>/`. Só o `SKILL.md` é lido; scripts e modelos 3D da
cartoon-3d-short não rodam aqui, porque a fábrica é 2D em Remotion.
