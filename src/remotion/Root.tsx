import React from "react";
import { Composition } from "remotion";
import { VideoComposition, calculateMetadata } from "./VideoComposition";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="VideoComposition"
    component={VideoComposition}
    durationInFrames={1350}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{ project_id: "preview", title: "Preview", scenes: [] }}
    calculateMetadata={calculateMetadata}
  />
);
