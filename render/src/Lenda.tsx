// Lenda Viva / Living Legend Tales: lenda contada em 1ª pessoa pelo próprio personagem (estilo "Órbita", só código).
// Genérico: o personagem sai de um vocabulário fechado (pele, cabelo, roupa, pés, porte, acessório), e cada frase
// (batida) escolhe um gesto, um plano de câmera, a ação da 2ª figura e um efeito. Base: o ep01 (Curupira) feito à mão
// em engine/remotion-teste/src/LendaEp01.tsx. Kit: kit/Toon2.tsx (palco 2.5D, peças com sombra em faixa).
import React from "react";
import { AbsoluteFill, Audio, Easing, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import {
  POSE, Pose, poseEm, anda, respira, Mundo, Pintor, Obj, Deitado, camEm, ChaveCam, Cam, Defs2, Luz, Peca,
  elipse, suave, poli, tubo, C, rnd, lerp, P, add, fim,
} from "./kit/Toon2";
import { Particulas, Grao, Vinheta } from "./kit/Efeitos";

for (const peso of [800, 900] as const) {
  loadFont({ family: "Poppins", url: staticFile(`fontes/poppins-${peso}.woff2`), weight: String(peso) });
}
const FONTE = "Poppins, sans-serif";

export const GESTOS = ["parado", "olhaPe", "riso", "orgulho", "conta", "abre", "assobia", "tcharam", "aponta", "tras", "bravo", "susto", "anda", "some", "aparece"] as const;
export const PLANOS = ["close", "corpo", "geral", "dois", "outro", "baixo"] as const;
export const ACOES = ["nenhum", "parado", "entra", "procura", "susto", "foge"] as const;
export const EFEITOS = ["nenhum", "fogo", "brilho", "fumaca", "agua"] as const;
export const CENARIOS = ["mata", "mar", "montanha", "templo"] as const;
export const OBJETOS = ["nenhum", "redemoinho", "pegadas", "fogueira", "tesouro", "peneira"] as const;
type Gesto = (typeof GESTOS)[number];
type Plano = (typeof PLANOS)[number];
type Acao = (typeof ACOES)[number];
type Efeito = (typeof EFEITOS)[number];
type Cenario = (typeof CENARIOS)[number];
type Objeto = (typeof OBJETOS)[number];

export type Personagem = {
  pele: string;
  cabelo: "fogo" | "longo" | "curto" | "capacete" | "coroa" | "chifres" | "careca" | "gorro" | "chapeu";
  corCabelo: string;
  roupa: "folhas" | "tunica" | "armadura" | "vestido" | "manto" | "cauda";
  corRoupa: string;
  pes: "normal" | "tras";
  porte: "crianca" | "adulto" | "gigante";
  acessorio: "nenhum" | "lanca" | "tridente" | "cajado" | "escudo" | "tocha";
  olhos: string;
  aura: string;
  pernas?: 1 | 2;
  ciclope?: boolean;
};
export type Batida = { t: number; d: number; gesto: Gesto; plano: Plano; outro: Acao; efeito: Efeito; objeto?: Objeto; numero?: { valor: number; de?: number; rotulo: string } | null };
export type LendaProps = {
  lang: "pt" | "en";
  duracao: number;
  audio: string;
  musica?: { arquivo: string; volume?: number } | null;
  cenario: Cenario;
  personagem: Personagem;
  outro: "cacador" | "pescador" | "viajante" | "guerreiro" | "nenhum";
  batidas: Batida[];
  legendas: [number, number, string, number[]][];
  boca: number[]; // abertura da boca por quadro (0..1), do volume da voz
};

const K = "#0A1216";
const escuro = (hex: string, f = 0.68) => {
  const n = parseInt(hex.replace("#", ""), 16);
  const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => Math.round(v * f));
  return `#${c.map((v) => v.toString(16).padStart(2, "0")).join("")}`;
};
const claro = (hex: string) => escuro(hex, 1.35).replace(/[0-9a-f]{2}/g, (h) => (parseInt(h, 16) > 255 ? "ff" : h));

