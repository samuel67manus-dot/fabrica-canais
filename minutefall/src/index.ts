import React from "react";
import { registerRoot, Composition } from "remotion";
import { Prova } from "./Prova";
import { TOTAL } from "./roteiro";

const Root: React.FC = () => React.createElement(Composition, { id: "Prova", component: Prova, durationInFrames: TOTAL, fps: 30, width: 1080, height: 1920 });
registerRoot(Root);
