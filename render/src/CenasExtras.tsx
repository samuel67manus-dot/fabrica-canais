// Cenas próprias dos canais novos (22/12/2026). O juiz dos pilotos cobrou: emoji pequeno no topo, todas as cenas
// com o mesmo layout (anel com número) e o Map Twist sem nenhum mapa. Cada canal liga as suas em `cenas_extras`.
//  - mapa: mapa real (Natural Earth 1:50m, domínio público, via world-atlas) com zoom do mundo até os países e pino
//  - corrida: barras que crescem enquanto a escala "dá zoom out" (o menor vira um risco quando o maior entra)
//  - grafico: linha que se desenha ponto a ponto (preço no tempo)
//  - personagem: boneco com expressão, holofote e balão de pensamento
import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { geoMercator, geoPath, geoInterpolate } from "d3-geo";
import { feature } from "topojson-client";
import type { Topology, GeometryCollection } from "topojson-specification";
import mundoTopo from "world-atlas/countries-50m.json";
import { Canal, Cena } from "./tipos";

const FONTE = "Poppins, 'Arial Black', Arial, sans-serif";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Pais = GeoJSON.Feature<GeoJSON.Geometry, { name: string }>;
const topo = mundoTopo as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
const PAISES: Pais[] = (feature(topo, topo.objects.countries) as unknown as GeoJSON.FeatureCollection<GeoJSON.Geometry, { name: string }>).features;
const norm = (s: string) => s.toLowerCase().replace(/[^a-z]/g, "");
const ALIAS: Record<string, string> = { usa: "unitedstatesofamerica", unitedstates: "unitedstatesofamerica", us: "unitedstatesofamerica", uk: "unitedkingdom", holland: "netherlands" };
export const achaPais = (nome: string): Pais | undefined => {
  const n = ALIAS[norm(nome)] ?? norm(nome);
  return PAISES.find((p) => norm(p.properties.name) === n);
};

const Titulo: React.FC<{ texto: string; destaque?: string; canal: Canal; tamanho?: number }> = ({ texto, destaque, canal, tamanho = 92 }) => {
  const alvo = (destaque || "").toLowerCase();
  const palavras = texto.split(/\s+/).filter(Boolean);
  const maior = Math.max(1, ...palavras.map((w) => w.length));
  const t = Math.min(tamanho, Math.floor(780 / (maior * 0.72)));
  return (
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 22px", padding: "0 60px", textAlign: "center" }}>
      {palavras.map((w, i) => {
        const eh = alvo && alvo.split(/\s+/).some((a) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "") === a.replace(/[^\p{L}\p{N}]/gu, ""));
        return (
          <span key={i} style={{ fontFamily: FONTE, fontWeight: 900, fontSize: t, lineHeight: 1.1, color: eh ? canal.paleta.acento : canal.paleta.texto,
            WebkitTextStroke: "6px #111", paintOrder: "stroke fill", textTransform: canal.visual?.caixa_alta === false ? "none" : "uppercase" }}>{w}</span>
        );
      })}
    </div>
  );
};

