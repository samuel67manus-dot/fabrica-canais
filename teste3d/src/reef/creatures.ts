// The reef cast, our own flat 2D cartoon creatures on a 1000 x 600 design canvas, facing screen-right:
//   Pip   the snapping shrimp (oversized claw, antennae, tail fan)
//   Dot   the goby (yellow, flicks its tail)
//   Gus   the round blue fish that swims into trouble
// plus the story props (finger, sun, jar, bike pump, water-drop buddies, bubbles, shock rings, jet streaks).
// Same drawing language as toon.ts (Pen, plum ink, thick-thin outline), no captions, no letters anywhere.
import { Pen, INK, mix, shade, toonEye, toonMouth, eyeKind, FACE, ellPts, curve, taper, rrect, rad, rotPts, Expr, fxBurst, fxStars } from "./toon";
type P2 = [number, number];
const WHITE = "#ffffff";
const lidOf = (b: number | undefined) => Number(b) || 0;

// ---------------- Pip ----------------
export type PipOpts = { expr: Expr; lid?: number; claw: number; snap?: number; ant: number; legs: number; look?: number; light: number; squint?: number };
const SHR = "#f2693a", SHR_D = "#c9452d", BELLY = "#ffb27c", CLAW = "#e8452f", TIP = "#fff0cf";

export const pip = (p: Pen, o: PipOpts) => {
  const { light } = o;
  // tail fan (behind the abdomen)
  for (const [a, dx, dy] of [[-28, 0, 0], [0, -8, 6], [28, 0, 10]] as const) {
    const leaf = rotPts(ellPts(186, 410, 78, 34, 0, 360, 0, 24), rad(a + 18), 250, 395);
    p.poly(leaf.map(([x, y]) => [x + dx, y + dy] as P2), a === 0 ? SHR : SHR_D, 11);
  }
  // abdomen: thick curved capsule, tail -> head, with segment ticks
  const spine = curve([240, 410], [380, 235], [560, 300], 18);
  p.line(spine, SHR, 118, true);
  p.line(curve([262, 440], [384, 290], [540, 352], 14), BELLY, 34, false);
  for (const t of [0.22, 0.38, 0.54, 0.7]) {
    const i = Math.round(t * 18), [x, y] = spine[i], [x2, y2] = spine[Math.min(18, i + 1)];
    const a = Math.atan2(y2 - y, x2 - x) + Math.PI / 2;
    p.stroke([[x + Math.cos(a) * 52, y + Math.sin(a) * 52], [x - Math.cos(a) * 44, y - Math.sin(a) * 44]], 8, INK);
  }
  // swimmerets / walking legs (small ink-rimmed sticks, alternate phase)
  for (let i = 0; i < 4; i++) {
    const x0 = 360 + i * 46, y0 = 386 + (i === 0 ? -18 : i === 1 ? -4 : 6) , ph = Math.sin(o.legs * Math.PI * 2 + i * 1.6) * 14;
    p.line([[x0, y0], [x0 - 8 + ph, y0 + 38], [x0 - 14 + ph * 1.4, y0 + 78]], BELLY, 11, true);
  }
  // antennae
  for (const [k, c] of [[0, 1], [1, -1]] as const) {
    const w = Math.sin(o.ant * Math.PI * 2 + k * 2) * 26;
    p.stroke(curve([700, 262], [820 + w * 0.5, 150 + k * 40 - w], [930 + w, 120 + k * 70 + c * w], 12), 8, INK);
    p.stroke(curve([700, 262], [820 + w * 0.5, 150 + k * 40 - w], [930 + w, 120 + k * 70 + c * w], 12), 3.5, "#ffd0a0");
  }
  // head / carapace
  const head = ellPts(626, 300, 128, 100, 0, 360, -8);
  p.shadedFill(head, SHR, shade(SHR, 0.7), light, 128);
  p.poly(head, null, 12);
  p.poly(ellPts(668, 232, 62, 40, 180, 360, 0, 16), SHR_D, 9); // orbital hood
  // small claw
  p.line([[690, 366], [740, 392], [770, 380]], SHR_D, 17, true);
  p.poly(ellPts(780, 378, 24, 17, 0, 360, -20, 16), SHR_D, 8);
  // big claw: upper arm, forearm, palm, fixed finger, hammer finger rotating about the hinge
  const snap = o.snap ?? 0;
  p.line([[650, 372], [720, 440], [800, 430]], SHR_D, 40, true);
  const hx = 870, hy = 404, cock = o.claw;
  const palm = ellPts(hx + 20, hy + 6, 112, 80, 0, 360, -6, 28);
  p.shadedFill(palm, CLAW, shade(CLAW, 0.7), light, 112);
  p.poly(palm, null, 12);
  const fixed = rotPts([[hx + 70, hy + 54], [hx + 190, hy + 50], [hx + 232, hy + 70], [hx + 120, hy + 88]], rad(8), hx, hy);
  p.poly(fixed, TIP, 10);
  const ang = -rad(8 + cock * 62 - snap * 6);
  const ham = rotPts([[hx + 74, hy - 40], [hx + 196, hy - 36], [hx + 236, hy - 8], [hx + 190, hy + 8], [hx + 74, hy + 22]], ang, hx + 40, hy + 24);
  p.poly(ham, CLAW, 11);
  p.poly(rotPts([[hx + 150, hy - 34], [hx + 196, hy - 36], [hx + 236, hy - 8], [hx + 190, hy + 8], [hx + 150, hy + 6]], ang, hx + 40, hy + 24), TIP, 9);
  // face on the carapace (profile-ish: one big eye, brow, small mouth)
  const L = lidOf(o.lid), u = 1.45, F = FACE[o.expr];
  const kind = eyeKind(F.eye[1], L);
  toonEye(p, kind, 690, 296, u, 1, o.look ?? 0.6, SHR);
  const [dI, dO] = F.brow;
  if (kind === "shock" || kind === "shockHalf") p.arc(690, 296 - 25 * u - 8, 9 * u, 3 * u, 200, 340, 4 * u);
  else taper(p, [690 + 8 * u, 296 - 20 * u + dI * u], [690 - 8 * u, 296 - 21 * u + dO * u], 6 * u, 3 * u);
  toonMouth(p, F.mouth, 712, 352, u * 0.9, 0.7);
};

