// "The Shrimp That Claps Underwater": one three.js reef world posed per frame (world.ts) from the story timeline
// (story.ts). Post chain: InkPass -> lens blur pre + main (thin-lens DOF) -> [bloom (HDR emissive only) + NEUTRAL tone
// map + colour grade], MSAA 4. Hard cuts only (one world); the hook ends on a 4-frame white flash.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { World } from "./world";
import { InkPass, noInkFallback } from "./ink";
import { LensBlur } from "./lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "./grade";
import { TOTAL, FLASH_AT, shotAt, dofAt } from "./story";
import WORDS from "../../voice/words.json";
import { Explainer } from "./Explainer";

export const REEF_FRAMES = TOTAL;
type PostToggles = { ink: boolean; lens: boolean; pre: boolean; bloom: boolean; grade: boolean };
const toggles = (): PostToggles => ({ ink: true, lens: true, pre: true, bloom: true, grade: true, ...((getInputProps() as { post?: Partial<PostToggles> }).post ?? {}) });

/** bloom for emissive sources only; its MIP chain always starts at 540x960 so the glow keeps its size at any output size */
const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass;
  const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};
const fwd = new THREE.Vector3(), fpt = new THREE.Vector3();

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new World(), []);
  const target = useMemo(() => new THREE.Vector3(), []);
  const on = useMemo(toggles, []);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
  }), [camera, scene]);
  React.useEffect(() => () => fx.ink.dispose(), [fx]);
  const post = useMemo(() => {
    const kids: React.ReactElement[] = [];
    const add = (k: string, o: object) => kids.push(<primitive key={k} object={o} dispose={null} />);
    if (on.ink) add("ink", fx.ink);
    if (on.lens && on.pre) add("pre", fx.lens.pre);
    if (on.lens) add("main", fx.lens.main);
    if (on.bloom) add("bloom", fx.bloom);
    add("tone", fx.tone);
    if (on.grade) add("grade", fx.grade);
    return <EffectComposer multisampling={4}>{kids}</EffectComposer>;
  }, [fx, on]);
  const cam = camera as THREE.PerspectiveCamera;
  target.copy(world.update(f, cam, scene));
  noInkFallback(world.root);
  const d = dofAt(f);
  cam.getWorldDirection(fwd);
  if (d.focus) fpt.set(...d.focus(f)); else fpt.copy(target);
  fx.lens.focus = Math.max(0.3, fpt.sub(cam.position).dot(fwd));
  fx.lens.cInf = d.cInf;
  gradeFor(fx.grade, shotAt(f).light);
  return (<><primitive object={world.root} dispose={null} />{post}</>);
};

// captions: up to 3 words per page, never across sentences; the spoken word turns yellow
type W = { id: string; word: string; start: number; end: number };
const PAGES = (WORDS as W[]).reduce<W[][]>((p, w) => { const g = p[p.length - 1]; if (g && g.length < 3 && g[0].id === w.id && !/[.?!:]$/.test(g[g.length - 1].word)) g.push(w); else p.push([w]); return p; }, []);
const Captions: React.FC<{ f: number }> = ({ f }) => {
  const s = f / 30, i = PAGES.findIndex((g, n) => s >= g[0].start - 0.05 && s < (PAGES[n + 1]?.[0].start ?? g[g.length - 1].end + 0.6) - 0.05);
  const g = PAGES[i];
  return (
    <AbsoluteFill style={{ top: 1440, height: 260, alignItems: "center" }}>
      <div style={{ fontFamily: "'Arial Black', Arial, sans-serif", fontSize: 82, maxWidth: 960, textAlign: "center", lineHeight: 1.15, WebkitTextStroke: "15px #000", paintOrder: "stroke fill" }}>
        {f >= 2204 ? <span style={{ color: "#fff" }}>Which animal next?</span> : g?.map((w, n) => <span key={n} style={{ color: s >= w.start && s < (g[n + 1]?.start ?? 1e9) ? "#ffd21e" : "#fff" }}>{w.word} </span>)}
      </div>
    </AbsoluteFill>
  );
};
const dprOverride = () => (getInputProps() as { post?: { dpr?: number } }).post?.dpr;
export const ReefShort: React.FC = () => {
  const f = useCurrentFrame();
  const flash = f >= FLASH_AT && f < FLASH_AT + 4 ? [1, 0.75, 0.45, 0.2][f - FLASH_AT] : 0;
  return (
    <AbsoluteFill style={{ background: "#2b90b6" }}>
      <ThreeCanvas width={1080} height={1920} {...(dprOverride() ? { dpr: dprOverride() } : {})} shadows
        gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }} camera={{ fov: 40, near: 0.2, far: 600 }}>
        <Inner />
      </ThreeCanvas>
      <Explainer f={f} />
      <Captions f={f} />
      {flash > 0 && <AbsoluteFill style={{ background: "#ffffff", opacity: flash }} />}
    </AbsoluteFill>
  );
};