// ---------- personagem genérico ----------
const PORTE = { crianca: { magro: 0.8, pl: 0.62, esc: 0.75 }, adulto: { magro: 0.95, pl: 0.9, esc: 0.7 }, gigante: { magro: 1.15, pl: 1.05, esc: 0.85 } };
// altura da cabeça (y negativo) no palco, já com a escala: a câmera mira aqui
export const alturaCabeca = (porte: Personagem["porte"]) => {
  const q = PORTE[porte];
  return -(250 * q.pl + 168 * q.magro + 52) * q.esc;
};
type Boca = "seria" | "sorriso" | "assobio" | "fala" | "grito";
const Fogo = ({ Cb, s, forca = 1, cor, frente = false }: { Cb: P; s: number; forca?: number; cor: string; frente?: boolean }) => (<g>
  <circle cx={Cb[0] - 20} cy={Cb[1] - 70} r={110 * forca} fill={cor} opacity={0.2} filter="url(#brilhoG)" style={{ mixBlendMode: "screen" }} />
  {[...Array(7)].map((_, i) => {
    const a = frente ? 118 + i * 21 : 205 + i * 22, base = fim(Cb, a, 58), l = (95 + 35 * Math.sin(s * 9 + i * 1.7)) * forca * (i === 3 ? 1.3 : 1);
    const pt = add(fim(base, a - (frente ? 0 : 12), l), [frente ? 0 : -30 * forca, 0]), w = 26;
    const d = suave([fim(base, a + 90, w), add(fim(base, a, l * 0.5), [-10, 0]), pt, add(fim(base, a, l * 0.45), [8, 0]), fim(base, a - 90, w)]);
    const din = suave([fim(base, a + 90, w * 0.45), add(fim(base, a, l * 0.6), [-14, 0]), fim(base, a - 90, w * 0.45)]);
    return <g key={i}><Peca d={d} cor={cor} sombra={escuro(cor)} k={K} semRim /><path d={din} fill="#FFE7A6" /></g>;
  })}
</g>);
const Cabelo = ({ cfg, C2, s, fogo, frente = false }: { cfg: Personagem; C2: P; s: number; fogo: number; frente?: boolean }) => {
  const c = cfg.corCabelo, cs = escuro(c);
  switch (cfg.cabelo) {
    case "fogo": return <Fogo Cb={C2} s={s} forca={fogo} cor={c} frente={frente} />;
    case "longo": return <Peca d={suave([add(C2, [-60, -50]), add(C2, [10, -78]), add(C2, [56, -46]), add(C2, [-20, -30]), add(C2, [-40, 40]), add(C2, [-30, 150 + 6 * Math.sin(s * 3)]), add(C2, [-96, 150]), add(C2, [-90, 20])])} cor={c} sombra={cs} k={K} />;
    case "curto": return <Peca d={suave([add(C2, [-66, 0]), add(C2, [-58, -60]), add(C2, [10, -82]), add(C2, [62, -44]), add(C2, [30, -46]), add(C2, [-20, -34]), add(C2, [-40, 10])])} cor={c} sombra={cs} k={K} />;
    case "capacete": return (<g>
      <Peca d={suave([add(C2, [-70, 10]), add(C2, [-66, -60]), add(C2, [0, -84]), add(C2, [62, -56]), add(C2, [70, -14]), add(C2, [20, -24]), add(C2, [-30, -10])])} cor={c} sombra={cs} k={K} />
      <Peca d={suave([add(C2, [-50, -70]), add(C2, [-20, -150]), add(C2, [30, -120]), add(C2, [10, -80])])} cor="#B8322A" sombra="#7A1E18" k={K} />
    </g>);
    case "coroa": return <Peca d={poli([add(C2, [-56, -44]), add(C2, [-60, -100]), add(C2, [-34, -70]), add(C2, [-10, -112]), add(C2, [12, -72]), add(C2, [36, -108]), add(C2, [48, -66]), add(C2, [64, -96]), add(C2, [60, -40])])} cor={c} sombra={cs} k={K} />;
    case "chifres": return (<g>
      {[-1, 1].map((sg) => <Peca key={sg} d={suave([add(C2, [sg * 20 - 6, -58]), add(C2, [sg * 50, -120]), add(C2, [sg * 86, -150]), add(C2, [sg * 60, -96]), add(C2, [sg * 30 + 10, -54])])} cor={c} sombra={cs} k={K} />)}
    </g>);
    case "gorro": return <Peca d={suave([add(C2, [-60, -34]), add(C2, [-48, -84]), add(C2, [6, -100]), add(C2, [-40, -190 + 8 * Math.sin(s * 3)]), add(C2, [-58, -176]), add(C2, [56, -62]), add(C2, [50, -40])])} cor={c} sombra={cs} k={K} />;
    case "chapeu": return (<g>
      <Peca d={elipse(add(C2, [8, -40]), 104, 19, 4)} cor={c} sombra={cs} k={K} />
      <Peca d={suave([add(C2, [-50, -44]), add(C2, [-46, -100]), add(C2, [4, -92]), add(C2, [58, -104]), add(C2, [60, -44])])} cor={c} sombra={cs} k={K} />
    </g>);
    default: return null;
  }
};
const Roupa = ({ cfg, H, S, p, s }: { cfg: Personagem; H: P; S: P; p: Pose; s: number }) => {
  const c = cfg.corRoupa, cs = escuro(c);
  switch (cfg.roupa) {
    case "folhas": return <Peca d={poli([add(H, [-46, -14]), add(H, [46, -14]), add(H, [52, 40]), add(H, [30, 26]), add(H, [16, 58]), add(H, [-2, 30]), add(H, [-20, 60]), add(H, [-34, 28]), add(H, [-54, 44])])} cor={c} sombra={cs} k={K} />;
    case "tunica": return <Peca d={suave([add(S, [-40, 4]), add(S, [36, 6]), add(H, [46, 10]), add(H, [54 + p.pf1 * 0.4, 70]), add(H, [-56 + p.pt1 * 0.4, 70]), add(H, [-44, 8])])} cor={c} sombra={cs} k={K} />;
    case "armadura": return (<g>
      <Peca d={suave([add(S, [-42, 2]), add(S, [38, 4]), add(H, [44, 6]), add(H, [40, 30]), add(H, [-42, 30]), add(H, [-46, 6])])} cor={c} sombra={cs} k={K} />
      {[-36, -12, 12, 36].map((x) => <Peca key={x} d={poli([add(H, [x - 11, 28]), add(H, [x + 11, 28]), add(H, [x + 9, 76]), add(H, [x - 9, 76])])} cor={cs} sombra={escuro(cs)} k={K} semRim />)}
      <path d={`M${S[0] - 20} ${S[1] + 30} q22 40 44 0`} stroke={claro(c)} strokeWidth={8} fill="none" />
    </g>);
    case "vestido": return <Peca d={suave([add(S, [-36, 4]), add(S, [34, 6]), add(H, [40, 0]), add(H, [86 + p.pf1 * 0.6, 190]), add(H, [-92 + p.pt1 * 0.6, 190]), add(H, [-40, 0])])} cor={c} sombra={cs} k={K} />;
    case "cauda": { const w = 10 * Math.sin(s * 3);
      return <Peca d={suave([add(S, [-36, 4]), add(S, [34, 6]), add(H, [44, 10]), add(H, [40, 150]), add(H, [70 + w, 250]), add(H, [-10 + w, 225]), add(H, [-80 + w, 260]), add(H, [-34, 150]), add(H, [-44, 10])])} cor={c} sombra={cs} k={K} />; }
    case "manto": return <Peca d={suave([add(S, [-40, 4]), add(S, [36, 6]), add(H, [44, 10]), add(H, [50 + p.pf1 * 0.4, 100]), add(H, [-60 + p.pt1 * 0.4, 100]), add(H, [-44, 8])])} cor={c} sombra={cs} k={K} />;
  }
};
const Acessorio = ({ cfg, mao, ang, s }: { cfg: Personagem; mao: P; ang: number; s: number }) => {
  if (cfg.acessorio === "nenhum" || cfg.acessorio === "escudo") return null;
  const a = ang + 90, baixo = fim(mao, a + 180, 170), cima = fim(mao, a, cfg.acessorio === "tocha" ? 120 : 260);
  const haste = <Peca d={tubo([baixo, mao, cima], [13, 13, 11], 3)} cor="#8A6234" sombra="#5A3E1E" k={K} semRim />;
  if (cfg.acessorio === "lanca") return <g>{haste}<Peca d={poli([fim(cima, a + 90, 16), fim(cima, a, 70), fim(cima, a - 90, 16)])} cor="#C9C6D8" sombra="#8C89A0" k={K} /></g>;
  if (cfg.acessorio === "tridente") return <g>{haste}
    <path d={`M${fim(cima, a + 90, 40).join(" ")} L${fim(cima, a - 90, 40).join(" ")}`} stroke={K} strokeWidth={16} strokeLinecap="round" />
    <path d={`M${fim(cima, a + 90, 40).join(" ")} L${fim(cima, a - 90, 40).join(" ")}`} stroke="#E6C15A" strokeWidth={8} strokeLinecap="round" />
    {[-36, 0, 36].map((o) => { const b0 = fim(cima, a + 90, o); return <Peca key={o} d={poli([fim(b0, a + 90, 8), fim(b0, a, o === 0 ? 74 : 56), fim(b0, a - 90, 8)])} cor="#E6C15A" sombra="#A8862E" k={K} />; })}
  </g>;
  if (cfg.acessorio === "cajado") return <g>{haste}
    <circle cx={cima[0]} cy={cima[1]} r={60} fill={cfg.aura} opacity={0.35 + 0.15 * Math.sin(s * 4)} filter="url(#brilhoG)" style={{ mixBlendMode: "screen" }} />
    <Peca d={elipse(cima, 24, 24)} cor={claro(cfg.aura)} sombra={cfg.aura} k={K} /></g>;
  return <g>{haste}<Fogo Cb={fim(cima, a, 30)} s={s} forca={0.45} cor="#FF8A2A" /></g>; // tocha
};
const BocaD = ({ C2: C0, boca, ab }: { C2: P; boca: Boca; ab: number }) => {
  const C2: P = add(C0, [6, 10]);
  if (React.useContext(Luz).sil) return null;
  if (boca === "sorriso") return <><path d={`M${C2[0] + 6} ${C2[1] + 30} q22 22 48 0 Z`} fill="#2A0C08" stroke={K} strokeWidth={4} strokeLinejoin="round" /><path d={`M${C2[0] + 12} ${C2[1] + 31} h34 v6 h-34 Z`} fill="#fff" /></>;
  if (boca === "assobio") return <ellipse cx={C2[0] + 44} cy={C2[1] + 34} rx={7} ry={8} fill="#2A0C08" stroke={K} strokeWidth={4} />;
  if (boca === "grito") return <ellipse cx={C2[0] + 36} cy={C2[1] + 38} rx={14} ry={13} fill="#2A0C08" stroke={K} strokeWidth={4} />;
  if (boca === "fala") return ab < 0.08 ? <path d={`M${C2[0] + 16} ${C2[1] + 32} q16 10 34 -2`} stroke={K} strokeWidth={4} fill="none" />
    : <g><path d={`M${C2[0] + 14} ${C2[1] + 30} Q${C2[0] + 34} ${C2[1] + 26 - 2 * ab} ${C2[0] + 54} ${C2[1] + 29} Q${C2[0] + 36} ${C2[1] + 34 + 26 * ab} ${C2[0] + 14} ${C2[1] + 30} Z`} fill="#2A0C08" stroke={K} strokeWidth={4} strokeLinejoin="round" />
      {ab > 0.45 && <ellipse cx={C2[0] + 34} cy={C2[1] + 31 + 16 * ab} rx={9} ry={4 * ab} fill="#C4473A" />}</g>;
  return <path d={`M${C2[0] + 18} ${C2[1] + 34} q14 8 30 -2`} stroke={K} strokeWidth={4} fill="none" />;
};
type Olho = "normal" | "bravo" | "fechado" | "susto";
// mão de pele com 3 dedos e polegar, na direção do antebraço (a luva do kit tinha sombra cinza fixa)
const Mao = ({ a, cor, sombra }: { a: P[]; cor: string; sombra: string }) => {
  const c = a[2], v: P = [a[2][0] - a[1][0], a[2][1] - a[1][1]], n0 = Math.hypot(v[0], v[1]) || 1, d: P = [v[0] / n0, v[1] / n0], n: P = [-d[1], d[0]];
  const pt = (u: number, w: number): P => [c[0] + d[0] * u + n[0] * w, c[1] + d[1] * u + n[1] * w];
  return (<g>
    <Peca d={tubo([pt(18, 14), pt(28, 20)], [7, 6], 2)} cor={cor} sombra={sombra} k={K} semRim />
    {[-9, 0, 9].map((w, i) => <Peca key={i} d={tubo([pt(14, w), pt(32 - Math.abs(w) * 0.3, w * 1.25)], [7, 6], 2)} cor={cor} sombra={sombra} k={K} semRim />)}
    <Peca d={elipse(pt(8, 0), 17, 15, Math.atan2(d[1], d[0]) * 57.3)} cor={cor} sombra={sombra} k={K} semRim />
  </g>);
};
// rosto (v5, estilo da referência): dois círculos brancos grandes encostados, pupila preta pequena, sobrancelha fina
const Olhos3 = ({ C2, o, mira }: { C2: P; o: Olho; iris?: string; mira: P }) => {
  const L = React.useContext(Luz), lw = L.k * 0.85;
  if (L.sil) return null; // sombra no chão: sem rosto
  return (<g>
  {([[add(C2, [20, -14]), 21, 0], [add(C2, [52, -16]), 19, 1]] as [P, number, number][]).map(([c, r0, i]) => {
    const ry = o === "susto" ? r0 * 1.1 : r0, top = c[1] - ry - 9 - (o === "susto" ? 10 : 0), dentro = i === 0 ? 1 : -1;
    const ya = o === "bravo" ? (dentro > 0 ? -4 : 9) : 2, yb = o === "bravo" ? (dentro > 0 ? 9 : -4) : 2;
    const brow = `M${c[0] - r0 * 0.8} ${top + ya} Q${c[0]} ${top - (o === "bravo" ? 0 : 6)} ${c[0] + r0 * 0.8} ${top + yb}`;
    if (o === "fechado") return <g key={i}><path d={`M${c[0] - r0} ${c[1]} Q${c[0]} ${c[1] - r0 * 0.7} ${c[0] + r0} ${c[1]}`} stroke={K} strokeWidth={lw * 1.3} fill="none" strokeLinecap="round" /></g>;
    const pr = o === "susto" ? 3.2 : 4.6, pc: P = [c[0] + mira[0] * r0 * 0.45, c[1] + mira[1] * r0 * 0.4];
    return <g key={i}>
      <ellipse cx={c[0]} cy={c[1]} rx={r0} ry={ry} fill="#FFFFFF" stroke={K} strokeWidth={lw} />
      {o === "bravo" && <path d={`M${c[0] - r0} ${c[1] - ry * 0.35 + (dentro > 0 ? -4 : 6)} L${c[0] + r0} ${c[1] - ry * 0.35 + (dentro > 0 ? 6 : -4)} L${c[0] + r0} ${c[1] - ry - 2} L${c[0] - r0} ${c[1] - ry - 2} Z`} fill={K} />}
      <circle cx={pc[0]} cy={pc[1]} r={pr} fill={K} />
      {o !== "bravo" && <path d={brow} stroke={K} strokeWidth={lw * 1.1} fill="none" strokeLinecap="round" opacity={0.9} />}
    </g>;
  })}
</g>); };
// v5: personagem de frente em 3/4, como na referência (corpo largo, dois braços e duas pernas visíveis,
// sapatões, rosto que gira com "v": -1 olha à esquerda, 1 à direita). Os ângulos da pose de perfil viram ângulos laterais.
const Frente = ({ cfg, p, s, olhos, boca, ab, fogo, mira = [0, 0], v = 0.35, bigode = false }: { cfg: Personagem; p: Pose; s: number; olhos: Olho; boca: Boca; ab: number; fogo: number; mira?: P; v?: number; bigode?: boolean }) => {
  const lk = React.useContext(Luz).k, q = PORTE[cfg.porte], m = q.magro, pl = q.pl, pele = cfg.pele, ps = escuro(pele), pss = escuro(pele, 0.55);
  const H: P = [0, -250 * pl + p.y], S = fim(H, 180 + p.t * 0.4, 150 * m), N = fim(S, 180 + p.t * 0.4, 16);
  const C: P = add(fim(N, 180 + (p.t + p.c) * 0.35, 64), [v * 10, 0]), ox = v * 12;
  const semPernas = cfg.roupa === "cauda", umaPerna = cfg.pernas === 1;
  const corTronco = cfg.roupa === "folhas" ? pele : cfg.corRoupa, roupaNoBraco = cfg.roupa === "armadura" || cfg.roupa === "manto";
  const perna = (sx: number, sobe: number): P[] => { const h = add(H, [sx, 0]), pe: P = [sx * 1.2, -sobe], dob = sx * (0.12 + Math.max(0, p.y) * 0.02);
    return [h, [(h[0] + pe[0]) / 2 + dob, (h[1] + pe[1]) / 2 - sobe * 0.4], pe]; };
  const passo = p.pf1 - p.pt1 - 12;
  const pernas: [number, number][] = umaPerna ? [[0, 0]] : [[-30 * m, Math.max(0, -passo) * 0.9], [30 * m, Math.max(0, passo) * 0.9]];
  const braco = (o: P, a1: number, a2: number): P[] => { const e = fim(o, a1, 100 * m); return [o, e, fim(e, a1 + a2, 94 * m)]; };
  const BE = braco(add(S, [-62 * m * 1.3 + ox * 0.5, 20]), -(8 + Math.abs(p.bt1) * 0.75), p.bt2);
  const BD = braco(add(S, [62 * m * 1.3 + ox * 0.5, 20]), 6 + p.bf1 * 0.75, -p.bf2 * 1.25);
  const lg = 1.3; // ombros e quadril largos: corpo "de verdade" da referência, não palito
  const tronco = suave([add(S, [-64 * m * lg + ox * 0.4, 18]), add(S, [-40 * m * lg, -8]), add(S, [40 * m * lg, -8]), add(S, [64 * m * lg + ox * 0.4, 18]),
    add(H, [50 * m * lg, -16]), add(H, [46 * m * lg, 16]), add(H, [-46 * m * lg, 16]), add(H, [-50 * m * lg, -16])]);
  const cabeca = suave([[0, -72], [42, -64], [60, -26], [58, 22], [40, 60], [0, 74], [-40, 60], [-58, 22], [-60, -26], [-42, -64]].map(([x, y]) => add(C, [x, y]) as P));
  const bracoD = <g key="bd"><Peca d={tubo(BD, [30, 26, 22])} cor={roupaNoBraco ? cfg.corRoupa : pele} sombra={roupaNoBraco ? escuro(cfg.corRoupa) : ps} k={K} /><Mao a={BD} cor={pele} sombra={ps} /></g>;
  return (<g>
    {cfg.roupa === "manto" && <Peca d={suave([add(S, [-70, 0]), add(S, [70, 0]), add(H, [110, 200]), add(H, [-110 - 10 * Math.sin(s * 4), 210])])} cor={escuro(cfg.corRoupa, 0.75)} sombra={escuro(cfg.corRoupa, 0.5)} k={K} />}
    {cfg.cabelo === "longo" && <Peca d={suave([add(C, [-66, -40]), add(C, [66, -40]), add(C, [80, 150 + 6 * Math.sin(s * 3)]), add(C, [-80, 150])])} cor={cfg.corCabelo} sombra={escuro(cfg.corCabelo)} k={K} />}
    <Peca d={tubo(BE, [29, 25, 21])} cor={roupaNoBraco ? escuro(cfg.corRoupa) : ps} sombra={pss} k={K} />
    <Mao a={BE} cor={ps} sombra={pss} />
    {!semPernas && pernas.map(([sx, sobe], i) => { const a = perna(sx, sobe), pe = a[2], tras = cfg.pes === "tras";
      return <g key={i}>
        <Peca d={tubo(a, [38, 33, 28])} cor={i === 0 && !umaPerna ? ps : pele} sombra={pss} k={K} />
        {cfg.roupa === "armadura" ? <Peca d={elipse(add(pe, [v * 14, -6]), 38, 22)} cor="#4A3322" sombra="#2E1E12" k={K} />
          : <g><Peca d={elipse(add(pe, [v * 14 + sx * 0.2, tras ? -12 : -4]), 36, 21)} cor={i === 0 && !umaPerna ? ps : pele} sombra={pss} k={K} />
            {[-1, 0, 1].map((t) => <circle key={t} cx={pe[0] + v * 14 + t * 13} cy={pe[1] + (tras ? -28 : 10)} r={6} fill={ps} stroke={K} strokeWidth={lk * 0.7} />)}</g>}
      </g>; })}
    <Peca d={tronco} cor={corTronco} sombra={escuro(corTronco)} k={K} />
    {cfg.roupa === "folhas" ? <path d={`M${S[0] - 30 + ox} ${S[1] + 50} q30 16 60 0 M${S[0] + ox} ${S[1] + 70} v40`} stroke={pss} strokeWidth={4} fill="none" opacity={0.6} />
      : <path d={`M${S[0] - 22 + ox * 1.5} ${S[1] - 4} L${S[0] + ox * 1.5} ${S[1] + 70} L${S[0] + 22 + ox * 1.5} ${S[1] - 4}`} stroke={claro(cfg.corRoupa)} strokeWidth={8} fill="none" strokeLinejoin="round" opacity={0.8} />}
    <Roupa cfg={cfg} H={H} S={S} p={p} s={s} />
    <Peca d={tubo([add(S, [ox, 4]), add(C, [v * 4, 44])], [24, 22], 2)} cor={ps} sombra={pss} k={K} semRim />
    {cfg.cabelo === "fogo" && <Cabelo cfg={cfg} C2={C} s={s} fogo={fogo} frente />}
    {v < 0.45 && <Peca d={elipse(add(C, [58 - v * 20, 8]), 11 * (1 - v), 17)} cor={pele} sombra={ps} k={K} />}
    <Peca d={cabeca} cor={pele} sombra={ps} k={K} />
    {v > -0.45 && <Peca d={elipse(add(C, [-58 - v * 4, 8]), 12 * (1 + Math.min(0, v)), 18)} cor={pele} sombra={ps} k={K} />}
    {cfg.cabelo === "gorro" ? <Peca d={suave([add(C, [-64, -38]), add(C, [-54, -84]), add(C, [-6, -106]), add(C, [44 + 6 * Math.sin(s * 3), -172]), add(C, [62, -166]), add(C, [52, -110]), add(C, [64, -66]), add(C, [66, -38]), add(C, [0, -50])])} cor={cfg.corCabelo} sombra={escuro(cfg.corCabelo)} k={K} />
      : cfg.cabelo !== "fogo" && cfg.cabelo !== "longo" && <Cabelo cfg={cfg} C2={C} s={s} fogo={fogo} />}
    {cfg.cabelo === "longo" && <Peca d={suave([add(C, [-62, -24]), add(C, [-44, -72]), add(C, [44, -72]), add(C, [62, -24]), add(C, [20, -50]), add(C, [-20, -50])])} cor={cfg.corCabelo} sombra={escuro(cfg.corCabelo)} k={K} />}
    {cfg.ciclope ? <g>
      <ellipse cx={C[0] + v * 24} cy={C[1] - 12} rx={24} ry={olhos === "fechado" ? 3 : olhos === "susto" ? 28 : 24} fill={olhos === "fechado" ? K : "#fff"} stroke={K} strokeWidth={5} />
      {olhos !== "fechado" && <circle cx={C[0] + v * 24 + mira[0] * 8} cy={C[1] - 10} r={9} fill={K} />}
    </g> : <Olhos3 C2={add(C, [v * 26 - 36, -2])} o={olhos} mira={mira} />}
    <Peca d={elipse(add(C, [v * 44, 18]), 15, 14)} cor={pele} sombra={ps} k={K} semRim />
    <BocaD C2={add(C, [v * 30 - 40, 2])} boca={boca} ab={ab} />
    {bigode && <Peca d={suave([add(C, [v * 44 - 34, 34]), add(C, [v * 44, 24]), add(C, [v * 44 + 34, 34]), add(C, [v * 44 + 20, 42]), add(C, [v * 44, 34]), add(C, [v * 44 - 20, 42])])} cor="#2A1A12" sombra="#150C08" k={K} semRim />}
    <Acessorio cfg={cfg} mao={BD[2]} ang={6 + p.bf1 * 0.75 - p.bf2 * 1.25} s={s} />
    {bracoD}
  </g>);
};

