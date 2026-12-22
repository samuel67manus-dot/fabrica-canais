// Elenco próprio do "e se": cabeças (espaço do centro da cabeça), peitos (espaço do quadril) e o controle do universo.
import React from "react";
import { elipse, P, poli, suave, tubo } from "./Toon2";
import { AmbCtx, K, Pc } from "./Boneco";
import type { PoseB } from "./Boneco";
import { Galinha } from "../saci/coisas";

export type Traje = "zero" | "bigorna" | "escotilha" | "faisca" | "panela" | "pausa" | "mudo" | "cueca";
export const MASCARA: Traje[] = ["escotilha"]; // cobre o rosto: sem boca, nariz e orelha
const useSil = () => !!React.useContext(AmbCtx).sil;
const Ln = ({ d, w = 5, cor = K, op = 1 }: { d: string; w?: number; cor?: string; op?: number }) => useSil() ? null : <path d={d} stroke={cor} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={op} />;
const RAIO: P[] = [[12, -70], [-40, 8], [-6, 8], [-22, 72], [40, -14], [6, -14], [34, -70]];

/** Atrás da cabeça: o aro do vilão. */
export const Atras = ({ tj, cor2 }: { tj: Traje; cor2: string }) => tj !== "zero" ? null : <g><Pc d={`${elipse([0, -70], 236, 262)} ${elipse([0, -70], 172, 198)}`} cor={cor2} w={470} rim={12} />{[-0.9, -0.3, 0.3, 0.9].map((a) => <Pc key={a} d={poli([[Math.sin(a) * 236 - 22, -70 - Math.cos(a) * 260], [Math.sin(a) * 330, -70 - Math.cos(a) * 366], [Math.sin(a) * 236 + 22, -70 - Math.cos(a) * 260]])} cor={cor2} w={50} rim={5} />)}</g>;

