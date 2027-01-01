import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring, Easing } from "remotion";
export const C = { papel: "#EFE5CF", creme: "#FBF5E6", tinta: "#1E1B22", tomate: "#E5432D", verde: "#17605A", ceu: "#A9CFD0", rosa: "#F0B7A4", azul: "#26406B", cinza: "#B9B1A0" };
export const F = { t: "BigS", s: "Serifa", o: "Outfit" };
export const Fontes = () => <style>{`@font-face{font-family:BigS;src:url(${staticFile("BigShoulders-Bold.ttf")})}@font-face{font-family:Serifa;src:url(${staticFile("YoungSerifLF-Regular.ttf")})}@font-face{font-family:Outfit;src:url(${staticFile("Outfit-Bold.ttf")})}`}</style>;
// relógio em passos: 12 desenhos por segundo (30 fps)
export const passo = (f: number) => Math.floor(f / 2.5) * 2.5;
export const usePasso = () => passo(useCurrentFrame());
export const surge = (f: number, em: number, fps = 30) => { const q = passo(f - em); return q < 0 ? 0 : spring({ frame: q + 2.5, fps, config: { damping: 11, stiffness: 190, mass: 0.7 } }); };
export const suave = (f: number, a: number, b: number, de: number, ate: number) => interpolate(f, [a, b], [de, ate], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.2, 0.8, 0.2, 1) });
export const Defs: React.FC = () => {
  const f = useCurrentFrame(); const s = Math.floor(f / 7.5) % 3;
  return <svg width={0} height={0} style={{ position: "absolute" }}><defs>
    {[["rec", 7, 8], ["recp", 4, 5]].map(([id, r, d]) => <filter key={id} id={id as string} x="-15%" y="-15%" width="130%" height="135%">
      <feMorphology in="SourceAlpha" operator="dilate" radius={r} result="d" />
      <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves={2} seed={s + 3} result="n" />
      <feDisplacementMap in="d" in2="n" scale={d} result="dd" />
      <feFlood floodColor={C.creme} /><feComposite in2="dd" operator="in" result="borda" />
      <feOffset in="dd" dx={9} dy={13} /><feGaussianBlur stdDeviation={5} /><feColorMatrix values="0 0 0 0 0.08  0 0 0 0 0.06  0 0 0 0 0.08  0 0 0 0.42 0" result="som" />
      <feMerge><feMergeNode in="som" /><feMergeNode in="borda" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>)}
    <pattern id="ret" width={12} height={12} patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx={6} cy={6} r={3.4} fill={C.tinta} /></pattern>
    <pattern id="retf" width={12} height={12} patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx={6} cy={6} r={2.1} fill={C.tinta} /></pattern>
    <pattern id="retc" width={14} height={14} patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx={7} cy={7} r={3} fill={C.creme} /></pattern>
  </defs></svg>;
};
export const Papel: React.FC<{ cor: string }> = ({ cor }) => { const i = Math.floor(useCurrentFrame() / 7.5) % 3; return <AbsoluteFill style={{ background: cor }}><Img src={staticFile(`papel${i}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", mixBlendMode: "multiply" }} /></AbsoluteFill>; };
export const Grao: React.FC = () => { const i = (Math.floor(useCurrentFrame() / 7.5) + 1) % 3; return <AbsoluteFill style={{ mixBlendMode: "multiply", opacity: 0.45, pointerEvents: "none" }}><Img src={staticFile(`papel${i}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></AbsoluteFill>; };
// peça recortada: posição do centro, escala, giro
export const Peca: React.FC<{ x: number; y: number; w: number; h: number; e?: number; g?: number; op?: number; fino?: boolean; children: React.ReactNode; origem?: string }> = ({ x, y, w, h, e = 1, g = 0, op = 1, fino, children, origem = "50% 50%" }) => e <= 0.001 ? null :
  <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: x - w / 2, top: y - h / 2, transform: `rotate(${g}deg) scale(${e})`, transformOrigin: origem, overflow: "visible", opacity: op, filter: `url(#${fino ? "recp" : "rec"})` }}>{children}</svg>;