// um gesto por frase (graus a partir de "para baixo"; + aponta para a frente)
const G: Record<string, Pose> = {
  parado: POSE.parado,
  olhaPe: { ...POSE.parado, c: 26, t: 8, bf1: 25, bf2: 20 },
  riso: { ...POSE.parado, t: 12, c: 12, bf1: 35, bf2: 95, bt1: -10 },
  orgulho: { ...POSE.parado, t: -8, c: -12, bf1: 40, bf2: 150, bt1: -20, bt2: -40 },
  conta: { ...POSE.parado, t: -2, c: -4, bf1: 95, bf2: 60, bt1: 5 },
  abre: { ...POSE.parado, t: -4, c: -6, bt1: -75, bt2: -15, bf1: 80, bf2: 15, y: 4 },
  assobia: { ...POSE.parado, t: -3, c: -12, bf1: 55, bf2: 125 },
  tcharam: { ...POSE.parado, t: -6, c: -10, bt1: -140, bt2: -10, bf1: 140, bf2: 10, pt1: -18, pf1: 20 },
  aponta: { ...POSE.parado, t: 4, c: -2, bf1: 100, bf2: -8 },
  tras: { ...POSE.parado, t: -4, c: 8, bf1: -75, bf2: -15, bt1: -20 },
  bravo: { ...POSE.guarda, c: -2 },
  susto: { ...POSE.parado, t: -14, c: -10, bt1: -60, bt2: -30, bf1: 150, bf2: 40, y: -6 },
  anda: POSE.parado, some: { ...POSE.parado, t: -6, bf1: 120, bf2: 30 }, aparece: { ...POSE.parado, t: -6, c: -10, bt1: -140, bt2: -10, bf1: 140, bf2: 10, pt1: -18, pf1: 20 },
};
const H2: Record<string, Pose> = {
  agacha: { ...POSE.parado, t: 14, c: 34, y: 30, pt1: -34, pt2: 56, pf1: 26, pf2: 4, bf1: 18, bf2: 24, bt1: 8, bt2: 20 },
  coca: { ...POSE.parado, t: 4, c: -6, bf1: 150, bf2: 120 },
};
const figuraOutro = (o: string): Personagem => {
  const c = { cacador: ["#9A7A44", "#5A3E26"], pescador: ["#3E6A8A", "#C9A85A"], viajante: ["#6E6A64", "#3E3A36"], guerreiro: ["#8A3A2A", "#B08A48"] }[o] ?? ["#9A7A44", "#5A3E26"];
  return { pele: "#B97A4E", cabelo: "chapeu", corCabelo: c[1], roupa: "tunica", corRoupa: c[0], pes: "normal", porte: "adulto", acessorio: "nenhum", olhos: "#222", aura: "#fff", pernas: 2, ciclope: false } as Personagem;
};

