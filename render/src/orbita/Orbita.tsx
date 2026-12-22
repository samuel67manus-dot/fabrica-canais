// Lenda no estilo aprovado do Saci v6, mas dirigida por dados: fabrica/orbita.py escreve a lista de planos e esta composição desenha.
// O vocabulário (poses, objetos, figuras, luzes) é fechado e validado no Python; aqui nada vem como código.
import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import { C, elipse, P } from "../kit/Toon2";
import { Amb, AmbCtx, Chave, Fig, K, Livre as FigLivre, NOITE, Pc, PoseB } from "../kit/Boneco";
import { Ator, Brilhos, Estrela, Estrelas, Impacto, Lua, Mato, Poeira, Raios, Tonto, Velocidade } from "../saci/coisas";
import { LegendaV6, Palco, palavras, V6Props } from "../LendaV6";
import { Vinheta } from "../kit/Efeitos";
import { CORPOS, ROSTOS } from "./poses";
import { Desenho, Livre, OBJETOS } from "./objetos";

for (const peso of [800, 900] as const) loadFont({ family: "Poppins", url: staticFile(`fontes/poppins-${peso}.woff2`), weight: String(peso) });

type Figura = { id: string; porte: "crianca" | "adulto" | "gigante"; pele: string; cabelo: FigLivre["cabelo"]; cor_cabelo: string; cor_cabeca: string; barba: FigLivre["barba"]; roupa: FigLivre["roupa"]; cor_roupa: string; cor_detalhe: string; capa?: string | null; ciclope?: boolean; orelhas_pontudas?: boolean; uma_perna?: boolean; garras?: boolean; boca_na_barriga?: boolean };
type ChaveO = { q: number; corpo: string; rosto: string; vira: number; olha_x: number; olha_y: number };
type AtorO = { fig: string; x: number; dy: number; tam: number; mov: string; caido: boolean; costas: boolean; mao_esq?: string | null; mao_dir?: string | null; sem_cabeca?: boolean; chaves: ChaveO[] };
type CoisaO = { obj: string; x: number; y: number; tam: number; gira: number; q: number; ate: number; mov: string; atras: boolean; cor?: string | null };
type EfeitoO = { tipo: string; q: number; x: number; y: number };
export type PlanoO = { t: number; d: number; fundo: string; luz: string; quadro: "geral" | "corpo" | "medio" | "close"; camera: string; ceu: string[]; moldura: boolean; atores: AtorO[]; coisas: CoisaO[]; efeitos: EfeitoO[]; numero?: { texto: string; rotulo: string } | null; sons: { nome: string; q: number }[] };
export type OrbitaProps = V6Props & { ambiente?: string; elenco: Figura[]; desenhos: { id: string; pecas: Desenho }[]; planos: PlanoO[] };

export const LUZES: Record<string, Amb> = {
  noite: NOITE,
  lampiao: { ...NOITE, rim: "#FFD08A", tinta: "#B0603A", forca: 0.12, sombra: "#2A1440" },
  por_do_sol: { lado: 1, rim: "#FFE2A8", sombra: "#46205A", tinta: "#E87A4A", forca: 0.12 },
  dia: { lado: -1, rim: "#FFFBEA", sombra: "#4B3A86", tinta: "#FFFFFF", forca: 0.02 },
  agua: { lado: -1, rim: "#C8F6FF", sombra: "#16285E", tinta: "#2E8AB8", forca: 0.2 },
};
const back = (t: number) => { const f = Math.floor(t * 30 + 0.01); return f < 0 ? 0 : [0.55, 0.95, 1.14, 1.06][f] ?? 1; };
const treme = (t: number, a: number, dur = 0.25) => (t < 0 || t > dur ? 0 : Math.sin(Math.floor(t * 30) * 2.4) * a * (1 - t / dur));
const PORTE = { crianca: { perna: 220, tr: 200, lt: 86, bw: 44 }, adulto: { perna: 325, tr: 290, lt: 116, bw: 54 }, gigante: { perna: 400, tr: 400, lt: 190, bw: 88 } } as const;
export const figura = (f: Figura): Fig => ({ tipo: "livre", pele: f.pele, cabelo: f.cor_cabelo, corpo: f.cor_roupa, camisa: "#EADFC6", calca: ["folhas", "cauda"].includes(f.roupa) ? f.pele : f.roupa === "armadura" ? "#4A4458" : f.roupa === "tunica" ? f.pele : f.roupa === "pelo" ? f.cor_roupa : f.cor_detalhe, pe: f.roupa === "folhas" ? f.pele : f.roupa === "pelo" ? f.cor_roupa : "#4A2E22", chapeu: f.cor_cabeca, ...PORTE[f.porte],
  l: { cabelo: f.cabelo, roupa: f.roupa, barba: f.barba, cor2: f.cor_detalhe, capa: f.capa, ciclope: f.ciclope, orelhas: f.orelhas_pontudas, umaPerna: f.uma_perna, garras: f.garras, bocaBarriga: f.boca_na_barriga } });
