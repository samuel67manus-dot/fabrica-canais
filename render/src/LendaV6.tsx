// Lenda v6: receita da referência. Um plano por pedaço de frase, fundo pintado (Z-Image local) e personagem em código.
// Cada plano começa numa PALAVRA da narração (índice), não em segundos: trocar a voz não desmonta a edição.
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { C, P } from "./kit/Toon2";
import { AmbCtx } from "./kit/Boneco";
import { PLANOS_SACI, SONS_SACI } from "./saci/planos";
import { Vinheta } from "./kit/Efeitos";

for (const peso of [800, 900] as const) loadFont({ family: "Poppins", url: staticFile(`fontes/poppins-${peso}.woff2`), weight: String(peso) });

export type V6Props = { duracao: number; audio: string; musica?: { arquivo: string; volume?: number } | null; legendas: [number, number, string, number[]][]; boca: number[]; de?: number; ate?: number };
export type CtxPlano = { t: number; d: number; s: number; ab: number; quando: (palavra: number) => number };
export type Plano = { em: number; render: (c: CtxPlano) => React.ReactNode };

export const palavras = (l: V6Props["legendas"]) => l.flatMap(([, fim, txt, ts]) => {
  const ws = txt.split(" ");
  while (ws.length > ts.length) { const i = Math.max(1, ws.findIndex((w, k) => k > 0 && /^\d/.test(w))); ws.splice(i - 1, 2, `${ws[i - 1]} ${ws[i]}`); } // "Em 1917" tem um tempo só
  return ws.map((w, i) => ({ w, t: ts[i], fim, ult: i === ts.length - 1 }));
});

// vídeo longo 16:9 (orbita/Orbita.tsx, prop `largo`): o palco não corta nas bordas e o fundo continua para os lados em cópias espelhadas
export const LargoCtx = React.createContext(false);
// camadas: fundo, personagens e frente aproximam em ritmos diferentes (profundidade sem 3D)
export const Palco = ({ img, t, foco = [540, 1100], z = 1, push = 0.026, dx = 0, dy = 0, blur = 0, filtro, org = "50% 50%", ceu, tras, cortes = [], entre, frente, children }: {
  img?: string; t: number; foco?: P; z?: number; push?: number; dx?: number; dy?: number; blur?: number; filtro?: string; org?: string; ceu?: React.ReactNode; tras?: React.ReactNode; cortes?: string[]; entre?: React.ReactNode; frente?: React.ReactNode; children?: React.ReactNode }) => {
  const cam = (k: number, base = 1): React.CSSProperties => ({ position: "absolute", inset: 0, transformOrigin: `${foco[0]}px ${foco[1]}px`, transform: `scale(${base * (1 + push * k * t)})` });
  const svg = (n: React.ReactNode, k: number) => n && <div style={cam(k)}><svg width={1080} height={1920} style={{ overflow: "visible" }}>{n}</svg></div>;
  // o recorte da frente usa a mesma câmera do fundo: encaixa no pixel, sem borda dupla
  const largo = React.useContext(LargoCtx), tela: React.CSSProperties = { position: "absolute", width: 1080, height: 1920, objectFit: "cover" };
  const fundo = (arq: string) => <div style={cam(1)}><div style={{ ...tela, transformOrigin: org, transform: `translate(${dx}px, ${dy}px) scale(${z})`, filter: [blur ? `blur(${blur}px)` : "", filtro ?? ""].join(" ").trim() || undefined }}>
    <Img src={staticFile(`fundos/orbita/${arq}`)} style={tela} />{largo && [-2, -1, 1, 2].map((l) => <Img key={l} src={staticFile(`fundos/orbita/${arq}`)} style={{ ...tela, left: l * 1079, transform: l % 2 ? "scaleX(-1)" : undefined }} />)}</div></div>;
  return (<AbsoluteFill style={{ background: largo ? undefined : "#1B1236", overflow: largo ? "visible" : "hidden" }}>
    {img && fundo(`${img}.jpg`)}
    {svg(ceu, 0.8)}{svg(tras, 1.15)}{cortes.map((c) => <React.Fragment key={c}>{fundo(`frente/${c}.webp`)}</React.Fragment>)}{svg(entre, 1.1)}{svg(children, 1.35)}{svg(frente, 2.4)}
  </AbsoluteFill>);
};