// ---------- cenários ----------
const PAL: Record<Cenario, { ceu: [string, string, string]; chao: [string, string, string, string]; lua: string; brilho: string }> = {
  mata: { ceu: ["#16122E", "#241D48", "#3A2F66"], chao: ["#8E8656", "#5A5844", "#2E2A4A", "#15112A"], lua: "#F4E6C0", brilho: "#E9F27A" },
  mar: { ceu: ["#06101F", "#0E2A4A", "#1F5A7A"], chao: ["#C9B48A", "#8A7A5A", "#2A4A5A", "#0A1A2A"], lua: "#EAE2C8", brilho: "#9FE7FF" },
  montanha: { ceu: ["#0A0E1F", "#1E2A48", "#3A4E72"], chao: ["#8A96A8", "#4E5A70", "#2A3248", "#0E1220"], lua: "#F0E8D0", brilho: "#DDEBFF" },
  templo: { ceu: ["#120A18", "#2E1A2E", "#5A3A3A"], chao: ["#B89A6A", "#7A6244", "#3E3024", "#140E0A"], lua: "#F2D9A8", brilho: "#FFD27A" },
};
const LUA: Record<Plano, [number, number, number]> = { close: [590, 760, 340], corpo: [590, 720, 310], baixo: [560, 640, 380], geral: [760, 470, 210], dois: [800, 450, 200], outro: [300, 470, 200] };
const Ceu = ({ cam, s, pal, plano }: { cam: Cam; s: number; pal: (typeof PAL)[Cenario]; plano: Plano }) => {
  const [x0, y0, R] = LUA[plano] ?? LUA.geral, lx = x0 - cam.yaw * 3, ly = y0 + cam.pitch * 4, e = R / 220;
  return (<svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
    <defs><linearGradient id="ceuL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={pal.ceu[0]} /><stop offset="0.6" stopColor={pal.ceu[1]} /><stop offset="1" stopColor={pal.ceu[2]} /></linearGradient></defs>
    <rect width={1080} height={1920} fill="url(#ceuL)" />
    {[[180, 260, 420], [820, 180, 380], [560, 520, 520], [120, 700, 360], [960, 640, 300]].map(([x, y, w], i) => <ellipse key={`n${i}`} cx={x - cam.yaw * 4 + Math.sin(s * 0.1 + i) * 20} cy={y + cam.pitch * 6} rx={w} ry={w * 0.22} fill="#120E26" opacity={0.55} filter="url(#brilhoG)" />)}
    {[...Array(70)].map((_, i) => <circle key={i} cx={(rnd(i) * 2400 - cam.yaw * 6) % 1300 - 100} cy={rnd(i + 50) * 1100 + cam.pitch * 10} r={0.8 + rnd(i + 9) * 2} fill="#fff" opacity={(0.3 + rnd(i + 3) * 0.5) * (0.7 + 0.3 * Math.sin(s * 3 + i))} />)}
    <circle cx={lx} cy={ly} r={480 * e} fill="url(#haloL)" />
    <circle cx={lx} cy={ly} r={R} fill={pal.lua} />
    {[[-60, -40, 34], [60, 70, 24], [30, -90, 16], [-90, 60, 20], [90, -20, 12]].map(([x, y, r], k) => <circle key={k} cx={lx + x * e} cy={ly + y * e} r={r * e} fill="#FFF6DE" stroke={escuro(pal.lua, 0.9)} strokeWidth={5 * e} />)}
  </svg>);
};
const Chao = ({ pal, calor, cenario, s }: { pal: (typeof PAL)[Cenario]; calor: number; cenario: Cenario; s: number }) => (
  <div style={{ position: "absolute", left: -3000, top: -2500, width: 6000, height: 5000, transform: "translateZ(-500px) rotateX(90deg)",
    background: `radial-gradient(circle at 50% 60%, ${pal.chao[0]} 0%, ${pal.chao[0]} 8%, ${pal.chao[1]} 26%, ${pal.chao[2]} 50%, ${pal.chao[3]} 78%)` }}>
    <svg width={6000} height={5000} viewBox="-3000 -3000 6000 5000" style={{ position: "absolute", inset: 0 }}>
      {cenario === "mata" && [...Array(160)].map((_, i) => { const x = rnd(i) * 3600 - 1800, z = rnd(i + 77) * 3000 - 2200;
        return <path key={i} d={`M${x} ${z} l6 -16 l6 16 M${x + 14} ${z} l5 -12 l5 12 M${x - 10} ${z} l4 -9 l4 9`} stroke="#4A4630" strokeWidth={4} fill="none" opacity={0.7} />; })}
      {cenario === "mar" && [...Array(9)].map((_, i) => <path key={i} d={`M-3000 ${-1300 - i * 160 + Math.sin(s * 1.5 + i) * 20} q300 -40 600 0 t600 0 t600 0 t600 0 t600 0 t600 0 t600 0 t600 0 t600 0 t600 0`} stroke="#7FC4D8" strokeWidth={10} fill="none" opacity={0.35} />)}
      {cenario === "mar" && <rect x={-3000} y={-3000} width={6000} height={1700} fill="#123A5A" opacity={0.75} />}
      {cenario === "templo" && [...Array(40)].map((_, i) => <rect key={i} x={-1800 + (i % 8) * 450} y={-2200 + Math.floor(i / 8) * 450} width={440} height={440} fill="none" stroke="#2A2018" strokeWidth={6} opacity={0.5} />)}
      {cenario === "montanha" && [...Array(60)].map((_, i) => <ellipse key={i} cx={rnd(i + 5) * 3600 - 1800} cy={rnd(i + 15) * 2800 - 2200} rx={40 + rnd(i) * 60} ry={20 + rnd(i + 2) * 20} fill="#E8EEF6" opacity={0.25} />)}
      <ellipse cx={0} cy={0} rx={600} ry={420} fill="#FF8A3A" opacity={0.18 * calor} style={{ mixBlendMode: "screen" }} />
    </svg>
  </div>
);
const Arvore = ({ e = 1, v = 0 }: { e?: number; v?: number }) => (
  <g transform={`scale(${e})`}>
    <path d="M-34 0 C-30 -300 -20 -600 -16 -900 L16 -900 C20 -600 30 -300 34 0 Z" fill="#1E1838" stroke="#0E0B1E" strokeWidth={4} />
    <path d="M18 -40 C22 -300 18 -600 14 -880" stroke="#5A4C88" strokeWidth={6} fill="none" opacity={0.6} />
    {[[-150, -900, 190], [130, -960, 200], [0, -1100, 230], [-60, -780, 150], [120, -760, 140]].map(([x, y, r], i) =>
      <g key={i}><ellipse cx={x + v * 4} cy={y} rx={r} ry={r * 0.72} fill={i % 2 ? "#2A2350" : "#241E46"} />
        <ellipse cx={x + v * 4 + r * 0.12} cy={y - r * 0.1} rx={r * 0.9} ry={r * 0.6} fill="none" stroke="#5E5090" strokeWidth={8} strokeDasharray={`${r * 1.2} ${r * 3}`} opacity={0.7} /></g>)}
  </g>
);
const Pinheiro = ({ e = 1 }: { e?: number }) => (
  <g transform={`scale(${e})`}><rect x={-20} y={-140} width={40} height={140} fill="#1A1E2A" />
    {[0, 1, 2].map((i) => <path key={i} d={`M${-220 + i * 50} ${-120 - i * 260} L0 ${-460 - i * 260} L${220 - i * 50} ${-120 - i * 260} Z`} fill={i % 2 ? "#1E3248" : "#182A3E"} stroke="#0A0E1A" strokeWidth={6} />)}
    <path d="M-60 -930 L0 -1000 L60 -930 Z" fill="#E8EEF6" opacity={0.8} /></g>
);
const Rocha = ({ e = 1, cor = "#2A3248" }: { e?: number; cor?: string }) => (
  <g transform={`scale(${e})`}><path d="M-160 0 L-120 -110 L-30 -170 L80 -140 L150 -60 L170 0 Z" fill={cor} stroke="#0A0E1A" strokeWidth={6} /><path d="M-30 -170 L-10 -60 L80 -140" stroke="#0A0E1A" strokeWidth={4} fill="none" opacity={0.5} /></g>
);
const Coluna = ({ e = 1, quebrada = false }: { e?: number; quebrada?: boolean }) => (
  <g transform={`scale(${e})`}>
    <rect x={-80} y={-30} width={160} height={30} fill="#7A6244" stroke="#140E0A" strokeWidth={6} />
    <rect x={-56} y={quebrada ? -520 : -880} width={112} height={quebrada ? 490 : 850} fill="#9A7E58" stroke="#140E0A" strokeWidth={6} />
    {[-30, 0, 30].map((x) => <line key={x} x1={x} y1={quebrada ? -510 : -870} x2={x} y2={-40} stroke="#5E4A32" strokeWidth={5} />)}
    {!quebrada && <rect x={-90} y={-920} width={180} height={44} fill="#7A6244" stroke="#140E0A" strokeWidth={6} />}
    {quebrada && <path d="M-56 -520 l30 -40 l26 30 l30 -50 l26 60" fill="#9A7E58" stroke="#140E0A" strokeWidth={6} />}
  </g>
);
const Onda = ({ s, i }: { s: number; i: number }) => (
  <path d={`M-1800 ${-40 + Math.sin(s * 1.2 + i) * 18} ${[...Array(12)].map((_, k) => `q150 ${k % 2 ? 60 : -60} 300 0`).join(" ")} V80 H-1800 Z`} fill={i % 2 ? "#1F5A7A" : "#174A68"} stroke="#0A1A2A" strokeWidth={6} opacity={0.9} />
);
type Item = { x: number; z: number; el: React.ReactNode };
// faixa de mato recortada (esconde a borda do chão e dá profundidade); borda de cima pega luz da lua
const Mato = ({ w, h, cor, rim, sem }: { w: number; h: number; cor: string; rim: string; sem: number }) => {
  const n = Math.round(w / 90), pts: string[] = [];
  for (let i = 0; i <= n; i++) { const x = -w / 2 + (i * w) / n, y = -h * (0.55 + 0.45 * rnd(i + sem)); pts.push(`${x} ${y}`); }
  const topo = `M${-w / 2} 0 L${pts.map((q, i) => (i ? `Q${q.split(" ")[0]} ${Number(q.split(" ")[1]) - 40} ${q}` : q)).join(" ")} L${w / 2} 0 Z`;
  return <g><path d={topo} fill={cor} /><path d={topo} fill="none" stroke={rim} strokeWidth={6} opacity={0.55} strokeDasharray="60 90" /></g>;
};
// pedra 2.5D (como as lápides da referência): face da frente + lateral escura + topo claro, rachaduras e tufos
const Pedra25 = ({ e = 1, sem = 0, lado = 1 }: { e?: number; sem?: number; lado?: number }) => {
  const w = 150 + rnd(sem) * 90, h = 170 + rnd(sem + 1) * 160, dx = 46 * lado, dy = -26;
  const f: P[] = [[-w / 2, 0], [-w / 2 - 6, -h * 0.7], [-w * 0.3, -h], [w * 0.28, -h - 10], [w / 2, -h * 0.66], [w / 2 + 4, 0]];
  const lat = f.slice(3).concat([[w / 2 + 4 + dx, dy], [w / 2 + dx, -h * 0.66 + dy], [w * 0.28 + dx, -h - 10 + dy]] as P[]);
  const topo: P[] = [f[2], f[3], [f[3][0] + dx, f[3][1] + dy], [f[2][0] + dx, f[2][1] + dy]];
  const pl = (a: P[]) => `M${a.map((q) => q.join(" ")).join(" L")} Z`;
  return (<g transform={`scale(${e})`}>
    <path d={pl(lat)} fill="#2A2448" stroke="#0E0B1E" strokeWidth={5} strokeLinejoin="round" />
    <path d={pl(topo)} fill="#8C80B8" stroke="#0E0B1E" strokeWidth={5} strokeLinejoin="round" />
    <path d={pl(f)} fill="#5C5388" stroke="#0E0B1E" strokeWidth={6} strokeLinejoin="round" />
    <path d={`M${-w / 2 + 10} ${-h * 0.68} L${-w * 0.28} ${-h + 10} L${w * 0.26} ${-h}`} stroke="#B4A8DC" strokeWidth={7} fill="none" opacity={0.75} />
    <path d={`M${-w * 0.1} ${-h * 0.9} l14 30 l-12 26 l18 34`} stroke="#2A2448" strokeWidth={5} fill="none" />
    {[-0.4, 0.1, 0.42].map((u, i) => <path key={i} d={`M${w * u - 22} 4 l10 -34 l8 26 l8 -40 l8 36 l10 -24 l6 36 Z`} fill="#6E6A3E" stroke="#0E0B1E" strokeWidth={4} strokeLinejoin="round" />)}
  </g>);
};
// oca ao longe com luz quente na porta (equivale à capela distante da referência)
const Oca = () => (<g>
  <path d="M-260 0 Q-250 -230 0 -300 Q250 -230 260 0 Z" fill="#2A2350" stroke="#0E0B1E" strokeWidth={8} />
  {[-180, -90, 0, 90, 180].map((x) => <path key={x} d={`M${x} -10 Q${x * 0.6} -170 0 -290`} stroke="#3E3570" strokeWidth={8} fill="none" />)}
  <path d="M-50 0 Q-50 -110 0 -116 Q50 -110 50 0 Z" fill="#FFC46A" />
  <ellipse cx={0} cy={-60} rx={180} ry={140} fill="#FFB14A" opacity={0.25} filter="url(#brilhoG)" style={{ mixBlendMode: "screen" }} />
</g>);
const Moita = ({ e = 1 }: { e?: number }) => (<g transform={`scale(${e})`}>
  {[[-110, -90, 120], [0, -150, 150], [120, -100, 120], [60, -60, 100], [-60, -60, 100]].map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r} fill={i % 2 ? "#221C42" : "#1C1738"} />)}
  <path d="M-200 -120 Q-150 -260 -40 -280 Q80 -300 150 -220" fill="none" stroke="#6A5C9A" strokeWidth={8} opacity={0.55} strokeLinecap="round" />
