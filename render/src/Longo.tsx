// Vídeo longo (16:9) e cortes (9:16) a partir do MESMO roteiro (22/12/2026, piloto Collapse Files).
// Um componente só, que lê a proporção do quadro: 1920x1080 = longo com capítulos; 1080x1920 = corte em Short.
// Cenas: capitulo, frase, numero, linha, barras, fluxo, gancho (só corte), fim_corte, final.
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Sequence } from "remotion";
import { geoAlbersUsa, geoPath } from "d3-geo";
import { feature, mesh } from "topojson-client";
import type { Topology, GeometryCollection } from "topojson-specification";
import estadosTopo from "us-atlas/states-10m.json";
import { loadFont } from "@remotion/fonts";

for (const peso of [700, 800, 900]) {
  loadFont({ family: "Poppins", url: staticFile(`fontes/poppins-${peso}.woff2`), weight: String(peso) });
}
const FONTE = "Poppins, 'Arial Black', Arial, sans-serif";
const EMOJI = "'Noto Color Emoji', 'Apple Color Emoji', 'Segoe UI Emoji', sans-serif";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Paleta = { fundo1: string; fundo2: string; acento: string; acento2: string; texto: string };
export type CenaL = {
  tipo: "capitulo" | "frase" | "numero" | "linha" | "barras" | "fluxo" | "gancho" | "fim_corte" | "final" | "mapa" | "foto" | "documento";
  icone_svg?: string; // ícone vetorial (Fluent Emoji, MIT) em public/icones
  pinos?: { lat: number; lon: number; rotulo: string }[]; // mapa dos EUA
  imagem?: { arquivo: string; credito: string; legenda?: string }; // foto real com licença livre
  fonte?: string; // documento: de onde vem a frase
  texto: string;
  destaque?: string;
  icone?: string;
  fala?: string;
  numero?: { valor: number; prefixo?: string; unidade?: string; casas?: number };
  marcos?: { ano: string; rotulo: string }[];
  ativo?: number;
  barras?: { rotulo: string; valor: number }[];
  unidade?: string;
  passos?: string[];
  capitulo?: number;
  numero_cap?: number;
  inicio: number;
  duracao: number;
};
export type LongoProps = {
  canal: { nome: string; handle: string; paleta: Paleta };
  modo: "longo" | "corte";
  titulo: string;
  capitulos?: string[];
  cenas: CenaL[];
  palavras: { t: number; d: number; w: string }[];
  audio: string;
  duracao: number;
  musica?: string;
};

const useV = () => {
  const { width, height } = useVideoConfig();
  return { vert: height > width, W: width, H: height };
};

