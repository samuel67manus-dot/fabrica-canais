// The reef cast as lit-by-fog flat cards in the 3D world. Every frame stage() returns the drawings wanted (key + draw
// call + placement); the Pool keeps one canvas per distinct drawing (animated parameters are quantised so the
// number of distinct canvases stays small). Cards live on the NOINK layer so the world ink pass never outlines quads.
import * as THREE from "three";
import { Pen, fxContact, fxStars, fxBurst, fxShadow } from "./toon";
import { pip, dot, gus, fxFinger, fxSun, fxJar, fxPump, fxDrop, fxBubble, fxShock, fxJet, fxNoise, fxBang, PipOpts, DotOpts, GusOpts } from "./creatures";
import { FPS, B, story, pumpState, hh, lin, seg, easeOut, smooth, clamp01, Expr } from "./story";
import { NOINK } from "./ink";
import { blobMaterial } from "./cardshade";

// ---------------- canvas pool ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
const makeEntry = (w: number, h: number): Entry => {
  const cv = document.createElement("canvas");
  cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, tex, w, h };
};
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: Req = { key: `${w}x${h}|${key}`, w: Math.round(w * k), h: Math.round(h * k), k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = i >= 0 ? this.free.splice(i, 1)[0] : makeEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g));
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

// ---------------- card meshes ----------------
const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
const QUAD = new THREE.PlaneGeometry(1, 1);
export class Card {
  mesh: THREE.Mesh; hard: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; blob: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.hard = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blank);
    this.mesh = new THREE.Mesh(QUAD, this.hard);
    this.mesh.visible = false; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  bind(p: Place) {
    const t = this.r?.tex;
    if (!t) return;
    if (p.blob) {
      if (t.generateMipmaps) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; }
      this.blob.map = t; this.mesh.material = this.blob; this.mesh.renderOrder = 0.5;
    } else {
      const m = p.soft ? this.soft : this.hard;
      m.map = t; m.color.setRGB(...(p.tint ?? [1, 1, 1])); this.mesh.material = m; this.mesh.renderOrder = p.order ?? 1;
    }
  }
}

export type Place = {
  key: string; cw: number; ch: number; k: number; draw: (p: Pen) => void;
  x: number; y: number; z: number; w: number; h: number;
  mirror?: boolean; roll?: number; flat?: boolean; soft?: boolean; blob?: boolean; tint?: [number, number, number]; order?: number;
};
export type Spark = { x: number; y: number; z: number; size: number; k: number };
export type Stage = { cards: Place[]; sparks: Spark[] };

const q = (v: number, n = 24) => Math.round(v * n) / n;
const U = 0.0015; // metres per design unit of a creature canvas
const LID = [0.5, 1, 1, 0.5];
const lidAt = (f: number, i: number) => {
  let s = Math.round(-60 * hh(i, 9));
  for (let n = 0; s <= f && n < 600; n++) { const k = f - s; if (k >= 0 && k < 4) return LID[k]; s += Math.round(15 + 54 * hh(i * 31 + n, 13)); }
  return 0;
};
/** drawing resolution factor by distance to the lens */
const res = (d: number) => (d < 4.5 ? 1.7 : d < 9 ? 1.1 : 0.7);
const SUNL = -0.8; // painted crescent: light from upper right (mirrored cards bake the opposite so it reads the same)

