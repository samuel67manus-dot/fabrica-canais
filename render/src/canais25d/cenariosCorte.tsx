// Corte das Coisas: oficina da Dona Lupa, cozinha de casa, banheiro, chão de fábrica e rua de bairro.
// Verde-escuro com laranja e amarelo. Nenhum texto: o centro de baixo fica livre para a Dona Lupa e o objeto aberto.
import React from "react";
import { Azulejo, Brilho, Grad, Grao, Longe, Manchas, Nevoa, Nuvem, Piso, SombraChao, Vinheta, Xadrez, W, H, rnd, serra } from "./pintura";

const MATA = "#0B3D2E", VERDE = "#127A5A", LAR = "#FF8C42", AMA = "#FFD166", CREME = "#FFF1DC", ACO = "#B9C4C0", BREU = "#06281E";

const Engrenagem = ({ x, y, r, cor, n = 10 }: { x: number; y: number; r: number; cor: string; n?: number }) => (<g transform={`translate(${x} ${y})`}>
  {[...Array(n)].map((_, k) => <rect key={k} x={-r * 0.14} y={-r * 1.16} width={r * 0.28} height={r * 0.4} fill={cor} transform={`rotate(${(k * 360) / n})`} />)}
  <circle r={r} fill={cor} /><circle r={r * 0.7} fill="#000000" opacity={0.16} /><circle r={r * 0.34} fill={cor} /><circle r={r * 0.14} fill={BREU} /></g>);

/** Sanefa de cortina em ondas. */
const Sanefa = ({ n, l, cor }: { n: number; l: number; cor: string }) => <g>{[...Array(n)].map((_, i) => <path key={i} d={`M${(i - n / 2) * l} 0 h${l} v60 a${l / 2} ${l / 2} 0 0 1 ${-l} 0 Z`} fill={cor} opacity={i % 2 ? 1 : 0.82} />)}</g>;

/** Casa de bairro de frente: parede, telhado de duas águas, porta e janelas (base no chão). */
const Casa = ({ x, w, a, parede, telhado, porta, base }: { x: number; w: number; a: number; parede: string; telhado: string; porta: string; base: number }) => (<g transform={`translate(${x} ${base})`}>
  <rect x={0} y={-a} width={w} height={a} fill={parede} /><rect x={w * 0.74} y={-a} width={w * 0.26} height={a} fill="#000000" opacity={0.07} />
  <path d={`M-26 ${-a} L${w / 2} ${-a - w * 0.42} L${w + 26} ${-a} Z`} fill={telhado} /><path d={`M${w / 2} ${-a - w * 0.42} L${w + 26} ${-a} L${w * 0.62} ${-a} Z`} fill="#000000" opacity={0.14} />
  <rect x={w * 0.14} y={-150} width={w * 0.24} height={150} rx={10} fill={porta} /><circle cx={w * 0.33} cy={-74} r={7} fill={AMA} />
  <rect x={w * 0.52} y={-220} width={w * 0.32} height={120} fill="#BFE6F2" stroke="#FFFFFF" strokeWidth={10} /><line x1={w * 0.68} y1={-220} x2={w * 0.68} y2={-100} stroke="#FFFFFF" strokeWidth={8} />
  {a > 430 && <g><rect x={w * 0.34} y={-a + 50} width={w * 0.32} height={110} fill="#BFE6F2" stroke="#FFFFFF" strokeWidth={10} /><line x1={w * 0.5} y1={-a + 50} x2={w * 0.5} y2={-a + 160} stroke="#FFFFFF" strokeWidth={8} /></g>}
  <rect x={-10} y={-16} width={w + 20} height={16} fill="#000000" opacity={0.12} /></g>);

