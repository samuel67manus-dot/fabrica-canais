import React from "react";
import { registerRoot, Composition } from "remotion";
import { ReefShort, REEF_FRAMES } from "./reef/Reef";
const Root: React.FC = () => React.createElement(Composition, { id: "ReefShort", component: ReefShort, durationInFrames: REEF_FRAMES, fps: 30, width: 1080, height: 1920 });
registerRoot(Root);