// ---------- mapa ----------
export const CenaMapa: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const W = 1000, H = 900;
  const alvos = (c.paises || []).map(achaPais).filter(Boolean) as Pais[];
  const colecao: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: alvos.length ? alvos : PAISES };
  // projeção final: enquadra os países pedidos; a inicial: o mundo. O zoom anda de uma para a outra.
  const fim = geoMercator().fitExtent([[60, 60], [W - 60, H - 60]], colecao);
  const ini = geoMercator().fitExtent([[20, 120], [W - 20, H - 120]], { type: "Sphere" } as unknown as GeoJSON.FeatureCollection);
  const k = interpolate(frame, [0, Math.min(durationInFrames * 0.55, 45)], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const escala = Math.exp(Math.log(ini.scale()) + (Math.log(fim.scale()) - Math.log(ini.scale())) * k);
  const centroIni = ini.invert!([W / 2, H / 2])!;
  const centroFim = fim.invert!([W / 2, H / 2])!;
  const centro = geoInterpolate(centroIni as [number, number], centroFim as [number, number])(k);
  const proj = geoMercator().scale(escala).center(centro as [number, number]).translate([W / 2, H / 2]);
  const path = geoPath(proj);
  const nomes = new Set(alvos.map((a) => a.properties.name));
  const cores = [canal.paleta.acento, canal.paleta.acento2, "#ffffff", "#9aa7b8"];
  const pino = c.pino;
  const pp = pino ? proj([pino.lon, pino.lat]) : null;
  const sp = spring({ frame: frame - 40, fps, config: { damping: 9, stiffness: 140 } });
  const pulsoR = 30 + ((frame * 2) % 60);
  return (
    <AbsoluteFill style={{ alignItems: "center", gap: 20 }}>
      <Titulo texto={c.texto} destaque={c.destaque} canal={canal} />
      <div style={{ width: W, height: H, borderRadius: 40, overflow: "hidden", border: "8px solid #111", boxShadow: "0 16px 0 rgba(0,0,0,0.35)",
        background: "rgba(10,40,70,0.85)" }}>
        <svg width={W} height={H}>
          {PAISES.map((p, i) => {
            const idx = alvos.findIndex((a) => a.properties.name === p.properties.name);
            const eh = nomes.has(p.properties.name);
            return (
              <path key={i} d={path(p) || ""} fill={eh ? cores[idx % cores.length] : "#e9e2cf"} stroke="#111" strokeWidth={eh ? 5 : 1.5}
                opacity={eh ? 1 : 0.55} />
            );
          })}
          {pp ? (
            <g transform={`translate(${pp[0]}, ${pp[1]})`} opacity={sp}>
              <circle r={pulsoR} fill="none" stroke="#ff2d55" strokeWidth={6} opacity={1 - pulsoR / 90} />
              <path d="M0 0 C -26 -40 -40 -60 -40 -84 A 40 40 0 1 1 40 -84 C 40 -60 26 -40 0 0 Z" fill="#ff2d55" stroke="#111" strokeWidth={6}
                transform={`scale(${0.6 + 0.4 * sp})`} />
              <circle cy={-84 * (0.6 + 0.4 * sp)} r={14} fill="#fff" />
            </g>
          ) : null}
        </svg>
      </div>
      {pino?.rotulo ? (
        <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 60, color: "#111", background: canal.paleta.texto, border: "6px solid #111",
          borderRadius: 24, padding: "8px 26px", transform: `scale(${sp})`, marginTop: -60 }}>{pino.rotulo}</div>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------- corrida (zoom out de escala) ----------
const curto = (v: number) => {
  const a = Math.abs(v);
  if (a >= 1e12) return (v / 1e12).toLocaleString("en-US", { maximumFractionDigits: 1 }) + "T";
  if (a >= 1e9) return (v / 1e9).toLocaleString("en-US", { maximumFractionDigits: 1 }) + "B";
  if (a >= 1e6) return (v / 1e6).toLocaleString("en-US", { maximumFractionDigits: 1 }) + "M";
  return v.toLocaleString("en-US", { maximumFractionDigits: a < 10 ? 1 : 0 });
};

export const CenaCorrida: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const barras = (c.barras || []).slice(0, 4);
  const vals = barras.map((b) => Math.max(Math.abs(b.valor), 1e-9));
  const menor = Math.min(...vals), maior = Math.max(...vals);
  // a régua começa do tamanho do menor e "afasta a câmera" até caber o maior (em escala log, para o salto aparecer)
  const k = interpolate(frame, [8, Math.max(20, durationInFrames * 0.75)], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const teto = Math.exp(Math.log(menor * 1.15) + (Math.log(maior * 1.05) - Math.log(menor * 1.15)) * k);
  const L = 700; // 22/12: com 820 o rótulo da barra saía cortado na borda esquerda quando a câmera reenquadrava
  const cores = [canal.paleta.acento2, canal.paleta.acento, "#ff6b6b", "#ffffff"];
  return (
    <AbsoluteFill style={{ alignItems: "center", gap: 46 }}>
      <Titulo texto={c.texto} destaque={c.destaque} canal={canal} />
      <div style={{ display: "flex", flexDirection: "column", gap: 44, width: 840 }}>
        {barras.map((b, i) => {
          const s = spring({ frame: frame - i * 6, fps, config: { damping: 14, stiffness: 120 } });
          const larg = Math.min(L, (Math.abs(b.valor) / teto) * L) * s;
          const estoura = Math.abs(b.valor) > teto;
          return (
            <div key={i} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontFamily: FONTE, fontWeight: 900, fontSize: 52, color: canal.paleta.texto,
                WebkitTextStroke: "4px #111", paintOrder: "stroke fill", textTransform: "uppercase" }}>
                <span>{b.rotulo}</span>
                <span style={{ color: cores[i % cores.length] }}>{curto(b.valor)}{b.unidade ? " " + b.unidade : ""}</span>
              </div>
              <div style={{ position: "relative", height: 86, width: L + 60 }}>
                <div style={{ position: "absolute", left: 0, top: 0, height: 86, width: Math.max(10, larg), background: cores[i % cores.length],
                  border: "7px solid #111", borderRadius: 22, boxShadow: "0 10px 0 rgba(0,0,0,0.3)" }} />
                {estoura ? (
                  <div style={{ position: "absolute", left: L + 6, top: 4, fontFamily: FONTE, fontWeight: 900, fontSize: 70, color: cores[i % cores.length],
                    WebkitTextStroke: "5px #111", paintOrder: "stroke fill", transform: `translateX(${Math.sin(frame / 3) * 8}px)` }}>»</div>
                ) : null}
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ fontFamily: FONTE, fontWeight: 700, fontSize: 34, color: canal.paleta.texto, opacity: 0.75 }}>
        zooming out: 1 bar = {curto(teto)}{barras[0]?.unidade ? " " + barras[0].unidade : ""}
      </div>
    </AbsoluteFill>
  );
};

// ---------- gráfico de linha ----------
export const CenaGrafico: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const s = c.serie || { pontos: [] };
  const pts = s.pontos.slice(0, 8);
  const W = 940, H = 760, M = { l: 40, r: 40, t: 110, b: 120 };
  const max = Math.max(...pts.map((p) => p.valor), 1e-9);
  const x = (i: number) => M.l + (i * (W - M.l - M.r)) / Math.max(pts.length - 1, 1);
  const y = (v: number) => H - M.b - (v / max) * (H - M.t - M.b);
  const prog = interpolate(frame, [6, Math.max(20, durationInFrames * 0.7)], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const ate = prog * (pts.length - 1);
  const ultimo = Math.floor(ate);
  const frac = ate - ultimo;
  const visiveis = pts.slice(0, ultimo + 1).map((p, i) => [x(i), y(p.valor)] as [number, number]);
  if (ultimo < pts.length - 1) {
    const a = pts[ultimo], b = pts[ultimo + 1];
    visiveis.push([x(ultimo) + (x(ultimo + 1) - x(ultimo)) * frac, y(a.valor + (b.valor - a.valor) * frac)]);
  }
  const d = visiveis.map((p, i) => `${i ? "L" : "M"}${p[0]},${p[1]}`).join(" ");
  const area = visiveis.length > 1 ? `${d} L${visiveis[visiveis.length - 1][0]},${H - M.b} L${visiveis[0][0]},${H - M.b} Z` : "";
  const fmt = (v: number) => (s.prefixo || "") + v.toLocaleString("en-US", { maximumFractionDigits: v < 10 ? 2 : 0 }) + (s.unidade ? " " + s.unidade : "");
  return (
    <AbsoluteFill style={{ alignItems: "center", gap: 20 }}>
      <Titulo texto={c.texto} destaque={c.destaque} canal={canal} />
      <div style={{ width: W, height: H, background: "rgba(0,0,0,0.35)", border: "8px solid #111", borderRadius: 36, boxShadow: "0 16px 0 rgba(0,0,0,0.3)" }}>
        <svg width={W} height={H}>
          <line x1={M.l} y1={H - M.b} x2={W - M.r} y2={H - M.b} stroke={canal.paleta.texto} strokeWidth={4} opacity={0.5} />
          {area ? <path d={area} fill={canal.paleta.acento} opacity={0.18} /> : null}
          <path d={d} fill="none" stroke={canal.paleta.acento} strokeWidth={14} strokeLinejoin="round" strokeLinecap="round" />
          {pts.map((p, i) => i <= ate + 0.001 ? (
            <g key={i}>
              <circle cx={x(i)} cy={y(p.valor)} r={18} fill={canal.paleta.texto} stroke="#111" strokeWidth={6} />
              <text x={x(i)} y={y(p.valor) - 34} textAnchor={i === 0 ? "start" : i === pts.length - 1 ? "end" : "middle"} fontFamily={FONTE} fontWeight={900}
                fontSize={46} fill={canal.paleta.texto} stroke="#111" strokeWidth={8} paintOrder="stroke">{fmt(p.valor)}</text>
              <text x={x(i)} y={H - M.b + 64} textAnchor={i === 0 ? "start" : i === pts.length - 1 ? "end" : "middle"} fontFamily={FONTE} fontWeight={800}
                fontSize={42} fill={canal.paleta.texto} opacity={0.9}>{p.rotulo}</text>
            </g>
          ) : null)}
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// ---------- personagem ----------
const Boneco: React.FC<{ cor: string; humor: string; tamanho: number; virado?: boolean; frame: number }> = ({ cor, humor, tamanho, virado = false, frame }) => {
  const piscar = frame % 90 > 85 ? 0.1 : 1;
  const resp = Math.sin(frame / 9) * 4;
  const boca: Record<string, string> = {
    feliz: "M78 128 Q100 150 122 128",
    vergonha: "M82 136 Q100 128 118 136",
    pensando: "M86 134 L114 130",
    surpreso: "M100 132 m-10 0 a10 12 0 1 0 20 0 a10 12 0 1 0 -20 0",
  };
  return (
    <svg width={tamanho} height={tamanho * 1.5} viewBox="0 0 200 300" style={{ transform: `translateY(${resp}px) scaleX(${virado ? -1 : 1})` }}>
      <path d="M40 300 C40 200 60 175 100 175 C140 175 160 200 160 300 Z" fill={cor} stroke="#111" strokeWidth={7} />
      <circle cx={100} cy={100} r={72} fill="#ffd9b3" stroke="#111" strokeWidth={7} />
      {virado ? null : (
        <>
          <ellipse cx={75} cy={95} rx={9} ry={12 * piscar} fill="#111" />
          <ellipse cx={125} cy={95} rx={9} ry={12 * piscar} fill="#111" />
          <path d={boca[humor] || boca.feliz} fill={humor === "surpreso" ? "#3a0d12" : "none"} stroke="#111" strokeWidth={6} strokeLinecap="round" />
          {humor === "vergonha" ? (
            <>
              <ellipse cx={62} cy={122} rx={16} ry={9} fill="#ff6b8b" opacity={0.8} />
              <ellipse cx={138} cy={122} rx={16} ry={9} fill="#ff6b8b" opacity={0.8} />
            </>
          ) : null}
        </>
      )}
    </svg>
  );
};

export const CenaPersonagem: React.FC<{ c: Cena; canal: Canal }> = ({ c, canal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 11, stiffness: 120 } });
  const balao = spring({ frame: frame - 10, fps, config: { damping: 10, stiffness: 140 } });
  const plateia = Math.max(0, Math.min(6, c.plateia ?? 0));
  const holofote = interpolate(frame, [0, 12], [0, 0.32], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-end" }}>
      <svg width={1080} height={1100} style={{ position: "absolute", bottom: 0 }}>
        <polygon points="540,0 240,1100 840,1100" fill="#fff6c8" opacity={holofote} />
      </svg>
      <div style={{ position: "absolute", top: 0, left: 70, right: 70, display: "flex", justifyContent: "center", transform: `scale(${balao})` }}>
        <div style={{ position: "relative", background: canal.paleta.texto, border: "8px solid #111", borderRadius: 60, padding: "30px 44px",
          boxShadow: "0 14px 0 rgba(0,0,0,0.3)", maxWidth: 880 }}>
          <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 64, color: "#111", textAlign: "center", lineHeight: 1.12 }}>{c.texto}</div>
          <div style={{ position: "absolute", bottom: -54, left: "50%", width: 40, height: 40, borderRadius: 99, background: canal.paleta.texto, border: "7px solid #111" }} />
          <div style={{ position: "absolute", bottom: -96, left: "54%", width: 24, height: 24, borderRadius: 99, background: canal.paleta.texto, border: "6px solid #111" }} />
        </div>
      </div>
      <div style={{ display: "flex", alignItems: "flex-end", gap: 10, transform: `translateY(${(1 - s) * 400}px)` }}>
        {Array.from({ length: Math.ceil(plateia / 2) }, (_, i) => (
          <div key={"e" + i} style={{ opacity: 0.8 }}><Boneco cor={canal.paleta.acento2} humor="pensando" tamanho={150} virado frame={frame + i * 13} /></div>
        ))}
        <Boneco cor={canal.paleta.acento} humor={c.humor || "pensando"} tamanho={330} frame={frame} />
        {Array.from({ length: Math.floor(plateia / 2) }, (_, i) => (
          <div key={"d" + i} style={{ opacity: 0.8 }}><Boneco cor={canal.paleta.acento2} humor="pensando" tamanho={150} virado frame={frame + i * 7} /></div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
