// Lenda no estilo aprovado do Saci v6, mas dirigida por dados: fabrica/orbita.py escreve a lista de planos e esta composição desenha.
// O vocabulário (poses, objetos, figuras, luzes) é fechado e validado no Python; aqui nada vem como código.
import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { C, elipse, P } from "../kit/Toon2";
import { Amb, AmbCtx, Fig, K, Livre as FigLivre, NOITE, Pc } from "../kit/Boneco";
import { Brilhos, Estrela, Estrelas, Impacto, Lua, Mato, Poeira, Raios, Tonto, Velocidade } from "../saci/coisas";
import { LargoCtx, LegendaV6, Palco, palavras, V6Props } from "../LendaV6";
import { Vinheta } from "../kit/Efeitos";
import { AtorVivo, JEITOS, pose } from "./movimento";
import { CORPOS } from "./poses";
import CENARIOS from "./cenarios.json";
import { Desenho, Livre, OBJETOS as OBJ_LENDA } from "./objetos";
import { OBJETOS_25D } from "./objetos25d";
import { Pais } from "./pais25d";
import { Desliga } from "./desliga";
import { Fx, Poder, Pos, PosImagem } from "./poderes";

const OBJETOS = { ...OBJ_LENDA, ...OBJETOS_25D }; // os canais de fatos (motor 2.5D) usam os dois vocabulários

for (const peso of [800, 900] as const) loadFont({ family: "Poppins", url: staticFile(`fontes/poppins-${peso}.woff2`), weight: String(peso) });

type Figura = { id: string; jeito?: string; porte: "crianca" | "adulto" | "gigante"; pele: string; cabelo: FigLivre["cabelo"]; cor_cabelo: string; cor_cabeca: string; barba: FigLivre["barba"]; roupa: FigLivre["roupa"]; cor_roupa: string; cor_detalhe: string; capa?: string | null; ciclope?: boolean; orelhas_pontudas?: boolean; uma_perna?: boolean; garras?: boolean; boca_na_barriga?: boolean; traje?: FigLivre["traje"]; mascara?: string; luva?: string; cor_calca?: string; cor_pe?: string };
type ChaveO = { q: number; corpo: string; rosto: string; vira: number; olha_x: number; olha_y: number };
type AtorO = { fig: string; x: number; dy: number; tam: number; mov: string; prof?: number | null; caido: boolean; costas: boolean; mao_esq?: string | null; mao_dir?: string | null; sem_cabeca?: boolean; desliga?: { q: number; dur: number }; cresce?: { q: number; dur: number; de: number; para: number }; rastro?: string; aparece?: number; espelho?: boolean; vai?: { q: number; x: number; alto?: number; dur: number; arco?: number }[]; giro?: { q: number; dur: number; graus: number }; borra?: string; chaves: ChaveO[] };
type CoisaO = { obj: string; x: number; y: number; tam: number; gira: number; q: number; ate: number; mov: string; atras: boolean; prof?: number | null; cor?: string | null };
type EfeitoO = { tipo: string; q: number; x: number; y: number };
export type PlanoO = { esc?: number; chao?: number; fx?: Fx[]; pos?: Pos; amb?: Partial<Amb>; onda?: { q: number; x: number; y: number; cor: string; atores: AtorO[]; coisas: CoisaO[] }; t: number; d: number; fundo: string; luz: string; quadro: "geral" | "corpo" | "medio" | "close"; camera: string; ceu: string[]; moldura: boolean; atores: AtorO[]; coisas: CoisaO[]; efeitos: EfeitoO[]; numero?: { texto: string; rotulo: string } | null; sons: { nome: string; q: number }[] };
export type Direcao = { paleta: string; transicao: string; numero: string };
type FigO = Fig & { jeito?: string };
export type OrbitaProps = V6Props & { largo?: boolean; capitulo?: { n: number; nome: string; origem: string } | null; capa?: { texto: string } | null; direcao?: Direcao | null; ambiente?: string; silencio?: [number, number][]; elenco: Figura[]; desenhos: { id: string; pecas: Desenho }[]; planos: PlanoO[]; gancho?: string | null };