export const Cabeca = ({ tj, p, cor, cor2 }: { tj: Traje; p: PoseB; cor: string; cor2: string }) => {
  const x = p.v * 40;
  if (tj === "escotilha") { const h = 30 * (1 - 0.8 * Math.min(1, p.pal)) + p.sob * 0.4, rir = p.boca === "riso" || p.boca === "maroto";
    return (<g><Pc d={suave([[-146, -80], [-96, -170], [96, -170], [146, -80], [146, 80], [96, 152], [-96, 152], [-146, 80]])} cor={cor} w={290} rim={13} />
      <Pc d={elipse([x, -8], 112, 112)} cor={cor2} w={210} rim={8} /><circle cx={x} cy={-8} r={84} fill="#12314A" stroke={K} strokeWidth={9} /><path d={`M${x - 58} -40 Q${x - 40} -72 ${x - 6} -76`} stroke="#fff" strokeWidth={11} strokeLinecap="round" fill="none" opacity={0.75} />
      {([-1, 1] as const).map((l) => <ellipse key={l} cx={x + l * 32 + p.mx * 12} cy={-14 + p.my * 12} rx={14} ry={Math.max(5, h * 0.8)} fill="#8CFFE1" transform={`rotate(${p.raiva * 18 * l} ${x + l * 32} -14)`} />)}
      <path d={p.boca === "grito" || p.boca === "bico" ? elipse([x + p.mx * 12, 36], 16, 18) : `M${x - 26} ${rir ? 28 : 38} Q${x} ${rir ? 58 : 34} ${x + 26} ${rir ? 28 : 38}`} stroke="#8CFFE1" strokeWidth={9} fill="none" strokeLinecap="round" />
      <Pc d={tubo([[60, -160], [96, -238]], [16, 14], 2)} cor={cor2} w={16} rim={0} /><Pc d={elipse([98, -250], 24, 24)} cor="#FF7A3C" w={44} rim={5} /></g>); }
  if (tj === "bigorna" || tj === "cueca") return (<g><Pc d={poli([[-214, -168], [-120, -238], [176, -238], [176, -158], [96, -150], [78, -104], [122, -70], [-122, -70], [-78, -104], [-96, -140]])} cor={cor} w={330} rim={11} /><Ln d="M-110 -214 H160 M-92 -88 H92" w={7} op={0.5} /></g>);
  if (tj === "faisca") return (<g><Pc d={poli([[-118, -40], [-132, -120], [-84, -112], [-112, -206], [-36, -150], [-22, -262], [36, -158], [104, -228], [92, -126], [140, -128], [118, -40], [92, -86], [40, -70], [0, -96], [-44, -70], [-92, -86]])} cor={cor2} w={250} rim={10} /></g>);
  if (tj === "panela") return (<g><Pc d={tubo([[120, -104], [276, -132]], [32, 28], 2)} cor="#3B3242" w={30} rim={5} /><Pc d={suave([[-146, -52], [-140, -176], [-92, -206], [92, -206], [140, -176], [146, -52], [0, -40]])} cor={cor2} w={290} rim={12} /><Pc d={poli([[-154, -66], [154, -66], [150, -36], [-150, -36]])} cor={cor2} w={300} rim={0} k={7} /></g>);
  if (tj === "pausa") return (<g>{([-1, 1] as const).map((l) => <g key={l}><path d={elipse([x + l * 50, -22], 50, 50)} fill="#fff" opacity={0.16} /><path d={elipse([x + l * 50, -22], 50, 50)} fill="none" stroke={K} strokeWidth={22} /><path d={elipse([x + l * 50, -22], 50, 50)} fill="none" stroke={cor2} strokeWidth={11} /></g>)}<Ln d={`M${x - 8} -26 h16`} w={13} cor={cor2} /><Ln d="M-92 -96 Q-60 -112 -30 -104 M30 -104 Q60 -112 92 -96" w={6} op={0.4} /></g>);
  if (tj === "mudo") return (<g><path d="M-128 -20 C-150 -240 150 -240 128 -20" fill="none" stroke={K} strokeWidth={48} /><path d="M-128 -20 C-150 -240 150 -240 128 -20" fill="none" stroke={cor2} strokeWidth={28} />{[-1, 1].map((l) => <g key={l}><Pc d={elipse([l * 132, -8], 44, 66)} cor={cor2} w={80} rim={8} /><Pc d={elipse([l * 140, -8], 22, 40)} cor="#FFFDF6" w={40} rim={0} k={6} /></g>)}
    <Pc d={poli([[x - 62, 52], [x + 62, 44], [x + 66, 92], [x - 58, 100]])} cor="#FFFDF6" w={120} rim={0} k={8} /><Ln d={`M${x - 22} 58 L${x + 26} 88 M${x + 26} 56 L${x - 22} 90`} w={11} cor="#D6337C" /></g>);
  return (<g><Pc d={elipse([x * 0.9, -98], 22, 26)} cor={cor2} w={40} rim={5} /><Ln d={`M${x - 26} 108 Q${x} 124 ${x + 26} 108`} w={6} op={0.5} /></g>);
};

