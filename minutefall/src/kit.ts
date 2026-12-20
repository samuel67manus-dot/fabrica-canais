// Peças comuns: material toon de 3 tons, contorno por casca invertida, curvas de tempo.
import * as THREE from "three";

export const FPS = 30;
export type V3 = [number, number, number];

export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (t: number) => { const x = clamp(t); return x * x * (3 - 2 * x); };
/** 0 antes de a, 1 depois de b, suave no meio */
export const k = (f: number, a: number, b: number) => smooth((f - a) / Math.max(1e-6, b - a));
/** aleatório determinístico em [0, 1) */
export const rnd = (s: number) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const grad = (() => {
  const t = new THREE.DataTexture(new Uint8Array([80, 165, 255]), 3, 1, THREE.RedFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
})();

const cache = new Map<string, THREE.Material>();
const memo = <M extends THREE.Material>(key: string, make: () => M) => {
  let m = cache.get(key);
  if (!m) { m = make(); cache.set(key, m); }
  return m as M;
};
export const toon = (c: string, glow = 0) =>
  memo(`t${c}${glow}`, () => new THREE.MeshToonMaterial({ color: c, gradientMap: grad, emissive: glow ? c : "#000000", emissiveIntensity: glow }));
export const flat = (c: string, opacity = 1) =>
  memo(`f${c}${opacity}`, () => new THREE.MeshBasicMaterial({ color: c, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 }));
export const INK = new THREE.MeshBasicMaterial({ color: "#161225", side: THREE.BackSide });

type Opts = { p?: V3; r?: V3; s?: V3 | number; ink?: number };
/** malha com contorno: a casca é a mesma geometria, de costas, um pouco maior */
export function part(parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, o: Opts = {}) {
  const m = new THREE.Mesh(geo, mat);
  if (o.p) m.position.set(...o.p);
  if (o.r) m.rotation.set(...o.r);
  if (o.s !== undefined) typeof o.s === "number" ? m.scale.setScalar(o.s) : m.scale.set(...o.s);
  const ink = o.ink ?? 0.06;
  if (ink > 0) { const h = new THREE.Mesh(geo, INK); h.scale.setScalar(1 + ink); m.add(h); }
  parent.add(m);
  return m;
}
export const pivot = (parent: THREE.Object3D, p: V3) => { const g = new THREE.Group(); g.position.set(...p); parent.add(g); return g; };
