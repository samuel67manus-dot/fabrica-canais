// Mesma cena de teste da maquete (mesa, máquina, garrafas, boneco, dois refletores), em three.js dentro do Remotion.
import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { extend } from "@react-three/fiber";
extend({ RoundedBoxGeometry });
declare module "@react-three/fiber" { interface ThreeElements { roundedBoxGeometry: any } }
import { EffectComposer, N8AO, DepthOfField, Noise, Vignette, Bloom } from "@react-three/postprocessing";

const lerp = (f: number, a: number[], b: number[]) => interpolate(f, a, b, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });

// câmera da cena a cada quadro (a do Canvas é a que renderiza) e luz de ambiente de estúdio para metal e vidro
const Camera = ({ x, z }: { x: number; z: number }) => {
  const { camera } = useThree();
  camera.position.set(x, 1.2, z);
  (camera as THREE.PerspectiveCamera).fov = 39.6;
  (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
  camera.lookAt(-0.1, 0.85, -0.3);
  return null;
};
const Ambiente = () => {
  const { gl, scene } = useThree();
  React.useMemo(() => { const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.45; }, [gl, scene]);
  return null;
};

const Cena: React.FC = () => {
  const f = useCurrentFrame();
  const x = lerp(f, [1, 30, 45, 60, 90], [-0.7, -0.5, -0.45, -0.4, -0.4]);
  const z = lerp(f, [30, 45, 60], [0, 0.12, 0]);
  const rz = lerp(f, [1, 30, 45, 60], [0, -10, -20, -25]) * Math.PI / 180;
  const camY = lerp(f, [1, 90], [-4.2, -3.3]), camX = lerp(f, [1, 90], [0.3, -0.1]);
  const mad = { color: "#6b3d1f", roughness: 0.55 };
  return <>
    {/* blender z-up -> three y-up: (x, y, z) vira (x, z, -y) */}
    <Camera x={camX} z={-camY} />
    <Ambiente />
    <hemisphereLight args={["#ffe9d0", "#5a3a28", 0.6]} />
    <spotLight position={[-1.6, 3.2, 2.2]} angle={0.48} penumbra={0.6} intensity={35} color="#ffdcae" castShadow shadow-mapSize={[2048, 2048]} shadow-radius={8} shadow-bias={-0.0005} target-position={[0, 0.6, -0.3]} />
    <spotLight position={[2.2, 2.6, 1.5]} angle={0.4} penumbra={0.7} intensity={18} color="#b3d1ff" castShadow shadow-mapSize={[1024, 1024]} shadow-radius={10} />
    <mesh position={[0, -0.1, 0]} receiveShadow><roundedBoxGeometry args={[6, 0.2, 4, 4, 0.04]} /><meshStandardMaterial {...mad} /></mesh>
    <mesh position={[0, 1.4, -1.6]} receiveShadow><roundedBoxGeometry args={[6, 3.2, 0.1, 4, 0.04]} /><meshStandardMaterial color="#dcc79e" roughness={0.9} /></mesh>
    <mesh position={[0.75, 0.85, -0.9]} castShadow receiveShadow><roundedBoxGeometry args={[0.9, 1.7, 0.7, 4, 0.04]} /><meshStandardMaterial color="#c0100d" roughness={0.35} /></mesh>
    <mesh position={[0.75, 1.15, -0.54]}><roundedBoxGeometry args={[0.66, 0.7, 0.04, 4, 0.04]} /><meshStandardMaterial color="#f2f2eb" roughness={0.3} /></mesh>
    <mesh position={[0.75, 0.45, -0.53]}><roundedBoxGeometry args={[0.5, 0.24, 0.04, 4, 0.04]} /><meshStandardMaterial color="#cccccf" metalness={1} roughness={0.2} /></mesh>
    {[0, 1, 2].map((i) => <mesh key={i} position={[0.55 + i * 0.2, 1.12, -0.5]}><cylinderGeometry args={[0.055, 0.055, 0.32, 32]} /><meshPhysicalMaterial color="#5ac07a" transmission={0.9} roughness={0.05} thickness={0.1} ior={1.5} /></mesh>)}
    <mesh position={[0.1, 0.21, 0.35]} castShadow><cylinderGeometry args={[0.07, 0.07, 0.42, 48]} /><meshPhysicalMaterial color="#5ac07a" transmission={0.85} roughness={0.05} thickness={0.2} ior={1.5} transparent opacity={0.9} /></mesh>
    <mesh position={[0.1, 0.11, 0.35]}><cylinderGeometry args={[0.06, 0.06, 0.2, 48]} /><meshStandardMaterial color="#1f0a04" roughness={0.1} /></mesh>
    <mesh position={[0.35, 0.006, 0.55]} castShadow><cylinderGeometry args={[0.08, 0.08, 0.012, 48]} /><meshStandardMaterial color="#b88c40" metalness={1} roughness={0.3} /></mesh>
    <group position={[x, z, -0.05]} rotation={[0, rz, 0]}>
      {[-0.1, 0.1].map((dx) => <mesh key={dx} position={[dx, 0.25, 0]} castShadow><capsuleGeometry args={[0.07, 0.36, 8, 24]} /><meshStandardMaterial color="#2e2933" roughness={0.8} /></mesh>)}
      <mesh position={[0, 0.78, 0]} scale={[1, 1.25, 0.8]} castShadow><sphereGeometry args={[0.3, 64, 48]} /><meshStandardMaterial color="#1f5a8c" roughness={0.85} /></mesh>
      <mesh position={[0, 1.35, 0.05]} castShadow><sphereGeometry args={[0.26, 64, 48]} /><meshPhysicalMaterial color="#d99a73" roughness={0.5} sheen={0.4} /></mesh>
      {[-0.09, 0.09].map((dx) => <group key={dx}><mesh position={[dx, 1.4, 0.27]}><sphereGeometry args={[0.055, 32, 24]} /><meshStandardMaterial color="#f2f2eb" roughness={0.3} /></mesh><mesh position={[dx, 1.4, 0.315]}><sphereGeometry args={[0.028, 24, 16]} /><meshStandardMaterial color="#050505" roughness={0.1} /></mesh></group>)}
    </group>
  </>;
};

const POS = true;
export const Maquete3D: React.FC = () => {
  const { width, height } = useVideoConfig();
  return <ThreeCanvas width={width} height={height} style={{ background: "#151318" }} shadows={{ type: THREE.PCFSoftShadowMap }} gl={{ toneMapping: THREE.ACESFilmicToneMapping, antialias: true }} camera={{ fov: 27, position: [0, 1.2, 4] }}>
    <Cena />
    {POS && <EffectComposer multisampling={4}>
      <N8AO aoRadius={0.35} intensity={2.2} distanceFalloff={0.6} quality="medium" />
      <DepthOfField target={[-0.4, 1.35, 0]} focalLength={0.06} bokehScale={3.5} />
      <Bloom intensity={0.25} luminanceThreshold={0.85} />
      <Noise opacity={0.05} />
      <Vignette darkness={0.45} />
    </EffectComposer>}
  </ThreeCanvas>;
};
