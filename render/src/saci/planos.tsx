// Saci-Pererê v6: 25 planos. "em" = índice da palavra que abre o plano (ver palavras() em LendaV6).
import React from "react";
import type { Plano } from "../LendaV6";
import { Palco } from "../LendaV6";
import { Amb, AmbCtx, Chapeu, Chave, ESCRITOR, Gorro, K, NOITE, Pc, SACI, VIAJANTE, PoseB } from "../kit/Boneco";
import { poli, rnd, tubo } from "../kit/Toon2";
import { Ator, Brilhos, Carta, Estrela, Estrelas, Galinha, Impacto, Lua, Mato, Peneira, Poeira, Raios, Redemoinho, Velocidade } from "./coisas";

const LAMPIAO: Amb = { ...NOITE, rim: "#FFD08A", tinta: "#B0603A", forca: 0.12, sombra: "#2A1440" };
const POR: Amb = { lado: 1, rim: "#FFE2A8", sombra: "#46205A", tinta: "#E87A4A", forca: 0.12 };
const DIA: Amb = { lado: -1, rim: "#FFFBEA", sombra: "#4B3A86", tinta: "#FFFFFF", forca: 0.02 };
const Luz = ({ a, children }: { a: Amb; children: React.ReactNode }) => <AmbCtx.Provider value={a}>{children}</AmbCtx.Provider>;
type Pz = Partial<PoseB>;
// poses-base reaproveitadas
const cintura: Pz = { ex1: -26, ey1: 176, b1: 78, ex2: 26, ey2: 176, b2: -78, h1: "punho", h2: "punho" };
const vitoria: Pz = { ex1: -170, ey1: -150, b1: -34, ex2: 170, ey2: -150, b2: 34 };
const gargalha: Pz = { boca: "riso", pal: 1, pal2: 1, sob: 14, cab: -12, inc: -7 };
const alerta: Pz = { pal: 0, pal2: 0, sob: 18 };
const back = (t: number) => { const f = Math.floor(t * 30 + 0.01); return f < 0 ? 0 : [0.55, 0.95, 1.14, 1.06][f] ?? 1; }; // aparece em 3 quadros
const treme = (t: number, a: number, dur = 0.25) => (t < 0 || t > dur ? 0 : Math.sin(Math.floor(t * 30) * 2.4) * a * (1 - t / dur));

