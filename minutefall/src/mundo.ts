// O motor: monta Tidegate uma vez e posa tudo por quadro a partir de roteiro.ts.
import * as THREE from "three";
import { part, toon, flat, k, lerp, rnd, clamp, FPS, V3 } from "./kit";
import { Paperlight, Landlord } from "./elenco";
import { POSTES, APAGA, NIA, LANDLORD, SALTO, PLANOS, Chave } from "./roteiro";

const Z_POSTE = -1.3, Y_LUZ = 3.05;

const textura = (w: number, h: number, pinta: (c: CanvasRenderingContext2D) => void) => {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  pinta(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
};

/** onda parada: lençol que sobe e se enrola na direção da câmera, mais baixo nas pontas */
function ondaParada() {
  const NU = 60, NV = 40, W = 140, R = 16, pos: number[] = [], idx: number[] = [];
  for (let i = 0; i <= NU; i++) for (let j = 0; j <= NV; j++) {
    const u = i / NU, v = j / NV, x = (u - 0.5) * W, alt = 1 - 0.7 * ((u - 0.5) * 2) ** 2;
    const th = v * Math.PI * 1.45, r = R * (1 - 0.5 * v);
    pos.push(x, (R - r * Math.cos(th)) * alt, -r * Math.sin(th) * alt);
  }
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) {
    const a = i * (NV + 1) + j, b = a + NV + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

export class Mundo {
  root = new THREE.Group();
  nia = new Paperlight(); landlord = new Landlord();
  luzes: THREE.PointLight[] = []; cabecas: THREE.Mesh[] = [];
  sombraNia: THREE.Mesh; brilho: THREE.Mesh[] = []; risco: THREE.Mesh; clarao: THREE.Mesh[] = [];

  constructor(scene: THREE.Scene) {
    scene.background = textura(4, 256, (c) => {
      const g = c.createLinearGradient(0, 0, 0, 256);
      g.addColorStop(0, "#070d24"); g.addColorStop(0.55, "#16315a"); g.addColorStop(1, "#2c5878");
      c.fillStyle = g; c.fillRect(0, 0, 4, 256);
    });
    scene.fog = new THREE.Fog("#1d3a5c", 30, 150);
    const R = this.root;
    R.add(new THREE.HemisphereLight("#6f8fd0", "#141022", 1.6));
    const lua = new THREE.DirectionalLight("#b9c8ff", 1.1); lua.position.set(-20, 30, 15); R.add(lua);
    part(R, new THREE.CircleGeometry(4, 40), flat("#f6f1d8"), { p: [-38, 46, -130], ink: 0 });

    // cais de tábuas
    const tabuas = textura(512, 64, (c) => {
      c.fillStyle = "#5e4634"; c.fillRect(0, 0, 512, 64);
      for (let x = 0; x < 512; x += 32) { c.fillStyle = x % 64 ? "#4f3a2b" : "#6a503c"; c.fillRect(x, 0, 30, 64); c.fillStyle = "#2b1f18"; c.fillRect(x + 30, 0, 2, 64); }
    });
    tabuas.wrapS = THREE.RepeatWrapping; tabuas.repeat.set(9, 1);
    const chao = new THREE.Mesh(new THREE.PlaneGeometry(90, 7), new THREE.MeshToonMaterial({ map: tabuas, color: "#ffffff" }));
    chao.rotation.x = -Math.PI / 2; chao.position.set(0, 0, -0.2); R.add(chao);
    part(R, new THREE.BoxGeometry(90, 0.25, 0.3), toon("#2b1f18"), { p: [0, -0.1, 3.3], ink: 0 });
    const agua = new THREE.Mesh(new THREE.PlaneGeometry(400, 300), new THREE.MeshToonMaterial({ color: "#0e3b4a", emissive: "#0a2a36", emissiveIntensity: 0.5 }));
    agua.rotation.x = -Math.PI / 2; agua.position.set(0, -0.7, -100); R.add(agua);

    // armazéns baixos atrás do cais
    [[-16, 5, 1.8, "#2e4a5a"], [-8.5, 6, 1.4, "#3b2f4a"], [-1, 5, 2.0, "#2e4a5a"], [7, 7, 1.5, "#3b2f4a"], [15, 6, 1.9, "#2e4a5a"]].forEach(([x, w, h, c]) => {
      part(R, new THREE.BoxGeometry(1, 1, 1), toon(c as string), { p: [x as number, (h as number) / 2, -7], s: [w as number, h as number, 3], ink: 0.01 });
      part(R, new THREE.BoxGeometry(1, 1, 1), toon("#c9733a", 0.15), { p: [x as number, (h as number) * 0.45, -5.48], s: [(w as number) * 0.35, (h as number) * 0.5, 0.05], ink: 0 });
    });
    // guindastes
    for (const [x, z, h] of [[-30, -26, 16], [-9, -34, 19], [26, -24, 14]]) {
      part(R, new THREE.BoxGeometry(1, 1, 1), toon("#d9732b"), { p: [x, h / 2, z], s: [0.8, h, 0.8], ink: 0.02 });
      part(R, new THREE.BoxGeometry(1, 1, 1), toon("#d9732b"), { p: [x + 4, h, z], s: [12, 0.6, 0.6], ink: 0.02 });
      part(R, new THREE.BoxGeometry(1, 1, 1), toon("#161225"), { p: [x + 8, h - 3, z], s: [0.06, 6, 0.06], ink: 0 });
    }
    // a cidade empilhada no morro, com janelas acesas
    const jan = textura(128, 256, (c) => {
      c.fillStyle = "#000"; c.fillRect(0, 0, 128, 256);
      for (let y = 8; y < 256; y += 24) for (let x = 8; x < 128; x += 20) if (rnd(x * 13 + y) > 0.55) { c.fillStyle = rnd(x + y * 7) > 0.5 ? "#ffcf7a" : "#ff9f5a"; c.fillRect(x, y, 10, 12); }
    });
    const predio = new THREE.MeshLambertMaterial({ color: "#1c2540", emissive: "#ffffff", emissiveMap: jan });
    for (let i = 0; i < 26; i++) {
      const x = 18 + (i % 9) * 6.5 + rnd(i) * 3, fil = Math.floor(i / 9), h = 6 + rnd(i * 3) * 10;
      const b = new THREE.Mesh(new THREE.BoxGeometry(5 + rnd(i * 5) * 2, h, 5), predio);
      b.position.set(x, h / 2 + fil * 7 + (x - 18) * 0.35, -32 - fil * 9); R.add(b);
    }
    // a onda parada na boca do porto
    const onda = new THREE.Mesh(ondaParada(), new THREE.MeshToonMaterial({ color: "#3fb8a0", emissive: "#1d6e66", emissiveIntensity: 0.6, transparent: true, opacity: 0.88, side: THREE.DoubleSide }));
    onda.position.set(-25, -0.7, -75); onda.rotation.y = 0.25; R.add(onda);

    // postes com luz
    const POSTE = "#1f3b33";
    for (const x of POSTES) {
      part(R, new THREE.CylinderGeometry(0.07, 0.1, 3.2, 10), toon(POSTE), { p: [x, 1.6, Z_POSTE], ink: 0.08 });
      part(R, new THREE.BoxGeometry(0.6, 0.06, 0.06), toon(POSTE), { p: [x + 0.25, 3.15, Z_POSTE], ink: 0.15 });
      this.cabecas.push(part(R, new THREE.BoxGeometry(0.26, 0.2, 0.26), toon("#ffb347", 0.8), { p: [x + 0.5, Y_LUZ, Z_POSTE], ink: 0.12 }));
      const l = new THREE.PointLight("#ffc46b", 14, 9, 1.6); l.position.set(x + 0.5, Y_LUZ - 0.15, Z_POSTE + 0.2); R.add(l); this.luzes.push(l);
      const poca = new THREE.Mesh(new THREE.CircleGeometry(1.7, 40), flat("#ffd27a", 0.16));
      poca.rotation.x = -Math.PI / 2; poca.position.set(x + 0.5, 0.012, Z_POSTE + 0.9); poca.userData.poste = this.cabecas.length - 1; R.add(poca);
      this.brilho.push(poca);
    }
    // sombra falsa da Nia (o Landlord não tem sombra: é a piada visual)
    this.sombraNia = new THREE.Mesh(new THREE.CircleGeometry(1, 32), flat("#05040c", 0.5));
    this.sombraNia.rotation.x = -Math.PI / 2; R.add(this.sombraNia);
    this.risco = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 8), toon("#fff3b0", 2.5)); R.add(this.risco);
    const luz = new THREE.MeshBasicMaterial({ color: "#fff3b0", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
    for (let i = 0; i < 2; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), luz.clone()); c.visible = false; R.add(c); this.clarao.push(c); }
    R.add(this.nia.root, this.landlord.root);
  }

  acesa(i: number, f: number) {
    for (const [p, a, b] of APAGA) if (p === i && f >= a) return f >= b ? 0 : rnd(Math.floor(f / 2) + i) > 0.45 ? 1 : 0.15;
    return 1;
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    POSTES.forEach((_, i) => {
      const a = this.acesa(i, f);
      this.luzes[i].intensity = 14 * a;
      (this.cabecas[i].material as THREE.MeshToonMaterial) = toon(a > 0.5 ? "#ffb347" : "#3a3a30", a > 0.5 ? 0.8 : 0);
      this.brilho[i].visible = a > 0.5;
    });
    const n = trilha(NIA, f), l = trilha(LANDLORD, f);
    // Paperlight: salto de luz = estica para o poste, some, sai num clarão no outro
    const j = f - SALTO.f, de = POSTES[SALTO.de] + 0.5, para = POSTES[SALTO.para] + 0.5;
    this.nia.root.visible = n.acao !== "sumida" || j < 3 || j >= 8;
    const estica = j >= 0 && j < 3 ? j / 3 : 0;
    this.nia.root.position.set(lerp(n.x, de, estica * 0.5), estica * 1.4, lerp(n.z, Z_POSTE, estica * 0.5));
    if (j >= 8 && j < 14) { // sai do poste de chegada e cai no chão
      const t = (j - 8) / 6, alvo = NIA.find((c) => c.f > SALTO.f)!;
      this.nia.root.position.set(lerp(para, alvo.x, t), lerp(Y_LUZ - 0.6, 0, t * t), lerp(Z_POSTE, alvo.z, t));
    }
    this.nia.root.rotation.y = n.ry;
    this.nia.root.scale.set(j >= 0 && j < 3 ? 1 - 0.5 * (j / 3) : 1, j >= 0 && j < 3 ? 1 + 0.6 * (j / 3) : 1, 1);
    const pousa = j >= 12 && j < 22 ? Math.sin(((j - 12) / 10) * Math.PI) * 0.12 : 0;
    if (j >= 12) this.nia.root.scale.set(1 + pousa, 1 - pousa, 1 + pousa);
    const medo = n.acao === "congelar" ? k(f, 100, 112) : n.acao === "sumida" ? 1 : n.acao === "parado" ? 1 - k(f, 262, 290) * 0.6 : 0;
    this.nia.pose({ acao: n.acao, f, fase: f * 0.32, medo });
    this.risco.visible = j >= 3 && j < 9;
    if (this.risco.visible) {
      const t = (j - 3) / 6, x0 = lerp(de, para, Math.max(0, t - 0.35)), x1 = lerp(de, para, Math.min(1, t + 0.35));
      this.risco.position.set((x0 + x1) / 2, Y_LUZ, Z_POSTE); this.risco.scale.set(1, Math.abs(x1 - x0), 1); this.risco.rotation.z = Math.PI / 2;
    }
    // clarões no poste de saída e no de chegada
    const flash = (c: THREE.Mesh, i: number, t: number) => {
      c.visible = t >= 0 && t < 10;
      if (!c.visible) return;
      c.position.set(POSTES[i] + 0.5, Y_LUZ - 0.1, Z_POSTE);
      c.scale.setScalar(0.3 + 1.6 * Math.sin((t / 10) * Math.PI * 0.5));
      (c.material as THREE.MeshBasicMaterial).opacity = 0.9 * (1 - t / 10);
    };
    flash(this.clarao[0], SALTO.de, j - 2); flash(this.clarao[1], SALTO.para, j - 8);
    // sombra: do poste aceso mais perto, esticada para longe dele
    let melhor = -1, dist = 1e9;
    POSTES.forEach((x, i) => { const d = Math.abs(x + 0.5 - n.x); if (this.acesa(i, f) > 0.5 && d < dist) { dist = d; melhor = i; } });
    this.sombraNia.visible = this.nia.root.visible && melhor >= 0;
    if (melhor >= 0) {
      const dx = n.x - (POSTES[melhor] + 0.5), dz = n.z - Z_POSTE, d = Math.hypot(dx, dz) || 1, comp = 0.35 + clamp(d * 0.28, 0, 2.2);
      this.sombraNia.position.set(n.x + (dx / d) * comp * 0.9, 0.015, n.z + (dz / d) * comp * 0.9);
      this.sombraNia.scale.set(0.3, comp, 1);
      this.sombraNia.rotation.z = Math.atan2(dx, dz);
    }
    this.landlord.root.visible = l.acao !== "sumida";
    this.landlord.root.position.set(l.x, 0, l.z);
    this.landlord.root.rotation.y = l.ry;
    this.landlord.pose({ acao: l.acao, f, fase: 0, medo: 0 });
    camera(f, cam, { nia: [n.x, 0, n.z, n.ry], landlord: [l.x, 0, l.z, l.ry] });
  }
}