export const LUZES: Record<string, Amb> = {
  noite: NOITE,
  lampiao: { ...NOITE, rim: "#FFD08A", tinta: "#B0603A", forca: 0.12, sombra: "#2A1440" },
  por_do_sol: { lado: 1, rim: "#FFE2A8", sombra: "#46205A", tinta: "#E87A4A", forca: 0.12 },
  dia: { lado: -1, rim: "#FFFBEA", sombra: "#4B3A86", tinta: "#FFFFFF", forca: 0.02 },
  agua: { lado: -1, rim: "#C8F6FF", sombra: "#16285E", tinta: "#2E8AB8", forca: 0.2 },
};
// cor do dia: gira o cenário da noite e troca lua, destaque e luz do boneco. Dia, pôr do sol e lampião ficam como pintados
export const PALETAS: Record<string, { filtro?: string; lua: string; destaque: string; numero: string; amb?: Partial<Amb> }> = {
  roxa: { lua: "#FFEBCB", destaque: "#E8501A", numero: "#FFC23A" },
  azul: { filtro: "hue-rotate(-42deg) saturate(1.05) brightness(1.08)", lua: "#DDF1FF", destaque: "#D21F4B", numero: "#8FE6FF", amb: { tinta: "#2E5FA8", sombra: "#10264E", rim: "#E2F4FF" } },
  esmeralda: { filtro: "hue-rotate(-92deg) saturate(0.7) brightness(1.1)", lua: "#EEF8C6", destaque: "#C2185B", numero: "#C6F56E", amb: { tinta: "#2A7A68", sombra: "#0E302E", rim: "#F3FFD2" } },
  brasa: { filtro: "hue-rotate(68deg) saturate(1.05)", lua: "#FFB27A", destaque: "#C2264A", numero: "#FF9A66", amb: { tinta: "#9A2E48", sombra: "#3A0F2C", rim: "#FFD9B0" } },
  dourada: { lua: "#FFE08A", destaque: "#D26A08", numero: "#FFD84A" },
  // motores 2.5D dos canais de fatos: a cor é do canal (yaml motor_25d.paleta), o cenário pintado dá a luz
  scale: { lua: "#F2F6FF", destaque: "#FFB400", numero: "#FFB400" },
  map: { lua: "#FFF4D8", destaque: "#FF6B35", numero: "#F7E9C4" },
  price: { lua: "#F7EBC8", destaque: "#F2C14E", numero: "#9BE7A5" },
  mind: { lua: "#F2EEFF", destaque: "#FF4F8B", numero: "#7EE0FF" },
  tiny: { lua: "#F4EEFF", destaque: "#FFD23F", numero: "#3BCEAC" },
  corte: { lua: "#FFF1DC", destaque: "#FF8C42", numero: "#FFD166" },
};
// cenários de céu roxo: a noite inteira troca de cor junto, seja qual for a luz do boneco
const CEU_NOITE = new Set("arena babilonia bazar biblioteca capim castelo cerca ceu chao clareira deserto floresta_russa forja japao_rio japao_sala japao_vila labirinto mar morro navio nevada nilo nuvens palacio_grego pampa penhasco pinheiros ponte praia quarto redacao rio rua vila".split(" "));
// ficha de cada fundo: horizonte, lado e cor da luz, e o que fica na frente (feita por medição da pintura)
type Cenario = { h: number; lado: number; chao: string; longe: string; luz: string; sombra: string; frente?: { img: string; base: number; lado: number; cx: number; perto: boolean }[] };
const CEN = CENARIOS as Record<string, Cenario>;
// onde o horizonte cai na tela em cada quadro: quanto mais perto a câmera, mais alto ele fica atrás da pessoa
const HORIZ = { geral: 1010, corpo: 900, medio: 820, close: 840 }, ZMAX = { geral: 1.12, corpo: 1.36, medio: 1.6, close: 1.9 };
const noFundo = (q: string) => q === "corpo" || q === "geral" || q === "medio";
const suaviza = (u: number) => { const x = Math.max(0, Math.min(1, u)); return x * x * (3 - 2 * x); };
const mola = (t: number) => (t <= 0 ? 0 : 1 - Math.exp(-13 * t) * (Math.cos(20 * t) + 0.65 * Math.sin(20 * t)));
const back = (t: number) => (t < 0 ? 0 : 0.35 + 0.65 * mola(t + 0.02));
const treme = (t: number, a: number, dur = 0.25) => (t < 0 || t > dur ? 0 : Math.sin(Math.floor(t * 30) * 2.4) * a * (1 - t / dur));
const PORTE = { crianca: { perna: 220, tr: 200, lt: 86, bw: 44 }, adulto: { perna: 325, tr: 290, lt: 116, bw: 54 }, gigante: { perna: 400, tr: 400, lt: 190, bw: 88 } } as const;
export const figura = (f: Figura): FigO => ({ jeito: f.jeito, tipo: "livre", pele: f.pele, cabelo: f.cor_cabelo, corpo: f.cor_roupa, camisa: "#EADFC6", calca: f.cor_calca ? f.cor_calca : ["folhas", "cauda"].includes(f.roupa) ? f.pele : f.roupa === "armadura" ? "#4A4458" : f.roupa === "tunica" ? f.pele : f.roupa === "pelo" ? f.cor_roupa : f.cor_detalhe, pe: f.cor_pe ? f.cor_pe : f.roupa === "folhas" ? f.pele : f.roupa === "pelo" ? f.cor_roupa : "#4A2E22", chapeu: f.cor_cabeca, ...PORTE[f.porte],
  l: { traje: f.traje, mascara: f.mascara, luva: f.luva, cabelo: f.cabelo, roupa: f.roupa, barba: f.barba, cor2: f.cor_detalhe, capa: f.capa, ciclope: f.ciclope, orelhas: f.orelhas_pontudas, umaPerna: f.uma_perna, garras: f.garras, bocaBarriga: f.boca_na_barriga } });
const rostoAlt = (f: Fig) => f.perna + f.tr + 148; // do chão ao centro do rosto
const ESC = { geral: 0.74, corpo: 1.14, medio: 1.62, close: 2.25 }, BORRA = { geral: 0, corpo: 0, medio: 1.6, close: 3 }, ZOOM = { geral: 1, corpo: 1.05, medio: 1.28, close: 1.55 };
// ponto da mão em objetos compridos; o resto vai reduzido
const PEGA: Record<string, [number, number, number]> = { espada: [0, -115, 0.95], lanca: [0, -30, 1], tridente: [0, -30, 1], cajado: [0, -30, 1], bastao: [0, -20, 0.9], martelo: [0, -130, 0.85], machado: [0, -130, 0.85], tocha: [0, -110, 0.8], escudo: [0, 0, 0.9], arco: [0, 0, 0.85] };

const Numero = ({ texto, rotulo, t, estilo, cor, w }: { texto: string; rotulo: string; t: number; estilo: string; cor: string; w: number }) => {
  const T = { textAnchor: "middle" as const, fontFamily: "Poppins", stroke: K, paintOrder: "stroke", strokeLinejoin: "round" as const }, n = Number(texto.replace(/\D/g, "")), L = [...texto];
  const rot = <text {...T} y={112} fontWeight={800} fontSize={Math.min(62, 1500 / Math.max(1, rotulo.length))} fill="#fff" strokeWidth={15} opacity={suaviza((t - 0.18) / 0.15)}>{rotulo}</text>;
  if (estilo === "blocos") return <g transform="translate(540 640)">{L.map((c, i) => { const q = t - i * 0.07, u = Math.min(1, q / 0.2), r = Math.max(0, q - 0.2); return q < 0 ? null : <text key={i} {...T} transform={`translate(${(i - (L.length - 1) / 2) * w * 0.63} ${-(1 - u * u) * 900 - Math.abs(Math.sin(r * 14)) * 60 * Math.exp(-7 * r)}) rotate(${(i % 2 ? 7 : -6) * Math.exp(-3 * r)})`} fontWeight={900} fontSize={w} fill={cor} strokeWidth={34}>{c}</text>; })}{rot}</g>;
  if (estilo === "placa") { const g = 16 * Math.exp(-3.2 * t) * Math.cos(t * 9), lg = Math.min(930, Math.max(560, L.length * w * 0.66 + 120)); return <g transform={`translate(540 ${-60 - (1 - mola(t)) * 700}) rotate(${g})`}>{[-1, 1].map((l) => <path key={l} d={`M${l * lg * 0.34} 0 V420`} stroke={K} strokeWidth={26} />)}{[-1, 1].map((l) => <path key={`c${l}`} d={`M${l * lg * 0.34} 0 V420`} stroke="#C99A5B" strokeWidth={12} />)}
    <Pc d={`M${-lg / 2} 410 L${lg / 2} 396 L${lg / 2 - 10} 850 L${-lg / 2 + 14} 838 Z`} cor="#8A5A34" w={lg} /><g transform="translate(0 720)"><text {...T} fontWeight={900} fontSize={w * 0.9} fill={cor} strokeWidth={30}>{texto}</text><g transform="translate(0 -24)">{rot}</g></g></g>; }
  // conta só o primeiro número, no lugar dele: "<11.5 days" e "31,700" não perdem prefixo, vírgula nem sufixo
  const m = texto.match(/\d[\d,]*/), n1 = m ? Number(m[0].replace(/,/g, "")) : 0, cont = estilo === "contador" && n1 > 9 && t < 0.42;
  const vc = Math.round(n1 * (0.35 + 0.65 * suaviza(t / 0.42))), val = cont && m ? texto.slice(0, m.index) + (m[0].includes(",") ? vc.toLocaleString("en-US") : String(vc)) + texto.slice((m.index ?? 0) + m[0].length) : texto;
  return <g transform={`translate(540 640) scale(${estilo === "contador" ? 1 + 0.12 * Math.exp(-10 * Math.max(0, t - 0.42)) * (cont ? 0 : 1) : 1 + 1.1 * Math.exp(-17 * t)}) rotate(-3)`}><text {...T} fontWeight={900} fontSize={w} fill={cor} strokeWidth={34} letterSpacing={-w * 0.035}>{val}</text>{rot}</g>;
};

