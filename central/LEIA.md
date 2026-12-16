# Mudanças na central (central-canais) para a fábrica

Nada disto está publicado. Aplicar só depois do sim.

1. Copiar `fabrica.js` para `src/fabrica.js` da central.
2. `src/index.js`:
   - `import { rotaToken, rotaRoteiro, rotaRoteiroStatus } from "./fabrica.js";`
   - antes de `/api/resumo`:
     `if (u.pathname === "/api/token") return rotaToken(req, env);`
     `if (u.pathname === "/api/roteiro") return rotaRoteiro(req, env);`
     `if (u.pathname === "/api/roteiro/status") return rotaRoteiroStatus(req, env);`
   - pôr `"FABRICA_SEGREDO"` na lista `CHAVES` (limpa espaços ao colar).
3. `src/config.js`, em `ESCOPOS`:
   - youtube: acrescentar `"https://www.googleapis.com/auth/youtube.upload"`
   - tiktok: acrescentar `"video.upload"` (rascunho no app) e, depois da auditoria, `"video.publish"`
4. Segredo novo na Cloudflare: `FABRICA_SEGREDO` (40+ caracteres aleatórios). O mesmo valor vai nos segredos do GitHub.
5. Reconectar cada canal em `/conectar/youtube` e `/conectar/tiktok` para aceitar os escopos novos.
6. Criar a rotina do Claude Duet com o prompt de `rotina-roteiros.md` (todo dia 08:30 SP).

Teste local: `node central/teste/teste-fabrica.mjs` (19 checagens das 3 rotas).
