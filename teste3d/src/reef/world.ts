// The reef as one three.js scene: underwater sky + fog, painted sand with a burrow mound, branching corals, rocks,
// swaying seaweed, light shafts, drifting plankton, a caustic shimmer, and the cast (cast.ts) posed per frame.
// update(f, camera, scene) is a pure function of the frame number.
import * as THREE from "three";
import { Batch, V, lam } from "./build";
import { ctex, rng, rep, stoneHD, planksHD, chainTex } from "./paint";
import { LIGHTS, LOOK } from "./lights";
import { TONE, CHAR, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Card, stage } from "./cast";
import { FPS, camAt, shotAt, B } from "./story";

const PALETTE = {
  coral: ["#ff6f91", "#ff9671", "#ffc75f", "#c34a9f", "#9b6dff", "#ff5f6d"],
  rock: ["#7f86a8", "#9a8fb0", "#6b7595"],
  weed: ["#3fbf7f", "#2fa86e", "#5fd08a"],
};
const pick = <T,>(r: () => number, a: T[]) => a[Math.floor(r() * a.length) % a.length];

const sandTex = () => ctex("reefSand", 1024, 1024, (g, r) => {
  g.fillStyle = "#cfae78"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 46; i++) { // pedrinhas com contorno e manchas escuras
    const x = r() * 1024, y = r() * 1024, w = 8 + r() * 22; g.fillStyle = pick(r, ["#8d7a6a", "#a8896a", "#c98f7a", "#7f8a96", "#ece0c0"]); g.strokeStyle = "rgba(60,40,40,0.7)"; g.lineWidth = 3;
    g.beginPath(); g.ellipse(x, y, w, w * 0.6, r() * 3, 0, 7); g.fill(); g.stroke(); }
  for (let i = 0; i < 40; i++) { // ripples
    const y = r() * 1024, a = 4 + r() * 10; g.strokeStyle = r() > 0.5 ? "rgba(255,244,210,0.3)" : "rgba(150,112,76,0.3)"; g.lineWidth = 3 + r() * 4; g.beginPath();
    for (let x = 0; x <= 1024; x += 32) g.lineTo(x, y + Math.sin(x * 0.02 + i) * a);
    g.stroke();
  }
  for (let i = 0; i < 900; i++) { g.fillStyle = pick(r, ["#cdb27c", "#f4e6bd", "#d9c28d", "#b9a06f"]); g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 2 + r() * 5, 1.5 + r() * 3, r() * 3, 0, 7); g.fill(); }
});
const causticTex = () => ctex("reefCaustic", 512, 512, (g, r) => {
  g.fillStyle = "#000"; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(255,255,255,0.9)"; g.lineWidth = 3; g.lineCap = "round";
  const pts: [number, number][] = Array.from({ length: 34 }, () => [r() * 512, r() * 512]);
  for (const [x, y] of pts) for (const [x2, y2] of pts) {
    const d = Math.hypot(x - x2, y - y2);
    if (d > 0 && d < 90) for (const ox of [-512, 0, 512]) for (const oy of [-512, 0, 512]) { g.globalAlpha = 0.5 * (1 - d / 90); g.beginPath(); g.moveTo(x + ox, y + oy); g.lineTo(x2 + ox, y2 + oy); g.stroke(); }
  }
});
const discTex = () => ctex("reefDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.4, "rgba(255,255,255,0.8)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const shaftTex = () => ctex("reefShaft", 64, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 64, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.5, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
  const gy = g.createLinearGradient(0, 0, 0, 256); gy.addColorStop(0, "rgba(0,0,0,0)"); gy.addColorStop(0.7, "rgba(0,0,0,0.0)"); gy.addColorStop(1, "rgba(0,0,0,1)");
  g.globalCompositeOperation = "destination-out"; g.fillStyle = gy; g.fillRect(0, 0, 64, 256);
});