export const Peito = ({ tj, lt, tr, lat, cor2 }: { tj: Traje; lt: number; tr: number; lat: number; cor2: string }) => {
  if (tj === "faisca") return (<g><Pc d={poli([[-lt * 0.94, -50], [lt * 0.94, -50], [lt * 0.88, 0], [-lt * 0.88, 0]])} cor={cor2} w={lt * 2} rim={0} k={6} /><path d={poli(RAIO.map(([a, b]) => [lat + a * 1.05, -tr * 0.62 + b * 1.05]))} fill={cor2} stroke={K} strokeWidth={7} strokeLinejoin="round" /></g>);
  if (tj === "panela") return (<g><Pc d={poli([[lat - 16, -tr + 4], [lat + 16, -tr + 4], [lat + 26, -tr * 0.34], [lat, -tr * 0.2], [lat - 26, -tr * 0.34]])} cor="#E8501A" w={40} rim={0} k={6} /><Ln d={`M${lat - 46} ${-tr + 8} L${lat - lt * 0.52} ${-tr * 0.52}`} w={6} /><Pc d={poli([[lat - lt * 0.84, -tr * 0.54], [lat - lt * 0.2, -tr * 0.54], [lat - lt * 0.2, -tr * 0.16], [lat - lt * 0.84, -tr * 0.16]])} cor="#FFFDF6" w={50} rim={0} k={6} /><Ln d={`M${lat - lt * 0.7} ${-tr * 0.3} h${lt * 0.36}`} w={7} /><circle cx={lat - lt * 0.52} cy={-tr * 0.42} r={9} fill={K} /></g>);
  if (tj === "pausa") return (<g><Pc d={suave([[lat - lt * 1.12, -tr + 26], [lat, -tr + 2], [lat + lt * 1.12, -tr + 26], [lat + lt * 0.9, -tr * 0.5], [lat, -tr * 0.2], [lat - lt * 0.9, -tr * 0.5]])} cor={cor2} w={lt * 2} rim={8} /><Pc d={elipse([lat, -tr * 0.62], 42, 42)} cor="#FFD94A" w={70} rim={6} />{[-1, 1].map((l) => <Ln key={l} d={`M${lat + l * 11} ${-tr * 0.62 - 17} v34`} w={12} />)}</g>);
  if (tj === "cueca") return (<g><Pc d={poli([[-lt * 0.98, -46], [lt * 0.98, -46], [lt * 1.02, 118], [lt * 0.12, 128], [0, 62], [-lt * 0.12, 128], [-lt * 1.02, 118]])} cor="#FFFDF6" w={lt * 2} rim={8} />{[[-0.7, 0], [-0.3, -12], [0.12, 6], [0.56, -8], [0.8, 60], [-0.52, 66], [0.4, 72]].map(([a, y]) => <circle key={a} cx={a * lt} cy={y} r={17} fill="#F0412E" />)}<Pc d={poli([[-lt, -62], [lt, -62], [lt, -30], [-lt, -30]])} cor="#F0412E" w={lt * 2} rim={0} k={7} /></g>);
  if (tj === "mudo") return (<g><Ln d={`M${lat} ${-tr + 12} V0`} w={9} />{[14, 34, 52, 30, 44, 18].map((h, i) => <Ln key={i} d={`M${lat - 62 + i * 25} ${-tr * 0.55 - h} v${h * 2}`} w={13} cor={cor2} />)}</g>);
  if (tj === "bigorna") return (<g><Pc d={suave([[lat * 0.5 - lt * 0.6, -tr + 40], [lat * 0.5 + lt * 0.6, -tr + 40], [lt * 0.8, -tr * 0.4], [lt * 0.78, 60], [-lt * 0.78, 60], [-lt * 0.8, -tr * 0.4]])} cor={cor2} w={lt * 1.6} rim={0} k={7} /><Ln d={`M${lat * 0.5 - lt * 0.5} ${-tr + 56} L${-lt * 0.8} ${-tr + 4} M${lat * 0.5 + lt * 0.5} ${-tr + 56} L${lt * 0.8} ${-tr + 4}`} w={13} /><Ln d={`M${-lt * 0.44} ${-tr * 0.36} H${lt * 0.44} V${-tr * 0.1} H${-lt * 0.44} Z`} w={6} op={0.55} /></g>);
  if (tj === "escotilha") return (<g><Pc d={poli([[lat - lt * 0.6, -tr * 0.72], [lat + lt * 0.6, -tr * 0.72], [lat + lt * 0.56, -tr * 0.3], [lat - lt * 0.56, -tr * 0.3]])} cor={cor2} w={lt} rim={0} k={7} />{["#FF7A3C", "#FFD94A", "#8CFFE1"].map((c, i) => <circle key={c} cx={lat + (i - 1) * 34} cy={-tr * 0.51} r={12} fill={c} stroke={K} strokeWidth={5} />)}</g>);
  return (<g><Pc d={poli([[lat * 0.5 - lt * 0.98, -tr + 14], [lat, -tr + 74], [lat * 0.5 + lt * 0.98, -tr + 14], [lat * 0.5 + lt * 1.14, -tr - 26], [lat, -tr + 26], [lat * 0.5 - lt * 1.14, -tr - 26]])} cor={cor2} w={lt * 2} rim={8} /><Pc d={`${elipse([lat, -tr * 0.5], 52, 62)}`} cor={cor2} w={90} rim={6} /><path d={elipse([lat, -tr * 0.5], 38, 46)} fill={K} /><Ln d={`M${lat - 17} ${-tr * 0.5 - 14} A24 24 0 1 0 ${lat + 17} ${-tr * 0.5 - 14} M${lat} ${-tr * 0.5 - 28} v24`} w={9} cor="#FF5A4A" /></g>);
};