export const cdc_oficina = () => { const h = 0.7 * H, px = 250, py = h - 1270, pw = W - 500, ph = 880, bal = h - 320; return (<g>
  <Grad cores={[[0, BREU], [1, "#147A5C"]]} y1={h} />
  <Manchas y0={100} y1={h - 300} cor="#000000" n={10} sem={3} op={0.2} r={260} />
  {/* painel perfurado com as ferramentas penduradas */}
  <rect x={px} y={py} width={pw} height={ph} rx={16} fill="#D2A56A" stroke="#7A4E26" strokeWidth={18} />
  {[...Array(11)].map((_, r) => [...Array(11)].map((_, c) => <circle key={`${r}-${c}`} cx={px + 50 + c * ((pw - 100) / 10)} cy={py + 50 + r * ((ph - 100) / 10)} r={6} fill="#5A3A1C" opacity={0.35} />))}
  <g transform={`translate(${px} ${py})`}>
    <g transform="translate(150 110) rotate(-16)"><rect x={-13} y={0} width={26} height={300} rx={8} fill="#8A5630" /><path d="M-80 -24 h120 q40 0 62 46 l-30 14 q-12 -20 -32 -20 h-120 Z" fill="#5A6A66" /></g>
    <g transform="translate(300 90) rotate(14)" stroke={ACO} fill="none"><line x1={0} y1={48} x2={0} y2={252} strokeWidth={30} /><circle cy={20} r={34} strokeWidth={22} /><path d="M-26 262 v34 M26 262 v34" strokeWidth={20} strokeLinecap="round" /></g>
    <g transform="translate(400 80) rotate(-9)"><rect x={-7} y={120} width={14} height={190} fill={ACO} /><rect x={-24} y={0} width={48} height={130} rx={20} fill={LAR} /><rect x={-24} y={40} width={48} height={12} fill="#C85F1E" /></g>
    <g transform="translate(580 130) rotate(5)"><path d={`M0 0 L200 24 L200 60 ${[...Array(11)].map((_, k) => `L${200 - 20 * k - 10} ${60 + 7 * k + 16} L${200 - 20 * (k + 1)} ${60 + 7 * (k + 1)}`).join(" ")} Z`} fill="#E4ECE8" /><path d="M-10 -20 h-90 q-30 0 -30 30 v110 q0 30 30 30 h90 Z" fill={LAR} /><rect x={-92} y={30} width={50} height={70} rx={20} fill="#D2A56A" /></g>
    <g transform="translate(140 520) rotate(12)" strokeLinecap="round"><line x1={-30} y1={0} x2={30} y2={200} stroke={ACO} strokeWidth={18} /><line x1={30} y1={0} x2={-30} y2={200} stroke={ACO} strokeWidth={18} /><line x1={12} y1={110} x2={34} y2={220} stroke={LAR} strokeWidth={26} /><line x1={-12} y1={110} x2={-34} y2={220} stroke={LAR} strokeWidth={26} /></g>
    <path d="M270 810 L270 520 L520 810 Z" fill={AMA} /><path d="M310 770 L310 630 L430 770 Z" fill="#D2A56A" />
    <g fill="none" stroke="#C8452E" strokeWidth={14}><circle cx={610} cy={600} r={74} /><circle cx={610} cy={600} r={52} /><circle cx={610} cy={600} r={30} /></g><rect x={604} y={500} width={12} height={36} rx={6} fill={ACO} />
    <Engrenagem x={700} y={770} r={54} cor="#7E8E88" /></g>
  {/* luminária pendente e prateleiras nos cantos */}
  <path d={`M${W / 2 - 150} 250 L${W / 2 + 150} 250 L${W / 2 + 620} ${h} L${W / 2 - 620} ${h} Z`} fill="#FFE9A8" opacity={0.07} />
  <line x1={W / 2} y1={0} x2={W / 2} y2={130} stroke={BREU} strokeWidth={10} /><path d={`M${W / 2 - 50} 130 L${W / 2 + 50} 130 L${W / 2 + 150} 250 L${W / 2 - 150} 250 Z`} fill={LAR} /><ellipse cx={W / 2} cy={250} rx={150} ry={22} fill="#FFF1C0" />
  <Brilho x={W / 2} y={300} r={900} cor={AMA} op={0.45} />
  {[0, 1].map((l) => [h - 1040, h - 740].map((y, r) => <g key={`${l}-${r}`} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}><rect x={-10} y={y} width={230} height={20} fill="#8A5630" />
    {[0, 1, 2].map((c) => { const a = 80 + 70 * rnd(l * 9 + r * 5 + c); return <rect key={c} x={12 + c * 68} y={y - a} width={56} height={a} rx={8} fill={[LAR, AMA, "#2FA07A", CREME][(l + r + c) % 4]} />; })}</g>))}
  {/* bancada de madeira no fundo: morsa à esquerda, caixa de ferramentas à direita */}
  <rect x={-10} y={bal} width={W + 20} height={330} fill="#7A4A28" />{[0, 1].map((i) => <g key={i}><rect x={396 + i * 256} y={bal + 50} width={248} height={250} rx={8} fill="#96603A" /><circle cx={i ? 680 : 616} cy={bal + 170} r={11} fill={AMA} /></g>)}
  {[0, 1].map((l) => <g key={l} transform={l ? `translate(${W} 0) scale(-1 1)` : undefined}><rect x={-10} y={bal + 30} width={390} height={290} fill="#8A5630" />{[0, 1, 2].map((i) => <g key={i}><rect x={14} y={bal + 50 + i * 88} width={346} height={72} rx={8} fill="#A86A3A" /><rect x={150} y={bal + 78 + i * 88} width={80} height={14} rx={7} fill={AMA} /></g>)}</g>)}
  <rect x={-10} y={bal - 30} width={W + 20} height={56} rx={8} fill="#C98A4E" /><rect x={-10} y={bal + 26} width={W + 20} height={14} fill="#000000" opacity={0.3} />
  <g transform={`translate(250 ${bal - 30})`}><rect x={70} y={-110} width={110} height={16} fill={ACO} /><rect x={172} y={-150} width={14} height={96} rx={7} fill={ACO} /><rect x={-90} y={-50} width={180} height={50} rx={8} fill="#C8452E" /><rect x={-70} y={-150} width={50} height={110} rx={8} fill="#E0553A" /><rect x={20} y={-150} width={50} height={110} rx={8} fill="#E0553A" /></g>
  <g transform={`translate(${W - 260} ${bal - 30})`}><path d="M-60 -130 v-40 q0 -20 20 -20 h80 q20 0 20 20 v40" stroke={BREU} strokeWidth={14} fill="none" /><rect x={-130} y={-130} width={260} height={130} rx={12} fill={LAR} /><rect x={-130} y={-80} width={260} height={14} fill="#C85F1E" /><rect x={-20} y={-98} width={40} height={36} rx={6} fill={AMA} /></g>
  <Nevoa y={h} h={90} cor="#3FAE86" op={0.3} />
  <Piso h={h} cores={["#E6C08E", "#8E6238"]} fuga={7} corFuga="#4A2E14" opFuga={0.3} />
  <Grad y0={h} y1={h + 80} cores={[[0, "#00000055"], [1, "#00000000"]]} />
  <Manchas y0={h} y1={H} cor="#5A3A1C" n={8} sem={7} op={0.15} r={220} />
  <g transform={`translate(${W / 2} ${h + 280}) scale(1 0.32)`}><Brilho x={0} y={0} r={620} cor="#FFE9A8" op={0.55} /></g>
  <Grao /><Vinheta op={0.5} /></g>); };

