// Rotas da fábrica na central (todas exigem o segredo FABRICA_SEGREDO, >= 32 caracteres,
// comparado em tempo constante; sem o segredo configurado elas ficam desligadas):
//  POST /api/token           -> access token curto de um canal (nunca o refresh token); 40 por hora
//  GET  /api/roteiro         -> roteiro que a rotina do Claude Duet gravou para canal+dia
//  POST /api/roteiro/status  -> a fábrica marca o roteiro como usado ou reprovado (com o motivo)
// A rotina do Claude Duet grava na tabela `roteiros` direto no D1 (ver rotina-roteiros.md).
import { CANAIS } from "./config.js";
import { tokenValido } from "./oauth.js";

const PLATAFORMAS_TOKEN = ["youtube", "tiktok"];
const LIMITE_HORA = 40;

const resposta = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });

async function iguais(a, b) {
  const enc = new TextEncoder();
  const [ha, hb] = await Promise.all([
    crypto.subtle.digest("SHA-256", enc.encode(a)),
    crypto.subtle.digest("SHA-256", enc.encode(b)),
  ]);
  const x = new Uint8Array(ha), y = new Uint8Array(hb);
  let dif = a.length === b.length ? 0 : 1;
  for (let i = 0; i < x.length; i++) dif |= x[i] ^ y[i];
  return dif === 0;
}

const agora = () => Math.floor(Date.now() / 1000);

// Devolve uma Response de erro, ou null quando o pedido está autorizado.
async function autorizar(req, env, metodo) {
  if (req.method !== metodo) return resposta({ erro: `use ${metodo}` }, 405);
  const segredo = (env.FABRICA_SEGREDO || "").trim();
  if (segredo.length < 32) return resposta({ erro: "rota desligada" }, 404);
  const auth = req.headers.get("authorization") || "";
  const enviado = auth.startsWith("Bearer ") ? auth.slice(7).trim() : "";
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS log_token (quando INTEGER NOT NULL, ok INTEGER NOT NULL, detalhe TEXT)").run();
  if (!enviado || !(await iguais(enviado, segredo))) {
    // tentativas erradas só ficam no log: o segredo tem 40+ caracteres aleatórios, e contar
    // erradas no limite deixaria um estranho travar a fábrica
    await env.DB.prepare("INSERT INTO log_token VALUES (?, 0, 'segredo errado')").bind(agora()).run();
    return resposta({ erro: "não autorizado" }, 401);
  }
  return null;
}

export const SQL_ROTEIROS = `CREATE TABLE IF NOT EXISTS roteiros (
  canal TEXT NOT NULL, dia TEXT NOT NULL, pauta TEXT NOT NULL, roteiro TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pendente', motivo TEXT, criado_em INTEGER, atualizado_em INTEGER,
  PRIMARY KEY (canal, dia))`;
const DIA = /^\d{4}-\d{2}-\d{2}$/;

export async function rotaRoteiro(req, env) {
  const negado = await autorizar(req, env, "GET");
  if (negado) return negado;
  const u = new URL(req.url);
  const canal = u.searchParams.get("canal"), dia = u.searchParams.get("dia") || "";
  if (!CANAIS[canal] || !DIA.test(dia)) return resposta({ erro: "canal ou dia inválidos" }, 400);
  await env.DB.prepare(SQL_ROTEIROS).run();
  const r = await env.DB.prepare("SELECT pauta, roteiro, status FROM roteiros WHERE canal = ? AND dia = ?").bind(canal, dia).first();
  if (!r || r.status !== "pendente") return resposta({ erro: "sem roteiro pendente" }, 404);
  let roteiro;
  try { roteiro = JSON.parse(r.roteiro); } catch { return resposta({ erro: "roteiro gravado não é JSON" }, 422); }
  return resposta({ canal, dia, pauta: r.pauta, roteiro });
}

export async function rotaRoteiroStatus(req, env) {
  const negado = await autorizar(req, env, "POST");
  if (negado) return negado;
  let c;
  try { c = await req.json(); } catch { return resposta({ erro: "json inválido" }, 400); }
  if (!CANAIS[c?.canal] || !DIA.test(c?.dia || "") || !["usado", "reprovado"].includes(c?.status)) {
    return resposta({ erro: "canal, dia ou status inválidos" }, 400);
  }
  await env.DB.prepare(SQL_ROTEIROS).run();
  const r = await env.DB.prepare("UPDATE roteiros SET status = ?, motivo = ?, atualizado_em = ? WHERE canal = ? AND dia = ?")
    .bind(c.status, String(c.motivo || "").slice(0, 500), agora(), c.canal, c.dia).run();
  return resposta({ ok: true, alterados: r?.meta?.changes ?? null });
}

export async function rotaToken(req, env) {
  const negado = await autorizar(req, env, "POST");
  if (negado) return negado;
  const agora_ = agora();
  const { n } = await env.DB.prepare("SELECT COUNT(*) n FROM log_token WHERE ok = 1 AND quando > ?").bind(agora_ - 3600).first();
  if (n >= LIMITE_HORA) return resposta({ erro: "limite por hora" }, 429);
  let corpo;
  try { corpo = await req.json(); } catch { return resposta({ erro: "json inválido" }, 400); }
  const { plataforma, canal } = corpo || {};
  if (!PLATAFORMAS_TOKEN.includes(plataforma) || !CANAIS[canal]) return resposta({ erro: "canal ou plataforma inválidos" }, 400);
  const conta = await env.DB.prepare("SELECT * FROM contas WHERE plataforma = ? AND canal = ? ORDER BY atualizado_em DESC LIMIT 1")
    .bind(plataforma, canal).first();
  if (!conta) return resposta({ erro: "conta não conectada na central" }, 404);
  const access_token = await tokenValido(env, conta);
  await env.DB.prepare("INSERT INTO log_token VALUES (?, 1, ?)").bind(agora_, `${plataforma}/${canal}`).run();
  return resposta({ access_token, expira_em: conta.expira_em, conta_id: conta.conta_id });
}