const PLAST = "#EFE6D6", BOTAO = "#F0412E";
/** Controle remoto do universo, de pé. Base em y = 185. `t0` = quando o botão afunda. */
export const Controle = ({ s, t = 0, t0 = 9 }: { s: number; t?: number; t0?: number }) => { const f = t >= t0 && t < t0 + 0.22 ? 1 : 0, sil = useSil();
  return (<g>
    <Pc d={tubo([[46, -190], [74, -268]], [14, 12], 2)} cor="#6A6078" w={14} rim={0} /><Pc d={elipse([76, -282], 22, 22)} cor={Math.floor(s * 4) % 2 ? "#FFD94A" : "#FF9A3C"} w={40} rim={4} />
    <Pc d={suave([[-96, -196], [96, -196], [110, -150], [104, 150], [82, 186], [-82, 186], [-104, 150], [-110, -150]])} cor={PLAST} w={210} rim={11} />
    <Pc d={poli([[-72, -166], [72, -166], [72, -112], [-72, -112]])} cor="#1C3A4C" w={130} rim={0} k={7} />{!sil && <path d={`M-56 -138 ${[...Array(8)].map((_, i) => `L${-56 + (i + 1) * 14} ${-138 + Math.sin(s * 9 + i * 1.7) * 15}`).join(" ")}`} stroke="#8CFFE1" strokeWidth={6} fill="none" />}
    <Pc d={elipse([0, -28], 70, 66)} cor="#6A6078" w={120} rim={0} /><Pc d={elipse([0, -38 + f * 14], 56, 52)} cor={BOTAO} w={100} rim={9} />{!sil && <ellipse cx={-18} cy={-58 + f * 14} rx={15} ry={9} fill="#fff" opacity={0.75} />}
    {[[-52, 78, "#FFD94A"], [0, 78, "#4FC7E8"], [52, 78, "#7ED957"], [-52, 132, "#C77DFF"], [0, 132, "#FF9A3C"], [52, 132, "#FFFDF6"]].map(([x, y, c]) => <Pc key={`${x}${y}`} d={elipse([x as number, y as number], 18, 15)} cor={c as string} w={30} rim={0} k={6} />)}
  </g>); };

/** Dedo descendo no botão, em close. `c` = cor da mão. */
export const Aperta = ({ t, s, c, t0 = 0.3 }: { t: number; s: number; c: string; t0?: number }) => {
  const u = t < t0 ? Math.min(1, t / t0) ** 3 : 1, r = Math.max(0, t - t0), sobe = r > 0.16 ? Math.min(1, (r - 0.16) / 0.2) * 80 : 0, y = -300 * (1 - u) - sobe + (t < t0 ? Math.sin(t * 60) * 4 : 0), sil = useSil();
  return (<g><Controle s={s} t={t} t0={t0} />
    {!sil && r > 0 && r < 0.36 && <g transform="translate(0 -34)" opacity={1 - r / 0.36}>{[...Array(14)].map((_, i) => { const g = (i / 14) * Math.PI * 2, a = 80 + r * 700, l = i % 2 ? 60 : 130; return <path key={i} d={`M${Math.cos(g) * a} ${Math.sin(g) * a} L${Math.cos(g) * (a + l)} ${Math.sin(g) * (a + l)}`} stroke="#FFF3C4" strokeWidth={15} strokeLinecap="round" />; })}</g>}
    <g transform={`translate(20 ${y - 30})`}><Pc d={tubo([[150, -470], [120, -250]], [170, 150], 3)} cor={c} w={150} />
      <Pc d={suave([[40, -290], [170, -300], [206, -210], [180, -120], [70, -110], [24, -190]])} cor={c} w={170} rim={10} />{[0, 1, 2].map((i) => <Pc key={i} d={tubo([[84 + i * 40, -170 + i * -8], [104 + i * 38, -84 - i * 12], [70 + i * 40, -96 - i * 10]], [48, 46, 40], 5)} cor={c} w={46} rim={6} />)}
      <Pc d={tubo([[70, -210], [14, -130], [-18, 0]], [66, 58, 48], 6)} cor={c} w={58} rim={8} /><Pc d={elipse([-18, -10], 13, 16)} cor="#FBE9DA" w={24} rim={0} k={5} /></g>
  </g>);
};

