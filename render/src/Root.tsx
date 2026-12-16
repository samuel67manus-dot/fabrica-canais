import React from "react";
import { Composition } from "remotion";
import { Short } from "./Short";
import { Props } from "./tipos";
import exemplo from "./exemplo.json";

export const FPS = 30;
export const Root: React.FC = () => (
  <Composition
    id="Short"
    component={Short as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={Math.ceil((exemplo as Props).duracao * FPS)}
    defaultProps={exemplo as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => ({
      durationInFrames: Math.max(30, Math.ceil(((props as unknown as Props).duracao || 1) * FPS)),
    })}
  />
);
