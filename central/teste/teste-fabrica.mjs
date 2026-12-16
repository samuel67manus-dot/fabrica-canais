import { DatabaseSync } from "node:sqlite";
import { copyFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
const aqui = fileURLToPath(new URL(".", import.meta.url));
copyFileSync(aqui + "../fabrica.js", aqui + "fabrica.js"); // fabrica.js importa ./config.js e ./oauth.js (aqui, simulados)
const { rotaToken, rotaRoteiro, rotaRoteiroStatus, SQL_ROTEIROS } = await import("./fabrica.js");
const db = new DatabaseSync(":memory:");
db.exec("CREATE TABLE contas (plataforma TEXT, conta_id TEXT, canal TEXT, nome TEXT, access_token TEXT, refresh_token TEXT, expira_em INTEGER, atualizado_em INTEGER)");
db.exec("INSERT INTO contas VALUES ('youtube','UC1','tiny-big-facts','Tiny','a','REFRESH-SECRETO',9999999999,1)");
const D1 = { prepare(sql) { const st = db.prepare(sql); let args = []; const o = {
  bind(...a) { args = a; return o; }, async run() { const r = st.run(...args); return { meta: { changes: r.changes } }; },
  async first() { return st.get(...args) ?? null; }, async all() { return { results: st.all(...args) }; } }; return o; } };
const SEG = "s".repeat(40);
const env = { DB: D1, FABRICA_SEGREDO: SEG };
const req = (body, auth = SEG, method = "POST") => new Request("https://c/api/token", { method, headers: { authorization: "Bearer " + auth, "content-type": "application/json" }, body: method === "POST" ? JSON.stringify(body) : undefined });
let falhas = 0; const ok = (c, m) => { if (!c) { falhas++; console.log("FALHOU:", m); } else console.log("ok:", m); };
let r = await rotaToken(req({ plataforma: "youtube", canal: "tiny-big-facts" }), env); let j = await r.json();
ok(r.status === 200 && j.access_token === "ACCESS-tiny-big-facts", "token válido devolvido");
ok(!JSON.stringify(j).includes("REFRESH"), "refresh token nunca sai");
r = await rotaToken(req({ plataforma: "youtube", canal: "tiny-big-facts" }, "errado"), env); ok(r.status === 401, "segredo errado = 401");
r = await rotaToken(req({}, SEG, "GET"), env); ok(r.status === 405, "GET = 405");
r = await rotaToken(req({ plataforma: "instagram", canal: "tiny-big-facts" }), env); ok(r.status === 400, "plataforma fora da lista = 400");
r = await rotaToken(req({ plataforma: "tiktok", canal: "tiny-big-facts" }), env); ok(r.status === 404, "conta não conectada = 404");
r = await rotaToken(req({ plataforma: "youtube", canal: "x" }), env); ok(r.status === 400, "canal desconhecido = 400");
r = await rotaToken(req({ plataforma: "youtube", canal: "tiny-big-facts" }), { DB: D1, FABRICA_SEGREDO: "curto" }); ok(r.status === 404, "sem segredo configurado a rota fica desligada");
for (let i = 0; i < 60; i++) await rotaToken(req({}, "errado"), env);
r = await rotaToken(req({ plataforma: "youtube", canal: "tiny-big-facts" }), env); ok(r.status === 200, "tentativas erradas não travam a fábrica");
for (let i = 0; i < 40; i++) await rotaToken(req({ plataforma: "youtube", canal: "tiny-big-facts" }), env);
r = await rotaToken(req({ plataforma: "youtube", canal: "tiny-big-facts" }), env); ok(r.status === 429, "limite de 40 tokens por hora");

// roteiros gravados pela rotina do Claude Duet
db.exec(SQL_ROTEIROS);
const rot = { titulo: "Teste ção ✓ \"aspas\"", cenas: [] };
db.prepare("INSERT INTO roteiros (canal, dia, pauta, roteiro) VALUES (?, ?, ?, ?)").run("tiny-big-facts", "2026-12-18", "Polvo", JSON.stringify(rot));
const get = (q, auth = SEG) => new Request("https://c/api/roteiro?" + q, { headers: { authorization: "Bearer " + auth } });
r = await rotaRoteiro(get("canal=tiny-big-facts&dia=2026-12-18"), env); j = await r.json();
ok(r.status === 200 && j.pauta === "Polvo" && j.roteiro.titulo === rot.titulo, "roteiro pendente devolvido (unicode e aspas intactos)");
r = await rotaRoteiro(get("canal=tiny-big-facts&dia=2026-12-18", "x"), env); ok(r.status === 401, "roteiro sem segredo = 401");
r = await rotaRoteiro(get("canal=tiny-big-facts&dia=2026-12-19"), env); ok(r.status === 404, "dia sem roteiro = 404");
r = await rotaRoteiro(get("canal=tiny-big-facts&dia=18/12"), env); ok(r.status === 400, "dia inválido = 400");
r = await rotaRoteiro(get("canal=../x&dia=2026-12-18"), env); ok(r.status === 400, "canal inválido = 400");
const st = (b) => rotaRoteiroStatus(new Request("https://c/api/roteiro/status", { method: "POST", headers: { authorization: "Bearer " + SEG }, body: JSON.stringify(b) }), env);
r = await st({ canal: "tiny-big-facts", dia: "2026-12-18", status: "apagar" }); ok(r.status === 400, "status fora da lista = 400");
r = await st({ canal: "tiny-big-facts", dia: "2026-12-18", status: "reprovado", motivo: "gancho longo" }); j = await r.json();
ok(r.status === 200 && j.alterados === 1, "marcar reprovado");
const linha = db.prepare("SELECT status, motivo FROM roteiros").get();
ok(linha.status === "reprovado" && linha.motivo === "gancho longo", "motivo gravado no D1");
r = await rotaRoteiro(get("canal=tiny-big-facts&dia=2026-12-18"), env); ok(r.status === 404, "roteiro reprovado não volta a ser entregue");
process.exit(falhas ? 1 : 0);