// escala e chão do plano. No quadro "corpo" a escala sobe até o rosto do mais baixo ficar acima da faixa da legenda, sem cortar o mais alto
export const enquadra = (p: PlanoO, figs: FigO[]) => {
  const alts = p.atores.flatMap((a, i) => (a.caido || Math.abs(a.dy) > 120 || (a.prof ?? 0) > 0.12 || a.mov === "vem" || a.mov === "vai" ? [] : [rostoAlt(figs[i]) * a.tam]));
  const e0 = p.esc ? p.esc : p.quadro === "corpo" && alts.length ? Math.max(0.6, Math.min(1.45, 1240 / Math.max(...alts), Math.max(ESC.corpo, 800 / Math.min(...alts)))) : p.quadro === "geral" && alts.length ? Math.min(ESC.geral, 610 / Math.max(...alts)) : ESC[p.quadro];
  const media = figs.length ? figs.reduce((a, f) => a + rostoAlt(f), 0) / figs.length : 0;
  const chao = p.chao ? p.chao : p.quadro === "geral" ? 1820 : p.quadro === "corpo" ? 1670 : Math.min((p.quadro === "medio" ? 800 : 730) + media * e0, 880 + Math.min(...alts, 2000) * e0);
  return { alts, e0, chao };
};
// vídeo longo 16:9: o palco continua 1080x1920 e a tela mostra a faixa onde a ação está (o fundo espelhado cobre os lados).
// O número grande sai do palco e vai para o lado esquerdo da tela (componente raiz); a ação desliza para a direita.
// Devolve [escala, topo]: a janela é fixa no plano inteiro, então nada treme.
export const janela = (p: PlanoO, elenco: Record<string, FigO>): [number, number] => {
  const figs = p.atores.map((a) => elenco[a.fig]), { e0, chao } = enquadra(p, figs), cab = (i: number) => chao + p.atores[i].dy - (rostoAlt(figs[i]) + 230) * e0 * p.atores[i].tam; // 230: cabelo, chapéu ou coroa acima do rosto
  const fx: [number, number][] = [...p.atores.map((a, i): [number, number] => (a.caido ? [chao + a.dy - 260, chao + a.dy + 40] : [cab(i), chao + a.dy + 40])),
    ...p.coisas.map((c): [number, number] => (c.prof != null ? [chao - 400 * c.tam, chao + 20] : [c.y - 190 * c.tam, c.y + 190 * c.tam]))];
  const de = p.atores.map((a, i) => (a.caido ? 9999 : cab(i))), fechado = (p.quadro === "medio" || p.quadro === "close") && Math.min(...de, 9999) < 9999;
  if (fechado) { const alt = p.quadro === "medio" ? 1200 : 1100; return [1080 / alt, Math.min(...de) - (p.quadro === "medio" ? 90 : 80)]; }
  const topo = Math.max(-200, Math.min(...fx.map((f) => f[0]), 1400) - 60), base = Math.min(2000, Math.max(...fx.map((f) => f[1]), 700) + 50), alt = Math.min(1500, Math.max(base - topo, 860));
  return [1080 / alt, p.atores.length ? base - alt : (topo + base - alt) / 2]; // com gente, o chão manda; só objeto ou número, centraliza
};

