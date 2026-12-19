// Timeline of the reef short ("The Shrimp That Claps Underwater"): shots timed to the voice (voice/index.json sentence
// times, 30 fps), story state per frame, and the camera grammar of the cartoon-3d-short skill: cuts on big reframes,
// smootherstep glides of 18-40 f, every hold creeps (push-in), 7-frame kicks on impacts.
// Everything is a pure function of the frame number, so stills and parallel render chunks agree.
export const FPS = 30;
export const TOTAL = 2240;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 3;
export const seg = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
/** piecewise-linear through [frame, value] points */
export const lin = (pts: [number, number][], x: number) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
  }
  return pts[pts.length - 1][1];
};

// ---------------- beats (frames) ----------------
// sentence starts (s*30): s01 9, s02 137, s03 290, s04 417, s05 518, s06 708, s07 852, s08 1021, s09 1205, s10 1533, s11 1651, s12 1777, s13 1918
export const B = {
  finger: 0, clap1: 38,        // s01: Gus stunned
  flash: 125,                  // white flash, end of the hook
  noise0: 99999,
  cock0: 328, cock1: 420,      // s03 claw cocks "like a hammer"
  snap: 438,                   // s04 "Snap"
  jet0: 762, bubble0: 862,     // s06 jet, s07 bubble
  collapse: 1169,              // s09 "Boom"
  jar0: 99999, spark: 1449, sun0: 1345, drops0: 1490, pull: 99999, slam: 99999,
  pump0: 99999, hot: 99990, flash2: 99999,
  float0: 99999, drag: 99999,
  bump: 1740,                  // s12 cannot see
  dot0: 1800, flick: 1939, bang: 1977, dive: 99999,
};

