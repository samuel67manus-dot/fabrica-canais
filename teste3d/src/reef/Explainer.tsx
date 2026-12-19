// Didactic insert: the claw seen big, on a plain backdrop, while the narration explains it (3D returns for the consequences).
// Frame ranges follow voice/words.json and the story beats (cock0 328, cock1 420, snap 438, jet0 762, collapse 1169).
import React from "react";
import { AbsoluteFill, Easing, interpolate, random } from "remotion";

export const EXPLAINER: [number, number][] = [[306, 578], [589, 1169]];
const INK = "#1a0628", RED = "#ff3b12", ORANGE = "#ff6a1a", BELLY = "#ffc08a", CYAN = "#8ff3ff", YELLOW = "#ffd21e";
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const k = (f: number, a: number, b: number, e: (n: number) => number = Easing.out(Easing.cubic)) => interpolate(f, [a, b], [0, 1], { ...CL, easing: e });
const pop = (f: number, t: number) => interpolate(f, [t, t + 12], [0, 1], { ...CL, easing: Easing.bezier(0.34, 1.7, 0.64, 1) });

const Label: React.FC<{ f: number; t: number; x: number; y: number; size?: number; color?: string; children: string }> = ({ f, t, x, y, size = 62, color = "#fff", children }) =>
  f < t ? null : (
    <text transform={`translate(${x} ${y}) scale(${pop(f, t)})`} textAnchor="middle" fontFamily="'Arial Black', Arial, sans-serif" fontSize={size} fill={color} stroke={INK} strokeWidth={size / 5} strokeLinejoin="round" paintOrder="stroke">{children}</text>
  );
const Leader: React.FC<{ d: string; on: boolean }> = ({ d, on }) => (on ? <path d={d} fill="none" stroke="#fff" strokeWidth={7} strokeDasharray="4 18" strokeLinecap="round" /> : null);

// pistol claw pointing right; hinge at (0,0); open = dactyl angle in degrees
const Claw: React.FC<{ open: number }> = ({ open }) => (
  <g stroke={INK} strokeWidth={15} strokeLinejoin="round">
    <path d="M -520 150 Q -430 40 -270 40 L -250 170 Q -400 190 -470 260 Z" fill={ORANGE} />
    {/* palm + fixed finger with the socket */}
    <path d="M -300 -60 Q -140 -150 20 -20 L 110 40 Q 150 66 190 40 L 215 20 Q 290 25 420 -5 Q 340 130 110 180 Q -170 230 -300 130 Q -350 40 -300 -60 Z" fill={RED} />
    <path d="M -260 90 Q -80 180 180 120" fill="none" stroke={BELLY} strokeWidth={26} strokeLinecap="round" />
    <path d="M 100 34 Q 150 100 205 26" fill={INK} />
    {/* movable finger with the plunger */}
    <g transform={`rotate(${-open})`}>
      <path d="M -60 -90 Q 160 -200 430 -30 Q 300 -20 205 -8 L 180 62 Q 152 90 124 62 L 108 -6 Q 30 -8 -30 10 Q -90 -30 -60 -90 Z" fill={ORANGE} />
      <path d="M -10 -105 Q 160 -160 330 -65" fill="none" stroke={BELLY} strokeWidth={24} strokeLinecap="round" />
    </g>
    <circle r={38} fill={BELLY} />
  </g>
);

