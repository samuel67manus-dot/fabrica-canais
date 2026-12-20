// Elenco Minutefall feito de primitivas toon. Origem de cada personagem no chão, de frente para +z.
import * as THREE from "three";
import { part, pivot, toon, flat, rnd, lerp, k } from "./kit";

const G = {
  esfera: new THREE.SphereGeometry(1, 28, 20),
  capsula: new THREE.CapsuleGeometry(1, 1, 6, 14),
  cubo: new THREE.BoxGeometry(1, 1, 1),
  cil: new THREE.CylinderGeometry(1, 1, 1, 24),
  cone: new THREE.ConeGeometry(1, 1, 28),
  topoCabelo: new THREE.SphereGeometry(1, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.5),
  sorriso: new THREE.TorusGeometry(1, 0.16, 6, 20, Math.PI),
  anel: new THREE.TorusGeometry(1, 0.18, 8, 24),
};

/** asa de lanterna de papel: um leque de 3 gomos, extrudado para aceitar contorno */
const asa = (() => {
  const s = new THREE.Shape();
  s.moveTo(0, 0); s.lineTo(0.55, 0.32); s.lineTo(0.62, -0.05); s.lineTo(0.48, -0.42); s.lineTo(0.05, -0.18); s.lineTo(0, 0);
  return new THREE.ExtrudeGeometry(s, { depth: 0.025, bevelEnabled: false });
})();

export type Pose = { acao: string; f: number; fase: number; medo: number };