</g>);
// o que a fala cita aparece na tela (juiz 20/12: "fala do redemoinho e da peneira, nada disso aparece")
const objetoCena = (b: Batida, s: number): Item[] => {
  const o = b.objeto ?? "nenhum";
  if (o === "nenhum") return [];
  const u = interpolate(s, [b.t, b.t + 0.35], [0, 1], { ...C, easing: Easing.out(Easing.back(2.2)) }), x = -150, z = -120;
  if (o === "pegadas") return [{ x: 0, z: 80, el: <Deitado x={-120} z={80} w={1400}>{[...Array(7)].map((_, i) => {
    const v = interpolate(s, [b.t + i * 0.16, b.t + i * 0.16 + 0.12], [0, 1], C);
    return <g key={i} transform={`translate(${-560 + i * 150} ${i % 2 ? 40 : -40}) rotate(${i % 2 ? 8 : -8}) scale(${1.5 * v})`} opacity={0.9}>
      <ellipse rx={34} ry={16} fill="#CFE0FF" filter="url(#brilho)" opacity={0.6} /><ellipse rx={30} ry={13} fill="#EAF2FF" />{[0, 1, 2, 3].map((k) => <circle key={k} cx={-40} cy={-12 + k * 8} r={5} fill="#EAF2FF" />)}</g>; })}</Deitado> }];
  const el = (() => {
    switch (o) {
      case "redemoinho": return <g transform={`scale(${u})`}>{[...Array(9)].map((_, i) => { const y = -40 - i * 70, w = 50 + i * 26, f = s * 7 + i * 0.6;
        return <ellipse key={i} cx={Math.sin(f) * 18} cy={y} rx={w} ry={16 + i * 2} fill="none" stroke={i % 2 ? "#D8DEFF" : "#9AA6E0"} strokeWidth={10} strokeDasharray={`${w * 2} ${w}`} strokeDashoffset={-s * 400} opacity={0.75} />; })}
        {[...Array(10)].map((_, i) => <circle key={i} cx={Math.sin(s * 5 + i) * (40 + i * 18)} cy={-60 - ((s * 300 + i * 70) % 640)} r={7} fill="#4E3A22" />)}</g>;
      case "fogueira": return <g transform={`scale(${u})`}><circle cy={-60} r={240} fill="#FF8A2A" opacity={0.25} filter="url(#brilhoG)" style={{ mixBlendMode: "screen" }} />
        {[-24, 24].map((a) => <Peca key={a} d={tubo([[-90, -4], [0, -14], [90, -4]], [17, 18, 16], 3)} cor="#6A4426" sombra="#3E2614" k={K} semRim />)}
        {[-46, -16, 14, 42, 0].map((x, i) => { const h = (i === 4 ? 230 : 130 + (i % 2) * 40) * (1 + 0.14 * Math.sin(s * 11 + i * 2)), w = i === 4 ? 54 : 34, sw = 10 * Math.sin(s * 7 + i);
          return <g key={i}><Peca d={suave([[x - w, -10], [x - w * 0.6, -h * 0.45], [x + sw, -h], [x + w * 0.6, -h * 0.45], [x + w, -10]])} cor="#FF8A2A" sombra="#C84A18" k={K} semRim />
            <path d={suave([[x - w * 0.45, -12], [x + sw * 0.6, -h * 0.6], [x + w * 0.45, -12]])} fill="#FFE7A6" /></g>; })}</g>;
      case "tesouro": return <g transform={`scale(${u})`}><circle cy={-120} r={200} fill="#FFD27A" opacity={0.3} filter="url(#brilhoG)" style={{ mixBlendMode: "screen" }} />
        <Peca d={poli([[-110, 0], [110, 0], [110, -110], [-110, -110]])} cor="#7A4E26" sombra="#4E3014" k={K} />
        <Peca d={suave([[-116, -110], [-110, -170], [0, -196], [110, -170], [116, -110]])} cor="#8A5A2C" sombra="#5A3818" k={K} />
        {[...Array(8)].map((_, i) => <Peca key={i} d={elipse([-80 + i * 23, -118 - (i % 3) * 10], 16, 9)} cor="#F2C24A" sombra="#B08420" k={K} semRim />)}
        {[0, 1, 2].map((i) => { const v = (s * 1.3 + i / 3) % 1; return <path key={i} d="M0 -22 L6 -6 L22 0 L6 6 L0 22 L-6 6 L-22 0 L-6 -6 Z" transform={`translate(${-70 + i * 70} ${-200 - v * 80}) scale(${Math.sin(v * Math.PI)})`} fill="#FFF4C8" />; })}</g>;
      case "peneira": return <g transform={`translate(0 ${-160 - 20 * Math.sin(s * 2)}) rotate(${-18 + 6 * Math.sin(s * 1.7)}) scale(${u})`}>
        <ellipse rx={130} ry={120} fill="#C9A060" stroke={K} strokeWidth={7} />
        {[...Array(9)].map((_, i) => <line key={i} x1={-110 + i * 27} y1={-90} x2={-110 + i * 27} y2={90} stroke="#7A5A2C" strokeWidth={6} />)}
        {[...Array(9)].map((_, i) => <line key={`h${i}`} x1={-100} y1={-100 + i * 25} x2={100} y2={-100 + i * 25} stroke="#7A5A2C" strokeWidth={6} />)}
        <ellipse rx={130} ry={120} fill="none" stroke="#8A6234" strokeWidth={22} /><ellipse rx={130} ry={120} fill="none" stroke={K} strokeWidth={6} /></g>;
      default: return null;
    }
  })();
  return [{ x, z, el: <Obj x={x} z={z} w={900} h={900} ate={10}><g transform="scale(0.72)">{el}</g></Obj> }];
};
const props3D = (cen: Cenario, s: number, topo: number, perto = false): Item[] => {
  const T0: [number, number, number][] = [[-1300, -700, 1], [-650, -330, 0.85], [1150, -650, 1.1], [800, -1100, 0.95], [-300, -1300, 1.15], [350, -1500, 1],
    [-1700, -1500, 1.2], [1700, -1300, 1.1], [-1150, 300, 0.9], [1250, 250, 0.95], [-2100, -500, 1], [2100, -700, 1], [0, -2300, 1.3]];
  const T = perto ? T0.filter(([x]) => Math.abs(x) >= 1100) : T0;
  if (cen === "mata") return [
    { x: 0, z: -2200, el: <Obj x={0} z={-2200} w={9000} h={900} ate={0}><Mato w={9000} h={700} cor="#2C2552" rim="#5A4E8A" sem={3} /></Obj> },
    { x: 0, z: -1500, el: <Obj x={0} z={-1500} w={7000} h={700} ate={0}><Mato w={7000} h={420} cor="#1E1838" rim="#6A5C9A" sem={11} /></Obj> },
    { x: 420, z: -1900, el: <Obj x={420} z={-1900} w={700} h={400} ate={0}><Oca /></Obj> },
    ...(perto ? [[-470, -240, 1.25, 1], [520, -380, 1.1, -1], [-820, -600, 1.4, 1]] : [[-560, -260, 1.1, 1], [640, -420, 1.25, -1], [-1100, -800, 1.4, 1], [1000, 120, 1.3, -1]]).map(([x, z, e, l], i) => ({ x, z, el: <Obj x={x} z={z} w={500} h={500} ate={0}><Pedra25 e={e} sem={i * 7 + 2} lado={l} /></Obj> })),
    ...(perto ? [[-520, -260, 1.2], [560, -320, 1.4]].slice(1) : [[-1100, -650, 1.2], [1300, -700, 1.4]]).map(([x, z, e]) => ({ x, z, el: <Obj x={x} z={z} w={700} h={600} ate={0}><Moita e={e} /></Obj> })),
    ...T.map(([x, z, e], i) => ({ x, z, el: <Obj x={x} z={z} w={900} h={1500} ate={0} op={1 - topo * 0.6}><Arvore e={e} v={Math.sin(s * 0.8 + i)} /></Obj> }))];
  if (cen === "montanha") return T.map(([x, z, e], i) => ({ x, z, el: <Obj x={x} z={z} w={700} h={1100} ate={0} op={1 - topo * 0.6}>{i % 3 === 0 ? <Rocha e={e * 1.6} /> : <Pinheiro e={e} />}</Obj> }));
  if (cen === "templo") return T.slice(0, 10).map(([x, z, e], i) => ({ x, z, el: <Obj x={x} z={z} w={500} h={1000} ate={0} op={1 - topo * 0.6}><Coluna e={e} quebrada={i % 3 === 1} /></Obj> }));
  return [ // mar: rochas na areia e ondas no fundo
    ...T.slice(0, 6).map(([x, z, e]) => ({ x: x * 1.2, z: Math.max(z, -800), el: <Obj x={x * 1.2} z={Math.max(z, -800)} w={500} h={300} ate={10}><Rocha e={e * 0.9} cor="#3A4A52" /></Obj> })),
    ...[-1500, -1250, -1050].map((z, i) => ({ x: 0, z, el: <Obj x={0} z={z} w={3600} h={300} ate={0}><Onda s={s} i={i} /></Obj> })),
  ];
};