/** Galinha que ficou com a coisa da cabeça do dono. */
export const GalinhaDe = ({ tj, s, cor, cor2 }: { tj: Traje; s: number; cor: string; cor2: string }) => (<g transform={`translate(0 ${-Math.abs(Math.sin(s * 9)) * 16}) rotate(${Math.sin(s * 9) * 3})`}><Galinha susto />
  {tj === "escotilha" ? <g transform="translate(100 -196) scale(.44)"><Pc d={suave([[-146, -20], [-130, -120], [-70, -170], [70, -170], [130, -120], [146, -20]])} cor={cor} w={290} rim={10} /><Pc d={tubo([[20, -160], [56, -238]], [16, 14], 2)} cor={cor2} w={16} rim={0} /><Pc d={elipse([58, -250], 26, 26)} cor="#FF7A3C" w={44} rim={5} /></g>
    : <g transform={`translate(100 ${tj === "faisca" ? -186 : -176}) scale(.44)`}><Cabeca tj={tj} p={{ v: 0, pal: 0, sob: 0, raiva: 0, mx: 0, my: 0, boca: "riso" } as unknown as PoseB} cor={cor} cor2={cor2} /></g>}</g>);

/** Traseiro do grandão descendo no controle. */
export const Senta = ({ t, s, t0 = 0.24 }: { t: number; s: number; t0?: number }) => {
  const u = Math.min(1, t / t0) ** 2, r = Math.max(0, t - t0), k = 1 + 0.16 * Math.exp(-12 * r) * Math.cos(r * 34) * (r > 0 ? 1 : 0);
  return (<g><Controle s={s} t={t} t0={t0} /><g transform={`translate(0 ${-470 + u * 400}) scale(${k} ${2 - k})`}>
    <Pc d={suave([[-230, -420], [230, -420], [270, -190], [262, 0], [150, 76], [0, 40], [-150, 76], [-262, 0], [-270, -190]])} cor="#4C5B86" w={520} rim={12} />
    <Pc d={poli([[-244, -430], [244, -430], [250, -350], [-250, -350]])} cor="#7B4A2E" w={480} rim={0} k={8} />
    <Ln d="M0 -350 Q10 -150 0 40" w={9} />{[-1, 1].map((l) => <React.Fragment key={l}><Pc d={poli([[l * 70, -270], [l * 190, -270], [l * 182, -160], [l * 130, -128], [l * 78, -160]])} cor="#5C6C9C" w={110} rim={0} k={6} /></React.Fragment>)}</g></g>);
};

/** Cachecol sem fim saindo das agulhas. Cresce com o tempo. */
export const Trico = ({ t }: { t: number }) => { const n = 4 + Math.min(12, Math.floor(t * 14)), c = ["#F0412E", "#FFD94A", "#2F8F83", "#B78BE8"]; return (<g>{[...Array(n)].map((_, i) => { const x = Math.sin(i * 0.75) * 46, y = -20 + i * 36; return <Pc key={i} d={poli([[x - 78, y], [x + 78, y - 6], [x + 84, y + 40], [x - 72, y + 44]])} cor={c[i % 4]} w={150} rim={5} k={7} />; })}
  {[-1, 1].map((l) => <g key={l} transform={`rotate(${l * (34 + 12 * Math.sin(t * 40 + l))})`}><Pc d={tubo([[0, 40], [0, -150]], [14, 10], 2)} cor="#F4C13D" w={12} rim={0} /><Pc d={elipse([0, -158], 17, 17)} cor="#D6337C" w={30} rim={4} /></g>)}</g>); };
/** Caixa de som pulando com a batida. `mudo` = parou. */
export const Caixa = ({ s, mudo = false }: { s: number; mudo?: boolean }) => { const k = mudo ? 1 : 1 + 0.09 * Math.abs(Math.sin(s * 14)); return (<g transform={`translate(0 185) scale(${2 - k} ${k}) translate(0 -185)`}><Pc d={poli([[-120, -190], [120, -190], [120, 185], [-120, 185]])} cor="#D6337C" w={230} rim={11} />{[[-92, 54], [58, 88]].map(([y, r]) => <g key={y}><Pc d={elipse([0, y], r, r)} cor="#33284F" w={r * 2} rim={5} /><Pc d={elipse([0, y], r * 0.46 * k, r * 0.46 * k)} cor={mudo ? "#6A6078" : "#FFD94A"} w={r} rim={0} k={6} /></g>)}</g>); };