const Fish: React.FC<{ x: number; y: number; e?: number; dazed?: boolean }> = ({ x, y, e = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${e})`} stroke={INK} strokeWidth={13} strokeLinejoin="round">
    <path d="M 95 0 L 190 -80 L 190 80 Z" fill="#ffb52e" />
    <ellipse rx={130} ry={105} fill="#3da9ff" />
    <path d="M -126 20 Q 0 135 126 20 Q 0 70 -126 20 Z" fill="#dff1ff" stroke="none" />
    <circle cx={-52} cy={-25} r={30} fill="#fff" /><circle cx={-60} cy={-25} r={13} fill={INK} stroke="none" />
  </g>
);

// corte seco a cada ~3 s dentro da aula: [quadro, cor do centro, cor da borda, foco x, zoom]
const CORTES: [number, string, string, number, number][] = [
  [306, "#1f6f9e", "#06122e", 540, 1], [372, "#c04fd8", "#5a1275", 540, 1], [438, "#a3355f", "#2a0718", 540, 1], [505, "#35c9e8", "#0d5c8c", 700, 1.35], [589, "#7a2f8f", "#1c0630", 700, 1.3], [645, "#1f6f9e", "#06122e", 540, 1], [700, "#0f8a7a", "#032a2c", 330, 1.45],
  [762, "#1f6f9e", "#06122e", 540, 1], [849, "#3b3fa8", "#0b0c33", 720, 1.3], [925, "#0f8a7a", "#032a2c", 540, 1], [991, "#a3355f", "#2a0718", 540, 1], [1080, "#5a2ca0", "#14052e", 760, 1.5],
];

export const Explainer: React.FC<{ f: number }> = ({ f }) => {
  const r = EXPLAINER.find(([a, b]) => f >= a && f < b);
  if (!r) return null;
  const first = r[0] === 306;
  const snapAt = first ? 438 : 762;
  const open = first
    ? (f < snapAt ? 58 * k(f, 328, 415, Easing.inOut(Easing.cubic)) : 58 * (1 - k(f, snapAt, snapAt + 3, Easing.linear)))
    : (f < snapAt ? 58 * k(f, 703, 745, Easing.inOut(Easing.cubic)) : 58 * (1 - k(f, snapAt, snapAt + 3, Easing.linear)));
  const shake = Math.max(f >= snapAt && f < snapAt + 14 ? 1 - (f - snapAt) / 14 : 0, f > 1100 ? k(f, 1100, 1168) * 0.7 : 0);
  const dx = (random(`ex${f}`) - 0.5) * 44 * shake, dy = (random(`ey${f}`) - 0.5) * 44 * shake;
  // claw placement: big while it is the subject, moves left to make room for fish, jet and bubble
  const move = first ? 0 : k(f, 589, 620);
  const cx = interpolate(move, [0, 1], [590, 330]), cy = interpolate(move, [0, 1], [900, 920]), cs = interpolate(move, [0, 1], [1, 0.62]);
  const push = 1 + 0.07 * k(f, r[0], r[1], Easing.linear);
  const tipX = cx + 210 * cs, tipY = cy + 20 * cs;
  const jet = f >= 762 && !first ? k(f, 762, 850) : 0;
  const bx = 780, by = tipY;
  const grow = k(f, 855, 960), shut = k(f, 1010, 1168, Easing.in(Easing.cubic));
  const R = 215 * grow * (1 - 0.93 * shut) * (1 + 0.03 * Math.sin(f * 0.5));
  const corte = [...CORTES].reverse().find(([t]) => f >= t)!;
  const [, corA, corB, foco, zoom] = corte;
  const wipe = k(f, r[0], r[0] + 10, Easing.linear);
  return (
    <AbsoluteFill style={{ clipPath: `circle(${wipe * 150}% at 50% 47%)` }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <radialGradient id="exbg" cx="50%" cy="45%" r="70%"><stop offset="0" stopColor={corA} /><stop offset="1" stopColor={corB} /></radialGradient>
        <rect width={1080} height={1920} fill="url(#exbg)" />
        {Array.from({ length: 26 }, (_, i) => {
          const y = random(`wy${i}`) * 1920, x = ((random(`wx${i}`) * 1500 - f * (3 + random(`wv${i}`) * 6)) % 1500 + 1500) % 1500 - 200;
          return <path key={i} d={`M ${x} ${y} q 45 -16 90 0 t 90 0`} fill="none" stroke={CYAN} strokeWidth={5} opacity={0.16} strokeLinecap="round" />;
        })}
        <g transform={`translate(${540 + dx} ${900 + dy}) scale(${push * zoom}) translate(${-foco} -900)`}>
          {jet > 0 && f < 1010 && [-1, 0, 1].map((i) => (
            <path key={i} d={`M ${tipX} ${tipY + i * 16} L ${tipX + (bx + 90 - tipX) * jet} ${tipY + i * (16 + 46 * jet)}`} stroke={i ? CYAN : "#fff"} strokeWidth={i ? 20 : 40} strokeDasharray="70 30" strokeDashoffset={-f * 34} strokeLinecap="round" opacity={(1 - k(f, 900, 1000)) * 0.95} />
          ))}
          <g transform={`translate(${cx} ${cy}) scale(${cs})`}><Claw open={open} /></g>
          {f >= snapAt && f < snapAt + 10 && Array.from({ length: 11 }, (_, i) => <line key={i} x1={tipX + 60 * Math.cos(i * 0.571)} y1={tipY + 60 * Math.sin(i * 0.571)} x2={tipX + (110 + 22 * (f - snapAt)) * Math.cos(i * 0.571)} y2={tipY + (110 + 22 * (f - snapAt)) * Math.sin(i * 0.571)} stroke="#fff" strokeWidth={16} strokeLinecap="round" />)}

          {/* s05: the claw never touches the fish */}
          {!first && f < 700 && <>
            <Fish x={870} y={tipY} e={0.9 * pop(f, 595)} />
            <path d={`M ${tipX + 90} ${tipY} L 720 ${tipY}`} stroke="#fff" strokeWidth={10} strokeDasharray="8 24" strokeDashoffset={-f * 2} strokeLinecap="round" />
            <Label f={f} t={625} x={600} y={tipY - 40} size={70} color={YELLOW}>GAP</Label>
          </>}

          {/* the bubble and the sea closing it */}
          {!first && grow > 0 && R > 1 && <g transform={`translate(${bx} ${by})`}>
            <circle r={R} fill={CYAN} fillOpacity={0.14 + 0.5 * shut} stroke="#fff" strokeWidth={13} />
            <path d={`M ${-R * 0.62} ${-R * 0.25} A ${R * 0.68} ${R * 0.68} 0 0 1 ${-R * 0.1} ${-R * 0.66}`} fill="none" stroke="#fff" strokeWidth={15} strokeLinecap="round" />
          </g>}
          {!first && f >= 1005 && Array.from({ length: 8 }, (_, i) => {
            const a = i * 45 + 22, d = R + 52 + 26 * ((f % 14) / 14 < 0.5 ? 1 - (f % 14) / 7 : 0);
            return <g key={i} transform={`translate(${bx} ${by}) rotate(${a}) translate(${d} 0) scale(${pop(f, 1008 + i * 2)})`}><path d="M 0 0 L 58 -44 L 58 -17 L 130 -17 L 130 17 L 58 17 L 58 44 Z" fill={YELLOW} stroke={INK} strokeWidth={9} strokeLinejoin="round" /></g>;
          })}
        </g>

        {!first && f < 700 && <Label f={f} t={610} x={540} y={430} size={92}>NEVER TOUCHED</Label>}
        {first ? <>
          <Label f={f} t={310} x={540} y={350} size={84}>THE BIG CLAW</Label>
          <Leader on={f >= 352 && f < 438} d="M 300 660 L 640 800" />{f < 470 && <Label f={f} t={352} x={260} y={640} color={YELLOW}>PLUNGER</Label>}
          <Leader on={f >= 374 && f < 438} d="M 800 1210 L 750 980" />{f < 470 && <Label f={f} t={374} x={800} y={1270} color={YELLOW}>SOCKET</Label>}
          {f < 438 ? <Label f={f} t={395} x={540} y={490} size={66} color={CYAN}>1. OPEN AND LOCK</Label> : <Label f={f} t={440} x={540} y={500} size={110} color={YELLOW}>2. SNAP!</Label>}
          {f >= 470 && <g>
            <Label f={f} t={470} x={310} y={1200} size={52}>YOUR BLINK: 0.1 s</Label><rect x={100} y={1225} width={880 * k(f, 480, 560, Easing.linear)} height={36} rx={18} fill={CYAN} />
            <Label f={f} t={490} x={310} y={1340} size={52} color={YELLOW}>CLAW: 0.001 s</Label><rect x={100} y={1365} width={10} height={36} rx={5} fill={YELLOW} />
            <Label f={f} t={530} x={540} y={650} size={96} color={CYAN}>100× FASTER</Label>
          </g>}
        </> : f >= 700 && <>
          {f < 849 && <><Label f={f} t={706} x={540} y={390} size={72} color={CYAN}>3. IT SHOOTS WATER</Label><Label f={f} t={790} x={660} y={620} size={96} color={YELLOW}>90 km/h</Label></>}
          {f >= 849 && f < 991 && <><Label f={f} t={852} x={540} y={390} size={72} color={CYAN}>4. A BUBBLE FORMS</Label><Label f={f} t={915} x={720} y={1250} size={60}>ALMOST EMPTY</Label></>}
          {f >= 991 && <><Label f={f} t={993} x={540} y={390} size={72} color={CYAN}>5. THE SEA CRUSHES IT</Label><Label f={f} t={1070} x={720} y={1290} size={60} color={YELLOW}>FROM EVERY SIDE</Label></>}
        </>}
      </svg>
    </AbsoluteFill>
  );
};