type PlanoProps = { p: PlanoO; t: number; s: number; ab: number; elenco: Record<string, FigO>; desenhos: Record<string, Desenho>; dir?: Direcao };
// congela a ação no impacto; câmera, tremor e clarão seguem no tempo real
export const PlanoOrbita = (o: PlanoProps) => { const t = (o.p.pos?.para ?? []).reduce((a, k) => a - Math.max(0, Math.min(k.dur, o.t - k.q * o.p.d)), o.p.pos?.rev ? o.p.d * (1 - Math.min(1, o.t / o.p.d) ** 0.8) : o.t); return <PosImagem p={o.p.pos} t={o.t} d={o.p.d} s={o.s}><PlanoOnda {...o} t={t} s={o.s - o.t + t} /></PosImagem>; };
const PlanoOnda = (o: PlanoProps) => {
  const w = o.p.onda; if (!w) return <Plano1 {...o} />;
  const p0 = { ...o.p, onda: undefined }, u = (o.t - w.q * o.p.d) / 0.42, r = 1500 * Math.max(0, u) ** 1.25;
  return (<><Plano1 {...o} p={p0} />{u > 0 && <div style={{ position: "absolute", inset: 0, clipPath: u < 1.3 ? `circle(${r}px at ${w.x}px ${w.y}px)` : undefined }}><Plano1 {...o} p={{ ...p0, atores: w.atores, coisas: w.coisas }} /></div>}
    {u > 0 && u < 1.3 && <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}><circle cx={w.x} cy={w.y} r={r} fill="none" stroke={w.cor} strokeWidth={70} opacity={0.45} /><circle cx={w.x} cy={w.y} r={r} fill="none" stroke="#F4FFE0" strokeWidth={20} /></svg>}</>);
};
const Plano1 = ({ p, t, s, ab, elenco, desenhos, dir: D }: { p: PlanoO; t: number; s: number; ab: number; elenco: Record<string, FigO>; desenhos: Record<string, Desenho>; dir?: Direcao }) => {
  const d = p.d, cor = PALETAS[D?.paleta ?? "roxa"] ?? PALETAS.roxa, noite = p.luz === "noite", tinge = CEU_NOITE.has(p.fundo), C = CEN[p.fundo], base = LUZES[p.luz] ?? NOITE, girado = tinge && !!cor.filtro,
    amb: Amb = { ...base, ...(C && !girado && p.luz !== "agua" ? { tinta: C.chao, sombra: C.sombra, rim: C.luz, forca: noite || p.luz === "lampiao" ? 0.24 : 0.12 } : {}), ...(C?.lado ? { lado: C.lado as 1 | -1 } : {}), ...(noite && girado ? { ...cor.amb, forca: 0.2 } : {}), ...p.amb }, figs = p.atores.map((a) => elenco[a.fig]);
  const { alts, e0, chao } = enquadra(p, figs), largo = React.useContext(LargoCtx);
  const fxs = (tras: boolean) => (p.fx ?? []).filter((f) => !!f.atras === tras).map((f, i) => <Poder key={`${tras}${i}`} f={f} t={t} d={d} s={s} desenhaImg={(n) => staticFile(`fundos/orbita/${n}.jpg`)} />);
  const desenha = (nome: string, cor?: string | null, t0 = t, some = 1) => (desenhos[nome] ? <Livre pecas={desenhos[nome]} /> : nome.startsWith("pais:") ? <Pais nome={nome.slice(5)} cor={cor ?? undefined} /> : OBJETOS[nome]?.({ s, t: t0, c: cor ?? undefined, some }) ?? null);
  const naMao = (nome: string | null | undefined, lado: 1 | -1) => { if (!nome) return undefined; const [x, y, e] = PEGA[nome] ?? [0, -40, 0.62]; return <g transform={`rotate(${lado * 10}) translate(${x} ${y * e}) scale(${e})`}>{desenha(nome)}</g>; };
  // o chão da pintura manda: o tamanho cai em linha reta até zero no horizonte, e o pé sobe junto
  const folga = 40 + (p.camera === "afasta" ? 24 * d : 0), zf = Math.max(ZOOM[p.quadro], Math.min(ZMAX[p.quadro], (1920 - HORIZ[p.quadro]) / (1920 * (1 - (C?.h ?? 0.65)))))
    + (p.camera === "orbita" ? 0.1 : 0) + (p.camera.startsWith("segue") ? 0.06 + 0.13 * d : 0) + (p.camera === "afasta" ? 0.045 * d : 0) + 0.04;
  const naTela = (h: number) => 1920 + folga - 1920 * (1 - h) * zf, Hs = naTela(C?.h ?? 0.65), perto = (pr: number) => 1 - 0.86 * Math.max(0, Math.min(1, pr)), pisa = (pr: number) => Hs + (chao - Hs) * perto(pr);
  const cortes = noFundo(p.quadro) ? C?.frente ?? [] : [], corteY = cortes.length ? Math.min(...cortes.map((c) => (c.base > 1 ? 9999 : naTela(c.base)))) : -1;
  const profDe = (a: AtorO, q = t) => { const u = suaviza(q / (d * 0.92)), f = a.prof || 0.75; return a.mov === "vem" ? f * (1 - u) : a.mov === "vai" ? f * u : a.prof ?? 0; };
  const imp = p.efeitos.find((x) => x.tipo === "impacto"), noImp = imp && t >= imp.q * d && t < imp.q * d + 0.07;
  const tremor = p.efeitos.filter((x) => ["treme", "impacto", "poeira"].includes(x.tipo)).reduce((a, x) => a + treme(t - x.q * d, x.tipo === "poeira" ? 8 : 22), 0);
  const ator = (a0: AtorO, i: number) => {
    if (a0.aparece != null && t < a0.aparece * d) return null;
    const g = a0.cresce, a = g ? { ...a0, tam: g.de + (g.para - g.de) * mola((t - g.q * d) * (0.5 / g.dur)) } : a0;
    const fig = figs[i], pr = profDe(a), fundao = a.mov === "vem" || a.mov === "vai", e = e0 * a.tam * perto(pr), J = JEITOS[fig.jeito ?? "malandro"] ?? JEITOS.malandro, dir = a.mov.endsWith("_esq") ? -1 : 1, corre = !a.mov.startsWith("anda");
    const flutua = a.mov === "flutua" || (fig.jeito === "fantasma" && !a.caido), viaja = (fundao || /^(anda|corre|entra|sai)_(dir|esq)$/.test(a.mov)) && !a.caido, V = Math.min(a.mov.startsWith("corre") ? 620 : 300, 640 / d);
    const posX = (q: number) => { if (a.mov.startsWith("anda") || a.mov.startsWith("corre")) return a.x + (q - d / 2) * V * dir;
      if (a.mov.startsWith("entra_")) { const u = 1 - Math.min(1, q / Math.min(0.6, d * 0.6)); return a.x + (a.mov === "entra_esq" ? -1 : 1) * u * u * 900; }
      if (a.mov === "sai_dir" || a.mov === "sai_esq") { const u = Math.max(0, (q - Math.max(0, d - 0.5)) / Math.min(0.5, d)); return a.x + dir * u * u * 1100; } return a.x; };
    // recuo da câmera que segue também conta como chão passando
    const pan = p.camera === "segue_dir" ? 70 : p.camera === "segue_esq" ? -70 : 0, dist = posX(t) - posX(0) + pan * t, vel = (posX(t + 0.017) - posX(Math.max(0, t - 0.017))) / (0.017 + Math.min(0.017, t)) + pan;
    let x = 540 + (posX(t) - 540) * (1 - 0.35 * pr), y = pisa(pr) + a.dy * perto(pr), voo = 0;
    if (a.mov === "sobe") y += (1 - mola(t)) * 760;
    if (a.mov === "cai") voo = (1 - Math.min(1, (t + 0.33) / 0.5) ** 2) * 1500; // já entra caindo: o quadro 0 não fica vazio
    if (a.mov === "sai_cima") voo = Math.max(0, (t - (d - 0.34)) / 0.34) ** 2 * 1900;
    if (flutua) { voo += 70 + Math.sin(t * 2.6) * 24; x += Math.sin(t * 1.7) * 18; }
    // caminho de luta: sai rápido e freia; `arco` é a altura do salto
    const trilha = (q: number): [number, number] => { let X = a.x, H = 0; for (const k of a.vai ?? []) { const u = (q - k.q * d) / k.dur; if (u <= 0) continue; const w = Math.min(1, u), s1 = 1 - (1 - w) ** 3; X += (k.x - X) * s1; H += ((k.alto ?? 0) - H) * s1 + (k.arco ?? 0) * 4 * w * (1 - w); } return [X, H]; };
    if (a.vai) { const [X, H] = trilha(t); x = X; voo += H; }
    const k0 = [...a.chaves].reverse().find((k) => t >= k.q * d) ?? a.chaves[0], alvo = (CORPOS[k0.corpo]?.inc ?? 0) + (viaja && corre ? 13 * dir : 0);
    const q = pose(fig, viaja && !fundao ? a.chaves.map((k) => ({ ...k, vira: dir * Math.max(0.5, Math.abs(k.vira)) })) : a.chaves, d, t, J, ab, a.caido ? 99 : a.mov === "cai" ? 1 : 0, viaja ? { dist: fundao ? Math.log(perto(profDe(a, t)) / perto(profDe(a, 0))) * 1500 : dist / e, v: flutua ? 0 : fundao ? Math.min(1, 6 * Math.min(t, d * 0.95 - t) + 0.05) : suaviza(Math.abs(vel) / 240), corre, livre: !!fig.l?.umaPerna || fig.l?.roupa === "cauda" || fig.jeito === "bicho" } : undefined);
    if (!a.caido && Math.abs(alvo) > 1) x -= Math.sin((q.p.inc * Math.PI) / 180) * (fig.tr + 150) * e * (p.quadro === "close" || p.quadro === "medio" ? 0.75 : 0.45); // inclinado continua no quadro
    // quem despenca não pula de novo ao tocar o chão (semPulo = 1)
    if (a.mov === "cai" && !a.caido) { const c = t - 0.17; if (c > 0) { q.p.ey -= 0.16 * Math.exp(-9 * c) * Math.cos(c * 20); q.p.ag += 80 * Math.exp(-8 * c); } else q.p.ey += 0.1; }
    if (a.mov === "sai_cima") q.p.ag += 80 * suaviza((t - (d - 0.5)) / 0.12) * (voo > 0 ? 0 : 1);
    const pes = p.quadro === "corpo" || p.quadro === "geral", some = Math.max(0, 1 - voo / 700);
    const no = <AtorVivo key={i} fig={fig} q={{ ...q, p: { ...q.p, y: q.p.y - voo / e }, ar: q.ar + voo / e }} x={a.caido ? 0 : x} y={a.caido ? 0 : y} e={e} ab={ab} costas={a.costas} semChapeu={a.sem_cabeca} chao={pes && !a.caido && some > 0} sombra={!pes || a.caido || some < 0.4 ? null : amb.lado > 0 ? [0.5, 0.3] : [-0.3, 0.4]} naMao1={naMao(a.mao_esq, -1)} naMao2={naMao(a.mao_dir, 1)} />;
    // rastro: silhuetas coloridas que ficam para trás de quem dispara
    if (a.espelho || a.vai || a.giro) {
      const g1 = a.giro ? suaviza((t - a.giro.q * d) / a.giro.dur) * a.giro.graus : 0, cy = y - voo - rostoAlt(fig) * e * 0.55, [xa, ha] = trilha(Math.max(0, t - 1 / 30)), [xb, hb] = trilha(t), v = Math.hypot(xb - xa, hb - ha) * 30;
      const vira = (n: React.ReactNode, k: string | number) => <g key={k} transform={`${a.espelho ? `translate(${2 * x} 0) scale(-1 1)` : ""} rotate(${g1} ${x} ${cy})`}>{n}</g>;
      return <g key={i}>{a.vai && v > 900 && [4, 3, 2, 1].map((n) => { const [xo, ho] = trilha(Math.max(0, t - n * 0.026)); return <g key={n} transform={`translate(${xo - xb} ${hb - ho})`} opacity={0.42 - n * 0.075}><AmbCtx.Provider value={{ ...amb, sil: a.borra ?? "#D6FFF4" }}>{vira(no, "r")}</AmbCtx.Provider></g>; })}{vira(no, "c")}</g>;
    }
    if (a.rastro) return <g key={i}>{[5, 4, 3, 2, 1].map((n) => <g key={n} transform={`translate(${-dir * n * 88} ${n % 2 ? 5 : -5})`} opacity={0.5 - n * 0.075}><AmbCtx.Provider value={{ ...amb, sil: a.rastro }}>{no}</AmbCtx.Provider></g>)}{no}</g>;
    if (a.desliga) return <Desliga key={i} x={x} y={y} alto={rostoAlt(fig) * e} u={(t - a.desliga.q * d) / a.desliga.dur}>{no}</Desliga>;
    // ar entre a câmera e quem está longe: puxa a cor para a do horizonte
    if (!a.caido) return pr > 0.12 ? <AmbCtx.Provider key={i} value={{ ...amb, tinta: C && !girado ? C.longe : amb.tinta, forca: Math.min(0.55, amb.forca + pr * 0.45) }}>{no}</AmbCtx.Provider> : no; const h = rostoAlt(fig) * e * 0.55, cai = 1 - Math.min(1, t / 0.2) ** 2, lado = i % 2 ? -1 : 1; // tomba no começo do plano em vez de já nascer deitado
    return <g key={i}><ellipse cx={x} cy={y + 14} rx={h * 1.05} ry={30} fill="#1B1038" opacity={0.5} /><g transform={`translate(${x - lado * h * (1 - cai * 0.35)} ${y - fig.lt * e * 0.7 * (1 - cai)}) rotate(${lado * (90 - cai * 38 - 5 * Math.exp(-9 * Math.max(0, t - 0.2)) * Math.sin(Math.max(0, t - 0.2) * 22))})`}>{no}</g></g>;
  };
  const coisa = (o: CoisaO, i: number) => {
    const t0 = o.q * d, dt = t - t0, fim = o.ate * d; if (dt < -0.001 || (o.ate < 1 && t > fim)) return null;
    const du = Math.max(0.1, fim - t0), u = Math.min(1, dt / du); let { x, y, tam, gira } = o; const noChao = o.prof != null, k = perto(o.prof ?? 0); // pousado: a base (190 abaixo do centro) encosta no chão da pintura
    if (noChao) { tam *= k; x = 540 + (x - 540) * (1 - 0.35 * o.prof!); y = pisa(o.prof!) - 185 * tam; } const y0 = y, t1 = tam; let lx = 1;
    switch (o.mov) {
      case "surge": tam *= back(dt); break;
      case "cai": { const c = Math.min(1, dt / 0.26), r = dt - 0.26; y -= (1 - c * c) * 1300; if (r > 0) { y -= Math.abs(Math.sin(r * 15)) * 70 * Math.exp(-7 * r); gira += Math.sin(r * 18) * 9 * Math.exp(-6 * r); } break; }
      case "voa_camera": tam *= 0.5 + u * u * 6; gira += dt * 420; break;
      case "gira": if (noChao) { const v = dt * 5.2; lx = Math.max(0.1, Math.abs(Math.cos(v))); y -= Math.abs(Math.sin(v * 2)) * 34 * k; gira += Math.sin(v * 2) * 4; } else gira += dt * 260; break; // quem está no chão vira de costas aos pulinhos, não de ponta-cabeça
      case "flutua": y += Math.sin(dt * 4) * 26; gira += Math.sin(dt * 3) * 5; break;
      case "cruza_dir": x = -250 + u * 1580; break;
      case "cruza_esq": x = 1330 - u * 1580; break;
      case "sobe": y += (1 - mola(dt)) * 900; break;
      case "cresce": tam *= 0.3 + 0.9 * u * u + 0.1; break;
      case "treme": x += Math.sin(Math.floor(s * 24) * 2.4) * 9; break;
      case "balanca": gira += Math.sin(dt * 9) * 14; break;
      case "chove": return <g key={i}>{[...Array(14)].map((_, k) => { const r = (n: number) => { const v = Math.sin((k + 1) * 12.9 + n * 7.7) * 43758.5; return v - Math.floor(v); }; return <g key={k} transform={`translate(${r(1) * 1080} ${((r(2) * 2200 + Math.floor(s * 15) / 15 * 1700) % 2300) - 200}) rotate(${r(3) * 360 + s * 160}) scale(${o.tam * (0.7 + 0.5 * r(4))})`}>{desenha(o.obj, o.cor)}</g>; })}</g>;
    }
    const pe = y0 + 185 * t1, alto = Math.max(0, y0 - y), cs = noChao || ((p.quadro === "corpo" || p.quadro === "geral") && Math.abs(pe - chao) < 200 && !["voa_camera", "gira"].includes(o.mov));
    const des = <g key={i}>{cs && o.obj !== "pegada" && !["fumaca", "cheiro"].includes(o.obj) && <ellipse cx={x} cy={pe} rx={165 * Math.min(tam, t1) * Math.max(0.3, 1 - alto / 900)} ry={24 * t1 ** 0.5} fill="#120A26" opacity={0.45 * Math.max(0, 1 - alto / 1000)} />}<g transform={`translate(${x} ${y}) rotate(${gira}) scale(${tam * lx} ${tam})`}>{desenha(o.obj, o.cor, dt, o.ate < 1 ? Math.min(1, Math.max(0, fim - t) / 0.3) : 1)}</g></g>;
    return (o.prof ?? 0) > 0.12 ? <AmbCtx.Provider key={i} value={{ ...amb, tinta: C && !girado ? C.longe : amb.tinta, forca: Math.min(0.55, amb.forca + o.prof! * 0.45) }}>{des}</AmbCtx.Provider> : des;
  };
  const efeito = (f: EfeitoO, i: number) => { const dt = t - f.q * d, k = `${f.tipo}${i}`; if (dt < 0) return null;
    switch (f.tipo) {
      case "poeira": return <Poeira key={k} t={dt} x={f.x} y={f.y} e={e0} n={11} cor={amb.lado > 0 ? "#E8C9A0" : undefined} />;
      case "velocidade": return <Velocidade key={k} s={s} n={11} op={0.4} />;
      case "tonto": return <Tonto key={k} t={dt} x={f.x} y={f.y} />;
      case "estrelas": return dt < 0.6 ? <g key={k}>{[0, 1, 2, 3].map((j) => <Estrela key={j} x={f.x + Math.cos(j * 1.7) * (90 + dt * 420)} y={f.y + Math.sin(j * 1.7) * (90 + dt * 420)} r={62 * back(dt) * Math.max(0, 1 - dt * 1.6)} s={dt} />)}</g> : null;
      case "exclama": case "interroga": return dt < 0.7 ? <text key={k} transform={`translate(${f.x} ${f.y}) scale(${back(dt)}) rotate(8)`} textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={250} fill="#FFC23A" stroke={K} strokeWidth={26} paintOrder="stroke">{f.tipo === "exclama" ? "!" : "?"}</text> : null;
      case "zzz": return <g key={k}>{[0, 1].map((j) => <text key={j} x={f.x + j * 70} y={f.y - j * 110 - ((dt * 90) % 60)} fontFamily="Poppins" fontWeight={900} fontSize={90 + j * 30} fill="#fff" stroke={K} strokeWidth={14} paintOrder="stroke">z</text>)}</g>;
      case "respingo": return dt < 0.45 ? <g key={k}>{[...Array(9)].map((_, j) => { const a = Math.PI * (1.1 + 0.1 * j), v = 520 + (j % 3) * 160; return <Pc key={j} d={elipse([f.x + Math.cos(a) * v * dt, f.y + Math.sin(a) * v * dt * 1.5 + 1500 * dt * dt], 22 + (j % 3) * 9, 28 + (j % 3) * 10)} cor="#8FE0F0" w={40} rim={4} k={6} />; })}</g> : null;
      default: return null;
    } };
  // de longe para perto; quem pisa atrás da base de um tronco ou móvel vai para trás do recorte
  const pilha = [...p.coisas.map((o, i) => ({ z: o.prof ?? (o.atras ? 0.05 : -0.05), y: o.prof != null ? pisa(o.prof) : o.atras ? -1 : 99999, n: () => coisa(o, i) })), ...p.atores.map((a, i) => ({ z: profDe(a), y: pisa(profDe(a)), n: () => ator(a, i) })),
    ...p.efeitos.map((f, i) => ({ z: 0.04, y: 99999, n: () => (f.tipo === "poeira" ? efeito(f, i) : null) }))].sort((a, b) => b.z - a.z);
  const atrasDe = (q: { y: number }) => q.y >= 0 && q.y < corteY && !noImp, cena = <>{pilha.filter((q) => !atrasDe(q)).map((q, i) => <React.Fragment key={i}>{q.n()}</React.Fragment>)}</>, tras = pilha.filter(atrasDe);
  const primeiro = cortes.find((c) => c.perto), mostra = !noImp && (p.moldura || (noFundo(p.quadro) && p.quadro === "geral") || p.camera.startsWith("segue") || p.camera === "orbita");
  const foco: P = [540, p.quadro === "medio" || p.quadro === "close" ? 850 : 1250], push = p.camera === "afasta" ? -0.03 : ["parada", "sobe", "desce", "orbita"].includes(p.camera) ? 0.012 : p.quadro === "close" ? 0.04 : 0.028;
  const dx = p.camera === "segue_dir" ? -t * 70 : p.camera === "segue_esq" ? t * 70 : p.camera === "orbita" ? (suaviza(t / d) - 0.5) * 90 : 0, nl = p.numero?.texto.length ?? 1, corpoN = Math.min(390, 1380 / nl), bn = back(t - 0.12);
  // o mergulho entra no rosto de quem fala, sem perder o corpo por baixo
  const alvoM = p.atores.findIndex((a) => !a.caido), aM = p.atores[alvoM], pivo: P = p.camera === "mergulho" && aM ? [aM.x, Math.min(1500, chao + aM.dy - rostoAlt(figs[alvoM]) * e0 * aM.tam * 0.45)] : [540, 960];
  // câmera em volta de tudo: [escala, x, y, giro]. A escala cobre a borda que o giro e o passeio abririam
  const uc = suaviza(t / d), chic = Math.exp(-13 * t);
  const cam: [number, number, number, number] = p.numero && p.camera !== "parada" ? [1 + 0.04 * uc, 0, 0, 0] : p.camera === "mergulho" ? [1 + 0.34 * suaviza((t - d * 0.3) / 0.3), (540 - pivo[0]) * 0.2 * suaviza((t - d * 0.3) / 0.3), 0, 0] : p.camera === "inclina" ? [1.13, 0, 0, -3.6 + 5.4 * uc] : p.camera === "sobe" ? [1.12, 0, -90 + 180 * uc, 0] : p.camera === "desce" ? [1.12, 0, 90 - 180 * uc, 0]
    : p.camera === "chicote" ? [1.02 + 0.75 * chic, 380 * chic, 0, 0] : p.camera === "orbita" ? [1.1, (0.5 - uc) * 70, 0, 0] : p.camera === "mao" ? [1.045, Math.sin(t * 3.1) * 12, Math.sin(t * 4.3 + 1) * 13, Math.sin(t * 2.3) * 0.7] : [1, 0, 0, 0];
  return (<AmbCtx.Provider value={amb}><div style={{ position: "absolute", inset: 0, transformOrigin: `${pivo[0]}px ${pivo[1]}px`, transform: `translate(${tremor + cam[1]}px, ${tremor * 0.6 + cam[2]}px) rotate(${cam[3]}deg) scale(${cam[0] + Math.abs(tremor) / 500})`, filter: p.camera === "chicote" && chic > 0.12 ? `blur(${chic * 12}px)` : undefined }}>
    <Palco img={noImp ? undefined : p.fundo} t={t} foco={foco} z={zf + (tremor ? 0.03 : 0)} org="50% 100%" dy={folga} tras={tras.length ? <>{tras.map((q, i) => <React.Fragment key={i}>{q.n()}</React.Fragment>)}</> : undefined} cortes={noImp ? [] : cortes.map((c) => c.img)} dx={dx} blur={BORRA[p.quadro]} push={push} filtro={tinge ? cor.filtro : undefined}
      ceu={noImp || !p.ceu.length ? undefined : <g><Brilhos />{p.ceu.includes("estrelas") && <Estrelas />}{p.ceu.includes("lua") && <Lua y={780} r={440} cor={cor.lua} />}{p.ceu.includes("lua_canto") && <Lua x={300} y={560} r={215} cor={cor.lua} />}
        {p.ceu.includes("raios") && <g><rect x={-1400} y={-200} width={3900} height={2400} fill={amb.sombra} opacity={0.62} /><g transform="translate(540 800)"><Raios s={s} op={0.42} /></g></g>}{p.ceu.includes("brilho") && <circle cx={540} cy={780} r={400} fill="#FFB84A" opacity={0.5} filter="url(#b30)" />}</g>}
      frente={!mostra ? undefined : primeiro ? <g transform={`translate(${dx * 1.8} 0)`} style={{ filter: `${tinge && cor.filtro ? cor.filtro + " " : ""}brightness(0.42) blur(9px)` }}><image href={staticFile(`fundos/orbita/frente/${primeiro.img}.webp`)} width={1080} height={1920} preserveAspectRatio="none" transform={`translate(${(primeiro.lado < 0 ? 20 : 1060) - 2.4 * primeiro.cx * 1080} ${2150 - 2.4 * primeiro.base * 1920}) scale(2.4)`} /></g>
        : p.moldura ? <g transform={`translate(${dx * 1.8} 0)`} style={{ filter: "blur(5px)" }}><Mato x={-20} y={1970} e={1} /><Mato x={1110} y={1990} e={1.1} /></g> : undefined}>
      {fxs(true)}{noImp ? <Impacto>{cena}</Impacto> : cena}{fxs(false)}{p.efeitos.map((f, i) => (f.tipo === "poeira" ? null : efeito(f, i)))}
      {p.numero && !largo && t > 0.1 && <Numero {...p.numero} t={t - 0.1} estilo={D?.numero ?? "carimbo"} cor={cor.numero} w={corpoN} />}
    </Palco></div></AmbCtx.Provider>);
};