export const cdc_cozinha = () => { const h = 0.68 * H, az = h - 960, bal = h - 330, fx = 290, jx = W - 290; return (<g>
  <Grad cores={[[0, MATA], [1, "#157A5C"]]} y1={az} />
  <rect x={0} y={az} width={W} height={bal - az} fill="#FFF4E0" />
  {[...Array(7)].map((_, r) => [...Array(13)].map((_, c) => (r * 3 + c * 2) % 7 === 0 ? <rect key={`${r}-${c}`} x={c * 100} y={az + r * 100} width={100} height={100} fill={(r + c) % 2 ? LAR : VERDE} opacity={0.4} /> : null))}
  <Azulejo y0={az} y1={bal} t={100} cor="#D9B88A" op={0.6} />
  <rect x={0} y={az - 14} width={W} height={22} fill={AMA} />
  {/* janela à direita com sanefa laranja */}
  <g transform={`translate(${jx} ${h - 1150})`}><Grad x0={-190} x1={190} y0={-230} y1={210} cores={[[0, "#9ADCF2"], [1, "#FFF6DC"]]} /><path d="M-190 210 L-190 130 Q-60 70 60 130 Q130 100 190 140 L190 210 Z" fill="#7CC79A" />
    <rect x={-190} y={-230} width={380} height={440} fill="none" stroke={CREME} strokeWidth={28} /><line x1={0} y1={-230} x2={0} y2={210} stroke={CREME} strokeWidth={14} /><rect x={-236} y={210} width={472} height={32} rx={8} fill={CREME} />
    <g transform="translate(0 -262)"><Sanefa n={5} l={92} cor={LAR} /></g></g>
  <Brilho x={jx} y={h - 1150} r={700} cor="#FFF4D0" op={0.4} />
  {/* coifa sobre o fogão e panelas penduradas no meio */}
  <path d={`M${fx - 110} -20 h220 V${h - 1080} l110 150 h-440 l110 -150 Z`} fill="#C9D2CE" /><rect x={fx - 220} y={h - 930} width={440} height={30} fill="#9EAAA5" />
  <rect x={560} y={h - 1010} width={330} height={14} rx={7} fill={BREU} />
  <g transform={`translate(620 ${h - 1000})`}><rect x={-8} y={0} width={16} height={120} fill="#3A2A20" /><circle cy={190} r={78} fill="#C8632E" /><circle cy={190} r={58} fill="#E0824A" /></g>
  <g transform={`translate(760 ${h - 1000})`}><rect x={-7} y={0} width={14} height={100} fill="#3A2A20" /><circle cy={156} r={62} fill="#2A3A34" /><circle cy={156} r={45} fill="#3E5048" /></g>
  <g transform={`translate(858 ${h - 1000})`}><rect x={-5} y={0} width={10} height={170} fill={ACO} /><circle cy={190} r={30} fill={AMA} /></g>
  {/* armários e tampo no fundo */}
  <rect x={-10} y={bal} width={W + 20} height={340} fill="#A8642F" />
  {[...Array(4)].map((_, i) => <g key={i}><rect x={500 + i * 204} y={bal + 60} width={186} height={230} rx={10} fill="#C27E44" /><circle cx={500 + i * 204 + (i % 2 ? 28 : 158)} cy={bal + 110} r={11} fill={AMA} /></g>)}
  <rect x={-10} y={h - 34} width={W + 20} height={40} fill={BREU} opacity={0.6} />
  <rect x={-10} y={bal - 34} width={W + 20} height={46} rx={8} fill="#E9C68C" /><rect x={-10} y={bal + 12} width={W + 20} height={14} fill="#000000" opacity={0.2} />
  {/* fogão à esquerda com panela no fogo */}
  <g transform={`translate(${fx} 0)`}><rect x={-190} y={bal - 40} width={380} height={h - bal + 46} rx={10} fill="#F6F1E6" /><rect x={-190} y={h - 30} width={380} height={36} fill="#C9C2B4" />
    <rect x={-160} y={bal + 60} width={320} height={210} rx={14} fill="#26302C" /><rect x={-130} y={bal + 96} width={260} height={130} rx={10} fill="#4A3A22" /><Brilho x={0} y={bal + 170} r={120} cor={LAR} op={0.55} /><rect x={-140} y={bal + 66} width={280} height={14} rx={7} fill={ACO} />
    {[...Array(5)].map((_, i) => <circle key={i} cx={-140 + i * 70} cy={bal + 14} r={18} fill={LAR} />)}
    <rect x={-190} y={bal - 52} width={380} height={24} rx={6} fill="#26302C" /><ellipse cx={-90} cy={bal - 52} rx={74} ry={10} fill="#0E1512" /><ellipse cx={96} cy={bal - 52} rx={74} ry={10} fill="#0E1512" />
    {[0, 1, 2].map((i) => <path key={i} d={`M${-130 + i * 42} ${bal - 210} q-30 -60 0 -120 q30 -60 0 -120`} stroke="#FFFFFF" strokeWidth={16} strokeLinecap="round" fill="none" opacity={0.4} />)}
    <g transform={`translate(-90 ${bal - 56})`}><rect x={-112} y={-100} width={30} height={16} rx={8} fill="#26302C" /><rect x={82} y={-100} width={30} height={16} rx={8} fill="#26302C" /><rect x={-84} y={-120} width={168} height={120} rx={14} fill="#D9482E" /><ellipse cy={-122} rx={90} ry={16} fill="#E8684A" /><circle cy={-142} r={12} fill="#26302C" /></g>
    <g transform={`translate(100 ${bal - 56})`}><path d="M50 -70 L100 -104 L94 -78 L56 -40 Z" fill={AMA} /><path d="M-62 0 Q-70 -100 -38 -116 L38 -116 Q70 -100 62 0 Z" fill={AMA} /><path d="M-40 -112 Q0 -190 40 -112" stroke="#26302C" strokeWidth={12} fill="none" /></g></g>
  {/* potes e tábua à direita */}
  {[[1010, 150], [1110, 120], [1196, 96]].map(([x, a], i) => <g key={i}><rect x={x - 42} y={bal - 34 - a} width={84} height={a} rx={10} fill={CREME} /><rect x={x - 42} y={bal - 34 - a * 0.55} width={84} height={18} fill={VERDE} opacity={0.6} /><rect x={x - 46} y={bal - 52 - a} width={92} height={24} rx={8} fill={LAR} /></g>)}
  <g transform={`translate(890 ${bal - 34}) rotate(-7)`}><rect x={-50} y={-190} width={100} height={190} rx={16} fill="#C98A4E" /><circle cy={-160} r={12} fill="#8A5630" /></g>
  <Nevoa y={h} h={60} cor="#FFF4D0" op={0.3} />
  <Xadrez h={h} a={CREME} b="#F2B680" />
  <Grad y0={h} y1={H} cores={[[0, "#0B3D2E50"], [0.25, "#0B3D2E10"], [1, "#5A2E0E40"]]} />
  <g transform={`translate(${W / 2} ${h + 280}) scale(1 0.35)`}><Brilho x={0} y={0} r={600} cor="#FFFFFF" op={0.35} /></g>
  <Grao op={0.07} /><Vinheta op={0.35} cor={BREU} /></g>); };