const Texto: React.FC<{ texto: string; destaque?: string; p: Paleta; tam: number; largura: number; atraso?: number }> = ({ texto, destaque, p, tam, largura, atraso = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const alvo = (destaque || "").toLowerCase().replace(/[^\p{L}\p{N}%$']/gu, "");
  const ws = texto.split(/\s+/);
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: `0 ${tam * 0.28}px`, width: largura, justifyContent: "center", textAlign: "center" }}>
      {ws.map((w, i) => {
        const limpo = w.toLowerCase().replace(/[^\p{L}\p{N}%$']/gu, "");
        const eh = alvo && limpo === alvo;
        const s = spring({ frame: frame - atraso - i * 2, fps, config: { damping: 14, stiffness: 180 } });
        return (
          <span key={i} style={{ position: "relative", fontFamily: FONTE, fontWeight: 900, fontSize: tam, lineHeight: 1.12, color: eh ? p.acento : p.texto,
            WebkitTextStroke: `${Math.max(3, tam / 16)}px #0a0d14`, paintOrder: "stroke fill", transform: `translateY(${(1 - s) * 30}px)`, opacity: atraso === 0 && i === 0 ? 1 : Math.min(1, s * 1.4) }}>
            {w}
            {eh ? <span style={{ position: "absolute", left: 0, bottom: tam * 0.02, height: tam * 0.12, borderRadius: 8, background: p.acento2,
              width: `${interpolate(frame - atraso, [8, 22], [0, 100], clamp)}%`, zIndex: -1 }} /> : null}
          </span>
        );
      })}
    </div>
  );
};

const Emoji: React.FC<{ e?: string; tam: number; pronto?: boolean; svg?: string }> = ({ e, tam, pronto, svg }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!e && !svg) return null;
  const s = pronto ? 1 : spring({ frame, fps, config: { damping: 9, stiffness: 120 } });
  const resp = 1 + Math.sin(frame / 9) * 0.03;
  const estilo: React.CSSProperties = { transform: `scale(${(0.6 + 0.4 * s) * resp}) rotate(${Math.sin(frame / 14) * 5}deg)`, filter: "drop-shadow(0 18px 0 rgba(0,0,0,0.35))" };
  if (svg) return <Img src={staticFile(svg)} style={{ width: tam, height: tam, ...estilo }} />;
  return <div style={{ fontFamily: EMOJI, fontSize: tam, lineHeight: 1, ...estilo }}>{e}</div>;
};

const Cartao: React.FC<{ p: Paleta; children: React.ReactNode; w: number; h?: number }> = ({ p, children, w, h }) => (
  <div style={{ width: w, height: h, padding: 36, borderRadius: 36, background: "rgba(255,255,255,0.06)", border: `4px solid ${p.acento2}55`,
    boxShadow: "0 18px 0 rgba(0,0,0,0.3)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 24 }}>{children}</div>
);

const fmt = (v: number, casas = 0) => v.toLocaleString("en-US", { minimumFractionDigits: casas, maximumFractionDigits: casas });

const CenaFrase: React.FC<{ c: CenaL; p: Paleta; grande?: boolean }> = ({ c, p, grande }) => {
  const { vert } = useV();
  if (vert)
    return (
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 50, paddingBottom: 170 }}>
        <Emoji e={c.icone} svg={c.icone_svg} tam={grande ? 440 : 400} pronto={c.tipo === "gancho"} />
        <Texto texto={c.texto} destaque={c.destaque} p={p} tam={grande ? 112 : 104} largura={980} atraso={c.tipo === "gancho" ? -40 : 0} />
      </AbsoluteFill>
    );
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "row", gap: 70, paddingBottom: 140 }}>
      <Emoji e={c.icone} svg={c.icone_svg} tam={360} />
      <Texto texto={c.texto} destaque={c.destaque} p={p} tam={grande ? 120 : 108} largura={1100} />
    </AbsoluteFill>
  );
};

const CenaNumero: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { vert } = useV();
  const n = c.numero!;
  const k = interpolate(frame, [0, 28], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const v = n.valor * k;
  const txt = `${n.prefixo || ""}${fmt(v, n.casas || 0)}${n.unidade || ""}`;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 10, paddingBottom: vert ? 170 : 140 }}>
      <Emoji e={c.icone} svg={c.icone_svg} tam={vert ? 230 : 170} />
      <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: vert ? 290 : 250, color: p.acento, WebkitTextStroke: "10px #0a0d14", paintOrder: "stroke fill",
        transform: `scale(${1 + (1 - k) * 0.25})`, lineHeight: 1 }}>{txt}</div>
      <Texto texto={c.texto} p={p} tam={vert ? 80 : 72} largura={vert ? 960 : 1400} atraso={10} />
    </AbsoluteFill>
  );
};