export const PLANOS_SACI: Plano[] = [
  // 1 "Eu tenho uma perna só": herói contra a lua; em "perna" salta e mostra
  { em: 0, render: ({ t, ab, quando }) => { const p = quando(3); return (
    <Palco img="clareira" t={t} foco={[540, 1200]} ceu={<g><Estrelas /><Lua y={800} r={450} /></g>} frente={<g><Mato x={-20} y={1960} e={1} /><Mato x={1110} y={1990} e={1.1} /></g>}>
      <Ator fig={SACI} t={t} x={540} y={1590} e={1.22} ab={ab} sombra={[0.05, 0.5]} ch={[[0, { ...cintura, v: 0.5, mx: 0.7, pal: 0.42, pal2: 0.42, boca: "fala", cab: 4 }], [p, { v: -0.35, mx: 0.1, my: 0.5, boca: "fala", ...alerta, y: -120, ey: 1.05, ex: 0.97, p1y: -20, ex1: -150, ey1: 10, b1: 40, ex2: 60, ey2: 215, b2: -40, h2: "aponta", cab: -8 }], [p + 0.17, { v: -0.35, mx: 0.1, my: 0.6, boca: "fala", ey: 0.94, ex: 1.05, ag: 40, ex1: -150, ey1: 60, b1: 40, ex2: 30, ey2: 210, b2: -50, h2: "aponta", cab: -4 }], [p + 0.36, { ...cintura, v: -0.45, mx: -0.2, boca: "fala", pal: 0.3, pal2: 0.3, cab: -9, inc: -4 }]]} />
      <Poeira t={t - p - 0.17} x={540} y={1590} e={0.9} />
    </Palco>); } },
  // 2 "e mesmo assim ninguém": pula na frente, o homem corre atrás com a rede
  { em: 5, render: ({ t, s }) => { const c = Math.floor(t * 12) % 2, sal = Math.abs(Math.sin(t * 9.5)), cor = (o: number): Chave[] => [[0, { v: 0.6, inc: 14, boca: "grito", ...alerta, ex1: -90, ey1: 60, ex2: 150, ey2: -110, b2: 30, h2: "punho", p1x: (c ? -150 : 60) + o, p1y: c ? -110 : 0, p2x: (c ? 120 : -60) + o, p2y: c ? 0 : -110, mx: 0.8 }]]; return (
    <Luz a={LAMPIAO}><Palco img="vila" t={t} dx={-t * 70} z={1.18} foco={[540, 1200]}>
      <Ator fig={VIAJANTE} t={t} x={-80 + t * 170} y={1430 - c * 16} e={0.78} ch={cor(0)} naMao2={<g transform="rotate(38)"><Pc d={tubo([[0, 60], [0, -330]], [16, 14], 2)} cor="#9A6B3C" w={14} rim={0} /><path d="M-90 -410 Q-60 -250 0 -170 Q70 -260 90 -410 Z" fill="#fff" opacity={0.45} stroke={K} strokeWidth={5} /><ellipse cy={-410} rx={92} ry={34} fill="none" stroke={K} strokeWidth={14} /></g>} />
      <Ator fig={SACI} t={t} x={690 + t * 60} y={1690 - sal * 230} e={1.25} sombra={null} ch={[[0, { ...vitoria, v: -0.5, mx: -0.9, boca: "maroto", pal: 0.25, pal2: 0.25, inc: 10, p1x: -110, p1y: -60, ey: 1.04 }], [0.55, { ...gargalha, ...vitoria, v: 0.4, inc: 8, p1x: -110, p1y: -60 }]]} />
      <ellipse cx={700 + t * 60} cy={1700} rx={150 - sal * 60} ry={26} fill="#1B1038" opacity={0.6} />
      <Velocidade s={s} n={7} op={0.3} />
    </Palco></Luz>); } },
  // 3 "me alcança.": o homem de cara no chão
  { em: 9, render: ({ t }) => (
    <Luz a={LAMPIAO}><Palco img="cerca" t={t} foco={[540, 1300]} z={1.1} dx={20}>
      <g transform={`translate(110 ${1650 + treme(t, 14)}) rotate(90)`}><Ator fig={VIAJANTE} t={9} x={0} y={0} e={0.95} sombra={null} costas ch={[[0, { ex1: -160, ey1: -160, b1: -30, ex2: 170, ey2: -120, b2: 30, p1x: -110, p2x: 100 }]]} /></g>
      <ellipse cx={520} cy={1748} rx={560} ry={34} fill="#1B1038" opacity={0.5} />
      <Poeira t={t} x={560} y={1740} e={1.5} n={11} />
      <Ator fig={SACI} t={t} x={650} y={1490} e={1.05} sombra={null} ch={[[0, { v: -0.4, mx: -0.7, my: 0.8, ...alerta, boca: "bico", ag: 20 }], [0.3, { ...gargalha, v: -0.3, ex1: 40, ey1: 130, b1: 90, ex2: 170, ey2: -20, b2: 40, h2: "aponta" }]]} />
    </Palco></Luz>) },
  // 4 "Eu sou o Saci-Pererê.": rosto enorme; no nome, pisca e toca o gorro
  { em: 11, render: ({ t, ab, quando }) => { const p = quando(14); return (
    <Palco img="morro" t={t} foco={[540, 900]} z={1.7} dy={-260} blur={3} push={0.035} ceu={<Lua x={760} y={620} r={520} />}>
      <Ator fig={SACI} t={t} x={510} y={2340} e={2.7} ab={ab} sombra={null} ch={[[0, { v: 0.7, mx: 1, pal: 0.5, pal2: 0.5, boca: "fala", cab: 6 }], [p, { v: -0.3, mx: 0.1, pal: 0.15, pal2: 1, boca: "maroto", cab: -10, ex2: 96, ey2: -250, b2: 80, h2: "aponta", sob: 12 }]]} />
      {t > p + 0.1 && <Estrela x={700} y={770} r={90 * back(t - p - 0.1) * Math.max(0, 1 - (t - p - 0.1) * 1.6)} s={t} />}
    </Palco>); } },
  // 5 "Em 1917": o ano cai em cima da mesa do jornal
  { em: 15, render: ({ t }) => { const b = back(t - 0.35), cai = t < 0.35 ? 0 : 1; return (
    <Luz a={LAMPIAO}><Palco img="redacao" t={t} foco={[540, 1200]}>
      <g transform={`translate(${540 + treme(t - 0.4, 14)} ${1500 + treme(t - 0.4, 18)}) rotate(-5)`}>
        <Pc d={poli([[-330, -210], [330, -210], [390, 230], [-390, 230]])} cor="#EADFC4" w={300} />
        <text x={0} y={-130} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={70} fill={K}>JORNAL</text><path d="M-300 -104 H300" stroke={K} strokeWidth={8} />
        {[...Array(7)].map((_, i) => <path key={i} d={`M-320 ${-60 + i * 38} h${230 - (i % 3) * 40} M110 ${-60 + i * 38} h${230 - (i % 2) * 50}`} stroke="#7A6A58" strokeWidth={9} />)}
        <g transform="translate(0 176) scale(.27)"><AmbCtx.Provider value={{ ...NOITE, sil: K }}><Ator fig={SACI} t={t} x={0} y={0} e={1} sombra={null} ch={[[0, cintura], [1.05, vitoria], [1.35, cintura]]} /></AmbCtx.Provider></g>
      </g>
      {cai > 0 && <g transform={`translate(540 ${800 + treme(t - 0.4, 20)}) scale(${b}) rotate(-4)`}><text textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={390} fill="#FFC23A" stroke={K} strokeWidth={34} paintOrder="stroke" strokeLinejoin="round" letterSpacing={-14}>1917</text><text textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={390} fill="none" stroke="#FFF1C9" strokeWidth={7} letterSpacing={-14}>1917</text></g>}
    </Palco></Luz>); } },
  // 6 "Monteiro Lobato": sobrancelhas primeiro
  { em: 16, render: ({ t, d }) => (
    <Luz a={LAMPIAO}><Palco img="redacao" t={t} foco={[540, 900]} z={1.35} dy={-120} blur={2} push={0.03}>
      <Ator fig={ESCRITOR} t={t} x={540} y={2070} e={1.7} sombra={null} ch={[[0, { v: -0.2, mx: 0, my: 1, pal: 0.5, pal2: 0.5, cab: 7, ex2: -60, ey2: 190, b2: -40, h2: "punho" }], [d * 0.5, { v: 0.15, mx: 0, my: 0, ...alerta, sob: 26, cab: -5, ex2: 150, ey2: -90, b2: 40, h2: "aponta" }]]}
        naMao2={<g transform="rotate(-24)"><Pc d={poli([[-9, 40], [9, 40], [9, -120], [0, -150], [-9, -120]])} cor="#2E6E8A" w={18} rim={4} k={6} /></g>} />
    </Palco></Luz>) },
  // 7 "fez uma pesquisa só sobre mim": chuva de cartas e o Saci sai do monte
  { em: 18, render: ({ t, ab, quando }) => { const p = quando(22), q = Math.floor(t * 15) / 15, monte = Math.min(1, t / Math.max(0.2, p)); return (
    <Luz a={LAMPIAO}><Palco img="redacao" t={t} foco={[540, 1200]} z={1.1}>
      {[...Array(16)].map((_, i) => { const y = ((rnd(i) * 1900 + q * 2300) % 2100) - 200; return t < p + 0.1 ? <g key={i} transform={`translate(${60 + rnd(i + 20) * 960} ${y}) rotate(${rnd(i + 5) * 360 + q * 200}) scale(1.15)`}><Carta /></g> : null; })}
      {t >= p - 0.02 && <Ator fig={SACI} t={t} x={540} y={1690} e={1.45} ab={ab} sombra={null} ch={[[p - 0.03, { y: 420, ey: 0.8 }], [p, { ...vitoria, y: -90, ey: 1.08, boca: "fala", ...alerta, v: 0.2, mx: 0 }], [p + 0.2, { ...vitoria, y: 0, boca: "fala", v: 0.2, mx: 0, ey1: -90, ey2: -90 }]]} />}
      {[...Array(34)].map((_, i) => { const c = i % 9, l = Math.floor(i / 9), v = t > p ? Math.max(0, 1 - (t - p) * 0) : 1, pula = t > p && t < p + 0.35 && l > 1 ? -Math.sin(((t - p) / 0.35) * Math.PI) * 260 * rnd(i + 3) : 0;
        return i / 34 < monte ? <g key={i} transform={`translate(${70 + c * 118 + rnd(i) * 50} ${1870 - l * 74 - rnd(i + 8) * 40 + pula}) rotate(${rnd(i + 2) * 70 - 35}) scale(${1.25 * v})`}><Carta selo={i % 3 === 0} /></g> : null; })}
    </Palco></Luz>); } },
  // 8 "Meu segredo está neste": cochicha para a câmera, confere os lados
  { em: 24, render: ({ t, ab, d }) => (
    <Luz a={LAMPIAO}><Palco img="varanda" t={t} foco={[540, 900]} z={1.25} blur={2} push={0.04}>
      <Ator fig={SACI} t={t} x={550} y={2070} e={2.0} ab={ab} sombra={null} ch={[[0, { v: -0.8, mx: -1, ...alerta, boca: "seria", inc: -4 }], [d * 0.3, { v: 0.8, mx: 1, ...alerta, boca: "seria", inc: 4 }], [d * 0.58, { v: 0.1, mx: 0, my: 0.1, pal: 0.35, pal2: 0.35, boca: "fala", inc: 6, cab: 7, ex1: -58, ey1: -104, b1: -56, h1: "aberta" }]]} />
    </Palco></Luz>) },
  // 9 "gorro vermelho.": o gorro vira relíquia
  { em: 28, render: ({ t, s }) => (
    <Palco img="clareira" t={t} foco={[540, 800]} z={1.3} blur={6} push={0.05} ceu={<g><rect x={-200} y={-200} width={1500} height={2400} fill="#3A0F2A" opacity={0.75} /><g transform="translate(540 800)"><Raios s={s} op={0.4} /></g></g>}>
      <Brilhos /><circle cx={540} cy={760} r={400} fill="#FFB84A" opacity={0.5} filter="url(#b30)" />
      <g transform={`translate(${520} ${960}) scale(${2.5 * back(t)}) rotate(${treme(t, 10)})`}><Gorro cor="#F0322A" sw={30 * Math.exp(-5 * t) * Math.cos(t * 22)} /></g>
      {[[210, 620, 60], [880, 520, 80], [820, 1180, 50], [250, 1200, 44]].map(([x, y, r], i) => <Estrela key={i} x={x} y={y} r={r * back(t - 0.12 - i * 0.12)} s={t} />)}
      <Ator fig={SACI} t={t} x={540} y={2520} e={2} sombra={null} semChapeu ch={[[0, { v: 0, ...alerta, my: -1, mx: 0, boca: "riso", ex1: -120, ey1: -190, b1: -40, ex2: 120, ey2: -190, b2: 40 }]]} />
    </Palco>) },
  // 10 "Eu viajo dentro dos": agacha, salta e vira giro
  { em: 30, render: ({ t, s, ab, d }) => { const a = d * 0.52, g = d * 0.74; return (
    <Palco img="capim" t={t} foco={[540, 1300]} z={1.05} ceu={<Lua x={300} y={560} r={230} />}>
      {t < g ? <Ator fig={SACI} t={t} x={540} y={1600} e={1.25} ab={ab} ch={[[0, { ...cintura, v: 0.3, mx: 0, boca: "fala", pal: 0.3, pal2: 0.3 }], [a - 0.3, { v: 0.2, mx: 0, my: -0.8, ag: 95, ey: 0.82, ex: 1.12, boca: "maroto", ex1: -150, ey1: 130, ex2: 150, ey2: 130 }], [a, { ...vitoria, y: -330, ey: 1.2, ex: 0.88, v: 0.1, my: -1, ...alerta, boca: "riso", p1y: 40 }]]} />
        : (<g transform="translate(540 1640)"><g opacity={0.9}><Redemoinho s={s} atras h={860 * back(t - g)} /></g><Redemoinho s={s} h={860 * back(t - g)} /></g>)}
      <Poeira t={t - a} x={540} y={1600} e={1.3} /><Poeira t={t - g} x={540} y={1640} e={1.8} n={12} />
      {t > g && <Velocidade s={s} op={0.4} />}
    </Palco>); } },
  // 11 "redemoinhos de vento.": passa pelo terreiro de dia levando galinha e lençol
  { em: 34, render: ({ t, s, d }) => { const u = t / d, x = 250 + u * 560, q = Math.floor(s * 15) / 15; return (
    <Luz a={DIA}><Palco img="terreiro" t={t} foco={[540, 1200]}>
      <g transform={`translate(${x} 1640)`}>
        <ellipse rx={190} ry={30} fill="#5A2A3A" opacity={0.45} />
        <Redemoinho s={s} atras h={1050} larg={370} cor="#FFF6E4" escuro="#C79C74" />
        <g transform={`translate(${Math.sin(q * 9) * 40} ${-560})`}><Ator fig={SACI} t={t} x={0} y={330} e={1.0} sombra={null} ch={[[0, { ...vitoria, v: 0.6, boca: "riso", ...alerta }], [d * 0.45, { ...gargalha, ...vitoria, v: -0.5, inc: 10 }]]} /></g>
        <g opacity={0.92}><Redemoinho s={s} h={520} larg={250} cor="#F7E2C2" /></g>
        <g transform={`translate(${Math.cos(q * 7) * 420} ${-1130 + Math.sin(q * 7) * 70}) rotate(${q * 260}) scale(.72)`}><Galinha susto /></g>
        <g transform={`translate(${Math.cos(q * 7 + 2.6) * 430} ${-260 + Math.sin(q * 7 + 2) * 60}) rotate(${q * 140})`}><Pc d={poli([[-130, -90], [120, -110], [140, 90], [20, 60], [-110, 110]])} cor="#FFFFFF" w={120} /></g>
      </g>
      <Velocidade s={s} n={8} op={0.5} />
    </Palco></Luz>); } },
  // 12 "Aí um viajante quis": para na estrada e tem a ideia
  { em: 37, render: ({ t, d }) => { const c = Math.floor(t * 8) % 2, an = d * 0.55; return (
    <Luz a={POR}><Palco img="estrada" t={t} foco={[540, 1200]} frente={<Mato x={1090} y={2000} e={1} cor="#3A1838" />}>
      <Ator fig={VIAJANTE} t={t} x={180 + Math.min(1, t / an) * 360} y={1640 - (t < an ? c * 14 : 0)} e={1.12} sombra={[0.55, 0.3]} ch={[[0, { v: 0.6, mx: 0.6, boca: "bico", p1x: c ? -110 : 40, p1y: c ? -50 : 0, p2x: c ? 90 : -40, p2y: c ? 0 : -50, ex1: c ? -90 : 20, ex2: c ? 90 : -10 }], [an, { v: -0.4, mx: -0.9, ...alerta, boca: "bico", ex2: 130, ey2: -170, b2: 40, h2: "aponta" }], [an + 0.3, { v: 0.15, mx: 0, raiva: 0.8, pal: 0.4, pal2: 0.4, boca: "maroto", ex1: 70, ey1: 90, b1: 70, ex2: -70, ey2: 90, b2: -70, h1: "punho", h2: "punho", cab: 5 }]]} />
      {t > an && t < an + 0.32 && <g transform={`translate(${740} ${470}) scale(${back(t - an)})`}><text fontFamily="Poppins" fontWeight={900} fontSize={260} fill="#FFC23A" stroke={K} strokeWidth={26} paintOrder="stroke">!</text></g>}
    </Palco></Luz>); } },
  // 13 "me pegar com uma peneira.": espia da árvore e saca a peneira na cara da câmera
  { em: 41, render: ({ t, quando }) => { const p = quando(45); return (
    <Palco img="mata" t={t} foco={[540, 1000]} frente={<Mato x={60} y={1990} e={1.25} />}>
      <Ator fig={VIAJANTE} t={t} x={t < p ? 560 : 500} y={1760} e={1.35} ch={[[0, { x: 150, v: -0.7, mx: -1, pal: 0.3, pal2: 0.3, raiva: 0.6, boca: "seria", inc: -10, ex1: -40, ey1: 100, b1: 50 }], [p * 0.45, { x: 120, v: 0.7, mx: 1, ...alerta, boca: "seria", inc: -14 }], [p, { v: 0, mx: 0, raiva: 1, pal: 0.3, pal2: 0.3, boca: "maroto", ex1: -150, ey1: -60, b1: -30, ex2: 60, ey2: 150, b2: -60, ey: 1.04 }]]} />
      {t < p && <path d="M700 -100 Q660 900 600 1960 H1200 V-100 Z" fill="#1B2542" stroke="#0E0822" strokeWidth={12} />}
      {t < p && <path d="M800 -100 Q770 500 742 1960 M900 -100 Q880 420 890 900 T850 1960 M1000 -100 Q1010 700 980 1960 M860 620 q60 -70 110 10 q-20 90 -80 80 q-50 -20 -30 -90" stroke="#0F1630" strokeWidth={14} fill="none" strokeLinecap="round" />}
      {t < p && <path d="M716 -100 Q680 900 624 1960" stroke="#7FA0D8" strokeWidth={14} fill="none" opacity={0.7} />}
      {t >= p && <g transform={`translate(${730} ${1390}) scale(${back(t - p) * (1 + (t - p) * 0.12)}) rotate(${-14 + treme(t - p, 9)})`}><Peneira r={330} /></g>}
    </Palco>); } },
  // 14 "Ele jogou a peneira": arma e lança para a câmera
  { em: 46, render: ({ t, s, d }) => { const p = d * 0.45, u = Math.max(0, (t - p) / (d - p)); return (
    <Luz a={POR}><Palco img="estrada" t={t} foco={[540, 1000]} z={1.15} push={0.05}>
      <Ator fig={VIAJANTE} t={t} x={520} y={1660} e={1.15} sombra={[0.55, 0.3]} ch={[[0, { v: -0.6, inc: -20, mx: 0.8, raiva: 1, pal: 0.2, pal2: 0.2, boca: "seria", ex1: -190, ey1: -120, b1: -30, h1: "punho", ex2: 150, ey2: 40, p1x: -140, p2x: 90, p2y: -70 }], [p, { v: 0.4, inc: 24, mx: 0.6, raiva: 1, pal: 0, pal2: 0, boca: "grito", ex1: 200, ey1: 40, b1: 30, ex2: -120, ey2: 160, p1x: -150, p2x: 190, ey: 1.05 }]]} naMao1={t < p ? <Peneira r={130} /> : undefined} />
      {t >= p && <g transform={`translate(${620 - u * 80} ${1050 - Math.sin(u * 3) * 260 + u * 120}) scale(${0.6 + u * u * 5} ${(0.6 + u * u * 5) * (0.55 + 0.45 * Math.abs(Math.cos(t * 14)))}) rotate(${t * 500})`}><Peneira r={150} /></g>}
      {t >= p && <Velocidade s={s} n={12} op={0.45} />}
    </Palco></Luz>); } },
  // 15 "no redemoinho,": tampa o redemoinho; 2 quadros de impacto
  { em: 50, render: ({ t, s, quando }) => { const p = quando(51), cena = (<g>
      <g transform={`translate(${540 + treme(t - p, 26)} 1660)`}><g opacity={0.95}><Redemoinho s={s} atras h={t < p ? 900 : 900 - 640 * Math.min(1, (t - p) * 9)} /></g><Redemoinho s={s} h={t < p ? 900 : 900 - 640 * Math.min(1, (t - p) * 9)} /></g>
      <g transform={`translate(540 ${t < p ? lerpc(-300, 640, t / p) : 1330 + treme(t - p, 24)}) scale(1.1 ${t < p ? 0.4 : 0.34})`}><Peneira r={360} /></g></g>); return t >= p && t < p + 0.07
      ? <Palco t={t}><Impacto>{cena}</Impacto></Palco>
      : (<Palco img="rio" t={t} foco={[540, 1300]} ceu={<Lua x={330} y={700} r={215} />}>{cena}<Poeira t={t - p - 0.05} x={540} y={1660} e={1.6} n={11} /></Palco>); } },
  // 16 "e eu sumi.": levanta a peneira e não há nada
  { em: 52, render: ({ t, quando }) => { const p = quando(54) - 0.1; return (
    <Palco img="rio" t={t} foco={[540, 1300]} z={1.15} push={0.04} ceu={<Lua x={290} y={640} r={215} />}>
      <Ator fig={VIAJANTE} t={t} x={420} y={1650} e={1.12} ch={[[0, { v: 0.5, mx: 0.5, my: 1, ag: 80, inc: 15, boca: "maroto", raiva: 0.7, pal: 0.3, pal2: 0.3, ex2: 230, ey2: 250, b2: -10, ex1: 60, ey1: 210, h2: "punho" }], [p, { v: 0.3, mx: 0.8, my: 0.9, ag: 70, inc: 8, ...alerta, sob: 30, boca: "triste", ex2: 250, ey2: 10, b2: 30, h2: "punho", ex1: -120, ey1: 120 }]]} />
      <g transform={t < p ? "translate(760 1590) scale(1 .36)" : `translate(860 ${1130 + treme(t - p, 14)}) rotate(24) scale(1 .8)`}><Peneira r={230} /></g>
      {t > p && <g><ellipse cx={740} cy={1650} rx={180} ry={34} fill="#1B1038" opacity={0.5} />{[0, 1, 2].map((i) => <path key={i} d="M0 -46 V46" transform={`translate(740 1560) rotate(${-50 + i * 50}) translate(0 -80)`} stroke="#FFF1C9" strokeWidth={12} strokeLinecap="round" />)}</g>}
      <Poeira t={t - p} x={740} y={1650} e={0.8} />
    </Palco>); } },
  // 17 "Apareci atrás dele": o Saci sobe por trás; o homem sente
  { em: 55, render: ({ t, quando }) => { const p = quando(56) - 0.05; return (
    <Palco img="mata" t={t} foco={[540, 900]} z={1.2} blur={2} push={0.045}>
      <Ator fig={SACI} t={t} x={800} y={1950} e={1.62} sombra={null} ch={[[0, { y: 700 }], [p, { v: -0.6, mx: -0.7, my: 0.3, pal: 0.35, pal2: 0.35, boca: "maroto", y: -150, inc: -8, cab: -6 }]]} />
      <Ator fig={VIAJANTE} t={t} x={350} y={2150} e={1.62} sombra={null} ch={[[0, { v: -0.4, mx: -0.6, boca: "triste", sob: 10, ex1: -110, ey1: 90, ex2: 60, ey2: 150 }], [p + 0.3, { v: 0.1, mx: 1, ...alerta, sob: 28, boca: "tremida", ex1: 70, ey1: 120, b1: 60, ex2: -70, ey2: 120, b2: -60, h1: "punho", h2: "punho", ey: 1.05, ex: 0.95 }]]} />
    </Palco>); } },
  // 18 "e escondi o chapéu": arranca o chapéu
  { em: 58, render: ({ t, quando }) => { const p = quando(59); return (
    <Palco img="mata" t={t} foco={[500, 900]} z={1.1} push={0.03}>
      <Ator fig={VIAJANTE} t={t} x={310} y={1690} e={1.2} semChapeu={t >= p} ch={[[0, { v: 0.2, mx: 1, ...alerta, boca: "tremida" }], [p, { v: -0.2, mx: 0, my: -1, ...alerta, sob: 34, boca: "grito", ex1: 30, ey1: -330, b1: -80, ex2: -30, ey2: -330, b2: 80, ey: 1.06, ex: 0.95 }], [p + 0.22, { v: -0.2, mx: 0, my: -1, ...alerta, sob: 34, boca: "grito", ex1: 30, ey1: -330, b1: -80, ex2: -30, ey2: -330, b2: 80 }]]} />
      <Ator fig={SACI} t={t} x={790} y={1690} e={1.2} ch={[[0, { v: -0.6, mx: -0.9, boca: "maroto", ex1: -160, ey1: -190, b1: -30, h1: "punho", y: -40 }], [p, { ...gargalha, v: 0.4, ex1: 60, ey1: -350, b1: -96, h1: "punho", ex2: 120, ey2: 100, y: -140, ey: 1.05 }], [p + 0.2, { ...gargalha, v: 0.4, ex1: 60, ey1: -350, b1: -96, h1: "punho", ex2: 60, ey2: 130, b2: -70 }]]} naMao1={t >= p ? <g transform="translate(30 20) rotate(-12) scale(.95)"><Chapeu cor={VIAJANTE.chapeu} /></g> : undefined} />
    </Palco>); } },
  // 19 "dele.": a galinha agora usa o chapéu
  { em: 62, render: ({ t }) => (
    <Luz a={LAMPIAO}><Palco img="galinheiro" t={t} foco={[560, 900]} push={0.05} z={1.05}>
      <g transform={`translate(520 1230) scale(${1.9} ${1.9 * (1 + treme(t, 0.05))})`}><Galinha /><g transform="translate(98 -196) rotate(9) scale(.62)"><Chapeu cor={VIAJANTE.chapeu} /></g></g>
    </Palco></Luz>) },
  // 20 "Dizem que quem rouba meu gorro": mão se aproxima do Saci dormindo
  { em: 63, render: ({ t, d }) => { const u = Math.min(1, t / (d * 0.75)), ac = d * 0.8; return (
    <Luz a={LAMPIAO}><Palco img="varanda" t={t} foco={[560, 1000]} push={0.04} z={1.1}>
      <Ator fig={SACI} t={t} x={640} y={1690} e={1.45} ch={[[0, { v: 0.3, pal: 1, pal2: 1, boca: "bico", cab: 14, ex1: 110, ey1: 110, b1: 60, ex2: -90, ey2: 120, b2: -60, h1: "punho", h2: "punho", ag: 60 }], [ac, { v: -0.6, pal: 1, pal2: 0, mx: -1, my: -0.4, boca: "seria", cab: 4, ex1: 110, ey1: 110, b1: 60, ex2: -90, ey2: 120, b2: -60, h1: "punho", h2: "punho", ag: 60 }]]} />
      {t < ac && [0, 1].map((i) => <text key={i} x={820 + i * 70} y={760 - i * 110 - ((t * 90) % 60)} fontFamily="Poppins" fontWeight={900} fontSize={90 + i * 30} fill="#fff" stroke={K} strokeWidth={14} paintOrder="stroke">z</text>)}
      <g transform={`translate(${-40 + (t < ac ? Math.floor(u * 6) / 6 : 0.9) * 480} ${640 + (t >= ac ? treme(t - ac, 16, 1) : 0)})`}><Pc d={tubo([[-700, -120], [-300, -50], [0, 0]], [110, 104, 92])} cor={VIAJANTE.corpo} w={100} /><Pc d={tubo([[-30, -4], [20, 4]], [104, 104], 2)} cor={VIAJANTE.camisa} w={90} rim={0} />
        {[-34, -6, 22].map((g) => <Pc key={g} d={tubo([[60, 6], [60 + Math.cos(g / 57) * 120, 6 + Math.sin(g / 57) * 120]], [38, 32], 3)} cor={VIAJANTE.pele} w={30} rim={0} k={7} />)}<Pc d={tubo([[60, 20], [110, 100]], [36, 30], 3)} cor={VIAJANTE.pele} w={30} rim={0} k={7} /><circle cx={66} cy={8} r={50} fill={VIAJANTE.pele} stroke={K} strokeWidth={8} /></g>
    </Palco></Luz>); } },
  // 21 "ganha um desejo.": sonha com ouro
  { em: 69, render: ({ t, s, quando }) => { const p = quando(71); return (
    <Luz a={{ ...LAMPIAO, rim: "#FFE59A" }}><Palco img="clareira" t={t} foco={[540, 900]} z={1.3} blur={5} push={0.05} ceu={<g><rect x={-200} y={-200} width={1500} height={2400} fill="#5A2A10" opacity={0.6} /><g transform="translate(540 760)"><Raios s={s} op={t > p ? 0.55 : 0.2} /></g><Brilhos /><circle cx={540} cy={t < p ? 1180 : 400} r={330} fill="#FFC64A" opacity={0.6} filter="url(#b30)" /></g>}>
      <Ator fig={VIAJANTE} t={t} x={540} y={2090} e={1.5} semChapeu sombra={null} ch={[[0, { v: 0, mx: 0, boca: "maroto", pal: 0.3, pal2: 0.3, ex1: 30, ey1: 90, b1: 60, ex2: -30, ey2: 90, b2: -60, my: 1 }], [p, { v: 0, mx: 0, my: -1, ...alerta, sob: 34, boca: "riso", ex1: -130, ey1: -270, b1: -50, ex2: 130, ey2: -270, b2: 50, ey: 1.04 }]]} />
      <g transform={`translate(540 ${t < p ? 1300 : 440}) scale(${t < p ? 0.8 : 1.15 * back(t - p)})`}><Gorro cor={SACI.chapeu} /></g>
      {t > p && [...Array(18)].map((_, i) => { const u = t - p, a = rnd(i) * 6.28, v = 700 + rnd(i + 4) * 700; return <g key={i} transform={`translate(${540 + Math.cos(a) * (230 + v * u)} ${420 + Math.sin(a) * (230 + v * u) + 900 * u * u}) rotate(${i * 40 + u * 400})`}><Pc d={poli([...Array(12)].map((_, k) => [Math.cos(k / 1.91) * 38, Math.sin(k / 1.91) * 38]))} cor="#FFC93A" w={50} rim={5} k={7} /></g>; })}
    </Palco></Luz>); } },
  // 22 "Mas ninguém nunca conseguiu.": monte de gente caída, Saci no topo
  { em: 72, render: ({ t, quando }) => { const p = quando(75); return (
    <Palco img="morro" t={t} foco={[540, 1100]} z={1.05} ceu={<g><Estrelas /><Lua x={540} y={760} r={430} /></g>} push={0.03}>
      <ellipse cx={540} cy={1740} rx={560} ry={60} fill="#1B1038" opacity={0.6} />
      {([[210, 1700, 82, "#4F7A78"], [850, 1690, -78, "#8A4A4A"], [360, 1590, 96, "#6A5A9A"], [730, 1580, -98, "#7A6A3A"], [540, 1500, 88, "#4F7A78"]] as const).map(([x, y, r, c], i) => <g key={i} transform={`translate(${x + (r > 0 ? -250 : 250)} ${y}) rotate(${r})`}><Ator fig={{ ...VIAJANTE, corpo: c, cabelo: i % 2 ? "#8A5A2A" : "#3A241C" }} t={9} x={0} y={0} e={0.72} sombra={null} semChapeu={i % 2 === 0} ch={[[0, { v: i % 2 ? 0.4 : -0.4, pal: i % 3 ? 1 : 0.4, pal2: i % 3 ? 1 : 0.4, boca: "tremida", ex1: -160, ey1: -60, ex2: 150, ey2: -100 }]]} /></g>)}
      <Ator fig={SACI} t={t} x={540} y={1410} e={1.12} sombra={null} ch={[[0, { ...cintura, v: 0.5, mx: 0.8, pal: 0.45, pal2: 0.45, boca: "seria" }], [p * 0.5, { v: -0.5, mx: -0.2, pal: 0.3, pal2: 0.3, boca: "seria", ex2: 90, ey2: -110, b2: 60, h2: "aponta", ex1: -26, ey1: 176, b1: 78, h1: "punho", cab: -6 }], [p, { ...gargalha, ...vitoria, y: -60, ey: 1.06, v: 0.2 }], [p + 0.2, { ...gargalha, v: 0.2, ex1: 60, ey1: 120, b1: 90, ex2: -60, ey2: 120, b2: -90 }]]} />
    </Palco>); } },
  // 23 "Então, se um redemoinho passar": rua de hoje, ele vem vindo
  { em: 76, render: ({ t, s, d }) => { const u = t / d, e = 0.16 + Math.pow(u, 2.2) * 1.05; return (
    <Luz a={POR}><Palco img="rua" t={t} foco={[540, 1050]} push={0.035}>
      <g transform={`translate(${540 + Math.sin(t * 3) * 50} ${1190 + u * u * 520}) scale(${e})`}><ellipse rx={200} ry={34} fill="#46205A" opacity={0.5} /><Redemoinho s={s} atras h={1050} larg={340} escuro="#B9835A" /><Redemoinho s={s} h={1050} larg={340} cor="#FFEBC8" />
        {t > d * 0.4 && [-1, 1].map((l) => <g key={l} transform={`translate(${l * 58 + Math.sin(Math.floor(s * 15) / 15 * 9) * 20} -640)`}><circle r={44} fill="#FFFDF6" stroke={K} strokeWidth={10} /><circle cy={6} r={19} fill={K} /><path d={`M${-l * -48} -52 L${-l * 48} -22`} stroke={K} strokeWidth={18} strokeLinecap="round" /></g>)}</g>
      {u > 0.6 && <Velocidade s={s} n={9} op={0.4} />}
    </Palco></Luz>); } },
  // 24 "por você,": sai de dentro e aponta para quem assiste
  { em: 81, render: ({ t, ab }) => (
    <Luz a={POR}><Palco img="rua" t={t} foco={[540, 900]} z={1.4} blur={4} push={0.05}>
      <Ator fig={SACI} t={t + 0.04} x={540} y={1990} e={2.05} ab={ab} sombra={null} semBraco2 ch={[[0, { y: 300, ey: 0.8 }], [0.05, { v: 0, mx: 0, my: 0, ...alerta, boca: "fala", inc: 5, ex1: -80, ey1: 150, b1: 60, cab: 5 }]]} />
      {t > 0.04 && <g><Pc d={tubo([[694, 1100], [760, 1210], [800, 1310]], [96, 128, 170])} cor={SACI.pele} w={120} /><g transform={`translate(810 1320) scale(${back(t - 0.05) * 1.7})`}><circle r={92} fill="#7E4B34" stroke={K} strokeWidth={6} />
        {[-60, -20, 20, 60].map((x) => <Pc key={x} d={tubo([[x, 20], [x * 1.02, 78]], [40, 38], 2)} cor={SACI.pele} w={34} rim={0} k={6} />)}<Pc d={tubo([[-74, 34], [-96, -40]], [40, 34], 2)} cor={SACI.pele} w={30} rim={0} k={6} /><Pc d={dedoFrente} cor={SACI.pele} w={80} k={6} /><ellipse cx={8} cy={-40} rx={22} ry={16} fill="#D9A078" opacity={0.7} /></g></g>}
    </Palco></Luz>) },
  // 25 "segura bem o chapéu...": já está com ele; o chapéu voa na câmera e fecha o ciclo
  { em: 83, render: ({ t, ab, d, quando }) => { const p = quando(86), z = d - 0.3, u = Math.max(0, (t - z) / 0.3); return (
    <Palco img="morro" t={t} foco={[540, 1000]} ceu={<g><Estrelas /><Lua y={800} r={450} /></g>}>
      <Ator fig={SACI} t={t} x={540} y={1800} e={1.55} ab={ab} sombra={[0.05, 0.4]} ch={[[0, { ...cintura, v: 0.4, mx: 0.2, boca: "fala", pal: 0.3, pal2: 0.3, cab: 4 }], [p, { v: -0.25, mx: 0, boca: "fala", pal: 0.4, pal2: 0.4, cab: -7, ex2: 150, ey2: -330, b2: 100, h2: "punho", ex1: -26, ey1: 176, b1: 78, h1: "punho" }], [p + 0.55, { v: -0.25, mx: 0, boca: "maroto", pal: 0.15, pal2: 1, sob: 10, cab: -10, ex2: 150, ey2: -330, b2: 100, h2: "punho", ex1: -26, ey1: 176, b1: 78, h1: "punho" }], [z, { v: 0, mx: 0, boca: "riso", ...alerta, ex2: 190, ey2: -60, b2: 30, inc: 8 }]]}
        naMao2={t >= p && t < z ? <g transform="translate(-222 84) rotate(-5) scale(1.06)"><Chapeu cor={VIAJANTE.chapeu} /></g> : undefined} />
      {u > 0 && <g transform={`translate(${540 + (1 - u) * 160} ${720 + u * 600}) rotate(${u * 200}) scale(${1 + u * u * 11})`}><Chapeu cor={VIAJANTE.chapeu} /></g>}
    </Palco>); } },
];
function lerpc(a: number, b: number, u: number) { const v = Math.max(0, Math.min(1, u)); return a + (b - a) * v * v; }
// dedo apontado de frente (encurtado): ponta em primeiro plano
const dedoFrente = "M-50 -10 A50 56 0 1 1 50 -10 A50 56 0 1 1 -50 -10 Z";


export const SONS_SACI = (w: (n: number) => number): [number, string, number][] => [
  [w(3), "pop", 0.5], [w(3) + 0.17, "passo", 0.9], [w(9), "passo", 1], [w(14), "brilho", 0.5], [w(15) + 0.33, "numero", 0.9], [w(16) + 0.45, "pop", 0.4],
  [w(18), "corte", 0.4], [w(20), "corte", 0.4], [w(22), "pop", 0.8], [w(28), "brilho", 0.9], [w(30) + 0.62, "assobio", 0.5], [w(34), "susto", 0.35], [w(39), "pop", 0.6],
  [w(45), "numero", 0.6], [w(47), "corte", 0.6], [w(51), "numero", 1], [w(54), "pop", 0.6], [w(56), "susto", 0.7], [w(59), "pop", 0.8], [w(62), "numero", 0.35], [w(68), "susto", 0.4],
  [w(71), "brilho", 0.9], [w(75), "pop", 0.6], [w(79), "assobio", 0.35], [w(81), "susto", 0.6], [w(86), "pop", 0.5],
];