export const LegendaV6 = ({ s, W, destaque = "#E8501A" }: { s: number; W: ReturnType<typeof palavras>; destaque?: string }) => {
  const { fps } = useVideoConfig();
  const blocos = React.useMemo(() => { // 1 ou 2 palavras; pontuação fecha o bloco
    const b: { txt: string; t: number; fim: number; cor: boolean }[] = [];
    let aberto = false;
    W.forEach((w, i) => {
      if (aberto && b.length) { const u = b[b.length - 1]; u.txt += ` ${w.w}`; u.cor = /[.]$/.test(w.w); if (w.ult) u.fim = w.fim;
        aberto = b.length === 1 && i === 1 && !w.ult && !/[.,]$/.test(w.w) && u.txt.length + (W[2]?.w.length ?? 99) <= 18; } // o quadro 0 já lê o gancho: 3 palavras
      else { b.push({ txt: w.w, t: w.t, fim: w.fim, cor: /[.]$/.test(w.w) }); aberto = !/[.,]$/.test(w.w) && !w.ult && w.w.length + (W[i + 1]?.w.length ?? 0) <= 14; }
    });
    return b;
  }, [W]);
  const i = blocos.reduce((a, b, k) => (s >= b.t ? k : a), 0), b = blocos[i];
  if (s > b.fim + 0.25) return null;
  const f = Math.floor((s - b.t) * fps + 0.01), pop = i === 0 ? 1 : [0.84, 0.94, 1.03][Math.max(0, f)] ?? 1;
  return <div style={{ position: "absolute", top: 1540 /* 27/12: embaixo (0,80), como nas 5 referências virais medidas; no meio tapava rosto e objeto */, left: 0, width: 1080, textAlign: "center", transform: `translateY(-50%) scale(${pop})`, fontFamily: "Poppins", fontWeight: 800, fontSize: 68, lineHeight: 1,
    color: b.cor ? destaque : "#fff", WebkitTextStroke: `${b.cor ? 13 : 15}px ${b.cor ? "#fff" : "#180F21"}`, paintOrder: "stroke fill", filter: `drop-shadow(0 5px 0 ${b.cor ? "rgba(24,15,33,.55)" : "rgba(24,15,33,.8)"})` }}>{b.txt}</div>;
};

export const LendaV6: React.FC<V6Props> = (props) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), s = f / fps + (props.de ?? 0), fb = Math.round(s * 30), b = props.boca;
  const W = React.useMemo(() => palavras(props.legendas), [props.legendas]);
  const ini = PLANOS_SACI.map((p, i) => (i === 0 ? 0 : W[p.em].t));
  const i = ini.reduce((a, t, k) => (s >= t - 0.001 ? k : a), 0);
  const ab = Math.max(b[fb] ?? 0, 0.6 * (b[fb - 1] ?? 0));
  const fimP = ini[i + 1] ?? props.duracao;
  const desde = props.de ?? 0;
  return (<AbsoluteFill style={{ background: "#1B1236" }}>
    <Audio src={staticFile(props.audio)} trimBefore={Math.round(desde * fps)} />
    {props.musica && <Audio src={staticFile(props.musica.arquivo)} volume={(q) => (props.musica?.volume ?? 0.1) * interpolate(q / fps, [0, 0.3, props.duracao - 1, props.duracao], [0.4, 1, 1, 0.4], C)} />}
    <Audio src={staticFile("sfx/grilo.mp3")} loop volume={0.35} />
    {[...ini.slice(1).map((t): [number, string, number] => [t - 0.1, "corte", 0.28]), ...SONS_SACI((n) => W[n].t)].filter(([t]) => t >= desde && t < props.duracao - 0.2)
      .map(([t, n, v], k) => <Sequence key={k} from={Math.round((t - desde) * fps)} durationInFrames={36}><Audio src={staticFile(`sfx/${n}.mp3`)} volume={v} /></Sequence>)}
    <React.Fragment key={i}>{PLANOS_SACI[i].render({ t: s - ini[i], d: fimP - ini[i], s, ab, quando: (n) => W[n].t - ini[i] })}</React.Fragment>
    <div style={{ position: "absolute", inset: 0, opacity: 0.4 }}><Vinheta /></div>
    <LegendaV6 s={s} W={W} />
  </AbsoluteFill>);
};