// ---------- câmera ----------
const planoCam = (pl: Plano, cab: number, sg: number): Omit<ChaveCam, "t"> => {
  const k = 263 / Math.abs(cab); // a câmera do ep01 foi feita para a cabeça a 263 px do chão
  switch (pl) {
    case "close": return { tx: -10, ty: cab * 0.66, tz: 0, pitch: -6, yaw: -6 * sg, zoom: 2.8 * k };
    case "corpo": return { tx: 0, ty: cab * 0.48, tz: 0, pitch: -10, yaw: 9 * sg, zoom: 2.3 * k };
    case "geral": return { tx: -60, ty: cab * 0.5, tz: 0, pitch: 2, yaw: -9 * sg, zoom: 1.7 * k };
    case "dois": return { tx: 250, ty: cab * 0.55, tz: -80, pitch: 3, yaw: 0, zoom: 1.4 * k };
    case "outro": return { tx: 680, ty: -150, tz: -150, pitch: 3, yaw: -12, zoom: 1.9 };
    case "baixo": return { tx: 0, ty: cab * 0.45, tz: 0, pitch: -24, yaw: 7 * sg, zoom: 2.1 * k };
  }
};
const deriva = (c: Omit<ChaveCam, "t">): Omit<ChaveCam, "t"> => ({ ...c, yaw: c.yaw + 6, zoom: c.zoom * 1.07 });