export const Camera: React.FC<{ dur: number; de?: number; ate?: number; dx?: number; dy?: number; children: React.ReactNode }> = ({ dur, de = 1, ate = 1.06, dx = 0, dy = 0, children }) => { const f = useCurrentFrame(); const k = f / dur; const s0 = suave(f, 0, 9, 1.07, 1); return <AbsoluteFill style={{ transform: `translate(${dx * k}px,${dy * k}px) scale(${(de + (ate - de) * k) * s0})` }}>{children}</AbsoluteFill>; };
// tira de papel com texto
export const Tira: React.FC<{ x: number; y: number; txt: string; tam: number; cor?: string; fundo?: string; fonte?: string; g?: number; e?: number; esp?: number }> = ({ x, y, txt, tam, cor = C.creme, fundo = C.tinta, fonte = F.t, g = 0, e = 1, esp = 0.56 }) => { const w = txt.length * tam * esp + tam * 0.9, h = tam * 1.36; return <Peca x={x} y={y} w={w} h={h} g={g} e={e} fino><path d={`M0 ${h * 0.05} L${w * 0.985} 0 L${w} ${h * 0.96} L${w * 0.01} ${h}Z`} fill={fundo} /><text x={w / 2} y={h * 0.76} textAnchor="middle" fontFamily={fonte} fontSize={tam} fill={cor}>{txt}</text></Peca>; };
export const Carimbo: React.FC<{ x: number; y: number; txt: string; tam: number; cor?: string; f: number; em: number; g?: number }> = ({ x, y, txt, tam, cor = C.tomate, f, em, g = -9 }) => { const q = passo(f - em); if (q < 0) return null; const e = q < 2.5 ? 1.55 : q < 5 ? 0.94 : 1; const w = txt.length * tam * 0.53 + tam * 0.9, h = tam * 1.45; return <Peca x={x} y={y} w={w} h={h} g={g} e={e}><rect width={w} height={h} rx={10} fill={cor} /><rect x={12} y={12} width={w - 24} height={h - 24} rx={5} fill="none" stroke={C.creme} strokeWidth={6} /><text x={w / 2} y={h * 0.785} textAnchor="middle" fontFamily={F.t} fontSize={tam} fill={C.creme}>{txt}</text></Peca>; };
// ---------- desenhos ----------
export const Bomba: React.FC<{ letreiro?: string; valor?: string }> = ({ letreiro = "POSTO", valor = "00,00" }) => <g>
  <circle cx={190} cy={105} r={100} fill={C.tomate} /><circle cx={190} cy={105} r={78} fill={C.creme} /><path d="M190 27a78 78 0 0 1 0 156Z" fill="url(#retf)" opacity={0.28} />
  <text x={190} y={126} textAnchor="middle" fontFamily={F.t} fontSize={58} fill={C.tinta}>{letreiro}</text>
  <rect x={150} y={196} width={80} height={36} fill={C.tinta} />
  <path d="M52 230 H328 Q346 230 346 250 V800 H34 V250 Q34 230 52 230Z" fill={C.verde} /><path d="M230 230 H328 Q346 230 346 250 V800 H230Z" fill="url(#ret)" opacity={0.5} />
  <rect x={70} y={268} width={240} height={158} rx={10} fill={C.creme} /><rect x={88} y={286} width={204} height={64} fill={C.tinta} /><text x={190} y={337} textAnchor="middle" fontFamily={F.t} fontSize={56} fill={C.rosa} letterSpacing={6}>{valor}</text>
  <rect x={88} y={366} width={130} height={12} fill={C.cinza} /><rect x={88} y={390} width={90} height={12} fill={C.cinza} /><circle cx={266} cy={386} r={20} fill={C.tomate} />
  <rect x={70} y={456} width={240} height={250} rx={8} fill="none" stroke={C.creme} strokeWidth={7} opacity={0.75} /><path d="M190 500 C150 560 138 590 138 618 a52 52 0 0 0 104 0 C242 590 230 560 190 500Z" fill={C.creme} /><path d="M190 500 C230 560 242 590 242 618 a52 52 0 0 1 -52 52Z" fill="url(#retf)" opacity={0.35} />
  <rect x={14} y={796} width={352} height={44} fill={C.tinta} /><rect x={346} y={420} width={30} height={90} rx={6} fill={C.tinta} /></g>;