// ---------------- Dot (goby) ----------------
export type DotOpts = { expr: Expr; lid?: number; tail: number; look?: number; light: number };
const GOB = "#ffd24a", GOB_D = "#e7a52a";
export const dot = (p: Pen, o: DotOpts) => {
  const { light } = o, tp: P2 = [250, 330], ta = rad(o.tail * 38);
  // tail fan (rotates about the peduncle)
  const tailPts = rotPts([[250, 330], [92, 214], [64, 262], [88, 330], [64, 398], [92, 446]], ta, tp[0], tp[1]);
  p.poly(tailPts, GOB_D, 12);
  p.stroke(rotPts([[230, 330], [96, 262]], ta, tp[0], tp[1]), 6, shade(GOB_D, 0.6));
  p.stroke(rotPts([[230, 330], [92, 398]], ta, tp[0], tp[1]), 6, shade(GOB_D, 0.6));
  // dorsal fin
  p.poly([[330, 232], [372, 150], [430, 214], [486, 126], [540, 218], [560, 250]], GOB_D, 11);
  // body
  const body = ellPts(470, 330, 245, 112, 0, 360, 0, 40);
  p.shadedFill(body, GOB, shade(GOB, 0.74), light, 245);
  p.poly(body, null, 12);
  p.clip(body, () => { for (const x of [380, 500]) p.stroke([[x, 220], [x - 30, 330], [x, 440]], 22, "#7fd0ff"); });
  p.poly(body, null, 12);
  // pectoral fin
  p.poly([[520, 350], [470, 420], [560, 408]], GOB_D, 9);
  // face
  const L = lidOf(o.lid), u = 1.7, F = FACE[o.expr], kind = eyeKind(F.eye[1], L);
  p.ell(640, 300, 40, 40, WHITE, 8);
  toonEye(p, kind === "shock" || kind === "shockHalf" ? "small" : kind, 646, 300, u * 0.8, 1, o.look ?? 0.8, GOB);
  if (F.brow[0] !== 0 || F.brow[1] !== 0) taper(p, [640 + 12, 250 + F.brow[0]], [640 - 14, 246 + F.brow[1]], 8, 4);
  toonMouth(p, F.mouth, 690, 358, u * 0.75, 0.6);
};