// pele pintada dos corais: poros, listras e manchas sobre a cor base
const coralTex = (col: string) => ctex("coral" + col, 512, 512, (g, r) => {
  g.fillStyle = col; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 26; i++) { const y = r() * 512; g.strokeStyle = r() > 0.5 ? "rgba(255,255,255,0.28)" : "rgba(60,0,60,0.3)"; g.lineWidth = 5 + r() * 12; g.beginPath(); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.05 + i) * 14); g.stroke(); }
  for (let i = 0; i < 240; i++) { const x = r() * 512, y = r() * 512, s = 3 + r() * 9; g.fillStyle = "rgba(50,0,50,0.45)"; g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); g.fillStyle = "rgba(255,240,220,0.7)"; g.beginPath(); g.arc(x - s * 0.25, y - s * 0.25, s * 0.45, 0, 7); g.fill(); }
});
const UP = V(0, 1, 0);
const cyl = (a: THREE.Vector3, b: THREE.Vector3, r0: number, r1: number) => {
  const g = new THREE.CylinderGeometry(r1, r0, a.distanceTo(b), 7, 1);
  const m = new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(UP, b.clone().sub(a).normalize()), V(1, 1, 1));
  return g.applyMatrix4(m);
};

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private cards: Card[] = [];
  private sparks: THREE.Sprite[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#2b90b6", 9, 70);
  private weeds: { geo: THREE.BufferGeometry; base: Float32Array; ph: number }[] = [];
  private plankton: THREE.Points; private pBase: Float32Array;
  private shafts: THREE.Mesh[] = [];
  private school: { g: THREE.Group; x: number; y: number; z: number; v: number }[] = [];
  private fg: { m: THREE.Mesh; x: number; y: number; r: number }[] = [];
  private bump: THREE.Mesh; private caustic: THREE.Mesh; private cTex: THREE.Texture;

  constructor() {
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() },
        c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 16), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK);
    R.add(this.sky);
    this.hemi = new THREE.HemisphereLight("#9ae8f0", "#e8d6a8", 0.55);
    this.sun = new THREE.DirectionalLight("#fff6e0", 2.8);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.hemi, this.sun, this.sun.target);

    // ---- sand + mound ----
    const b = new Batch(), rnd = rng(7);
    const sandM = lam("sand", () => ({ map: sandTex() }));
    const sandMap = sandM.map as THREE.Texture; sandMap.wrapS = sandMap.wrapT = THREE.RepeatWrapping; sandMap.repeat.set(30, 30); sandMap.needsUpdate = true;
    const floor = new THREE.PlaneGeometry(300, 300); floor.rotateX(-Math.PI / 2);
    b.add(floor, sandM);
    const mound = new THREE.SphereGeometry(1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2);
    b.add(mound, lam("mound", () => ({ color: "#d9be86" })), new THREE.Matrix4().compose(V(0, 0, -1.4), new THREE.Quaternion(), V(1.9, 0.6, 1.1)));
    // ---- corals, rocks ----
    const branch = (base: THREE.Vector3, dir: THREE.Vector3, len: number, r: number, depth: number, mat: THREE.Material) => {
      const tip = base.clone().addScaledVector(dir, len);
      b.add(cyl(base, tip, r, r * 0.72), mat);
      if (depth === 0) { b.add(new THREE.SphereGeometry(r * 0.85, 6, 5), mat, new THREE.Matrix4().makeTranslation(tip.x, tip.y, tip.z)); return; }
      const n = 2 + (rnd() > 0.55 ? 1 : 0);
      for (let i = 0; i < n; i++) {
        const d = dir.clone().add(V((rnd() - 0.5) * 1.2, rnd() * 0.25, (rnd() - 0.5) * 1.2)).normalize();
        branch(tip, d, len * (0.68 + rnd() * 0.15), r * 0.74, depth - 1, mat);
      }
    };
    const place = (x: number, z: number, scale: number) => {
      const kind = rnd(), col = pick(rnd, PALETTE.coral), mat = lam("coral" + col, () => ({ map: coralTex(col) }));
      if (kind < 0.5) { for (let k = 0; k < 2; k++) branch(V(x + (rnd() - 0.5) * 0.5 * scale, 0, z + (rnd() - 0.5) * 0.5 * scale), V((rnd() - 0.5) * 0.4, 1, (rnd() - 0.5) * 0.4).normalize(), 0.9 * scale, 0.13 * scale, 3, mat); }
      else if (kind < 0.75) { b.add(new THREE.IcosahedronGeometry(0.8 * scale, 2), mat, new THREE.Matrix4().compose(V(x, 0.35 * scale, z), new THREE.Quaternion(), V(1, 0.7, 1))); }
      else { for (let k = 0; k < 6; k++) { const a = k * 1.05 + rnd(), h = (0.8 + rnd() * 0.9) * scale; b.add(new THREE.CylinderGeometry(0.1 * scale, 0.13 * scale, h, 8, 1, true), mat, new THREE.Matrix4().makeTranslation(x + Math.cos(a) * 0.3 * scale, h / 2, z + Math.sin(a) * 0.3 * scale)); } }
    };
    for (let i = 0; i < 46; i++) {
      const side = rnd() < 0.5 ? -1 : 1, x = side * (3.2 + rnd() * 16) + (rnd() - 0.5) * 2, z = -2.5 - rnd() * 22;
      if (Math.abs(x) < 6.2 && z > -5.5) continue;
      place(x, z, 0.9 + rnd() * 1.6);
    }
    for (let i = 0; i < 20; i++) {
      const rm = lam("rock" + (i % 3), () => ({ color: PALETTE.rock[i % 3], map: rep(stoneHD("reefStone", ["#e8e4ee", "#cfc8dc", "#dcd4e4"], "#6d6480"), 1.6, 1) })), s = 0.5 + rnd() * 1.7;
      const g = new THREE.IcosahedronGeometry(1, 1), p = g.attributes.position;
      for (let k = 0; k < p.count; k++) { const j = 0.8 + 0.4 * Math.sin(k * 12.9898 + i); p.setXYZ(k, p.getX(k) * j, p.getY(k) * j, p.getZ(k) * j); }
      g.computeVertexNormals();
      const side = rnd() < 0.5 ? -1 : 1, x = side * (3.5 + rnd() * 14), z = -1.5 - rnd() * 20;
      if (Math.abs(x) < 6.2 && z > -5.5) continue;
      b.add(g, rm, new THREE.Matrix4().compose(V(x, 0.2 * s, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rnd() * 3, 0)), V(s, s * 0.7, s)));
    }
    // ---- navio naufragado, barris e bau: o "cenario cheio" atras da acao ----
    const wood = lam("wreck", () => ({ color: "#8a6a64", map: planksHD(), side: THREE.DoubleSide }));
    const dark = lam("wreckDark", () => ({ color: "#4a3550" })), ouro = lam("ouro", () => ({ color: "#ffcf3f" }));
    const at = (x: number, y: number, z: number, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(1, 1, 1));
    const casco = new THREE.CylinderGeometry(2.3, 2.3, 9, 20, 1, true, Math.PI * 0.5, Math.PI); casco.rotateZ(Math.PI / 2);
    b.add(casco, wood, at(5.5, 0.9, -10, 0.35, 0.35, 0.16));
    for (let i = 0; i < 6; i++) b.add(new THREE.TorusGeometry(2.36, 0.11, 6, 20, Math.PI), dark, at(2 + i * 1.45, 0.3 + i * 0.23, -8.7 - i * 0.53, 0.2, 0.35 + Math.PI / 2, 0));
    b.add(cyl(V(3.6, 1, -10.5), V(1.4, 9, -11.5), 0.22, 0.15), wood); b.add(cyl(V(0.2, 6.4, -11.2), V(4, 7.2, -11.2), 0.1, 0.1), wood);
    const vela = new THREE.PlaneGeometry(2.8, 2.4, 6, 4), vp = vela.attributes.position;
    for (let i = 0; i < vp.count; i++) { const x = vp.getX(i), y = vp.getY(i); vp.setXYZ(i, x, y + (y < -0.6 ? Math.sin(x * 4) * 0.35 : 0), Math.cos(x) * 0.4); }
    vela.computeVertexNormals(); b.add(vela, lam("vela", () => ({ color: "#e8d9c0", side: THREE.DoubleSide })), at(2.1, 5.5, -11.2, 0, 0, -0.12));
    for (const [x, z, tilt] of [[-4.6, -6.2, 0], [-5.6, -6.8, 1.35], [6.6, -5.9, 0.2]] as const) {
      b.add(new THREE.CylinderGeometry(0.52, 0.52, 1.25, 14), wood, at(x, tilt > 1 ? 0.5 : 0.62, z, 0, 0, tilt));
      for (const dy of [-0.38, 0.38]) b.add(new THREE.TorusGeometry(0.54, 0.05, 6, 16), dark, at(x - Math.sin(tilt) * dy, (tilt > 1 ? 0.5 : 0.62) + Math.cos(tilt) * dy, z, Math.PI / 2, -tilt, 0));
    }
    b.add(new THREE.BoxGeometry(1.5, 0.75, 0.95), wood, at(-3.1, 0.38, -5.8, 0, 0.45, 0));
    b.add(new THREE.CylinderGeometry(0.48, 0.48, 1.5, 14, 1, false, 0, Math.PI).rotateZ(Math.PI / 2), wood, at(-3.1, 0.95, -6.3, -0.9, 0.45, 0));
    for (let i = 0; i < 40; i++) b.add(new THREE.CylinderGeometry(0.11, 0.11, 0.04, 10), ouro, at(-3.1 + (rnd() - 0.5) * 1.6, 0.8 + rnd() * 0.12 - (i > 16 ? 0.76 : 0), -5.6 + rnd() * (i > 16 ? 1.2 : 0.3), rnd() * 0.6, 0, rnd() * 0.6));
    const corrente = chainTex();
    const cm = new THREE.Mesh(new THREE.PlaneGeometry(0.35, 7), new THREE.MeshBasicMaterial({ map: rep(corrente, 1, 3), transparent: true, side: THREE.DoubleSide }));
    cm.position.set(-6.4, 3.4, -7.5); cm.rotation.z = 0.12; cm.layers.set(NOINK); R.add(cm);
    // ---- cardume ao fundo e folhas escuras presas na camera (primeiro plano) ----
    const corpo = new THREE.SphereGeometry(0.22, 10, 8).scale(1.6, 0.9, 0.5), cauda = new THREE.ConeGeometry(0.16, 0.26, 4).rotateZ(-Math.PI / 2).translate(-0.45, 0, 0);
    for (let i = 0; i < 24; i++) {
      const g = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ color: pick(rnd, ["#ffd23f", "#ff8a5c", "#8ef0e0", "#ff77b0"]) });
      g.add(new THREE.Mesh(corpo, mat), new THREE.Mesh(cauda, mat));
      this.school.push({ g, x: rnd() * 30, y: 2 + rnd() * 5, z: -7 - rnd() * 9, v: 0.5 + rnd() * 0.9 }); R.add(g);
    }
    for (const lado of [-1, 1]) for (let k = 0; k < 4; k++) {
      const geo = new THREE.PlaneGeometry(0.09, 1.3, 1, 10), p = geo.attributes.position;
      for (let i = 0; i < p.count; i++) { const h = (p.getY(i) + 0.65) / 1.3; p.setX(i, p.getX(i) * (1 - 0.85 * h) + Math.sin(h * 4 + k) * 0.05 - lado * h * 0.07); }
      const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: k % 2 ? "#06343a" : "#0b4a45", side: THREE.DoubleSide, fog: false }));
      m.layers.set(NOINK); m.renderOrder = 5; this.fg.push({ m, x: lado * (0.5 + k * 0.045), y: -0.55 - k * 0.09, r: lado * (0.1 + k * 0.09) }); R.add(m);
    }
    // the coral Pip bumps into (shot 11): a big brain coral just right of the walk
    b.build(R, true);
    this.bump = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), lam("coralBump", () => ({ color: "#c34a9f" })));
    this.bump.position.set(4.35, 0.6, 0.0); this.bump.scale.set(1.0, 0.9, 1.0); this.bump.castShadow = true; this.bump.receiveShadow = true; R.add(this.bump);
    // ---- seaweed ----
    for (let i = 0; i < 18; i++) {
      const mat = lam("weed" + (i % 3), () => ({ color: PALETTE.weed[i % 3], side: THREE.DoubleSide }));
      const side = rnd() < 0.5 ? -1 : 1, bx = side * (2.4 + rnd() * 14), bz = -1.5 - rnd() * 14;
      if (Math.abs(bx) < 6.2 && bz > -5.5) continue;
      for (let k = 0; k < 3; k++) {
        const N = 8, h = 1.6 + rnd() * 2.2, w = 0.16 + rnd() * 0.08, geo = new THREE.BufferGeometry(), base = new Float32Array((N + 1) * 2 * 3), idx: number[] = [];
        const ox = bx + (rnd() - 0.5) * 0.7, oz = bz + (rnd() - 0.5) * 0.7;
        for (let j = 0; j <= N; j++) { const y = (j / N) * h, ww = w * (1 - 0.8 * (j / N)); base.set([ox - ww, y, oz, ox + ww, y, oz], j * 6); if (j < N) idx.push(j * 2, j * 2 + 1, j * 2 + 2, j * 2 + 1, j * 2 + 3, j * 2 + 2); }
        geo.setAttribute("position", new THREE.BufferAttribute(base.slice(), 3)); geo.setIndex(idx); geo.computeVertexNormals();
        const m = new THREE.Mesh(geo, mat); m.castShadow = false; m.receiveShadow = true; m.frustumCulled = false; R.add(m);
        this.weeds.push({ geo, base, ph: rnd() * 6.28 });
      }
    }
    // ---- light shafts, caustics, plankton ----
    for (let i = 0; i < 9; i++) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(3 + rnd() * 3, 40), new THREE.MeshBasicMaterial({ map: shaftTex(), color: "#d8fbff", transparent: true, opacity: 0.1, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide }));
      m.position.set(-14 + i * 3.6 + rnd() * 2, 14, -4 - rnd() * 14); m.rotation.set(0, rnd() * 1.2 - 0.6, 0.28 + rnd() * 0.12); m.layers.set(NOINK); m.renderOrder = 4;
      this.shafts.push(m); R.add(m);
    }
    this.cTex = shaftTex();
    const ct = causticTex().clone(); ct.wrapS = ct.wrapT = THREE.RepeatWrapping; ct.repeat.set(40, 40); ct.needsUpdate = true;
    this.caustic = new THREE.Mesh(new THREE.PlaneGeometry(300, 300).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: ct, color: "#bff6ff", transparent: true, opacity: 0.11, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    this.caustic.position.y = 0.015; this.caustic.layers.set(NOINK); this.caustic.renderOrder = 0.2; R.add(this.caustic);
    const NP = 260; this.pBase = new Float32Array(NP * 3);
    for (let i = 0; i < NP; i++) this.pBase.set([(rnd() - 0.5) * 24, rnd() * 5, 6 - rnd() * 22], i * 3);
    const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.BufferAttribute(this.pBase.slice(), 3));
    this.plankton = new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.05, color: "#e6ffff", transparent: true, opacity: 0.7, depthWrite: false, fog: false }));
    this.plankton.frustumCulled = false; this.plankton.layers.set(NOINK); R.add(this.plankton);
    for (let i = 0; i < 3; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(7, 5.6, 3.2), fog: false, depthWrite: false, transparent: true }));
      s.visible = false; s.layers.set(NOINK); s.renderOrder = 6; this.sparks.push(s); R.add(s);
    }
  }

  private card(i: number) { while (this.cards.length <= i) this.cards.push(new Card(this.root)); return this.cards[i]; }

  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = shotAt(f), L = LIGHTS[s.light], K = LOOK[s.light];
    const c = camAt(f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.2; cam.far = 600; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    // lights: a fixed sun from upper right front, shadow box fitted around the action
    const sunDir = V(0.45, 0.8, 0.4).normalize();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    this.sun.position.copy(focus).addScaledVector(sunDir, 120); this.sun.target.position.copy(focus);
    const R = THREE.MathUtils.clamp(cam.position.distanceTo(focus) * 1.1 + 6, 10, 26), sc = this.sun.shadow.camera;
    sc.left = -R; sc.right = R; sc.top = R; sc.bottom = -R; sc.near = 20; sc.far = 260; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (R / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((d) => THREE.MathUtils.degToRad(d));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar;
    scene.fog = this.fog; scene.background = null;
    CHAR.uCharTint.value.set(...L.charTint);
    for (const q of this.school) { q.g.position.set(((q.x + t * q.v) % 30) - 15, q.y + Math.sin(t * 2 + q.x) * 0.15, q.z); q.g.rotation.y = Math.sin(t * 7 + q.x) * 0.18; }
    const emQuadro = [2, 5, 7, 10, 13, 15].includes(s.id);
    const meia = Math.tan(THREE.MathUtils.degToRad(c.fov / 2)) * 2.4;
    this.fg.forEach((q, i) => {
      q.m.visible = emQuadro; if (!emQuadro) return;
      q.m.position.set(q.x * (meia / 0.87), q.y * (meia / 0.87), -2.4).applyMatrix4(cam.matrixWorld);
      q.m.quaternion.copy(cam.quaternion); q.m.rotateZ(q.r + Math.sin(t * 1.4 + i) * 0.07);
    });
    // ---- ambient motion ----
    for (const w of this.weeds) {
      const p = w.geo.attributes.position as THREE.BufferAttribute;
      for (let i = 0; i < p.count; i++) {
        const y = w.base[i * 3 + 1], k = y * y * 0.07;
        p.setXYZ(i, w.base[i * 3] + Math.sin(t * 1.3 + w.ph + y * 0.9) * k, y, w.base[i * 3 + 2] + Math.cos(t * 0.9 + w.ph) * k * 0.5);
      }
      p.needsUpdate = true; w.geo.computeBoundingSphere();
    }
    const pp = this.plankton.geometry.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pp.count; i++) pp.setXYZ(i, this.pBase[i * 3] + Math.sin(t * 0.4 + i) * 0.3, (this.pBase[i * 3 + 1] + t * 0.12 * (1 + (i % 3) * 0.3)) % 5, this.pBase[i * 3 + 2] + Math.cos(t * 0.33 + i * 0.7) * 0.3);
    pp.needsUpdate = true;
    this.shafts.forEach((m, i) => { (m.material as THREE.MeshBasicMaterial).opacity = (0.075 + 0.04 * Math.sin(t * 0.6 + i * 1.7)) * (s.light === "golden" ? 1.6 : 1); m.lookAt; });
    const ct = (this.caustic.material as THREE.MeshBasicMaterial).map!;
    ct.offset.set(t * 0.018, t * 0.011);
    this.bump.visible = f >= 1696 && f < 1781;
    // ---- cast ----
    const st = stage(f, cam.position);
    let ci = 0; const used: { c: Card; p: (typeof st.cards)[number] }[] = [];
    for (const p of st.cards) {
      const cd = this.card(ci++);
      cd.r = this.pool.req(p.key, p.cw, p.ch, p.k, p.draw);
      cd.mesh.visible = true; cd.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) { cd.mesh.rotation.set(-Math.PI / 2, 0, 0); }
      else { cd.mesh.quaternion.copy(cam.quaternion); cd.mesh.rotateZ(p.roll ?? 0); }
      cd.mesh.scale.set(p.mirror ? -p.w : p.w, p.h, 1);
      used.push({ c: cd, p });
    }
    for (let i = ci; i < this.cards.length; i++) this.cards[i].mesh.visible = false;
    this.pool.flush();
    for (const u of used) u.c.bind(u.p);
    this.sparks.forEach((sp, i) => {
      const k = st.sparks[i];
      sp.visible = !!k; if (k) { sp.position.set(k.x, k.y, k.z); sp.scale.setScalar(k.size * 1.0); }
    });
    void B;
    return focus;
  }
}