const CenaLinha: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { vert } = useV();
  const ms = c.marcos || [];
  const ativo = c.ativo ?? ms.length - 1;
  const prog = interpolate(frame, [0, 30], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const L = vert ? 1100 : 1500;
  const pos = (i: number) => (ms.length === 1 ? 0.5 : i / (ms.length - 1));
  const pulso = 1 + 0.12 * Math.sin(frame / 4);
  const pontos = ms.map((m, i) => {
    const s = spring({ frame: frame - i * 6, fps, config: { damping: 12 } });
    const eh = i === ativo;
    const cor = i < ativo ? p.acento2 : eh ? p.acento : "#5d6b84";
    const dot = (
      <div style={{ width: eh ? 70 : 46, height: eh ? 70 : 46, borderRadius: 99, background: cor, border: "6px solid #0a0d14", transform: `scale(${s * (eh ? pulso : 1)})` }} />
    );
    const rot = (
      <div style={{ textAlign: vert ? "left" : "center", opacity: s }}>
        <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: eh ? 70 : 54, color: eh ? p.acento : p.texto, WebkitTextStroke: "4px #0a0d14", paintOrder: "stroke fill" }}>{m.ano}</div>
        <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: eh ? 42 : 34, color: p.texto, opacity: eh ? 1 : 0.7 }}>{m.rotulo}</div>
      </div>
    );
    return vert ? (
      <div key={i} style={{ position: "absolute", top: pos(i) * L - 35, left: 0, display: "flex", alignItems: "center", gap: 40 }}>{dot}{rot}</div>
    ) : (
      <div key={i} style={{ position: "absolute", left: pos(i) * L - 120, top: -35, width: 240, display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>{dot}{rot}</div>
    );
  });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: vert ? 60 : 80, paddingBottom: vert ? 170 : 160 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
        <Emoji e={c.icone} svg={c.icone_svg} tam={vert ? 170 : 140} />
        <Texto texto={c.texto} p={p} tam={vert ? 80 : 84} largura={vert ? 760 : 1200} atraso={6} />
      </div>
      <div style={{ position: "relative", width: vert ? 600 : L, height: vert ? L : 260 }}>
        <div style={{ position: "absolute", background: "#5d6b84", borderRadius: 9, ...(vert ? { left: 17, top: 0, width: 12, height: L } : { top: 0, left: 0, height: 12, width: L }) }} />
        <div style={{ position: "absolute", background: p.acento2, borderRadius: 9,
          ...(vert ? { left: 17, top: 0, width: 12, height: L * pos(ativo) * prog } : { top: 0, left: 0, height: 12, width: L * pos(ativo) * prog }) }} />
        {pontos}
      </div>
    </AbsoluteFill>
  );
};

const CenaBarras: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { vert } = useV();
  const bs = c.barras || [];
  const max = Math.max(...bs.map((b) => b.valor), 1);
  const L = vert ? 640 : 1100;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 50, paddingBottom: vert ? 170 : 160 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
        <Emoji e={c.icone} svg={c.icone_svg} tam={vert ? 170 : 140} />
        <Texto texto={c.texto} p={p} tam={vert ? 78 : 80} largura={vert ? 760 : 1200} atraso={4} />
      </div>
      <Cartao p={p} w={vert ? 980 : 1600}>
        {bs.map((b, i) => {
          const k = interpolate(frame, [8 + i * 10, 40 + i * 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 30, width: "100%" }}>
              <div style={{ width: vert ? 260 : 330, fontFamily: FONTE, fontWeight: 900, fontSize: vert ? 50 : 58, color: p.texto, textAlign: "right" }}>{b.rotulo}</div>
              <div style={{ height: vert ? 86 : 96, width: L * (b.valor / max) * k, borderRadius: 18, background: i === 0 ? p.acento : p.acento2, border: "5px solid #0a0d14" }} />
              <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: vert ? 56 : 64, color: i === 0 ? p.acento : p.acento2, opacity: k, WebkitTextStroke: "4px #0a0d14", paintOrder: "stroke fill" }}>
                {fmt(b.valor * k, 1)}{c.unidade || ""}
              </div>
            </div>
          );
        })}
      </Cartao>
    </AbsoluteFill>
  );
};