// ---------- legenda e número ----------
const Legenda = ({ s, legendas }: { s: number; legendas: LendaProps["legendas"] }) => {
  const f = legendas.find(([a, z], i) => (i === 0 ? s >= 0 : s >= a) && s < z);
  if (!f) return null;
  const ws = f[2].split(" "), wi = Math.max(0, f[3].reduce((acc, t, i) => (s >= t ? i : acc), 0)), a0 = wi - (wi % 2);
  const t0 = f[3][a0] ?? f[0], pop = a0 === 0 && f[0] < 0.3 ? 1 : interpolate(s - t0, [0, 0.08], [0.9, 1], { ...C, easing: Easing.out(Easing.back(2)) });
  // referência: 1-2 palavras brancas no centro, sobre o personagem
  return <div style={{ position: "absolute", top: 1110, left: 40, width: 1000, textAlign: "center", transform: `scale(${pop})`,
    fontFamily: FONTE, fontWeight: 800, fontSize: 92, lineHeight: 1.1, color: "#fff", WebkitTextStroke: "10px #120E22", paintOrder: "stroke fill", textShadow: "0 5px 0 #120E22" }}>
    {ws.slice(a0, a0 + 2).join(" ")}</div>;
};
// ano (1000-2100) sem separador de milhar; o formato vem do valor final, não do valor no meio da contagem
const fmt = (v: number, alvo: number, lang: string) => (alvo >= 1000 && alvo <= 2100 && Number.isInteger(alvo) ? String(Math.round(v)) : Math.round(v).toLocaleString(lang === "pt" ? "pt-BR" : "en-US"));
const Numero = ({ s, b, lang }: { s: number; b: Batida; lang: string }) => {
  if (!b.numero) return null;
  const n = b.numero, de = n.de ?? (n.valor >= 1000 && n.valor <= 2100 ? n.valor - 160 : 0);
  const u = interpolate(s, [b.t, b.t + 0.9], [0, 1], { ...C, easing: Easing.out(Easing.cubic) });
  const vis = interpolate(s, [b.t, b.t + 0.15, b.t + b.d - 0.25, b.t + b.d], [0, 1, 1, 0], C);
  if (vis <= 0) return null;
  return <div style={{ position: "absolute", top: 250, left: 40, width: 1000, textAlign: "center", opacity: vis, transform: `scale(${0.85 + 0.15 * vis})` }}>
    <div style={{ fontFamily: FONTE, fontWeight: 900, fontSize: 230, color: "#E9B45A", WebkitTextStroke: "12px #06141B", paintOrder: "stroke fill", lineHeight: 1 }}>{fmt(lerp(de, n.valor, u), n.valor, lang)}</div>
    <div style={{ fontFamily: FONTE, fontWeight: 800, fontSize: 54, lineHeight: 1.15, color: "#EAD9B5", WebkitTextStroke: "7px #06141B", paintOrder: "stroke fill", marginTop: 10 }}>{n.rotulo}</div>
  </div>;
};
const COR_EFEITO: Record<Efeito, string> = { nenhum: "#fff", fogo: "#FF8A3A", brilho: "#E9F27A", fumaca: "#B8B8C8", agua: "#7FD8F0" };

// efeitos sintetizados (render/public/sfx, mesmas receitas do ep01); o loudnorm final acerta o volume total
const Sons = ({ B, fps, tot, cenario }: { B: Batida[]; fps: number; tot: number; cenario: Cenario }) => {
  const ev: [number, string, number][] = [];
  B.forEach((b, i) => {
    if (i > 0) ev.push([b.t - 0.12, "corte", 0.35]);
    if (b.numero) ev.push([b.t - 0.15, "numero", 0.6]);
    if ((b.objeto ?? "nenhum") !== "nenhum") ev.push([b.t, "pop", 0.45]);
    if (b.efeito === "fogo" || b.objeto === "fogueira") ev.push([b.t, "fogo", 0.7]);
    if (b.efeito === "brilho") ev.push([b.t, "brilho", 0.8]);
    if (b.gesto === "assobia") ev.push([b.t + 0.1, "assobio", 0.7]);
    if (b.gesto === "aparece") ev.push([b.t, "pop", 0.8], [b.t + 0.05, "susto", 0.8]);
    if (b.outro === "susto") ev.push([b.t + 0.05, "susto", 0.6]);
    if (b.gesto === "anda" || b.outro === "entra" || b.outro === "foge") for (let k = b.t + 0.2; k < b.t + b.d - 0.2; k += 0.47) ev.push([k, "passo", 0.5]);
  });
  return <>
    <Audio src={staticFile("sfx/amb_mata.mp3")} loop volume={0.5} />
    {cenario === "mata" && <Audio src={staticFile("sfx/grilo.mp3")} loop volume={0.6} />}
    {ev.filter(([t]) => t >= 0 && t < tot - 0.2).map(([t, n, v], i) => <Sequence key={i} from={Math.round(t * fps)} durationInFrames={Math.round(1.2 * fps)}><Audio src={staticFile(`sfx/${n}.mp3`)} volume={v} /></Sequence>)}
  </>;
};