// título do gancho (canais de fatos): já inteiro no quadro 0, no topo, e sai quando o 1º plano acaba
const Gancho = ({ texto, t, fim, cor }: { texto: string; t: number; fim: number; cor: string }) => {
  // quebra em 2 linhas no ponto mais equilibrado, sem deixar "of/the/a/to" no fim da linha nem separar "Rule of" de "72"
  const sai = suaviza((t - (fim - 0.18)) / 0.18), ws = texto.split(" "), fraca = /^(of|the|a|an|to|in|on|at|de|do|da|e|vs\.?)$/i;
  const corte = ws.length < 2 || texto.length <= 16 ? 0 : [...Array(ws.length - 1)].map((_, k) => k + 1).filter((k) => !fraca.test(ws[k - 1]) && !(/^\d/.test(ws[k]) && fraca.test(ws[k - 1] ?? "")))
    .reduce((m, k) => { const c = Math.max(ws.slice(0, k).join(" ").length, ws.slice(k).join(" ").length); return c < m[1] ? [k, c] : m; }, [0, 999])[0];
  const linhas = corte ? [ws.slice(0, corte).join(" "), ws.slice(corte).join(" ")] : [texto];
  const tam = Math.min(104, 1500 / Math.max(...linhas.map((l) => l.length)));
  return <div style={{ position: "absolute", top: 250 - sai * 400, left: 40, width: 1000, textAlign: "center", transform: `rotate(-2deg) scale(${1 + 0.04 * Math.sin(t * 5)})`, fontFamily: "Poppins", fontWeight: 900, fontSize: tam, lineHeight: 1.05,
    color: "#fff", WebkitTextStroke: `${tam * 0.2}px #180F21`, paintOrder: "stroke fill", textTransform: "uppercase", filter: "drop-shadow(0 8px 0 rgba(24,15,33,.7))" }}>{linhas.map((l, k) => <div key={k} style={{ color: k === linhas.length - 1 ? cor : "#fff" }}>{l}</div>)}</div>;
};