const CenaFluxo: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const { vert } = useV();
  const ps = c.passos || [];
  const passo = durationInFrames / (ps.length + 0.5);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: vert ? 30 : 50, paddingBottom: vert ? 420 : 160 }}>
      <Texto texto={c.texto} destaque={c.texto.split(" ")[0]} p={p} tam={vert ? 92 : 96} largura={vert ? 960 : 1600} />
      <div style={{ display: "flex", flexDirection: vert ? "column" : "row", alignItems: "center", gap: vert ? 6 : 26 }}>
        {ps.map((t, i) => {
          const s = spring({ frame: frame - i * passo, fps, config: { damping: 12 } });
          const eh = frame >= i * passo && frame < (i + 1) * passo + passo * 0.5;
          return (
            <React.Fragment key={i}>
              {i > 0 ? <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: vert ? 60 : 80, color: p.acento2, opacity: s, transform: vert ? "rotate(90deg)" : undefined }}>→</div> : null}
              <div style={{ width: vert ? 820 : 470, padding: vert ? "20px 24px" : "34px 26px", borderRadius: 30, background: eh ? p.acento : "rgba(255,255,255,0.08)", border: "5px solid #0a0d14",
                transform: `scale(${s})`, fontFamily: FONTE, fontWeight: 900, fontSize: vert ? 50 : 54, color: eh ? "#0a0d14" : p.texto, textAlign: "center", lineHeight: 1.15 }}>
                <span style={{ fontSize: vert ? 46 : 40, opacity: 0.75 }}>{i + 1}. </span>{t}
              </div>
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const CenaCapitulo: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 13 } });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 10 }}>
      <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 64, color: p.acento2, letterSpacing: 12, opacity: s }}>CHAPTER {c.numero_cap}</div>
      <div style={{ width: 900 * s, height: 10, background: p.acento, borderRadius: 9 }} />
      <Texto texto={c.texto} p={p} tam={130} largura={1600} atraso={4} />
    </AbsoluteFill>
  );
};

const CenaFimCorte: React.FC<{ c: CenaL; p: Paleta; canal: string }> = ({ c, p, canal }) => {
  const frame = useCurrentFrame();
  const y = Math.sin(frame / 5) * 24;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 40, paddingBottom: 300 }}>
      <Emoji e="🎬" svg="icones/1f3ac.svg" tam={260} />
      <Texto texto={c.texto} destaque="related" p={p} tam={92} largura={960} />
      <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: 48, color: p.acento2 }}>{canal}</div>
      <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 200, color: p.acento, transform: `translateY(${y}px)`, WebkitTextStroke: "8px #0a0d14", paintOrder: "stroke fill" }}>↓</div>
    </AbsoluteFill>
  );
};


type Estado = GeoJSON.Feature<GeoJSON.Geometry, { name: string }>;
const topoEUA = estadosTopo as unknown as Topology<{ states: GeometryCollection<{ name: string }> }>;
const ESTADOS: Estado[] = (feature(topoEUA, topoEUA.objects.states) as unknown as GeoJSON.FeatureCollection<GeoJSON.Geometry, { name: string }>).features;