export type Light = "day" | "golden" | "deep";
export type ShotDef = { id: number; a: number; b: number; light: Light };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 125, light: "day" },
  { id: 2, a: 125, b: 277, light: "day" },
  { id: 3, a: 277, b: 432, light: "golden" },
  { id: 4, a: 432, b: 592, light: "golden" },
  { id: 5, a: 592, b: 706, light: "deep" },
  { id: 6, a: 706, b: 852, light: "deep" },
  { id: 7, a: 852, b: 996, light: "deep" },
  { id: 8, a: 996, b: 1171, light: "day" },
  { id: 9, a: 1171, b: 1302, light: "day" },
  { id: 10, a: 1302, b: 1492, light: "deep" },
  { id: 11, a: 1492, b: 1696, light: "deep" },
  { id: 12, a: 1696, b: 1781, light: "deep" },
  { id: 13, a: 1781, b: 1926, light: "golden" },
  { id: 14, a: 1926, b: 2016, light: "golden" },
  { id: 15, a: 2016, b: 2240, light: "golden" },
];
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const FLASH_AT = B.flash;

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mixC = (a: Cam, b: Cam, k: number): Cam => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: a.fov + (b.fov - a.fov) * k, roll: a.roll + (b.roll - a.roll) * k,
});
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mixC(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
// orbit around the subject. |azimuth| <= 60: the characters are camera-facing cards, further round would flip screen direction
const orbit = (look: V3, dist: number, az0: number, az1: number, el: number, f0: number, n: number, fov = 40) => (f: number): Shot => {
  const u = smooth(seg(f, f0, f0 + n)), a = ((az0 + (az1 - az0) * u) * Math.PI) / 180, e = (el * Math.PI) / 180;
  // cartoon-3d-short skill: every hold creeps in (never a frozen frame), 4 deg rolls on some shots
  const d = dist * 0.93 * (1 - Math.min(0.16, 0.0016 * Math.max(0, f - f0))), roll = ROLLS[f0] ?? 0;
  return { pos: [look[0] + d * Math.cos(e) * Math.sin(a), look[1] + d * Math.sin(e), look[2] + d * Math.cos(e) * Math.cos(a)], look, fov, roll };
};
const ROLLS: Record<number, number> = { 75: 0.07, 355: -0.07, 505: 0.07, 1095: -0.07, 1235: 0.07, 1855: -0.06 };
type K3 = Key[];
const CAMS: Record<number, K3> = {
  1: [{ f: 0, s: orbit([1.3, 0.55, 0], 8.2, -35, 0, 2, 0, 75, 42) }, { f: 75, cut: true, s: orbit([2.0, 0.75, 0], 4.4, 25, 40, 4, 75, 50) }],
  2: [{ f: 125, s: orbit([1.0, 0.45, 0], 8.0, -10, 10, 18, 125, 90, 44) }, { f: 205, cut: true, s: orbit([0.25, 0.35, 0.2], 4.0 * 1.25, -20, -5, 6, 205, 72) }],
  3: [{ f: 277, s: orbit([1.5, 0.55, 0], 8.0, 50, 20, 8, 277, 80, 42) }, { f: 355, cut: true, s: orbit([0.25, 0.35, 0.2], 3.8 * 1.25, -45, -20, 5, 355, 75) }],
  4: [{ f: 432, s: orbit([0.4, 0.35, 0.2], 4.0, 5, 45, 2, 432, 70, 38) }, { f: 505, cut: true, s: orbit([0.25, 0.35, 0.2], 3.6 * 1.25, -30, -40, 14, 505, 85) }],
  5: [{ f: 592, s: orbit([1.4, 0.45, 0], 8.0, -50, 10, 22, 592, 110, 42) }],
  6: [{ f: 706, s: orbit([1.4, 0.45, 0.2], 8.0, -5, -40, 1, 706, 70) }, { f: 778, cut: true, s: orbit([2.2, 0.6, 0.2], 5.0, 35, 60, 6, 778, 70) }],
  7: [{ f: 852, s: orbit([2.6, 0.8, 0.3], 4.2, -60, 0, 10, 852, 140) }],
  8: [{ f: 996, s: orbit([2.6, 0.75, 0.3], 5.6, 40, 15, 28, 996, 100) }, { f: 1095, cut: true, s: orbit([2.6, 0.75, 0.3], 2.8, 15, -25, -8, 1095, 76) }],
  9: [{ f: 1171, s: orbit([2.4, 0.9, 0.2], 6.4, -30, -5, 0, 1171, 60, 42) }, { f: 1235, cut: true, s: orbit([2.9, 0.95, 0.2], 3.8, 30, 50, -6, 1235, 61) }],
  10: [{ f: 1302, s: orbit([2.6, 1.6, 0], 7.6, 0, 30, -10, 1302, 90, 46) }, { f: 1395, cut: true, s: orbit([2.6, 1.0, 0.3], 4.4, -40, -10, 12, 1395, 91) }],
  11: [{ f: 1492, s: orbit([0.25, 0.35, 0.2], 3.8 * 1.25, -15, 15, 8, 1492, 90) }, { f: 1585, cut: true, s: orbit([0.3, 0.5, 0], 9.0, 10, 30, 45, 1585, 105, 44) }],
  12: [{ f: 1696, s: orbit([1.9, 0.35, 0.2], 5.0, 45, 30, 10, 1696, 80) }],
  13: [{ f: 1781, s: orbit([-0.8, 0.45, 0], 8.6, -35, -5, 14, 1781, 70, 44) }, { f: 1855, cut: true, s: orbit([-1.6, 0.45, 0], 4.2, 20, 35, 3, 1855, 64) }],
  14: [{ f: 1926, s: orbit([-0.6, 0.4, 0], 9.6, -55, -30, 6, 1926, 83) }],
  15: [{ f: 2016, s: orbit([-0.6, 0.45, 0], 9.6, 35, 0, 12, 2016, 100) }, { f: 2120, cut: true, s: orbit([0.25, 0.35, 0.2], 4.0 * 1.25, -25, 0, 4, 2120, 120) }, { f: 2170, cut: true, s: orbit([-0.6, 0.5, 0], 9.8, 30, -20, 20, 2170, 70) }],
};

const KICKS: [number, number][] = [[B.clap1 / FPS, 1.2], [B.snap / FPS, 1.4], [B.collapse / FPS, 1.8], [B.bump / FPS, 1.0]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
export const camAt = (f: number): Cam => {
  const id = shotAt(f).id, c = run(CAMS[id], f), a = kickAt(f / FPS);
  if (!a) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a;
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};

// ---------------- lens (thin-lens depth of field) ----------------
// cInf = blur radius in px at 1080x1920 for things at infinity; 0 = sharp. focus = world point (else the look point).
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
// skill table: close-ups blur 13 px, medium 10, wides sharp
export const DOF: Dof[] = Object.values(CAMS).flat().map((k): Dof => {
  const c = k.s(k.f), d = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]);
  // "he can barely see": the whole frame goes soft (focus pulled to the lens)
  return k.f === 1696 ? { f: k.f, cInf: 11, focus: () => [1.3, 0.8, 3.4] } : { f: k.f, cInf: d <= 4.4 ? 13 : d < 6.5 ? 10 : 0 };
});
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};

// ---------------- story state ----------------
export type Expr = "neutral" | "stern" | "grin" | "smile" | "shock" | "nervous" | "dazed" | "laugh" | "smile_closed" | "pained" | "relief";
export type Creature = { x: number; y: number; z: number; mirror: boolean; scale: number; expr: Expr; spin?: number; visible: boolean };
export type Story = {
  pip: Creature & { claw: number; snap: number; ant: number; legs: number; look: number };
  gus: Creature & { fin: number; look: number };
  dot: Creature & { tail: number; look: number };
};
const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
export { hh };