// 16:9: legenda em frase embaixo, cartela do capítulo e texto da capa (espaço da tela, não do palco)
const TXT = (tam: number, borda = 0.2): React.CSSProperties => ({ fontFamily: "Poppins", fontWeight: 900, fontSize: tam, lineHeight: 1.02, color: "#fff", WebkitTextStroke: `${tam * borda}px #180F21`, paintOrder: "stroke fill" });
const LegendaLarga = ({ s, L, cor }: { s: number; L: V6Props["legendas"]; cor: string }) => {
  const l = L.find(([a, z]) => s >= a && s < z + 0.12); if (!l) return null; const ws = l[2].split(" "), ts = l[3];
  return <div style={{ position: "absolute", left: 0, width: 1920, bottom: 58, textAlign: "center", ...TXT(62), fontWeight: 800, filter: "drop-shadow(0 5px 0 rgba(24,15,33,.8))" }}>{ws.map((w, k) => <span key={k} style={{ color: s >= (ts[k] ?? 1e9) && s < (ts[k + 1] ?? 1e9) ? cor : "#fff" }}>{w} </span>)}</div>;
};
const Cartela = ({ c, s, cor }: { c: NonNullable<OrbitaProps["capitulo"]>; s: number; cor: string }) => { const u = suaviza(s / 0.3) * (1 - suaviza((s - 3.4) / 0.3)); return s > 3.7 ? null :
  <div style={{ position: "absolute", left: 70 - (1 - u) * 420, top: 56, opacity: u, display: "flex", alignItems: "center", gap: 26, filter: "drop-shadow(0 6px 0 rgba(24,15,33,.75))" }}><div style={{ ...TXT(170, 0.14), color: cor }}>{c.n}</div><div><div style={{ ...TXT(66), textTransform: "uppercase" }}>{c.nome}</div><div style={{ ...TXT(34), fontWeight: 800 }}>{c.origem}</div></div></div>; };