const CenaMapa: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { vert } = useV();
  const W = vert ? 1000 : 1500, H = vert ? 760 : 680;
  const pinos = c.pinos || [];
  const proj0 = geoAlbersUsa().fitExtent([[30, 30], [W - 30, H - 30]], { type: "FeatureCollection", features: ESTADOS } as GeoJSON.FeatureCollection);
  // zoom do país inteiro até a região dos pinos
  const pts = pinos.map((q) => proj0([q.lon, q.lat])).filter(Boolean) as [number, number][];
  const cx = pts.length ? pts.reduce((a, b) => a + b[0], 0) / pts.length : W / 2;
  const cy = pts.length ? pts.reduce((a, b) => a + b[1], 0) / pts.length : H / 2;
  const dist = pts.length > 1 ? Math.max(...pts.map((a) => Math.hypot(a[0] - cx, a[1] - cy))) : 0;
  const kFim = dist > 0 ? Math.max(2, Math.min(14, 170 / dist)) : 3.2;
  const k = interpolate(frame, [10, 55], [1, kFim], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const path = geoPath(proj0);
  const contornos = mesh(topoEUA, topoEUA.objects.states, (a, b) => a !== b);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 24, paddingTop: vert ? 0 : 90, paddingBottom: vert ? 170 : 150 }}>
      <Texto texto={c.texto} destaque={c.destaque} p={p} tam={vert ? 84 : 66} largura={vert ? 980 : 1500} />
      <div style={{ width: W, height: H, borderRadius: 36, overflow: "hidden", border: "6px solid #0a0d14", background: "#0b2236", boxShadow: "0 18px 0 rgba(0,0,0,0.3)" }}>
        <svg width={W} height={H}>
          <g transform={`translate(${W / 2},${H / 2}) scale(${k}) translate(${-(W / 2 + (cx - W / 2) * Math.min(1, (k - 1) / Math.max(0.01, kFim - 1)))},${-(H / 2 + (cy - H / 2) * Math.min(1, (k - 1) / Math.max(0.01, kFim - 1)))})`}>
            {ESTADOS.map((e, i) => <path key={i} d={path(e) || ""} fill="#e9e2cf" opacity={0.9} />)}
            <path d={path(contornos as unknown as GeoJSON.Geometry) || ""} fill="none" stroke="#7d8aa3" strokeWidth={1.2 / k} />
            {pinos.map((q, i) => {
              const xy = proj0([q.lon, q.lat]);
              if (!xy) return null;
              const sp = spring({ frame: frame - 45 - i * 18, fps, config: { damping: 9, stiffness: 140 } });
              const pulso = ((frame - i * 18) % 40) / 40;
              return (
                <g key={i} transform={`translate(${xy[0]},${xy[1]}) scale(${1 / k})`}>
                  <circle r={20 + pulso * 60} fill="none" stroke={p.acento} strokeWidth={5} opacity={sp * (1 - pulso)} />
                  <circle r={22 * sp} fill={i === pinos.length - 1 ? p.acento : p.acento2} stroke="#0a0d14" strokeWidth={6} />
                  <text x={i % 2 ? -34 : 34} textAnchor={i % 2 ? "end" : "start"} y={i % 2 ? -30 : 62} fontFamily={FONTE} fontWeight={900} fontSize={46} fill={p.texto} stroke="#0a0d14" strokeWidth={10} paintOrder="stroke" opacity={sp}>{q.rotulo}</text>
                </g>
              );
            })}
          </g>
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// Foto real (domínio público ou CC) com zoom lento e crédito sempre na tela, como pede a licença
const CenaFoto: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const { vert } = useV();
  const im = c.imagem!;
  const z = interpolate(frame, [0, durationInFrames], [1.04, 1.16]);
  const dx = interpolate(frame, [0, durationInFrames], [-20, 20]);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <Img src={staticFile(im.arquivo)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z}) translateX(${dx}px)`, filter: "saturate(0.9) contrast(1.05)" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,13,20,0.55) 0%, rgba(10,13,20,0) 30%, rgba(10,13,20,0) 55%, rgba(10,13,20,0.85) 100%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: vert ? 220 : 150, display: "flex", justifyContent: "center" }}>
        <Texto texto={c.texto} destaque={c.destaque} p={p} tam={vert ? 92 : 84} largura={vert ? 980 : 1600} />
      </div>
      <div style={{ position: "absolute", right: 24, bottom: vert ? 300 : 14, maxWidth: vert ? 900 : 1100, fontFamily: FONTE, fontWeight: 700, fontSize: vert ? 22 : 20,
        color: "rgba(255,255,255,0.8)", background: "rgba(0,0,0,0.45)", padding: "4px 10px", borderRadius: 6 }}>{im.credito}</div>
    </AbsoluteFill>
  );
};

// Cartão de fonte: a frase dita, com o veículo que a publicou (sem imitar o visual do veículo)
const CenaDocumento: React.FC<{ c: CenaL; p: Paleta }> = ({ c, p }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { vert } = useV();
  const s = spring({ frame, fps, config: { damping: 14 } });
  const marca = interpolate(frame, [12, 34], [0, 100], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", paddingBottom: vert ? 170 : 160 }}>
      <div style={{ width: vert ? 990 : 1300, padding: vert ? "60px 50px" : "60px 80px", background: "#f4f1ea", borderRadius: 14, transform: `rotate(${-1.5 + s * 0.5}deg) translateY(${(1 - s) * 80}px)`,
        boxShadow: "0 30px 60px rgba(0,0,0,0.5)", border: "2px solid #d8d2c2" }}>
        <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: vert ? 38 : 30, color: "#6b6456", letterSpacing: 4, textTransform: "uppercase", marginBottom: 24 }}>{c.fonte}</div>
        <div style={{ position: "relative", fontFamily: "Georgia, 'Times New Roman', serif", fontWeight: 700, fontSize: vert ? 84 : 76, lineHeight: 1.2, color: "#14110f" }}>
          <span style={{ background: `linear-gradient(90deg, ${p.acento2}cc ${marca}%, transparent ${marca}%)`, boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone", padding: "0 6px" }}>{c.texto}</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Cena: React.FC<{ c: CenaL; props: LongoProps }> = ({ c, props }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const p = props.canal.paleta;
  // câmera: soco de entrada (menos no gancho, que precisa estar pronto no quadro 0) + zoom lento
  const ent = c.tipo === "gancho" ? 1 : spring({ frame, fps, config: { damping: 15, stiffness: 160 } });
  const zoom = interpolate(frame, [0, durationInFrames], [1, 1.045]);
  const deriva = Math.sin(frame / 40) * 8;
  let corpo: React.ReactNode;
  switch (c.tipo) {
    case "numero": corpo = <CenaNumero c={c} p={p} />; break;
    case "linha": corpo = <CenaLinha c={c} p={p} />; break;
    case "barras": corpo = <CenaBarras c={c} p={p} />; break;
    case "fluxo": corpo = <CenaFluxo c={c} p={p} />; break;
    case "capitulo": corpo = <CenaCapitulo c={c} p={p} />; break;
    case "mapa": corpo = <CenaMapa c={c} p={p} />; break;
    case "foto": corpo = c.imagem ? <CenaFoto c={c} p={p} /> : <CenaFrase c={c} p={p} />; break;
    case "documento": corpo = <CenaDocumento c={c} p={p} />; break;
    case "fim_corte": corpo = <CenaFimCorte c={c} p={p} canal={props.canal.nome} />; break;
    default: corpo = <CenaFrase c={c} p={p} grande={c.tipo === "gancho" || c.tipo === "final"} />;
  }
  return (
    <AbsoluteFill style={{ transform: `scale(${zoom * (0.94 + 0.06 * ent)}) translateX(${deriva}px)`, opacity: c.tipo === "gancho" ? 1 : Math.min(1, ent * 2) }}>
      {corpo}
    </AbsoluteFill>
  );
};

const Fundo: React.FC<{ p: Paleta }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { vert, W, H } = useV();
  const off = (frame * 0.6) % 90;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 40%, ${p.fundo2} 0%, ${p.fundo1} 70%)` }}>
      <svg width={W} height={H} style={{ position: "absolute", opacity: 0.12 }}>
        {Array.from({ length: Math.ceil(H / 90) + 2 }).map((_, i) => (
          <line key={i} x1={0} x2={W} y1={i * 90 - off} y2={i * 90 - off} stroke={p.texto} strokeWidth={2} />
        ))}
        <line x1={vert ? 90 : 140} x2={vert ? 90 : 140} y1={0} y2={H} stroke={p.acento} strokeWidth={4} />
      </svg>
    </AbsoluteFill>
  );
};