const rostoAlt = (f: Fig) => f.perna + f.tr + 148; // do chão ao centro do rosto
const ESC = { geral: 0.74, corpo: 1.14, medio: 1.62, close: 2.25 }, BORRA = { geral: 0, corpo: 0, medio: 1.6, close: 3 }, ZOOM = { geral: 1, corpo: 1.05, medio: 1.28, close: 1.55 };
// ponto da mão em objetos compridos; o resto vai reduzido
const PEGA: Record<string, [number, number, number]> = { espada: [0, -115, 0.95], lanca: [0, -30, 1], tridente: [0, -30, 1], cajado: [0, -30, 1], bastao: [0, -20, 0.9], martelo: [0, -130, 0.85], machado: [0, -130, 0.85], tocha: [0, -110, 0.8], escudo: [0, 0, 0.9], arco: [0, 0, 0.85] };

export const PlanoOrbita = ({ p, t, s, ab, elenco, desenhos }: { p: PlanoO; t: number; s: number; ab: number; elenco: Record<string, Fig>; desenhos: Record<string, Desenho> }) => {
  const d = p.d, amb = LUZES[p.luz] ?? NOITE, figs = p.atores.map((a) => elenco[a.fig]);
  // no quadro "corpo" a escala sobe até o rosto do mais baixo ficar acima da faixa da legenda, sem cortar o mais alto
  const alts = p.atores.flatMap((a, i) => (a.caido || Math.abs(a.dy) > 120 ? [] : [rostoAlt(figs[i]) * a.tam]));
  const e0 = p.quadro === "corpo" && alts.length ? Math.max(0.6, Math.min(1.45, 1240 / Math.max(...alts), Math.max(ESC.corpo, 800 / Math.min(...alts)))) : p.quadro === "geral" && alts.length ? Math.min(ESC.geral, 610 / Math.max(...alts)) : ESC[p.quadro];
  const desenha = (nome: string, cor?: string | null, t0 = t) => (desenhos[nome] ? <Livre pecas={desenhos[nome]} /> : OBJETOS[nome]?.({ s, t: t0, c: cor ?? undefined }) ?? null);
  const naMao = (nome: string | null | undefined, lado: 1 | -1) => { if (!nome) return undefined; const [x, y, e] = PEGA[nome] ?? [0, -40, 0.62]; return <g transform={`rotate(${lado * 10}) translate(${x} ${y * e}) scale(${e})`}>{desenha(nome)}</g>; };
  const media = figs.length ? figs.reduce((a, f) => a + rostoAlt(f), 0) / figs.length : 0;
  const chao = p.quadro === "geral" ? 1820 : p.quadro === "corpo" ? 1670 : Math.min((p.quadro === "medio" ? 800 : 730) + media * e0, 880 + Math.min(...alts, 2000) * e0);
  const imp = p.efeitos.find((x) => x.tipo === "impacto"), noImp = imp && t >= imp.q * d && t < imp.q * d + 0.07;
  const tremor = p.efeitos.filter((x) => ["treme", "impacto", "poeira"].includes(x.tipo)).reduce((a, x) => a + treme(t - x.q * d, x.tipo === "poeira" ? 8 : 22), 0);
  const ator = (a: AtorO, i: number) => {
    const fig = figs[i], e = e0 * a.tam, dir = a.mov.endsWith("_esq") ? -1 : 1, passo = a.mov.startsWith("anda") || a.mov.startsWith("corre"), corre = a.mov.startsWith("corre"), c = Math.floor(t * (corre ? 12 : 8)) % 2;
    let x = a.x, y = chao + a.dy; const u = Math.min(1, t / 0.2), sai = Math.max(0, (t - (d - 0.24)) / 0.24);
    if (passo) x += (t - d / 2) * (corre ? 380 : 190) * dir;
    if (a.mov === "entra_esq") x -= (1 - u) * (1 - u) * 900; if (a.mov === "entra_dir") x += (1 - u) * (1 - u) * 900;
    if (a.mov === "sai_esq") x -= sai * sai * 1100; if (a.mov === "sai_dir") x += sai * sai * 1100;
    if (a.mov === "sobe") y += (1 - back(t)) * 760; if (a.mov === "cai") y -= (1 - u * u) * 1500; if (a.mov === "sai_cima") y -= sai * sai * 1900;
    if (a.mov === "flutua") { y += Math.sin(t * 4.2) * 26; x += Math.sin(t * 2.3) * 14; }
    const k0 = [...a.chaves].reverse().find((k) => t >= k.q * d) ?? a.chaves[0], incl = (CORPOS[k0.corpo]?.inc ?? 0) + (corre ? 13 * dir : 0);
    if (!a.caido) x -= Math.sin((incl * Math.PI) / 180) * (fig.tr + 150) * e * (p.quadro === "close" || p.quadro === "medio" ? 0.75 : 0.45); // inclinado continua no quadro
    const solta = fig.l?.umaPerna || fig.l?.roupa === "cauda";
    const ch: Chave[] = a.chaves.map((k) => { const cp = CORPOS[k.corpo] ?? {}, r = ROSTOS[k.rosto] ?? {};
      const o: Partial<PoseB> = { ...cp, ...r, cab: (cp.cab ?? 0) + (r.cab ?? 0), v: passo ? dir * Math.max(0.5, Math.abs(k.vira)) : k.vira, mx: k.olha_x, my: k.olha_y };
      if (passo) { const g = corre ? 1.3 : 1; if (solta) o.y = (o.y ?? 0) - Math.abs(Math.sin(t * 9)) * 90; else { o.p1x = (c ? -110 : 50) * g; o.p1y = c ? -56 * g : 0; o.p2x = (c ? 100 : -50) * g; o.p2y = c ? 0 : -56 * g; } if (corre) o.inc = (o.inc ?? 0) + 13 * dir; o.y = (o.y ?? 0) - (c ? 14 : 0); }
      return [k.q * d, o]; });
    const ar = p.quadro === "medio" || p.quadro === "close" || a.mov === "flutua" || a.dy < -120;
    const no = <Ator key={i} fig={fig} ch={ch} t={t} x={a.caido ? 0 : x} y={a.caido ? 0 : y} e={e} ab={ab} costas={a.costas} semChapeu={a.sem_cabeca} sombra={ar || a.caido ? null : amb.lado > 0 ? [0.5, 0.3] : [-0.3, 0.4]} naMao1={naMao(a.mao_esq, -1)} naMao2={naMao(a.mao_dir, 1)} />;
    if (!a.caido) return no; const h = rostoAlt(fig) * e * 0.55;
    return <g key={i}><ellipse cx={x} cy={y + 14} rx={h * 1.05} ry={30} fill="#1B1038" opacity={0.5} /><g transform={`translate(${x + (i % 2 ? h : -h)} ${y - fig.lt * e * 0.7}) rotate(${i % 2 ? -90 : 90})`}>{no}</g></g>;
  };
  const coisa = (o: CoisaO, i: number) => {
    const t0 = o.q * d, dt = t - t0, fim = o.ate * d; if (dt < -0.001 || (o.ate < 1 && t > fim)) return null;
    const du = Math.max(0.1, fim - t0), u = Math.min(1, dt / du); let { x, y, tam, gira } = o;
    switch (o.mov) {
      case "surge": tam *= back(dt); break;
      case "cai": { const c = Math.min(1, dt / 0.22); y -= (1 - c * c) * 1300; gira += treme(dt - 0.22, 10); break; }
      case "voa_camera": tam *= 0.5 + u * u * 6; gira += dt * 420; break;
      case "gira": gira += dt * 260; break;
      case "flutua": y += Math.sin(dt * 4) * 26; gira += Math.sin(dt * 3) * 5; break;
      case "cruza_dir": x = -250 + u * 1580; break;
      case "cruza_esq": x = 1330 - u * 1580; break;
      case "sobe": y += (1 - u) * 900; break;
      case "cresce": tam *= 0.3 + 0.9 * u * u + 0.1; break;
      case "treme": x += Math.sin(Math.floor(s * 24) * 2.4) * 9; break;
      case "balanca": gira += Math.sin(dt * 9) * 14; break;
      case "chove": return <g key={i}>{[...Array(14)].map((_, k) => { const r = (n: number) => { const v = Math.sin((k + 1) * 12.9 + n * 7.7) * 43758.5; return v - Math.floor(v); }; return <g key={k} transform={`translate(${r(1) * 1080} ${((r(2) * 2200 + Math.floor(s * 15) / 15 * 1700) % 2300) - 200}) rotate(${r(3) * 360 + s * 160}) scale(${o.tam * (0.7 + 0.5 * r(4))})`}>{desenha(o.obj, o.cor)}</g>; })}</g>;
    }
    return <g key={i} transform={`translate(${x} ${y}) rotate(${gira}) scale(${tam})`}>{desenha(o.obj, o.cor, dt)}</g>;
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
  const cena = <>{p.coisas.filter((o) => o.atras).map(coisa)}{p.atores.map(ator)}{p.coisas.filter((o) => !o.atras).map(coisa)}</>;
  const foco: P = [540, p.quadro === "medio" || p.quadro === "close" ? 850 : 1250], push = p.camera === "afasta" ? -0.03 : p.camera === "parada" ? 0.012 : p.quadro === "close" ? 0.04 : 0.028;
  const dx = p.camera === "segue_dir" ? -t * 70 : p.camera === "segue_esq" ? t * 70 : 0, nl = p.numero?.texto.length ?? 1, corpoN = Math.min(390, 1560 / nl), bn = back(t - 0.12);
  return (<AmbCtx.Provider value={amb}><div style={{ position: "absolute", inset: 0, transform: `translate(${tremor}px, ${tremor * 0.6}px) scale(${1 + Math.abs(tremor) / 500})` }}>
    <Palco img={noImp ? undefined : p.fundo} t={t} foco={foco} z={ZOOM[p.quadro] + (p.camera.startsWith("segue") ? 0.06 + 0.13 * d : 0) + (tremor ? 0.03 : 0) + (p.camera === "afasta" ? 0.045 * d : 0)} dx={dx} blur={BORRA[p.quadro]} push={push}
      ceu={noImp || !p.ceu.length ? undefined : <g><Brilhos />{p.ceu.includes("estrelas") && <Estrelas />}{p.ceu.includes("lua") && <Lua y={780} r={440} />}{p.ceu.includes("lua_canto") && <Lua x={300} y={560} r={215} />}
        {p.ceu.includes("raios") && <g><rect x={-200} y={-200} width={1500} height={2400} fill={amb.sombra} opacity={0.62} /><g transform="translate(540 800)"><Raios s={s} op={0.42} /></g></g>}{p.ceu.includes("brilho") && <circle cx={540} cy={780} r={400} fill="#FFB84A" opacity={0.5} filter="url(#b30)" />}</g>}
      frente={p.moldura && !noImp ? <g><Mato x={-20} y={1970} e={1} /><Mato x={1110} y={1990} e={1.1} /></g> : undefined}>
      {noImp ? <Impacto>{cena}</Impacto> : cena}{p.efeitos.map(efeito)}
      {p.numero && t > 0.1 && <g transform={`translate(${540 + treme(t - 0.2, 14)} 640) scale(${bn}) rotate(-3)`}><text textAnchor="middle" fontFamily="Poppins" fontWeight={900} fontSize={corpoN} fill="#FFC23A" stroke={K} strokeWidth={34} paintOrder="stroke" strokeLinejoin="round" letterSpacing={-corpoN * 0.035}>{p.numero.texto}</text>
        <text y={112} textAnchor="middle" fontFamily="Poppins" fontWeight={800} fontSize={Math.min(62, 1500 / Math.max(1, p.numero.rotulo.length))} fill="#fff" stroke={K} strokeWidth={15} paintOrder="stroke" strokeLinejoin="round">{p.numero.rotulo}</text></g>}
    </Palco></div></AmbCtx.Provider>);
};

export const Orbita: React.FC<OrbitaProps> = (props) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), s = f / fps, b = props.boca, fb = Math.round(s * 30);
  const W = React.useMemo(() => palavras(props.legendas), [props.legendas]);
  const elenco = React.useMemo(() => Object.fromEntries(props.elenco.map((x) => [x.id, figura(x)])), [props.elenco]), desenhos = React.useMemo(() => Object.fromEntries(props.desenhos.map((x) => [x.id, x.pecas])), [props.desenhos]);
  const PL = props.planos, i = PL.reduce((a, p, k) => (s >= p.t - 0.001 ? k : a), 0), ab = Math.max(b[fb] ?? 0, 0.6 * (b[fb - 1] ?? 0));
  const sons: [number, string, number][] = PL.flatMap((p, k) => [...(k ? [[p.t - 0.1, "corte", 0.28] as [number, string, number]] : []), ...(p.numero ? [[p.t + 0.12, "numero", 0.85] as [number, string, number]] : []), ...p.sons.map((x): [number, string, number] => [p.t + x.q * p.d, x.nome, x.nome === "assobio" ? 0.4 : 0.65])]);
  return (<AbsoluteFill style={{ background: "#1B1236" }}>
    <Audio src={staticFile(props.audio)} />
    {props.musica && <Audio src={staticFile(props.musica.arquivo)} volume={(q) => (props.musica?.volume ?? 0.1) * interpolate(q / fps, [0, 0.3, props.duracao - 1, props.duracao], [0.4, 1, 1, 0.4], C)} />}
    {props.ambiente && <Audio src={staticFile(`sfx/${props.ambiente}.mp3`)} loop volume={0.3} />}
    {sons.filter(([t]) => t >= 0 && t < props.duracao - 0.2).map(([t, n, v], k) => <Sequence key={k} from={Math.round(t * fps)} durationInFrames={36}><Audio src={staticFile(`sfx/${n}.mp3`)} volume={v} /></Sequence>)}
    <React.Fragment key={i}><PlanoOrbita p={PL[i]} t={s - PL[i].t} s={s} ab={ab} elenco={elenco} desenhos={desenhos} /></React.Fragment>
    <div style={{ position: "absolute", inset: 0, opacity: 0.4 }}><Vinheta /></div>
    <LegendaV6 s={s} W={W} />
  </AbsoluteFill>);
};
