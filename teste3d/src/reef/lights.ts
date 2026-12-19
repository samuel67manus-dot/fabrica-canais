// Light presets for the reef (day = bright turquoise shallows, golden = warm low sun shafts at the end). The sun is CAMERA-RELATIVE and frozen per shot (world.ts update()):
// az = degrees from the shot camera's forward axis (0 = sun straight ahead = backlight, +90 = screen right,
// 180 = behind camera), el = elevation. lit/shade/lift are LINEAR RGB multipliers for shade.ts (may exceed 1).
// Field names follow lighting.md 9.1 exactly (the CHAR and POST agents read them); values are tuned on renders.
type C3 = [number, number, number];
export type Light = "day" | "golden" | "deep";
export type LightPreset = {
  az: number; el: number;
  lit: C3; shade: C3; lift: C3; lambert: number; sideK: number; term: number;      // world two-tone (shade.ts)
  charTint: C3; charShade: number; charGrad: number; bodyGrad: number; sideTint: C3; // character cards (cast.ts)
  blob: C3; actorShadow: boolean;                                                    // contact blobs / card shadows
  top: string; hor: string; skyCurve: C3; fog: string; fogNear: number; fogFar: number; sunDisc: string; // depth.md 6.5
  sunCol: string; sunI: number; sky: string; ground: string; hemiI: number;         // three lights (unpatched mats only)
  bias: number; normalBias: number;
};
export const LIGHTS: Record<Light, LightPreset> = {
  deep: {
    az: 60, el: 50,
    lit: [0.78, 0.95, 1.35], shade: [0.1, 0.14, 0.42], lift: [0.02, 0.04, 0.14], lambert: 0.4, sideK: 0.8, term: 0.14,
    charTint: [0.82, 0.88, 1.08], charShade: 0.86, charGrad: 0.12, bodyGrad: 0.28, sideTint: [0.75, 0.8, 1.0],
    blob: [0.4, 0.45, 0.75], actorShadow: false,
    top: "#1d6f9a", hor: "#14235c", skyCurve: [0.0, 0.5, 0.6], fog: "#14235c", fogNear: 7, fogFar: 48, sunDisc: "#000000",
    sunCol: "#bfe4ff", sunI: 2.4, sky: "#5a80d0", ground: "#404878", hemiI: 0.5,
    bias: -0.0003, normalBias: 0.02,
  },
  day: {
    az: 60, el: 62,
    lit: [1.36, 1.3, 1.12], shade: [0.2, 0.26, 0.52], lift: [0.04, 0.09, 0.17], lambert: 0.35, sideK: 0.86, term: 0.22,
    charTint: [0.96, 1.0, 1.0], charShade: 0.88, charGrad: 0.07, bodyGrad: 0.2, sideTint: [0.88, 0.94, 1.0],
    blob: [0.45, 0.6, 0.7], actorShadow: false,
    top: "#3fc0da", hor: "#17668f", skyCurve: [0.0, 0.5, 0.6], fog: "#17668f", fogNear: 8, fogFar: 56, sunDisc: "#000000",
    sunCol: "#fff6e0", sunI: 2.8, sky: "#9ae8f0", ground: "#e8d6a8", hemiI: 0.55,
    bias: -0.0003, normalBias: 0.02,
  },
  golden: {
    az: 30, el: 26,
    lit: [1.5, 0.95, 0.5], shade: [0.2, 0.22, 0.46], lift: [0.05, 0.07, 0.2], lambert: 0.35, sideK: 0.84, term: 0.12,
    charTint: [1.0, 0.86, 0.7], charShade: 0.88, charGrad: 0.1, bodyGrad: 0.25, sideTint: [0.85, 0.82, 0.98],
    blob: [0.55, 0.55, 0.8], actorShadow: false,
    top: "#e49a6a", hor: "#4a5aa0", skyCurve: [0.05, 0.6, 1.0], fog: "#4a5aa0", fogNear: 8, fogFar: 60, sunDisc: "#000000",
    sunCol: "#ffb066", sunI: 4.0, sky: "#c0a0c0", ground: "#a07860", hemiI: 0.5,
    bias: -0.0004, normalBias: 0.03,
  },
};

export type WorldLook = {
  sky: { c: string[]; e: number[] };                         // 5 stops: c[i] at elevation e[i] (deg)
  bounce: C3; sat: number;
};
export const LOOK: Record<Light, WorldLook> = {
  deep: { sky: { c: ["#14235c", "#172e6c", "#1a4680", "#1f6596", "#3a96b8"], e: [0, 4, 12, 24, 55] }, bounce: [0, 0.01, 0.04], sat: 1.15 },
  day: { sky: { c: ["#17668f", "#1f7ea6", "#2f9ec0", "#3fbcd4", "#7ee4ea"], e: [0, 4, 12, 24, 55] }, bounce: [0, 0.01, 0.02], sat: 1.12 },
  golden: { sky: { c: ["#4a5aa0", "#6a62a8", "#9a74a0", "#cc8a80", "#f0a870"], e: [0, 5, 14, 28, 60] }, bounce: [0.03, 0.01, 0.0], sat: 1.1 },
};