const Legenda: React.FC<{ palavras: LongoProps["palavras"]; p: Paleta }> = ({ palavras, p }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { vert } = useV();
  const t = frame / fps;
  const i = palavras.findIndex((w) => t >= w.t && t < w.t + w.d + 0.08);
  if (i < 0) return null;
  // blocos de até N palavras que nunca atravessam o fim de uma frase
  const N = vert ? 4 : 7;
  let ini = 0;
  for (let k = 0, n = 0; k <= i; k++, n++) {
    if (n === N || (k > 0 && /[.?!,]$/.test(palavras[k - 1].w))) { ini = k; n = 0; }
  }
  let fim = ini;
  while (fim < palavras.length && fim - ini < N && !(fim > ini && /[.?!,]$/.test(palavras[fim - 1].w))) fim++;
  const janela = palavras.slice(ini, fim);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: vert ? 400 : 70, display: "flex", justifyContent: "center" }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 16px", maxWidth: vert ? 960 : 1500, padding: vert ? "10px 26px" : "12px 30px",
        borderRadius: 22, background: "rgba(6,9,15,0.72)" }}>
        {janela.map((w, k) => (
          <span key={k} style={{ fontFamily: FONTE, fontWeight: 800, fontSize: vert ? 66 : 50, color: ini + k === i ? p.acento2 : p.texto,
            transform: ini + k === i ? "scale(1.06)" : undefined }}>{w.w}</span>
        ))}
      </div>
    </div>
  );
};