export const Carro: React.FC<{ roda: number }> = ({ roda }) => <g>
  <path d="M36 268 C30 200 54 176 120 164 L262 66 Q286 48 322 46 L560 44 Q606 44 636 74 L724 158 L860 178 Q918 188 922 250 L922 296 Q920 318 896 318 L60 318 Q38 316 36 268Z" fill={C.tomate} />
  <path d="M36 268 L922 250 L922 296 Q920 318 896 318 L60 318 Q38 316 36 268Z" fill="url(#ret)" opacity={0.45} />
  <path d="M276 92 Q290 78 318 77 L430 76 L430 160 L186 160Z" fill={C.ceu} /><path d="M456 76 L556 75 Q590 76 612 98 L672 160 L456 160Z" fill={C.ceu} /><path d="M300 84 L350 80 L262 160 L214 160Z M500 77 L540 77 L500 160 L462 160Z" fill={C.creme} opacity={0.6} />
  <path d="M443 60 V310" stroke={C.tinta} strokeWidth={5} opacity={0.55} /><rect x={474} y={196} width={54} height={13} rx={6} fill={C.tinta} /><rect x={390} y={196} width={40} height={13} rx={6} fill={C.tinta} />
  <circle cx={140} cy={206} r={25} fill={C.tinta} /><circle cx={140} cy={206} r={14} fill={C.cinza} />
  <path d="M868 196 Q908 200 912 236 L872 236Z" fill={C.creme} /><rect x={30} y={214} width={24} height={46} rx={6} fill="#8C1F14" /><rect x={20} y={292} width={916} height={26} rx={12} fill={C.tinta} />
  {[232, 730].map((x) => <g key={x} transform={`translate(${x} 316)`}><path d="M-98 0a98 98 0 0 1 196 0Z" fill={C.tinta} /><circle r={78} fill="#2C2830" /><circle r={46} fill={C.creme} /><g transform={`rotate(${roda})`}>{[0, 72, 144, 216, 288].map((a) => <rect key={a} x={-7} y={-42} width={14} height={34} fill={C.cinza} transform={`rotate(${a})`} />)}</g><circle r={11} fill={C.tinta} /></g>)}</g>;
export const Bico: React.FC = () => <g><path d="M10 74 L120 40 Q136 34 146 46 L152 60 L330 66 Q352 66 356 92 L340 96 Q336 86 322 86 L160 92 L132 116 L60 190 L22 168 L70 104 L20 110Z" fill={C.tinta} /><path d="M86 108 q30 34 58 4" fill="none" stroke={C.tinta} strokeWidth={12} /><rect x={150} y={56} width={24} height={40} fill={C.cinza} /></g>;
export const Frentista: React.FC<{ v?: number }> = ({ v = 0 }) => { const u = [C.verde, C.azul, C.tomate][v % 3], p = ["#8A5A3C", "#C98F68", "#5E3B28", "#E0B08C"][(v * 7) % 4]; return <g>
  <path d="M20 250 L30 132 Q34 108 66 104 L114 104 Q146 108 150 132 L160 250Z" fill={u} /><path d="M92 104 H114 Q146 108 150 132 L160 250 H92Z" fill="url(#ret)" opacity={0.35} />
  <path d="M68 104 L90 134 L112 104Z" fill={C.creme} /><rect x={104} y={152} width={34} height={20} fill={C.creme} /><rect x={76} y={84} width={28} height={28} fill={p} /><circle cx={90} cy={62} r={34} fill={p} /><path d="M54 52 Q54 18 90 18 Q126 18 126 52 L142 56 L142 64 L54 60Z" fill={u} /><rect x={76} y={28} width={28} height={16} fill={C.creme} /></g>; };