// ---------------- Gus (round fish) ----------------
export type GusOpts = { expr: Expr; lid?: number; fin: number; look?: number; light: number; spin?: number };
const GUS = "#5b9ff0", GUS_B = "#d8ecff", GUS_T = "#ffa046";
export const gus = (p: Pen, o: GusOpts) => {
  const { light } = o, w = Math.sin(o.fin * Math.PI * 2) * 0.22;
  p.poly(rotPts([[290, 330], [130, 196], [96, 330], [130, 464]], w, 290, 330), GUS_T, 12);
  const body = ellPts(500, 330, 250, 190, 0, 360, 0, 44);
  p.shadedFill(body, GUS, shade(GUS, 0.7), light, 250);
  p.clip(body, () => p.poly(ellPts(520, 470, 250, 120, 0, 360, 0, 32), GUS_B, 0));
  p.poly(body, null, 13);
  p.poly([[440, 160], [500, 96], [580, 170]], GUS_T, 10);
  p.poly(rotPts([[470, 350], [420, 430], [540, 410]], -w * 1.4, 470, 350), GUS_T, 9);
  const L = lidOf(o.lid), u = 2.9, F = FACE[o.expr], kind = eyeKind(F.eye[1], L);
  toonEye(p, kind, 650, 290, u, 1, o.look ?? 0.7, GUS);
  const [dI, dO] = F.brow;
  if (kind === "shock" || kind === "shockHalf") p.arc(650, 290 - 25 * u - 6, 9 * u, 3 * u, 200, 340, 4 * u);
  else taper(p, [650 + 8 * u, 290 - 20 * u + dI * u], [650 - 8 * u, 290 - 21 * u + dO * u], 6 * u, 3 * u);
  toonMouth(p, F.mouth, 705, 392, u * 0.4, 0.5);
};