export const stage = (f: number, cam: THREE.Vector3): Stage => {
  const S = story(f), out: Stage = { cards: [], sparks: [] }, t = f / FPS;
  const add = (p: Place) => out.cards.push(p);
  const dist = (x: number, y: number, z: number) => cam.distanceTo(new THREE.Vector3(x, y, z));

  // ---- Pip ----
  const P = S.pip;
  if (P.visible) {
    const sc = P.scale, w = 1200 * U * sc, h = 600 * U * sc, k = res(dist(P.x, 0.4, P.z));
    const light = P.mirror ? -Math.PI - SUNL : SUNL;
    const o: PipOpts = { expr: P.expr as Expr, lid: lidAt(f, 1), claw: q(P.claw, 20), snap: P.snap, ant: q(P.ant, 20), legs: q(P.legs, 12), look: P.mirror ? 0.2 : 0.6, light };
    add({ key: `pip|${JSON.stringify(o)}`, cw: 1200, ch: 600, k, draw: (pen) => pip(pen, o), x: P.x, y: P.y + 0.3 * h, z: P.z, w, h, mirror: P.mirror });
    add({ key: "blob|pip", cw: 128, ch: 128, k: 1, draw: (pen) => fxContact(pen, "#7f8fb8"), x: P.x + 0.05, y: 0.03, z: P.z, w: 1.5 * sc, h: 0.9 * sc, flat: true, blob: true });
  }
  // ---- Gus ----
  const G = S.gus;
  if (G.visible) {
    const sc = G.scale, w = 1000 * U * sc, h = 600 * U * sc, k = res(dist(G.x, G.y, G.z));
    const light = SUNL - (G.mirror ? 0 : 0);
    const o: GusOpts = { expr: G.expr as Expr, lid: G.expr === "dazed" ? 0 : lidAt(f, 2), fin: q(G.fin, 16), look: 0.7, light: G.mirror ? -Math.PI - light : light };
    const dizzy = G.expr === "dazed";
    add({ key: `gus|${JSON.stringify(o)}`, cw: 1000, ch: 600, k, draw: (pen) => gus(pen, o), x: G.x, y: G.y, z: G.z, w, h, mirror: G.mirror,
      roll: dizzy ? 0.3 * Math.sin((G.spin ?? 0) * 6.283) : 0 });
    if (dizzy) { const u = q((t * 0.9) % 1, 30); add({ key: `stars${u}`, cw: 420, ch: 210, k: 1.2, draw: (pen) => fxStars(pen, u), x: G.x, y: G.y + 0.55 * sc, z: G.z + 0.05, w: 1.0 * sc, h: 0.5 * sc }); }
    if (G.y > 0.35) add({ key: "blob|gus", cw: 128, ch: 128, k: 1, draw: (pen) => fxContact(pen, "#a9b6d4"), x: G.x, y: 0.03, z: G.z, w: 1.4 * sc, h: 0.7 * sc, flat: true, blob: true });
  }
  // ---- Dot ----
  const D = S.dot;
  if (D.visible) {
    const sc = 1.1 * D.scale, w = 1000 * U * sc, h = 600 * U * sc, k = res(dist(D.x, D.y, D.z));
    const o: DotOpts = { expr: D.expr as Expr, lid: lidAt(f, 3), tail: q(D.tail, 20), look: 0.6, light: D.mirror ? -Math.PI - SUNL : SUNL };
    add({ key: `dot|${JSON.stringify(o)}`, cw: 1000, ch: 600, k, draw: (pen) => dot(pen, o), x: D.x, y: D.y + 0.24 * h, z: D.z, w, h, mirror: D.mirror });
    if (D.y < 0.5) add({ key: "blob|dot", cw: 128, ch: 128, k: 1, draw: (pen) => fxContact(pen, "#7f8fb8"), x: D.x, y: 0.03, z: D.z, w: 1.3, h: 0.7, flat: true, blob: true });
  }
  // ---- burrow hole (behind Pip) ----
  add({ key: "hole", cw: 400, ch: 260, k: 1, draw: (pen) => { pen.ell(200, 150, 180, 100, "#6a4a52", 12); pen.ell(195, 158, 128, 70, "#3a2438", 0); }, x: 0.1, y: 0.4, z: -0.3, w: 1.4, h: 0.9, order: 0.8 });

  // ---- hook (shot 1) ----
  const burst = (f0: number, x: number, y: number, z: number, size: number, n = 14) => {
    if (f >= f0 && f < f0 + n) { const u = q((f - f0) / n, 30); add({ key: `burst${u}`, cw: 500, ch: 500, k: 1, draw: (pen) => fxBurst(pen, u), x, y, z, w: size, h: size, order: 3 }); }
  };
  burst(B.clap1, 1.6, 0.6, 0.5, 1.3); burst(B.snap, 1.5, 0.6, 0.5, 1.5);
  // ---- loudest neighbour: zig-zags ----
  if (f >= B.noise0 && f < 290 && (f - B.noise0) % 26 < 14) { const u = q(((f - B.noise0) % 26) / 14, 12); add({ key: `noise${u}`, cw: 700, ch: 700, k: 1, draw: (pen) => fxNoise(pen, u), x: P.x + 0.1, y: 0.62, z: 0.1, w: 2.4 + 0.5 * u, h: 2.4 + 0.5 * u, order: 0.9 }); }
  // ---- jet, bubble (shot 5-6) ----
  if (f >= B.jet0 && f < B.bubble0 + 60) { const u = q(((f - B.jet0) / 30 * 0.9) % 1, 20); add({ key: `jet${u}`, cw: 900, ch: 300, k: 1, draw: (pen) => fxJet(pen, u), x: 2.1, y: 0.6, z: 0.35, w: 3.0, h: 1.0, order: 2 }); }
  const bx = 2.6, by = 0.75;
  if (f >= B.bubble0 && f < B.collapse + 8) {
    const grow = easeOut(seg(f, B.bubble0, B.collapse - 6)), shrink = f >= B.collapse ? 1 - seg(f, B.collapse, B.collapse + 8) : 1;
    const sz = 1.3 * grow * shrink, wob = q(Math.sin(f * 0.5), 6);
    if (sz > 0.03) add({ key: `bubble${wob}`, cw: 300, ch: 300, k: 1.5, draw: (pen) => fxBubble(pen, wob), x: bx, y: by, z: 0.4, w: sz, h: sz, soft: true, order: 2.5 });
  }
  if (f >= B.collapse && f < B.collapse + 48) { const u = q((f - B.collapse) / 48, 24); add({ key: `shock${u}`, cw: 600, ch: 600, k: 1, draw: (pen) => fxShock(pen, u), x: bx, y: by, z: 0.45, w: 3.4, h: 3.4, order: 3 }); }
  // jar (shot 6-7)
  if (f >= B.jar0 - 4 && f < B.drops0 - 10) {
    const crack = q(seg(f, B.collapse + 2, B.collapse + 58), 20), pop = easeOut(seg(f, B.jar0 - 4, B.jar0 + 6)), tilt = f >= B.collapse && f < B.collapse + 14 ? 0.12 * Math.sin(f * 2.4) : 0;
    add({ key: `jar${crack}`, cw: 420, ch: 560, k: 1.3, draw: (pen) => fxJar(pen, crack), x: 3.95, y: 0.55 * pop, z: -0.1, w: 0.95 * pop, h: 1.26 * pop, soft: true, roll: tilt });
  }
  // sparks: HDR flashes that bloom (tone is above 1.0)
  if (f >= B.spark && f < B.spark + 8) out.sparks.push({ x: bx, y: by + 0.2, z: 0.5, size: 0.5 * (1 - Math.abs(f - B.spark - 3) / 6), k: 1 });
  if (f >= B.flash2 + 8 && f < B.flash2 + 18) out.sparks.push({ x: 1.6, y: 1.15, z: 0.4, size: 0.9 * (1 - Math.abs(f - B.flash2 - 12) / 8), k: 1 });
  // sun looks over (shot 7)
  if (f >= B.sun0 - 6 && f < B.drops0 + 4) {
    const a = easeOut(seg(f, B.sun0 - 6, B.sun0 + 14)), o = q(clamp01(seg(f, B.drops0 - 10, B.drops0 + 4)), 10);
    const ex: Expr = f < B.sun0 + 16 ? "neutral" : "shock", lid = lidAt(f, 7);
    const ty = q(f * 0.05, 20);
    add({ key: `sun|${ex}|${lid}|${ty}`, cw: 600, ch: 600, k: 1.0, draw: (pen) => fxSun(pen, ex, ty, lid), x: 3.7, y: 4.8 - 2.3 * a + 0.4 * o, z: -1.5, w: 1.9, h: 1.9, tint: [1.45, 1.38, 1.1] });
  }
  // ---- water-drop buddies (shot 8-9) ----
  if (f >= B.drops0 && f < 1320) {
    const sp = 0.78, n = 5, X0 = -2 * sp;
    for (let i = 0; i < n; i++) {
      let x = X0 + i * sp, y = 1.25 + 0.05 * Math.sin(t * 2.2 + i), stretch = 0, ex: Expr = "smile", lean = 0;
      const gone = i === 2 && f >= B.pull && f < B.slam;
      if (f >= B.slam) {
        const c = easeOut(seg(f, B.slam, B.slam + 5)); // gap slams shut
        if (i < 2) x += 0.5 * sp * c; if (i > 2) x -= 0.5 * sp * c;
        ex = f < B.slam + 40 ? "shock" : "nervous";
        if (i === 2) { x += 7; }
      }
      if (f >= B.pull - 12 && f < B.slam) { ex = "nervous"; lean = (i < 2 ? 1 : -1) * 0.1 * seg(f, B.pull, B.pull + 20); }
      if (i === 2 && f >= B.pull - 12 && f < B.slam) { x += 8.5 * easeOut(seg(f, B.pull, B.pull + 14)); stretch = 1; ex = "grin"; }
      const fo = f >= 1290 ? 1 - seg(f, 1290, 1318) : 1;
      if (gone && x > 6) continue;
      if (fo <= 0.02 || (i === 2 && f >= B.slam)) continue;
      const lid = lidAt(f, 10 + i), st = stretch, e = ex;
      add({ key: `drop|${e}|${lid}|${st}`, cw: 340, ch: 460, k: 1.4, draw: (pen) => fxDrop(pen, e, lid, SUNL, st, 0), x, y, z: 0.0, w: 340 * 0.002 * fo, h: 460 * 0.002 * fo, roll: lean });
    }
    if (f >= B.pull + 4 && f < B.slam) {
      const gx = X0 + 2 * sp, grow = easeOut(seg(f, B.pull + 4, B.slam - 6)), wob = q(Math.sin(f * 0.6), 6);
      add({ key: `bubble${wob}`, cw: 300, ch: 300, k: 1.5, draw: (pen) => fxBubble(pen, wob), x: gx, y: 1.3, z: 0.2, w: 1.0 * grow, h: 1.0 * grow, soft: true, order: 2.5 });
    }
    if (f >= B.slam && f < B.slam + 24) { const u = q((f - B.slam) / 24, 24); add({ key: `shock${u}`, cw: 600, ch: 600, k: 1, draw: (pen) => fxShock(pen, u), x: X0 + 2 * sp, y: 1.3, z: 0.4, w: 2.8, h: 2.8, order: 3 }); burst(B.slam, X0 + 2 * sp, 1.3, 0.5, 1.2, 12); }
  }
  // ---- bike pump (shot 9) ----
  if (f >= B.pump0 && f < B.flash2 + 6) {
    const ps = pumpState(f), ex: Expr = ps.heat < 0.2 ? "neutral" : ps.heat < 0.7 ? "nervous" : "pained", lid = lidAt(f, 20);
    const pop = easeOut(seg(f, B.pump0, B.pump0 + 8)) * (1 - seg(f, B.flash2 - 4, B.flash2 + 6)), ph = q(ps.phase, 12), heat = q(ps.heat, 12);
    add({ key: `pump|${ph}|${heat}|${ex}|${lid}`, cw: 760, ch: 760, k: 1.2, draw: (pen) => fxPump(pen, ph, heat, ex, lid), x: 0.3, y: 1.15, z: 0.0, w: 2.0 * pop, h: 2.0 * pop });
    if (f >= B.flash2 - 14) { const sz = 1.0 * (1 - seg(f, B.flash2 - 14, B.flash2 + 4)); if (sz > 0.03) add({ key: "bubble0", cw: 300, ch: 300, k: 1.5, draw: (pen) => fxBubble(pen, 0), x: 1.7, y: 1.15, z: 0.4, w: sz, h: sz, soft: true, order: 2.5 }); }
  }
  // ---- impact + alert (shots 11-13) ----
  if (f >= B.bump && f < B.bump + 40) {
    const u = q(((f - B.bump) / 40) % 1, 30);
    add({ key: `stars${u}`, cw: 420, ch: 210, k: 1.2, draw: (pen) => fxStars(pen, u), x: P.x + 0.2, y: 1.15, z: 0.3, w: 1.0, h: 0.5 });
    burst(B.bump, P.x + 0.95, 0.6, 0.5, 1.1, 10);
  }
  if (f >= B.bang && f < B.bang + 60) {
    const pop = easeOut(seg(f, B.bang, B.bang + 6)) * (1 - seg(f, B.bang + 50, B.bang + 60));
    add({ key: "bang", cw: 200, ch: 320, k: 1.5, draw: (pen) => fxBang(pen), x: P.x + 0.15, y: 1.5, z: 0.3, w: 0.42 * pop, h: 0.67 * pop });
  }
  return out;
};
export { FPS, lin, smooth, fxShadow };