export const cdc_banheiro = () => { const h = 0.7 * H, az = h - 1180, mx = 340, vx = W - 260; return (<g>
  <Grad cores={[[0, MATA], [1, "#147A5C"]]} y1={az} />
  <rect x={0} y={az} width={W} height={h - az} fill="#E2F5EC" />
  <Azulejo y0={az} y1={h} t={118} cor="#8CC9B4" op={0.6} />
  <rect x={0} y={az} width={W} height={40} fill={LAR} />{[...Array(17)].map((_, i) => <rect key={i} x={i * 80 + 10} y={az + 8} width={40} height={24} fill={AMA} />)}
  {/* basculante fosco no alto à direita */}
  <g transform={`translate(${vx} ${az - 200})`}><Brilho x={0} y={0} r={420} cor="#DFF7EC" op={0.4} /><rect x={-140} y={-110} width={280} height={220} rx={16} fill="#CFEFE0" stroke={CREME} strokeWidth={20} /><line x1={-140} y1={0} x2={140} y2={0} stroke={CREME} strokeWidth={12} /></g>
  {/* espelho com luz em cima e pia de coluna, à esquerda */}
  <g transform={`translate(${mx} ${h - 800})`}><Grad x0={-180} x1={180} y0={-250} y1={250} cores={[[0, "#D6F4FA"], [1, "#8CCAD6"]]} /><path d="M-130 250 L10 -250 L80 -250 L-60 250 Z" fill="#FFFFFF" opacity={0.35} /><path d="M10 250 L150 -250 L172 -250 L32 250 Z" fill="#FFFFFF" opacity={0.25} />
    <rect x={-180} y={-250} width={360} height={500} rx={30} fill="none" stroke={AMA} strokeWidth={24} />
    <rect x={-120} y={-336} width={240} height={30} rx={15} fill="#F6F1E6" />{[-70, 70].map((x) => <g key={x}><Brilho x={x} y={-300} r={240} cor={AMA} op={0.6} /><circle cx={x} cy={-300} r={34} fill="#FFF6D0" /></g>)}</g>
  <g transform={`translate(${mx} ${h - 380})`}><SombraChao x={0} y={400} rx={150} op={0.25} cor={MATA} /><path d="M-60 60 L-40 400 L40 400 L60 60 Z" fill="#EEF4F1" /><path d="M10 60 L20 400 L40 400 L60 60 Z" fill="#D2DEDA" />
    <path d="M0 -64 v-70 q0 -40 40 -40 h20 v30" stroke={ACO} strokeWidth={22} fill="none" strokeLinecap="round" /><circle cx={-70} cy={-78} r={18} fill={ACO} />
    <path d="M-200 -40 h400 q0 120 -120 130 h-160 q-120 -10 -120 -130 Z" fill="#FFFFFF" /><rect x={-210} y={-64} width={420} height={34} rx={14} fill="#F4F8F6" /><path d="M-196 -28 h392" stroke="#C6D6D0" strokeWidth={6} />
    <g transform="translate(150 -64)"><rect x={-14} y={-150} width={10} height={90} fill={LAR} transform="rotate(-10 -9 -70)" /><rect x={6} y={-150} width={10} height={90} fill={AMA} transform="rotate(12 11 -70)" /><rect x={-28} y={-70} width={56} height={70} rx={10} fill={VERDE} /></g>
    <rect x={-176} y={-86} width={70} height={24} rx={12} fill={LAR} /></g>
  {/* toalha, papel e vaso, à direita */}
  <rect x={vx - 140} y={h - 870} width={280} height={14} rx={7} fill={ACO} /><rect x={vx - 100} y={h - 866} width={200} height={300} rx={8} fill={LAR} /><rect x={vx - 100} y={h - 640} width={200} height={18} fill={AMA} /><rect x={vx - 100} y={h - 606} width={200} height={18} fill={AMA} />
  <g transform={`translate(${vx - 220} ${h - 330})`}><rect x={-40} y={0} width={80} height={76} fill="#F7FAF9" /><circle r={40} fill="#FFFFFF" stroke="#D2DEDA" strokeWidth={4} /><circle r={12} fill="#C6D6D0" /></g>
  <g transform={`translate(${vx} ${h + 20})`}><SombraChao x={0} y={0} rx={190} op={0.25} cor={MATA} />
    <rect x={-120} y={-520} width={240} height={250} rx={18} fill="#FFFFFF" /><rect x={-132} y={-545} width={264} height={40} rx={14} fill="#EEF4F1" /><circle cx={0} cy={-526} r={12} fill={ACO} />
    <path d="M-110 -270 h220 v40 q0 110 -70 140 l10 90 h-100 l10 -90 q-70 -30 -70 -140 Z" fill="#F2F7F5" /><ellipse cx={0} cy={-250} rx={140} ry={44} fill="#FFFFFF" stroke="#D2DEDA" strokeWidth={8} /><ellipse cx={0} cy={-250} rx={96} ry={24} fill="#DDE8E4" /></g>
  <Nevoa y={h} h={60} cor="#FFFFFF" op={0.3} />
  <Xadrez h={h} a="#F4FCF8" b="#8ED0B8" n={12} larg={0.6} />
  <Grad y0={h} y1={H} cores={[[0, "#0B3D2E40"], [0.2, "#0B3D2E08"], [1, "#0B3D2E45"]]} />
  <g transform={`translate(${W / 2} ${h + 280}) scale(1 0.35)`}><Brilho x={0} y={0} r={600} cor="#FFFFFF" op={0.4} /></g>
  <Grao op={0.07} /><Vinheta op={0.35} cor={BREU} /></g>); };

