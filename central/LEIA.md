# Mudanças na central (central-canais) para a fábrica

Publicado em 16/12/2026 (versão 982026e8 do Worker; a anterior, 999832b9, serve para voltar atrás). Os passos 1 a 3 já estão no ar; faltam os passos 4 a 6.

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
   - tiktok: `"video.upload"` só entra quando o link é `/conectar/tiktok?postar=1`, para não quebrar a conexão das métricas antes de o app ter o produto Content Posting. `"video.publish"` fica para depois da auditoria do TikTok.
4. Segredo novo na Cloudflare: `FABRICA_SEGREDO` (40+ caracteres aleatórios). O mesmo valor vai nos segredos do GitHub.
5. Reconectar cada canal em `/conectar/youtube` e, depois de ativar o Content Posting no app do TikTok, em `/conectar/tiktok?postar=1`.
6. Criar a rotina do Claude Duet com o prompt de `rotina-roteiros.md` (todo dia 08:30 SP).

Teste local: `node central/teste/teste-fabrica.mjs` (19 checagens das 3 rotas).