const Capitulos: React.FC<{ props: LongoProps }> = ({ props }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p = props.canal.paleta;
  const caps = props.capitulos || [];
  const inicios = caps.map((_, i) => (i === 0 ? 0 : props.cenas.find((c) => c.tipo === "capitulo" && c.numero_cap === i)?.inicio ?? 0));
  const atual = inicios.reduce((a, ini, i) => (t >= ini ? i : a), 0);
  return (
    <>
      <div style={{ position: "absolute", top: 40, left: 180, display: "flex", alignItems: "center", gap: 18, fontFamily: FONTE, fontWeight: 800, fontSize: 34, color: p.texto, opacity: 0.85 }}>
        <span style={{ background: p.acento, color: "#0a0d14", padding: "4px 16px", borderRadius: 10 }}>{atual === 0 ? "INTRO" : `CH ${atual}`}</span>
        {caps[atual]}
      </div>
      <div style={{ position: "absolute", top: 40, right: 60, fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: p.acento2, opacity: 0.8 }}>{props.canal.nome.toUpperCase()}</div>
      <div style={{ position: "absolute", left: 180, right: 60, top: 100, height: 8, display: "flex", gap: 8 }}>
        {caps.map((_, i) => {
          const ini = inicios[i], fim = inicios[i + 1] ?? props.duracao;
          const k = Math.max(0, Math.min(1, (t - ini) / (fim - ini)));
          return (
            <div key={i} style={{ flex: fim - ini, background: "rgba(255,255,255,0.15)", borderRadius: 6, overflow: "hidden" }}>
              <div style={{ width: `${k * 100}%`, height: "100%", background: p.acento }} />
            </div>
          );
        })}
      </div>
    </>
  );
};

export const Longo: React.FC<LongoProps> = (props) => {
  const { fps } = useVideoConfig();
  const p = props.canal.paleta;
  return (
    <AbsoluteFill>
      <Fundo p={p} />
      {props.cenas.map((c, i) => (
        <Sequence key={i} from={Math.round(c.inicio * fps)} durationInFrames={Math.max(1, Math.round(c.duracao * fps))}>
          <Cena c={c} props={props} />
        </Sequence>
      ))}
      {props.modo === "longo" ? <Capitulos props={props} /> : null}
      <Legenda palavras={props.palavras} p={p} />
      {props.audio ? <Audio src={staticFile(props.audio)} /> : null}
      {props.musica ? <Audio src={staticFile(props.musica)} volume={0.1} /> : null}
    </AbsoluteFill>
  );
};