export class Paperlight {
  root = new THREE.Group();
  corpo: THREE.Group; cabeca: THREE.Group;
  pernaE: THREE.Group; pernaD: THREE.Group; bracoE: THREE.Group; bracoD: THREE.Group;
  asaE: THREE.Mesh; asaD: THREE.Mesh; olhos: THREE.Mesh[] = []; sobr: THREE.Mesh[] = [];
  pacote: THREE.Group; ponteiro: THREE.Mesh; lanterna: THREE.Mesh;
  constructor() {
    const NAVY = "#1b2a4a", PELE = "#a8714f", AMAR = "#ffc93c";
    this.corpo = pivot(this.root, [0, 0, 0]);
    const perna = (x: number) => {
      const g = pivot(this.corpo, [x, 0.6, 0]);
      part(g, G.capsula, toon("#14203a"), { p: [0, -0.26, 0], s: [0.075, 0.2, 0.075] });
      part(g, G.esfera, toon(AMAR), { p: [0, -0.56, 0.05], s: [0.1, 0.07, 0.16] });
      return g;
    };
    this.pernaE = perna(-0.11); this.pernaD = perna(0.11);
    part(this.corpo, G.cone, toon(NAVY), { p: [0, 0.88, 0], r: [Math.PI, 0, 0], s: [0.31, 0.62, 0.24] });
    this.lanterna = part(this.corpo, G.esfera, toon(AMAR, 0.9), { p: [0, 1.0, 0.2], s: 0.065, ink: 0.15 });
    part(this.corpo, G.cubo, toon(AMAR), { p: [0, 0.98, -0.26], s: [0.34, 0.36, 0.18], ink: 0.05 });
    const braco = (x: number) => {
      const g = pivot(this.corpo, [x, 1.1, 0]);
      part(g, G.capsula, toon(NAVY), { p: [0, -0.18, 0], s: [0.06, 0.15, 0.06] });
      part(g, G.esfera, toon(PELE), { p: [0, -0.37, 0], s: 0.065 });
      return g;
    };
    this.bracoE = braco(-0.29); this.bracoD = braco(0.29);
    this.asaE = part(this.corpo, asa, toon(AMAR, 0.55), { p: [-0.12, 1.12, -0.3], r: [0, Math.PI - 0.5, 0], s: 0.75, ink: 0.04 });
    this.asaD = part(this.corpo, asa, toon(AMAR, 0.55), { p: [0.12, 1.12, -0.3], r: [0, 0.5, 0], s: 0.75, ink: 0.04 });
    this.cabeca = pivot(this.corpo, [0, 1.42, 0]);
    part(this.cabeca, G.esfera, toon(PELE), { s: 0.3, ink: 0.05 });
    part(this.cabeca, G.topoCabelo, toon(NAVY), { p: [0, 0.02, -0.03], r: [-0.55, 0, 0], s: 0.325, ink: 0.04 });
    for (const x of [-0.1, 0.1]) {
      this.olhos.push(part(this.cabeca, G.esfera, flat("#161225"), { p: [x, 0.02, 0.27], s: [0.045, 0.06, 0.03], ink: 0 }));
      part(this.cabeca, G.esfera, flat("#ffffff"), { p: [x + 0.015, 0.045, 0.295], s: 0.013, ink: 0 });
      this.sobr.push(part(this.cabeca, G.cubo, flat("#161225"), { p: [x, 0.12, 0.27], s: [0.09, 0.018, 0.02], ink: 0 }));
    }
    part(this.cabeca, G.sorriso, flat("#5a1e28"), { p: [0, -0.1, 0.285], r: [0, 0, Math.PI], s: 0.045, ink: 0 });
    // o pacote do Pip: laço azul e relógio que anda para trás
    this.pacote = pivot(this.corpo, [0, 0.8, 0.3]);
    part(this.pacote, G.cubo, toon("#a0643a"), { s: [0.26, 0.2, 0.22], ink: 0.06 });
    part(this.pacote, G.cubo, toon("#3d7bd9"), { s: [0.27, 0.205, 0.05], ink: 0 });
    part(this.pacote, G.cubo, toon("#3d7bd9"), { s: [0.05, 0.205, 0.23], ink: 0 });
    part(this.pacote, G.anel, toon("#3d7bd9"), { p: [-0.05, 0.12, 0], r: [0, 0, 0.5], s: 0.045, ink: 0 });
    part(this.pacote, G.anel, toon("#3d7bd9"), { p: [0.05, 0.12, 0], r: [0, 0, -0.5], s: 0.045, ink: 0 });
    part(this.pacote, G.cil, flat("#f4ecdd"), { p: [0.06, 0.035, 0.115], r: [Math.PI / 2, 0, 0], s: [0.06, 0.008, 0.06], ink: 0.12 });
    const eixo = pivot(this.pacote, [0.06, 0.035, 0.122]);
    this.ponteiro = part(eixo, G.cubo, flat("#c0353a"), { p: [0, 0.025, 0], s: [0.008, 0.05, 0.004], ink: 0 });
    this.ponteiro.userData.eixo = eixo;
  }
  pose({ acao, f, fase, medo }: Pose) {
    const anda = acao === "andar" ? 1 : 0;
    const s = Math.sin(fase);
    this.pernaE.rotation.x = 0.55 * s * anda; this.pernaD.rotation.x = -0.55 * s * anda;
    this.corpo.position.y = anda * 0.035 * Math.abs(Math.cos(fase));
    this.corpo.rotation.x = anda * 0.06;
    // segura o pacote com as duas mãos; com medo, aperta contra o peito e treme
    const tremor = medo * 0.03 * (rnd(f) - 0.5);
    for (const [b, lado] of [[this.bracoE, -1], [this.bracoD, 1]] as [THREE.Group, number][]) {
      b.rotation.x = lerp(-1.05, -1.35, medo) + 0.05 * s * anda;
      b.rotation.z = -lado * lerp(0.42, 0.6, medo);
    }
    this.pacote.position.set(tremor, lerp(0.8, 0.9, medo), lerp(0.3, 0.22, medo));
    this.corpo.position.x = tremor * 0.6;
    this.cabeca.rotation.set(lerp(0, -0.12, medo), 0.08 * Math.sin(f * 0.07) * (1 - medo), tremor * 2);
    for (const o of this.olhos) o.scale.y = 0.06 * lerp(1, 1.35, medo) * (f % 97 < 3 ? 0.15 : 1);
    this.sobr.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * lerp(0, 0.35, medo); b.position.y = lerp(0.12, 0.15, medo); });
    const bate = Math.sin(f * 0.35) * 0.12;
    this.asaE.rotation.y = Math.PI - 0.5 - bate - medo * 0.35;
    this.asaD.rotation.y = 0.5 + bate + medo * 0.35;
    // ponteiro anda para trás em tiques de 8 quadros
    (this.ponteiro.userData.eixo as THREE.Group).rotation.z = Math.floor(f / 8) * (Math.PI / 6) + k(f % 8, 0, 2) * (Math.PI / 6);
  }
}