function trilha(ch: Chave[], f: number) {
  let i = 0; while (i < ch.length - 2 && f >= ch[i + 1].f) i++;
  const a = ch[i], b = ch[i + 1], t = clamp((f - a.f) / Math.max(1, b.f - a.f));
  const pula = a.acao === "sumida" && b.acao !== "sumida" && b.acao !== "deslizar";
  const u = pula ? (t > 0.99 ? 1 : 0) : t;
  return { x: lerp(a.x, b.x, u), z: lerp(a.z, b.z, u), ry: lerp(a.ry, b.ry, u), acao: a.acao };
}

const tmp = new THREE.Vector3();
function camera(f: number, cam: THREE.PerspectiveCamera, alvos: Record<string, [number, number, number, number]>) {
  const p = PLANOS.find((q) => f >= q.a && f < q.b) ?? PLANOS[PLANOS.length - 1];
  const t = k(f, p.a, p.b - 1) * 0.85 + ((f - p.a) / Math.max(1, p.b - p.a)) * 0.15;
  const [bx, by, bz, ry] = p.segue ? alvos[p.segue] : [0, 0, 0, 0];
  const c = Math.cos(ry), s = Math.sin(ry);
  const mix = (a: V3, b: V3): V3 => {
    const x = lerp(a[0], b[0], t), y = lerp(a[1], b[1], t), z = lerp(a[2], b[2], t);
    // giro do personagem: frente (0,0,1) vira (sin ry, 0, cos ry)
    return p.local ? [bx + x * c + z * s, by + y, bz - x * s + z * c] : [bx + x, by + y, bz + z];
  };
  cam.position.set(...mix(p.pos[0], p.pos[1]));
  cam.lookAt(tmp.set(...mix(p.mira[0], p.mira[1])));
  if (cam.fov !== (p.fov ?? 38)) { cam.fov = p.fov ?? 38; cam.updateProjectionMatrix(); }
}
export { FPS };