export const cdc_fabrica = () => { const h = 0.7 * H, ey = h - 260; return (<g>
  <Grad cores={[[0, "#041C15"], [1, "#0C4434"]]} y1={h} />
  {/* janelões no alto com fachos de luz */}
  {[...Array(4)].map((_, i) => { const x = 260 + i * 215; return <g key={i}><rect x={x} y={230} width={160} height={330} fill="#CFF2DC" opacity={0.55} /><g stroke={BREU} strokeWidth={10}><line x1={x + 80} y1={230} x2={x + 80} y2={560} /><line x1={x} y1={340} x2={x + 160} y2={340} /><line x1={x} y1={450} x2={x + 160} y2={450} /></g><path d={`M${x} 560 L${x + 160} 560 L${x + 400} ${h} L${x + 60} ${h} Z`} fill="#CFF2DC" opacity={0.05} /></g>; })}
  {/* engrenagens grandes ao fundo */}
  <Longe blur={3}><Engrenagem x={W * 0.5} y={h - 760} r={300} cor="#7E9E94" n={14} /><Engrenagem x={W * 0.5 + 400} y={h - 1040} r={190} cor="#C9862E" /><Engrenagem x={W * 0.5 - 390} y={h - 1030} r={230} cor="#B8962E" n={12} /></Longe>
  <Nevoa y={h - 620} h={420} cor="#0C4434" op={0.3} />
  {/* tubos: um corre no alto, um desce à esquerda com registro */}
  <rect x={-10} y={640} width={W + 20} height={54} fill="#E0752E" /><rect x={-10} y={640} width={W + 20} height={14} fill="#FFB070" opacity={0.6} />{[...Array(5)].map((_, i) => <rect key={i} x={250 + i * 250} y={628} width={26} height={78} rx={6} fill="#B85A1E" />)}
  <rect x={140} y={-10} width={60} height={h - 250} fill="#E0752E" /><rect x={140} y={-10} width={16} height={h - 250} fill="#FFB070" opacity={0.6} />{[420, 980].map((y) => <rect key={y} x={128} y={y} width={84} height={26} rx={6} fill="#B85A1E" />)}
  <g transform={`translate(170 ${h - 760})`}><circle r={64} fill="none" stroke={AMA} strokeWidth={18} />{[0, 60, 120].map((a) => <rect key={a} x={-7} y={-64} width={14} height={128} fill={AMA} transform={`rotate(${a})`} />)}<circle r={18} fill={BREU} /></g>
  {/* tanque com manômetro à direita */}
  <g transform={`translate(${W - 180} ${h})`}><rect x={-20} y={-900} width={40} height={160} fill="#E0752E" /><rect x={-120} y={-760} width={240} height={770} rx={110} fill="#2A9272" /><rect x={-120} y={-200} width={240} height={210} fill="#2A9272" /><rect x={-104} y={-700} width={50} height={690} rx={25} fill="#FFFFFF" opacity={0.12} />
    {[-560, -300].map((y) => <rect key={y} x={-128} y={y} width={256} height={22} fill="#1A6A52" />)}<circle cy={-430} r={46} fill={CREME} stroke={BREU} strokeWidth={8} /><line x1={0} y1={-430} x2={22} y2={-456} stroke="#C8452E" strokeWidth={8} strokeLinecap="round" /></g>
  {/* lâmpadas industriais */}
  {[W * 0.34, W * 0.7].map((x) => <g key={x}><line x1={x} y1={0} x2={x} y2={90} stroke={BREU} strokeWidth={8} /><path d={`M${x - 40} 90 L${x + 40} 90 L${x + 110} 170 L${x - 110} 170 Z`} fill="#26302C" /><ellipse cx={x} cy={170} rx={110} ry={16} fill="#FFF1C0" /><Brilho x={x} y={200} r={620} cor={AMA} op={0.3} /></g>)}
  {/* esteira com caixas */}
  {[120, 480, 840].map((x) => <g key={x}><rect x={x - 12} y={ey + 56} width={24} height={h - ey - 50} fill="#3E4A46" /><rect x={x - 50} y={h - 6} width={100} height={16} rx={6} fill="#26302C" /></g>)}
  {[150, 440, 720].map((x, i) => <g key={x}><rect x={x - 80} y={ey - 140 - i % 2 * 30} width={160} height={140 + i % 2 * 30} fill="#D2A56A" /><rect x={x - 12} y={ey - 140 - i % 2 * 30} width={24} height={140 + i % 2 * 30} fill="#B8864A" /><rect x={x - 80} y={ey - 140 - i % 2 * 30} width={160} height={10} fill="#000000" opacity={0.15} /></g>)}
  <rect x={-40} y={ey} width={950} height={56} rx={28} fill="#26302C" /><rect x={-10} y={ey} width={890} height={12} fill="#4E5C57" />{[...Array(9)].map((_, i) => <circle key={i} cx={40 + i * 105} cy={ey + 30} r={17} fill={ACO} />)}<rect x={-10} y={ey + 56} width={890} height={16} fill={AMA} />
  <Nevoa y={h} h={110} cor="#6FCFA8" op={0.35} />
  <Piso h={h} cores={["#C6D6CA", "#5E7A6C"]} fuga={6} ladrilho={6} corFuga={MATA} opFuga={0.16} />
  <rect x={0} y={h + 6} width={W} height={30} fill={AMA} />{[...Array(28)].map((_, i) => <path key={i} d={`M${i * 48 - 20} ${h + 36} l24 -30 h24 l-24 30 Z`} fill="#26302C" />)}
  <Manchas y0={h + 60} y1={H} cor={MATA} n={8} sem={7} op={0.18} r={220} />
  <g transform={`translate(${W / 2} ${h + 300}) scale(1 0.32)`}><Brilho x={0} y={0} r={640} cor="#FFF1C0" op={0.45} /></g>
  <Grao /><Vinheta op={0.5} /></g>); };

