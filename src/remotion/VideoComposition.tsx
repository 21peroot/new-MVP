import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

type Scene = {
  scene_id: string;
  duration_frames: number;
  narration?: string;
  visual: { mode: "ai" | "asset" | "procedural"; brief: string; media_path?: string | null };
  camera?: { movement?: string };
  on_screen_text?: string[];
  transition_out?: "cut" | "fade";
};
type Props = {
  project_id: string;
  title: string;
  scenes: Scene[];
  audio?: { narration_path?: string | null; music_path?: string | null };
};

export const calculateMetadata = ({ props }: { props: Props }) => ({
  durationInFrames: Math.max(1, props.scenes.reduce((sum, scene) => sum + scene.duration_frames, 0)),
});

const SceneVisual: React.FC<{ scene: Scene; index: number }> = ({ scene, index }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = scene.camera?.movement === "slow_push_in"
    ? interpolate(frame, [0, durationInFrames], [1, 1.12], { extrapolateRight: "clamp" })
    : scene.camera?.movement === "slow_pull_out"
      ? interpolate(frame, [0, durationInFrames], [1.12, 1], { extrapolateRight: "clamp" }) : 1;
  const media = scene.visual.media_path;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(155deg,#071426 0%,#102d4b 55%,#071426 100%)", overflow: "hidden" }}>
      {media ? (
        <Img src={staticFile(media)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      ) : (
        <AbsoluteFill style={{ transform: `scale(${zoom})`, justifyContent: "center", alignItems: "center" }}>
          <div style={{ width: 780, height: 780, borderRadius: 390, border: "3px solid #25C7D9", opacity: 0.22, boxShadow: "0 0 100px #1266A8" }} />
          <div style={{ position: "absolute", width: 580, height: 580, borderRadius: 290, background: "radial-gradient(circle,#1266A8 0%,#071426 70%)", opacity: 0.65 }} />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ padding: 88, justifyContent: "flex-end", background: "linear-gradient(0deg,rgba(2,8,18,.88),transparent 65%)" }}>
        <div style={{ color: "#25C7D9", fontFamily: "Arial", fontSize: 30, letterSpacing: 8, marginBottom: 30 }}>CAKRAWALA • {String(index + 1).padStart(2, "0")}</div>
        {(scene.on_screen_text ?? []).map((line, i) => (
          <div key={i} style={{ color: i === 0 ? "#ffffff" : "#D6B66E", fontSize: i === 0 ? 66 : 38, fontWeight: 800, lineHeight: 1.12, marginBottom: 18, fontFamily: "Arial", textShadow: "0 4px 24px #000" }}>{line}</div>
        ))}
        <div style={{ color: "rgba(255,255,255,.6)", fontSize: 22, marginTop: 24 }}>PENGETAHUAN • SAINS • DUNIA</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const VideoComposition: React.FC<Props> = ({ scenes, audio }) => {
  let offset = 0;
  const sequences = scenes.map((scene, index) => {
    const from = offset;
    offset += scene.duration_frames;
    return <Sequence key={scene.scene_id} from={from} durationInFrames={scene.duration_frames}>
      <SceneVisual scene={scene} index={index} />
    </Sequence>;
  });
  return (
    <AbsoluteFill style={{ backgroundColor: "#071426" }}>
      {sequences}
      {audio?.narration_path ? <Audio src={staticFile(audio.narration_path)} /> : null}
      {audio?.music_path ? <Audio src={staticFile(audio.music_path)} volume={0.18} /> : null}
      <AbsoluteFill style={{ pointerEvents: "none", border: "2px solid rgba(37,199,217,.12)" }} />
    </AbsoluteFill>
  );
};