export class Landlord {
  root = new THREE.Group();
  corpo: THREE.Group; cabeca: THREE.Group; bracoD: THREE.Group; bracoE: THREE.Group;
  contrato: THREE.Mesh; chaves: THREE.Group;
  constructor() {
    const VERDE = "#123524", LATAO = "#b08d57", PELE = "#cfd8c8";
    this.corpo = pivot(this.root, [0, 0, 0]);
    const casaco = new THREE.CylinderGeometry(0.27, 0.42, 2.0, 4, 1);
    part(this.corpo, casaco, toon(VERDE), { p: [0, 1.0, 0], r: [0, Math.PI / 4, 0], ink: 0.03 });
    part(this.corpo, G.cubo, toon(VERDE), { p: [0, 1.98, 0], s: [0.66, 0.14, 0.34], ink: 0.04 });
    part(this.corpo, G.cubo, toon("#0b2117"), { p: [0, 1.15, 0.27], r: [-0.06, 0, 0], s: [0.04, 1.6, 0.02], ink: 0 });
    for (const y of [1.55, 1.3, 1.05]) part(this.corpo, G.esfera, toon(LATAO, 0.2), { p: [0.07, y, 0.27], s: 0.025, ink: 0.2 });
    this.cabeca = pivot(this.corpo, [0, 2.34, 0]);
    part(this.cabeca, G.esfera, toon(PELE), { s: [0.22, 0.29, 0.23], ink: 0.05 });
    for (const x of [-0.08, 0.08]) part(this.cabeca, G.cubo, flat("#161225"), { p: [x, 0.04, 0.2], r: [0, 0, x > 0 ? -0.25 : 0.25], s: [0.09, 0.018, 0.02], ink: 0 });
    part(this.cabeca, G.sorriso, flat("#161225"), { p: [0, -0.09, 0.205], r: [0, 0, Math.PI], s: [0.085, 0.055, 0.05], ink: 0 });
    part(this.cabeca, G.cil, toon(VERDE), { p: [0, 0.27, 0], s: [0.36, 0.03, 0.36], ink: 0.05 });
    part(this.cabeca, G.cil, toon(VERDE), { p: [0, 0.48, 0], s: [0.21, 0.42, 0.21], ink: 0.04 });
    part(this.cabeca, G.cil, toon(LATAO), { p: [0, 0.32, 0], s: [0.215, 0.05, 0.215], ink: 0 });
    const braco = (x: number) => {
      const g = pivot(this.corpo, [x, 1.96, 0]);
      part(g, G.capsula, toon(VERDE), { p: [0, -0.36, 0], s: [0.065, 0.3, 0.065], ink: 0.05 });
      part(g, G.esfera, toon("#0b2117"), { p: [0, -0.72, 0], s: 0.075 });
      return g;
    };
    this.bracoD = braco(0.36); this.bracoE = braco(-0.36);
    this.contrato = part(this.bracoD, G.cubo, flat("#f4ecdd"), { p: [0, -0.8, 0.12], s: [0.22, 0.3, 0.008], ink: 0.06 });
    this.chaves = pivot(this.bracoE, [0, -0.8, 0]);
    part(this.chaves, G.anel, toon(LATAO, 0.25), { s: 0.07, ink: 0.15 });
    [-0.05, -0.015, 0.02, 0.05].forEach((x, i) => part(this.chaves, G.cubo, toon(LATAO, 0.25), { p: [x, -0.11, 0], r: [0, 0, (i - 1.5) * 0.25], s: [0.022, 0.13, 0.01], ink: 0.2 }));
  }
  pose({ acao, f }: Pose) {
    this.corpo.position.y = 0.025 * Math.sin(f * 0.09);
    const oferece = acao === "oferecer" ? k(f % 1000, 196, 212) : acao === "virar" ? 1 - k(f, 240, 255) : 0;
    this.bracoD.rotation.x = -1.25 * oferece;
    this.bracoD.rotation.z = 0.1;
    this.contrato.visible = oferece > 0.2;
    this.bracoE.rotation.z = -0.12;
    this.chaves.rotation.z = 0.35 * Math.sin(f * 0.5);
    this.chaves.rotation.x = 0.2 * Math.sin(f * 0.37);
    this.cabeca.rotation.set(oferece * -0.08, acao === "virar" ? -0.6 * k(f, 244, 262) : 0, 0.05 * Math.sin(f * 0.05));
    this.corpo.rotation.x = oferece * 0.08;
  }
}