// a cena fica à direita (a janela desloca 380, como no número) e o texto ocupa a coluna da esquerda: linhas de até 9 letras
const Capa = ({ texto, cor }: { texto: string; cor: string }) => { const ls = texto.toUpperCase().split(" ").reduce<string[]>((a, w) => (a.length && (a[a.length - 1] + " " + w).length <= 9 ? [...a.slice(0, -1), a[a.length - 1] + " " + w] : [...a, w]), []), tam = Math.min(250, 1300 / Math.max(...ls.map((l) => l.length)));
  return <div style={{ position: "absolute", left: 70, top: 70, transform: "rotate(-3deg)", transformOrigin: "0 0", ...TXT(tam, 0.15), filter: "drop-shadow(0 12px 0 rgba(24,15,33,.85))" }}>{ls.map((l, k) => <div key={k} style={{ color: k === ls.length - 1 ? cor : "#fff" }}>{l}</div>)}</div>; };

const entra = (tr: string, u: number): React.CSSProperties => tr === "iris" ? { clipPath: `circle(${u * 118}% at 50% 50%)` } : tr === "cortina" ? { clipPath: `polygon(0 0, ${u * 150}% 0, ${u * 150 - 50}% 100%, 0 100%)` } : { transform: `translateX(${(1 - u) * 100}%)` };