export const cdc_rua = () => { const h = 0.66 * H, cal = h + 190, px = 240, py = h + 380; const copa: [number, number, number, string][] = [[-150, -760, 190, "#2E8A5A"], [60, -820, 230, "#37A068"], [-40, -960, 200, "#49B87A"], [150, -700, 170, "#2E8A5A"], [-60, -800, 120, "#5ACB8A"]]; return (<g>
  <Grad cores={[[0, "#58B8E0"], [0.7, "#BDE6EA"], [1, CREME]]} y1={h} />
  <Brilho x={W * 0.7} y={300} r={600} cor="#FFF4C8" op={0.7} />
  <Nuvem x={W * 0.52} y={520} s={1.2} /><Nuvem x={W * 0.86} y={820} s={0.8} op={0.75} />
  <Longe blur={3}><path d={serra(h, h - 620, h - 470, 6, 17)} fill="#9AD2B4" /></Longe>
  {[90, 330, 610, 900, 1230].map((x, i) => <circle key={x} cx={x} cy={h - 420 - 60 * rnd(i + 5)} r={130 + 40 * rnd(i)} fill={i % 2 ? "#3E9A6A" : "#4CAE7A"} />)}
  <Nevoa y={h - 430} h={140} cor={CREME} op={0.35} />
  {/* casas do outro lado da rua */}
  <Casa x={-70} w={330} a={400} parede="#FFE2B0" telhado={LAR} porta={VERDE} base={h - 34} /><Casa x={300} w={290} a={520} parede="#F7F0E0" telhado="#C8553A" porta={MATA} base={h - 34} />
  <Casa x={630} w={330} a={380} parede="#FFD9A0" telhado={VERDE} porta="#C8553A" base={h - 34} /><Casa x={990} w={350} a={470} parede="#F4E8D0" telhado={LAR} porta={VERDE} base={h - 34} />
  <rect x={0} y={h - 34} width={W} height={40} fill="#E8DCC6" />
  {/* asfalto, meio-fio e a calçada de perto (clara) */}
  <Grad y0={h} y1={cal} cores={[[0, "#A9A7A2"], [1, "#8F8D8C"]]} />
  {[...Array(6)].map((_, i) => <rect key={i} x={40 + i * 230} y={h + 84} width={120} height={14} fill={CREME} opacity={0.9} />)}
  <rect x={0} y={cal} width={W} height={34} fill="#FBF3E4" /><rect x={0} y={cal + 34} width={W} height={10} fill="#000000" opacity={0.15} />
  <Grad y0={cal + 34} y1={H} cores={[[0, "#F2E4CA"], [1, "#BFA482"]]} />
  <g stroke="#8A6E4A" strokeWidth={3} opacity={0.3}>{[...Array(13)].map((_, i) => { const k = i - 6; return <line key={i} x1={W / 2 + k * 170} y1={cal + 34} x2={W / 2 + k * 420} y2={H} />; })}
    {[...Array(4)].map((_, i) => { const u = (i + 1) / 5, y = cal + 34 + (H - cal - 34) * u * u; return <line key={`h${i}`} x1={0} y1={y} x2={W} y2={y} />; })}</g>
  <Manchas y0={cal + 60} y1={H} cor="#8A6E4A" n={8} sem={4} op={0.14} r={220} />
  {/* poste com fios e lâmpada, à esquerda */}
  {[-130, -60, 60, 130].map((dx, i) => <g key={dx} stroke="#26302C" strokeWidth={4} fill="none" opacity={0.7}><path d={`M${px + dx} ${py - 1530} Q700 ${py - 1380 + i * 14} ${W + 20} ${py - 1560 + i * 10}`} /><path d={`M${px + dx} ${py - 1530} L-20 ${py - 1470 + i * 8}`} /></g>)}
  <g transform={`translate(${px} ${py})`}><SombraChao x={30} y={0} rx={110} op={0.3} /><rect x={-17} y={-1560} width={34} height={1560} fill="#6E4A30" /><rect x={3} y={-1560} width={14} height={1560} fill="#000000" opacity={0.15} />
    <rect x={-150} y={-1500} width={300} height={22} rx={6} fill="#5A3A24" />{[-130, -60, 60, 130].map((x) => <rect key={x} x={x - 8} y={-1530} width={16} height={30} rx={4} fill={ACO} />)}
    <path d="M0 -1130 q110 -70 200 -20" stroke="#3E4A46" strokeWidth={14} fill="none" /><path d="M156 -1160 h96 l-16 42 h-64 Z" fill="#3E4A46" /><ellipse cx={204} cy={-1116} rx={34} ry={10} fill={AMA} /></g>
  {/* árvore e hidrante, à direita */}
  <g transform={`translate(${W - 190} ${h + 400})`}><SombraChao x={-30} y={0} rx={230} op={0.25} /><rect x={-80} y={-14} width={160} height={30} rx={6} fill="#8A6E4A" opacity={0.6} />
    <path d="M-34 0 Q-20 -300 -30 -640 L30 -640 Q24 -300 40 0 Z" fill="#7A4E2E" /><path d="M6 0 Q10 -300 4 -640 L30 -640 Q24 -300 40 0 Z" fill="#5E3A20" />{copa.map(([x, y, r, c], i) => <circle key={i} cx={x} cy={y} r={r} fill={c} />)}</g>
  <g transform={`translate(${W - 300} ${h + 330})`}><SombraChao x={0} y={0} rx={60} ry={14} op={0.3} /><rect x={-52} y={-78} width={104} height={24} rx={10} fill="#E0752E" /><rect x={-30} y={-110} width={60} height={110} rx={8} fill={LAR} /><path d="M-30 -108 q30 -40 60 0 Z" fill="#E0752E" /><rect x={-38} y={-12} width={76} height={14} rx={5} fill="#E0752E" /></g>
  <Grao op={0.07} /><Vinheta op={0.25} cor="#3A2A1A" /></g>); };

export const CORTE = { cdc_oficina, cdc_cozinha, cdc_banheiro, cdc_fabrica, cdc_rua };
export const H_CORTE = { cdc_oficina: 0.7, cdc_cozinha: 0.68, cdc_banheiro: 0.7, cdc_fabrica: 0.7, cdc_rua: 0.66 };