export const story = (f: number): Story => {
  const t = f / FPS;
  // ---- Pip (faces right; Gus swims in from the right, the goby arrives from the left) ----
  let px = 0.25, pMirror = false, pex: Expr;
  if (f >= B.float0 - 20 && f < B.bump - 70) px = lin([[B.float0 - 20, 0.25], [B.drag, 0.55], [B.drag + 40, 0.3]], f);
  if (f >= B.bump - 70 && f < B.dot0 - 20) {
    px = lin([[B.bump - 70, 0.3], [B.bump - 4, 2.55], [B.bump + 6, 2.2], [B.bump + 40, 2.3], [B.bump + 80, 0.4], [B.dot0 - 20, 0.3]], f);
    pMirror = f >= B.bump + 40;
  }
  if (f >= B.dive) px = lin([[B.dive, 0.25], [B.dive + 30, 0.0]], f);
  if (f < B.flash) px = 0.5;
  const claw = f < B.cock0 ? 0 : f < B.cock1 ? easeOut(seg(f, B.cock0, B.cock1)) * 0.95 + 0.05 * Math.sin(f * 0.8) : f < B.snap ? 1 : f < B.snap + 4 ? 1 - (f - B.snap) / 4 : 0;
  const snapK = (f >= B.snap && f < B.snap + 6) || (f >= B.clap1 && f < B.clap1 + 5) ? 1 : 0;
  const clapClaw = f >= B.clap1 - 30 && f < B.clap1 ? easeOut(seg(f, B.clap1 - 30, B.clap1 - 3)) : f >= B.clap1 && f < B.clap1 + 4 ? 1 - (f - B.clap1) / 4 : 0;
  if (f < B.clap1) pex = "stern"; else if (f < B.cock0) pex = "grin"; else if (f < B.snap) pex = "stern"; else if (f < B.snap + 70) pex = "grin";
  else if (f < B.collapse) pex = "stern"; else if (f < 1696) pex = "smile"; else if (f < B.bump) pex = "stern"; else if (f < B.bump + 40) pex = "pained";
  else if (f < B.bang) pex = "nervous"; else if (f < 2016) pex = "shock"; else pex = "smile";
  const walking = (f >= B.bump - 70 && f < B.bump - 4) || (f >= B.bump + 40 && f < B.bump + 80) || (f >= B.drag - 20 && f < B.drag + 40);
  const pip = { x: px, y: 0, z: 0.2, mirror: pMirror, scale: 1.3, expr: pex, visible: true,
    claw: Math.max(claw, clapClaw), snap: snapK, ant: (t * 0.9) % 1, legs: walking ? (t * 2.2) % 1 : 0, look: 0.6 };
  if (f >= B.dive + 20) { pip.scale = 1.3 * Math.max(0, 1 - seg(f, B.dive + 20, B.dive + 50)); pip.z = -0.3 - 0.6 * seg(f, B.dive + 20, B.dive + 50); }
  if (pip.scale < 0.02) pip.visible = false;

  // ---- Gus (faces left when swimming toward Pip) ----
  let gx = 9, gy = 1.1, gex: Expr = "neutral", gspin = 0, gvis = false, gs = 1.45;
  if (f < B.flash) {
    gvis = true; gs = 1.1;
    gx = lin([[30, 5.2], [B.clap1 - 8, 2.0], [B.clap1, 2.0], [B.clap1 + 14, 2.35]], f); gy = 0.95 + 0.04 * Math.sin(t * 5);
    gex = f < B.clap1 ? "neutral" : "dazed"; gspin = f >= B.clap1 ? (t - B.clap1 / FPS) * 3 : 0;
  } else if (f >= 277 && f < B.collapse + 240) {
    gvis = true;
    gx = lin([[277, 7.5], [B.cock1, 3.6], [B.collapse - 4, 2.5], [B.collapse + 4, 2.6], [B.collapse + 220, 3.2]], f); gy = 0.95 + 0.06 * Math.sin(t * 4);
    gex = f < B.cock1 ? "neutral" : f < B.collapse ? "nervous" : "dazed"; gspin = f >= B.collapse ? (t - B.collapse / FPS) * 2.5 : 0;
  }
  const gus = { x: gx, y: gy, z: 0.1, mirror: true, scale: gs, expr: gex, visible: gvis, spin: gspin, fin: (t * 1.6) % 1, look: 0.7 };

  // ---- Dot (sits left of the burrow, faces right; swims in from the left in shot 12) ----
  let dx = -2.7, dy = 0, dz = -0.9, dtail = 0.2 * Math.sin(t * 1.4), dex: Expr = "smile", dvis = f >= B.dot0 - 40;
  if (f >= B.dot0 - 40 && f < B.dot0 + 30) { dvis = true; dx = lin([[B.dot0 - 40, -6.0], [B.dot0 + 30, -1.9]], f); dy = 0.35 + 0.1 * Math.sin(t * 6); dz = 0.0; }
  else if (f >= B.dot0 + 30) { dx = -1.9; dy = 0.25 + 0.04 * Math.sin(t * 2); dz = 0.0; }
  if (f >= B.flick - 6 && f < B.flick + 40) dtail = Math.sin((f - B.flick) * 0.9);
  if (f >= B.dot0 + 30 && f < B.flick - 6) dex = "nervous";
  const dot = { x: dx, y: dy, z: dz, mirror: false, scale: 1, expr: dex, visible: dvis, tail: dtail, look: 0.6 };
  return { pip, gus, dot };
};

/** the squeeze pump of shot 9: strokes per second slow-to-fast, heat rising */
export const pumpState = (f: number) => {
  const u = seg(f, B.pump0, B.flash2);
  return { phase: ((f - B.pump0) / 30 * (1.6 + 2.4 * u)) % 1, heat: clamp01(seg(f, B.hot, B.flash2 - 10)) };
};
