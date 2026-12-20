import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Mundo } from "./mundo";
import { TITULO } from "./roteiro";

const Cena: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const mundo = useMemo(() => new Mundo(scene), [scene]);
  mundo.update(f, camera as THREE.PerspectiveCamera);
  return <primitive object={mundo.root} dispose={null} />;
};

export const Prova: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#0b1530" }}>
      <ThreeCanvas width={1080} height={1920} gl={{ antialias: true, stencil: false }} camera={{ fov: 38, near: 0.05, far: 400 }}>
        <Cena />
      </ThreeCanvas>
      {f < TITULO.ate && (
        <AbsoluteFill style={{ top: 250, height: 400, alignItems: "center" }}>
          <div style={{ fontFamily: "'Arial Black', Arial, sans-serif", fontSize: 96, lineHeight: 1.05, maxWidth: 940, textAlign: "center", color: "#ffd21e", WebkitTextStroke: "16px #161225", paintOrder: "stroke fill" }}>
            {TITULO.texto}
          </div>
        </AbsoluteFill>
      )}
      <div style={{ position: "absolute", top: 120, left: 70, fontFamily: "'Arial Black', Arial, sans-serif", fontSize: 40, color: "#f4ecdd", WebkitTextStroke: "8px #161225", paintOrder: "stroke fill" }}>MINUTEFALL #001</div>
    </AbsoluteFill>
  );
};