// ---------------- props / effects (each states its canvas size) ----------------
/** a human index finger lying on a 900 x 360 canvas, pointing left, with a nail: the scale gag in the hook */
export const fxFinger = (p: Pen, light: number) => {
  const SK = "#ffd9b5";
  const f = [...curve([900, 120], [600, 150], [180, 190], 10), ...curve([150, 250], [560, 270], [900, 330], 10)] as P2[];
  const pts: P2[] = [[900, 120], [700, 130], [420, 150], [210, 168], [150, 210], [200, 258], [420, 276], [700, 300], [900, 330]];
  p.shadedFill(pts, SK, shade(SK, 0.8), light, 400);
  p.poly(pts, null, 13);
  p.poly(ellPts(220, 212, 70, 36, 0, 360, -4, 20), "#ffeede", 9);
  for (const x of [520, 640]) p.stroke([[x, 168], [x + 16, 214], [x, 264]], 6, shade(SK, 0.6));
  void f;
};
/** the Sun with a face on a 600 x 600 canvas; surprise raises the brows */
export const fxSun = (p: Pen, expr: Expr, t: number, lid = 0) => {
  const g = p.g;
  for (let i = 0; i < 14; i++) {
    const a = rad(i * (360 / 14) + t * 30), r0 = 190, r1 = 260 + 14 * Math.sin(t * 6 + i);
    p.poly([[300 + r0 * Math.cos(a - 0.12), 300 + r0 * Math.sin(a - 0.12)], [300 + r1 * Math.cos(a), 300 + r1 * Math.sin(a)], [300 + r0 * Math.cos(a + 0.12), 300 + r0 * Math.sin(a + 0.12)]], "#ffb52e", 10);
  }
  p.shadedFill(ellPts(300, 300, 190, 190, 0, 360, 0, 40), "#ffd23a", "#f0a020", -2.2, 190);
  p.ell(300, 300, 190, 190, null, 13);
  const F = FACE[expr], u = 2.6;
  for (const s of [-1, 1]) {
    toonEye(p, eyeKind(F.eye[s > 0 ? 1 : 0], lid), 300 + s * 62, 275, u, s, 0.3, "#ffd23a");
    taper(p, [300 + s * 62 - s * 22, 275 - 52 + F.brow[0] * 2], [300 + s * 62 + s * 22, 275 - 55 + F.brow[1] * 2], 12, 6);
  }
  toonMouth(p, F.mouth, 300, 372, u * 0.8, 1);
  void g;
};
/** glass jar on a 420 x 560 canvas; crack 0..1 grows zig-zag cracks from the lower right */
export const fxJar = (p: Pen, crack: number) => {
  const body = rrect(60, 130, 360, 520, 70);
  p.poly(body, "rgba(190,235,255,0.55)", 13);
  p.poly(rrect(84, 60, 336, 140, 14), "#c9ccd6", 11);
  p.stroke([[110, 190], [110, 400]], 14, "rgba(255,255,255,0.8)");
  const pts: P2[] = [[330, 470], [270, 420], [296, 360], [226, 320], [250, 250], [190, 210]];
  const n = Math.floor(crack * pts.length);
  if (n > 1) p.stroke(pts.slice(0, n + 1), 9, INK);
  if (crack > 0.5) p.stroke([[270, 420], [200, 440], [160, 500]], 7, INK);
  if (crack > 0.8) p.stroke([[226, 320], [150, 320], [110, 270]], 7, INK);
};
/** bike pump + tire on a 760 x 760 canvas. phase 0..1 = handle stroke, heat 0..1 reddens the barrel, sweat drop */
export const fxPump = (p: Pen, phase: number, heat: number, expr: Expr, lid = 0) => {
  const hy = 150 + 170 * Math.abs(Math.sin(phase * Math.PI));
  // tire (torus side view) at right
  p.ell(580, 560, 150, 150, "#3a3846", 14);
  p.ell(580, 560, 92, 92, "#c9d0d8", 12);
  p.ell(580, 560, 20, 20, "#7a7f8a", 8);
  p.line([[560, 470], [520, 360], [440, 400]], "#2a2833", 14, true);
  // barrel
  const hot = mix("#8fb0ff", "#ff5a2a", heat);
  p.poly(rrect(170, 300, 300, 650, 22), hot, 14);
  p.stroke([[190, 330], [190, 620]], 12, "rgba(255,255,255,0.55)");
  // rod + handle
  p.line([[235, hy + 20], [235, 310]], "#c9ccd6", 16, true);
  p.poly(rrect(150, hy - 18, 320, hy + 22, 16), "#ffc52e", 12);
  // face on the barrel
  const F = FACE[expr], u = 1.5;
  for (const s of [-1, 1]) toonEye(p, eyeKind(F.eye[s > 0 ? 1 : 0], lid), 235 + s * 34, 440, u, s, 0.2, hot);
  toonMouth(p, F.mouth, 235, 520, u, 0.8);
  if (heat > 0.3) p.ell(318, 400, 14, 22, "#9fd4ff", 7);
  // heat waves
  for (let i = 0; i < 3; i++) if (heat > 0.15 * (i + 1)) {
    const x = 150 + i * 70, w: P2[] = [];
    for (let k = 0; k <= 8; k++) w.push([x + 14 * Math.sin(k * 1.4 + phase * 8), 280 - k * 24 - heat * 20]);
    p.stroke(w, 7, "#ff7a3a");
  }
};
/** water-drop buddy on a 340 x 460 canvas: arms out to both sides (holding hands with the neighbours) */
export const fxDrop = (p: Pen, expr: Expr, lid: number, light: number, stretch = 0, armsUp = 0) => {
  const D = "#7fd2ff";
  const body = [...ellPts(170, 300, 108, 108, 20, 340, 0, 30), [118, 190] as P2, [170, 60] as P2, [222, 190] as P2];
  p.shadedFill(body, D, shade(D, 0.72), light, 120);
  p.poly(body, null, 12);
  const ay = 300 - armsUp * 90;
  p.stroke([[70, 300], [10, ay + 10 + stretch * 6], [-30, ay]], 11, INK); // (arms are clipped by the canvas if the neighbour is far)
  p.stroke([[270, 300], [330, ay + 10 + stretch * 6], [370, ay]], 11, INK);
  p.dot(0, ay, 12); p.dot(340, ay, 12);
  const F = FACE[expr], u = 1.6;
  for (const s of [-1, 1]) toonEye(p, eyeKind(F.eye[s > 0 ? 1 : 0], lid), 170 + s * 34, 292, u, s, 0.3, D);
  toonMouth(p, F.mouth, 170, 352, u, 0.9);
};
/** bubble / cavitation hole on a 300 x 300 canvas: pale fill, ink ring, one painted glint */
export const fxBubble = (p: Pen, wob = 0) => {
  p.poly(ellPts(150, 150, 118 + wob * 6, 118 - wob * 6, 0, 360, 0, 36), "rgba(215,248,255,0.5)", 12);
  p.arc(150, 150, 84, 84, 200, 250, 12, "rgba(255,255,255,0.95)");
};
/** expanding concentric shock rings (camera-facing) on a 600 x 600 canvas; t 0..1 */
export const fxShock = (p: Pen, t: number) => {
  for (let k = 0; k < 3; k++) {
    const u = t - k * 0.16;
    if (u <= 0 || u >= 1) continue;
    p.ell(300, 300, 40 + 250 * u, 40 + 250 * u, null, 9 * (1 - u) + 3);
  }
};
/** jet streaks (horizontal, flowing right) on a 900 x 300 canvas; t = animation phase */
export const fxJet = (p: Pen, t: number) => {
  for (let i = 0; i < 6; i++) {
    const y = 50 + i * 40, x0 = ((t * 1400 + i * 211) % 900) - 300, x1 = Math.min(900, x0 + 360 + (i % 3) * 80);
    if (x1 <= 0) continue;
    p.stroke([[Math.max(0, x0), y], [x1, y]], 24 - i * 2, INK);
    p.stroke([[Math.max(4, x0 + 6), y], [Math.max(6, x1 - 6), y]], 13 - i, "#e6fbff");
  }
};
/** loud-sound zig-zags radiating (camera-facing) on a 700 x 700 canvas */
export const fxNoise = (p: Pen, t: number) => {
  for (let i = 0; i < 8; i++) {
    const a = rad(i * 45 + 14), r0 = 150 + 20 * Math.sin(t * 22 + i), r1 = r0 + 130, pts: P2[] = [];
    for (let k = 0; k <= 4; k++) { const r = r0 + ((r1 - r0) * k) / 4, o = (k % 2 ? 1 : -1) * 22; pts.push([350 + r * Math.cos(a) - o * Math.sin(a), 350 + r * Math.sin(a) + o * Math.cos(a)]); }
    p.stroke(pts, 14, INK);
  }
};
/** exclamation mark (no letters) on a 200 x 320 canvas */
export const fxBang = (p: Pen) => {
  p.poly(rrect(70, 20, 130, 190, 28), "#ff4d3a", 12);
  p.ell(100, 260, 30, 30, "#ff4d3a", 12);
};
/** dizzy stars circling on 420 x 210 */
export { fxStars, fxBurst };
