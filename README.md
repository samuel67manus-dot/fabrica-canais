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
duração, tela preta, silêncio, volume -14 LUFS) → nota de retenção 0-10 (abaixo de 6 reescreve uma vez).

## Travas (nada sai sem você)

0. Os horários do GitHub só rodam com a variável do repositório `FABRICA_LIGADA` = `sim`.
1. `publicar: false` em cada `canais/*.yaml`.
2. Sem `--real`, todo envio vira ensaio.
3. Variável `PUBLICAR` do repositório diferente de `sim`.
4. Antes de subir no YouTube, confere que o token é do canal certo; se não for, para.
5. Clean Gateway (casos reais) para em `aguardando_aprovacao`. Aprovar: Actions → fabrica → Run workflow
   → comando `aprovar`, canal `clean-gateway`, data do vídeo.

## Comandos

```
python -m fabrica analisar
python -m fabrica produzir --canal tiny-big-facts --data amanha [--rascunho]
python -m fabrica publicar --canal tiny-big-facts --data amanha --plataforma youtube [--real]
python -m fabrica aprovar  --canal clean-gateway --data 2026-12-20
python -m fabrica ciclo --data amanha [--real]
python -m pytest -q tests
node central/teste/teste-fabrica.mjs
```

Variáveis: `CLAUDE_CODE_OAUTH_TOKEN`, `FABRICA_SEGREDO`, `PUBLICAR`, `FABRICA_ROTEIRO` (padrão `central,claude-code`;
`api` liga a API paga, desligada), `FABRICA_MODELO_CC` (padrão `opus`),
`FABRICA_VOZ=teste` (tom no lugar da voz, para testes), `FABRICA_CHROME` (Chrome local, opcional).

## O que o modelo decide e o que é código

- Modelo (créditos do plano Claude): escolher pautas novas e escrever o roteiro (com fontes).
- Código: todo o resto (validação, voz, animação, legendas, volume, checagens, nota, agenda, envio, análise).

## Divulgação de IA

A descrição leva o `rodape` do canal ("Synthetic voice…"). No YouTube, `containsSyntheticMedia` fica
`false` porque animação 2D não é conteúdo realista; mude no yaml se um vídeo mostrar algo que pareça real.
No TikTok, posts diretos vão com `is_aigc: true`.