export const Lenda: React.FC<LendaProps> = (props) => {
  const { batidas: B, personagem: cfg, boca, cenario } = props;
  const f = useCurrentFrame(), { fps } = useVideoConfig(), s = f / fps, TOT = props.duracao;
  const pal = PAL[cenario] ?? PAL.mata;
  const cab = alturaCabeca(cfg.porte), esc = PORTE[cfg.porte].esc;
  const iB = Math.max(0, B.reduce((acc, b, i) => (s >= b.t ? i : acc), 0)), bt = B[iB];
  const ab = Math.max(boca[f] ?? 0, 0.7 * (boca[f - 1] ?? 0), 0.4 * (boca[f - 2] ?? 0)), fala = ab > 0.08;

  // câmera: corta a cada frase, deriva dentro dela e volta ao 1º plano no fim (loop)
  const CAM: ChaveCam[] = [];
  B.forEach((b, i) => {
    const c = planoCam(b.plano, cab, i % 2 ? -1 : 1), fimB = i === B.length - 1 ? TOT - 0.45 : b.t + b.d - 0.01;
    CAM.push({ t: i === 0 ? 0 : b.t, ...c, corte: i > 0 }, { t: Math.max(b.t + 0.05, fimB), ...deriva(c) });
  });
  const c00 = planoCam(B[0].plano, cab, 1);
  CAM.push({ t: TOT - 0.08, ...c00 }, { t: TOT + 1, ...c00 });
  const surpresa = B.find((b) => b.gesto === "aparece" || b.outro === "susto");
  const punch = surpresa && s > surpresa.t ? Math.exp(-(s - surpresa.t) * 6) : 0;
  const c0 = camEm(s, CAM);
  const cam = { ...c0, tx: c0.tx + (Math.sin(s * 1.1) * 6 + Math.sin(s * 2.9) * 2) / c0.zoom, ty: c0.ty + (Math.cos(s * 1.3) * 5 + Math.sin(s * 3.3) * 2) / c0.zoom, zoom: c0.zoom * (1 + 0.08 * punch) };

  // personagem: um gesto por frase, com transição de 0,3 s; nos últimos 0,35 s volta ao gesto da 1ª frase
  const chaves: [number, Pose][] = [[0, G[B[0].gesto] ?? POSE.parado]];
  B.forEach((b, i) => { if (i > 0) chaves.push([b.t - 0.05, G[B[i - 1].gesto] ?? POSE.parado], [b.t + 0.3, G[b.gesto] ?? POSE.parado]); });
  chaves.push([TOT - 0.4, G[B[B.length - 1].gesto] ?? POSE.parado], [TOT - 0.05, G[B[0].gesto] ?? POSE.parado]);
  let pose = respira(poseEm(s, chaves), s);
  const rindo = bt.gesto === "riso";
  if (rindo) pose = { ...pose, t: pose.t + Math.sin(s * 19) * 3, y: pose.y + Math.abs(Math.sin(s * 19)) * 6 };
  let px = 0, vira = false, op = 1, pesc = 1;
  if (bt.gesto === "anda") { const u = (s - bt.t) / bt.d; px = Math.sin(u * Math.PI * 2) * 260; vira = Math.cos(u * Math.PI * 2) < 0; pose = anda(POSE.parado, s * 1.4); }
  if (bt.gesto === "some") op = interpolate(s, [bt.t + bt.d * 0.4, bt.t + bt.d * 0.85], [1, 0], C);
  if (bt.gesto === "aparece" && bt.plano === "outro") { px = 860; vira = true; }
  if (bt.gesto === "aparece") pesc = interpolate(s, [bt.t, bt.t + 0.25], [0.2, 1], { ...C, easing: Easing.out(Easing.back(2.5)) });
  // quadro 0 (o feed mostra antes do som) sempre de olhos abertos
  const pisca = (o: Olho): Olho => (f > 12 && f % 61 < 3 ? "fechado" : o);
  const olhos: Olho = bt.gesto === "bravo" ? "bravo" : bt.gesto === "susto" ? "susto" : pisca(rindo && !fala && s > 0.6 ? "fechado" : "normal");
  const semFala: Boca = bt.gesto === "assobia" ? "assobio" : bt.gesto === "susto" ? "grito" : bt.gesto === "bravo" ? "seria" : "sorriso";
  const bocaP: Boca = fala ? "fala" : semFala;
  const fogo = bt.efeito === "fogo" && s < bt.t + 0.8 ? 1.35 : 1;
  // o objeto citado fica à esquerda: o personagem olha para ele quando não há 2ª figura agindo
  const mira: P = bt.gesto === "olhaPe" ? [0.3, 0.9] : (bt.objeto ?? "nenhum") !== "nenhum" && bt.objeto !== "pegadas" ? [-0.9, 0.15] : bt.gesto === "aponta" || (bt.outro !== "nenhum" && bt.outro !== "parado") ? [0.9, 0] : [-0.15 + 0.15 * Math.sin(s * 0.7), 0.1];

  // 2ª figura (sem arma): x = 520, olha para o personagem
  let hun: { x: number; y: number; vira: boolean; p: Pose; olhos: Olho; grito: boolean } | null = null;
  if (props.outro !== "nenhum" && bt.outro !== "nenhum") {
    const u = interpolate(s, [bt.t, bt.t + bt.d * 0.75], [0, 1], C);
    if (bt.outro === "entra") hun = { x: lerp(1300, 520, u), y: 0, vira: true, p: u < 1 ? anda(POSE.parado, s * 1.05) : respira(POSE.parado, s), olhos: pisca("bravo"), grito: false };
    else if (bt.outro === "foge") hun = { x: lerp(520, 1600, u), y: 0, vira: false, p: anda(POSE.parado, s * 1.6), olhos: "susto", grito: true };
    else if (bt.outro === "procura") hun = { x: 520, y: 0, vira: true, p: respira(poseEm(s, [[bt.t, POSE.parado], [bt.t + 0.3, H2.agacha]]), s), olhos: pisca("bravo"), grito: false };
    else if (bt.outro === "susto") {
      const pulo = s > bt.t && s < bt.t + 0.45 ? Math.sin(((s - bt.t) / 0.45) * Math.PI) : 0;
      hun = { x: 520, y: -120 * pulo, vira: true, p: respira(poseEm(s, [[bt.t, POSE.salto], [bt.t + 0.45, POSE.ergue], [bt.t + 1.2, H2.coca]]), s), olhos: s > bt.t + 1.2 ? pisca("normal") : "susto", grito: s < bt.t + 1.2 };
    } else hun = { x: 520, y: 0, vira: true, p: respira(POSE.parado, s), olhos: pisca("normal"), grito: false };
  }
  const topo = 0;
  const kz = Math.max(0.6, cam.zoom * esc); // escala na tela do personagem: o traço fica ~4,6 px em qualquer plano
  const corEf = COR_EFEITO[bt.efeito] ?? "#fff";

  return (
    <AbsoluteFill style={{ background: pal.ceu[0] }}>
      <Audio src={staticFile(props.audio)} />
      {props.musica && <Audio src={staticFile(props.musica.arquivo)} volume={(fr) => (props.musica?.volume ?? 0.12) * interpolate(fr / fps, [0, 0.4, TOT - 1.2, TOT], [0, 1, 1, 0.3], C)} />}
      <Sons B={B} fps={fps} tot={TOT} cenario={cenario} />
      <Defs2 />
      <Luz.Provider value={{ sx: 9, sy: -4, rim: 9 / Math.sqrt(kz), corRim: "#FFF1CF", sil: "", k: 4.6 / kz }}>
        <Ceu cam={cam} s={s} pal={pal} plano={bt.plano} />
        <Mundo cam={cam}>
          <Chao pal={pal} calor={bt.efeito === "fogo" ? 1 : 0.4} cenario={cenario} s={s} />
          {op > 0 && <Deitado x={px} z={0} w={1400}><ellipse rx={80 * esc / 0.75} ry={34} fill="#0E0B22" opacity={0.5 * op} />
            <g transform={`scale(${(vira ? -1 : 1) * esc} ${-esc * 1.5})`} opacity={0.55 * op}><Luz.Provider value={{ sx: 0, sy: 0, rim: 0, corRim: "", sil: "#120E2A", k: 2 }}><Frente cfg={cfg} p={pose} s={s} olhos="normal" boca="seria" ab={0} fogo={fogo} /></Luz.Provider></g></Deitado>}
          {hun && <Deitado x={hun.x} z={-150} w={400}><ellipse rx={110} ry={55} fill="#000" opacity={0.42} /></Deitado>}
        </Mundo>
        <Pintor cam={cam} itens={[
          ...props3D(cenario, s, topo, ["close", "corpo", "baixo"].includes(bt.plano)),
          ...objetoCena(bt, s),
          ...[-1100, -750, -380].map((z, i) => { const x = ((s * 26 * (i + 1)) % 600) - 300; return { x: 0, z, el: <Obj x={x} z={z} w={3600} h={300} ate={0} op={0.4}>
            <g filter="url(#brilhoG)">{[-1200, -400, 400, 1200].map((ex) => <ellipse key={ex} cx={ex + rnd(ex + i) * 200} cy={-40} rx={420} ry={45} fill="#8E9CD8" opacity={0.45} />)}</g></Obj> }; }),
          { x: px, z: 0, el: <Obj x={px} z={0} w={1000} h={1300} op={op}>
            <ellipse cx={0} cy={cab * 0.6} rx={190} ry={300} fill={pal.lua} opacity={0.07} filter="url(#brilhoG)" style={{ mixBlendMode: "screen" }} />
            {bt.efeito !== "nenhum" && <circle cx={0} cy={cab / esc * 0.75 * esc} r={260} fill={cfg.aura} opacity={0.18} filter="url(#brilhoG)" style={{ mixBlendMode: "screen" }} />}
            <g transform={`scale(${(vira ? -1 : 1) * esc * pesc} ${esc * pesc})`}>
              <Frente cfg={cfg} p={pose} s={s} olhos={olhos} boca={bocaP} ab={ab} fogo={fogo} mira={mira} v={Math.max(-0.7, Math.min(0.7, 0.3 + mira[0] * 0.3))} />
            </g>
            {bt.gesto === "assobia" && !fala && [0, 1, 2].map((i) => { const u = ((s - bt.t) * 0.9 + i / 3) % 1;
              return <text key={i} x={70 + u * 160} y={cab * 1.25 - u * 160} fontSize={70} fill="#EAD9B5" stroke="#06141B" strokeWidth={4} opacity={1 - u} style={{ paintOrder: "stroke" }}>♪</text>; })}
            {bt.efeito !== "nenhum" && <Particulas s={s} t0={bt.t} t1={bt.t + Math.min(bt.d, 1.2)} x={0} y={cab * 0.9} n={45} cor={corEf} vel={bt.efeito === "fumaca" ? 90 : 240} abre={280} vida={1.2} tam={bt.efeito === "fumaca" ? 18 : 9} sem={iB + 3} />}
            {(bt.gesto === "aparece" || bt.gesto === "some") && <Particulas s={s} t0={bt.gesto === "aparece" ? bt.t : bt.t + bt.d * 0.4} t1={bt.gesto === "aparece" ? bt.t + 0.15 : bt.t + bt.d * 0.85} x={0} y={cab * 0.6} n={50} cor={cfg.aura} vel={380} abre={260} vida={0.8} tam={14} sem={iB + 9} />}
          </Obj> },
          ...(hun ? [{ x: hun.x, z: -150, el: <Obj x={hun.x} y={hun.y} z={-150} w={1000} h={1200}>
            <g transform={`scale(${hun.vira ? -0.85 : 0.85} 0.85)`}><Frente cfg={figuraOutro(props.outro)} p={hun.p} s={s} olhos={hun.olhos} boca={hun.grito ? "grito" : "seria"} ab={0} fogo={1} v={0.45} mira={[0.6, 0]} bigode /></g>
          </Obj> }] : []),
        ]} />
      </Luz.Provider>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "screen", pointerEvents: "none" }}>
        {[...Array(18)].map((_, i) => <circle key={i} cx={(rnd(i) * 1080 + Math.sin(s * 0.7 + i) * 60) % 1080} cy={700 + rnd(i + 30) * 700 + Math.cos(s * 0.9 + i * 2) * 50} r={4}
          fill={pal.brilho} opacity={0.25 + 0.5 * Math.max(0, Math.sin(s * 2 + i * 1.3))} filter="url(#brilho)" />)}
      </svg>
      <div style={{ position: "absolute", inset: 0, opacity: 0.45 }}><Vinheta /></div>
      <Grao f={f} />
      <Numero s={s} b={bt} lang={props.lang} />
      <Legenda s={s} legendas={props.legendas} />
    </AbsoluteFill>
  );
};