export const Orbita: React.FC<OrbitaProps> = (props) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), s = f / fps, b = props.boca, fb = Math.round(s * 30);
  const W = React.useMemo(() => palavras(props.legendas), [props.legendas]);
  const elenco = React.useMemo(() => Object.fromEntries(props.elenco.map((x) => [x.id, figura(x)])), [props.elenco]), desenhos = React.useMemo(() => Object.fromEntries(props.desenhos.map((x) => [x.id, x.pecas])), [props.desenhos]);
  const PL = props.planos, i = PL.reduce((a, p, k) => (s >= p.t - 0.001 ? k : a), 0), ab = Math.max(b[fb] ?? 0, 0.6 * (b[fb - 1] ?? 0));
  // passagem do dia: só quando o cenário muda e com 2,5 s de folga da anterior; o resto é corte seco
  const tr = props.direcao?.transicao ?? "corte", passa = React.useMemo(() => { const o = new Set<number>(); let u = -9; if (tr !== "corte") PL.forEach((p, k) => { if (k && p.fundo !== PL[k - 1].fundo && p.d > 0.7 && !p.numero && p.t - u > 2.5) { o.add(k); u = p.t; } }); return o; }, [PL, tr]);
  const ut = passa.has(i) ? suaviza((s - PL[i].t + 0.034) / 0.24) : 1;
  const sons: [number, string, number][] = PL.flatMap((p, k) => [...(k ? [[p.t - 0.1, "corte", 0.28] as [number, string, number]] : []), ...(p.numero ? [[p.t + 0.12, "numero", 0.85] as [number, string, number]] : []), ...p.sons.map((x): [number, string, number] => [p.t + x.q * p.d, x.nome, x.nome === "assobio" ? 0.4 : 0.65])]);
  const destaque = (PALETAS[props.direcao?.paleta ?? "roxa"] ?? PALETAS.roxa).destaque, L = !!props.largo;
  const jan = (p: PlanoO): React.CSSProperties | undefined => { if (!L) return undefined; const [k, topo] = janela(p, elenco); return { position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `translate(${960 + (p.numero || props.capa ? 380 : 0) - 540 * k}px, ${-topo * k}px) scale(${k})` }; };
  return (<LargoCtx.Provider value={L}><AbsoluteFill style={{ background: "#1B1236" }}>
    <Audio src={staticFile(props.audio)} />
    {props.musica && <Audio src={staticFile(props.musica.arquivo)} volume={(q) => (props.silencio?.some(([a, b]) => q / fps >= a && q / fps < b) ? 0 : 1) * (props.musica?.volume ?? 0.1) * interpolate(q / fps, [0, 0.3, props.duracao - 1, props.duracao], [0.4, 1, 1, 0.4], C)} />}
    {props.ambiente && <Audio src={staticFile(`sfx/${props.ambiente}.mp3`)} loop volume={0.3} />}
    {sons.filter(([t]) => t >= 0 && t < props.duracao - 0.2).map(([t, n, v], k) => <Sequence key={k} from={Math.round(t * fps)} durationInFrames={36}><Audio src={staticFile(`sfx/${n}.mp3`)} volume={v} /></Sequence>)}
    {ut < 1 && <div key={i - 1} style={{ position: "absolute", inset: 0, transform: tr === "empurra" ? `translateX(${-ut * 100}%)` : undefined }}><div style={jan(PL[i - 1])}><PlanoOrbita p={PL[i - 1]} t={PL[i - 1].d} s={s} ab={0} elenco={elenco} desenhos={desenhos} dir={props.direcao ?? undefined} /></div></div>}
    <div key={i} style={{ position: "absolute", inset: 0, ...(ut < 1 ? entra(tr, ut) : {}) }}><div style={jan(PL[i])}><PlanoOrbita p={PL[i]} t={s - PL[i].t} s={s} ab={ab} elenco={elenco} desenhos={desenhos} dir={props.direcao ?? undefined} /></div></div>
    {L ? <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 62% 90% at 50% 48%, rgba(14,8,30,0) 60%, rgba(14,8,30,.5) 100%)" }} /> : <div style={{ position: "absolute", inset: 0, opacity: 0.4 }}><Vinheta /></div>}
    {props.capa ? <Capa texto={props.capa.texto} cor={(PALETAS[props.direcao?.paleta ?? "roxa"] ?? PALETAS.roxa).numero} /> : L ? <LegendaLarga s={s} L={props.legendas} cor={(PALETAS[props.direcao?.paleta ?? "roxa"] ?? PALETAS.roxa).numero} /> : <LegendaV6 s={s} W={W} destaque={destaque} />}
    {L && PL[i].numero && s - PL[i].t > 0.1 && <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, overflow: "visible" }}><g transform="translate(41 -24) scale(0.85)">
      <Numero {...PL[i].numero!} t={s - PL[i].t - 0.1} estilo={props.direcao?.numero ?? "carimbo"} cor={(PALETAS[props.direcao?.paleta ?? "roxa"] ?? PALETAS.roxa).numero} w={Math.min(390, 1380 / PL[i].numero!.texto.length)} /></g></svg>}
    {L && props.capitulo && <Cartela c={props.capitulo} s={s} cor={(PALETAS[props.direcao?.paleta ?? "roxa"] ?? PALETAS.roxa).numero} />}
    {props.gancho && i === 0 && <Gancho texto={props.gancho} t={s} fim={PL[1]?.t ?? 2} cor={(PALETAS[props.direcao?.paleta ?? "roxa"] ?? PALETAS.roxa).destaque} />}
  </AbsoluteFill></LargoCtx.Provider>);
};
