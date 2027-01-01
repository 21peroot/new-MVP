import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

type Scene = {
  scene_id: string;
  duration_frames: number;
  narration?: string;
  visual: { mode: "ai" | "asset" | "procedural"; brief: string; media_path?: string | null };
  camera?: { movement?: string };
  on_screen_text?: string[];
  transition_out?: "cut" | "fade";
  audio_cues?: { media_path: string; start_frame: number; duration_frames?: number | null; volume: number }[];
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

// Deterministic atmospheric overlays add motion without extra assets or provider calls.
const Atmosphere: React.FC<{ frame: number; calm: boolean }> = ({ frame, calm }) => {
  const phase = frame % 197;
  const lightning = !calm && phase < 4 ? interpolate(phase, [0, 1, 3], [0.34, 0.16, 0], { extrapolateRight: "clamp" }) : 0;
  const drift = frame * (calm ? 0.22 : 0.9);
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      {[0, 1, 2].map((layer) => (
        <div key={layer} style={{ position: "absolute", left: "-18%", width: "136%", height: calm ? 280 : 340,
          bottom: (8 + layer * 12) + "%", opacity: calm ? 0.13 : 0.19 - layer * 0.025,
          background: "radial-gradient(ellipse at center,rgba(184,218,226,.34),rgba(86,147,166,.12) 38%,transparent 72%)",
          transform: "translate3d(" + (Math.sin(frame / (38 + layer * 17) + layer) * 34) + "px," + (Math.sin(frame / 49 + layer) * 13) + "px,0) scaleX(1.1)",
          filter: "blur(18px)" }} />
      ))}
      {!calm ? Array.from({ length: 28 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: (((i * 37 + 11) % 100) + "%"),
          top: (((i * 61 + Math.floor(drift * (1 + (i % 3) * 0.2))) % 125 - 12) + "%"),
          width: i % 5 === 0 ? 3 : 2, height: 28 + (i % 4) * 12,
          background: "linear-gradient(180deg,rgba(210,235,255,0),rgba(190,220,245,.62))",
          opacity: 0.2 + (i % 4) * 0.07, transform: "rotate(13deg)" }} />
      )) : null}
      <AbsoluteFill style={{ opacity: lightning, background: "linear-gradient(115deg,rgba(205,229,255,.7),rgba(160,202,255,.08) 55%,transparent)" }} />
      <AbsoluteFill style={{ opacity: calm ? 0.2 : 0.08, background: "radial-gradient(ellipse at 50% 110%,rgba(79,174,202,.5),transparent 55%)" }} />
    </AbsoluteFill>
  );
};
// Lightweight story-specific motion graphics: large readable symbols, not expensive particle simulations.
const StoryMotionGraphics: React.FC<{ frame: number; index: number }> = ({ frame, index }) => {
  const drift = Math.sin(frame / 22) * 12;
  const line = "2px solid rgba(196,232,244,.48)";
  const panel: React.CSSProperties = { position: "absolute", right: 54, top: 170, width: 330, height: 430,
    opacity: 0.78, pointerEvents: "none" };
  const ring = (size: number, left: number, top: number, delay: number) => (
    <div key={size} style={{ position: "absolute", width: size, height: size, left, top,
      border: line, borderRadius: "50%", opacity: 0.75,
      transform: `scale(${1 + Math.sin(frame / 30 + delay) * 0.035})` }} />
  );
  const wave = (top: number, width: number, height: number, phase: number) => (
    <div key={top} style={{ position: "absolute", left: -20, top: top + drift * Math.sin(frame / 25 + phase),
      width, height, borderTop: "5px solid rgba(82,208,226,.72)", borderRadius: "50%",
      transform: `rotate(${-8 + Math.sin(frame / 35 + phase) * 2}deg)` }} />
  );
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      <div style={panel}>
        <div style={{ position: "absolute", right: 0, top: 0, color: "rgba(220,244,255,.72)",
          fontSize: 20, fontWeight: 800, letterSpacing: 5, fontFamily: "Arial" }}>VISUAL STORY / {String(index + 1).padStart(2, "0")}</div>
        {index === 0 ? <>
          {[0,1,2,3].map((n) => wave(110 + n * 62, 390, 110, n))}
          <div style={{ position: "absolute", right: 92, top: 65, width: 125, height: 8, background: "rgba(225,240,255,.7)",
            transform: "rotate(-28deg)", boxShadow: "0 0 28px rgba(180,220,255,.7)" }} />
          <div style={{ position: "absolute", right: 125, top: 44, width: 3, height: 62, background: "rgba(225,240,255,.7)", transform: "rotate(25deg)" }} />
        </> : null}
        {index === 1 ? <>
          <div style={{ position: "absolute", left: 28, top: 160, width: 275, height: 100,
            border: "5px solid rgba(210,235,245,.8)", borderTop: 0, borderRadius: "0 0 48% 48%",
            background: "linear-gradient(180deg,transparent,rgba(62,174,206,.14))",
            transform: `translateY(${drift}px)` }} />
          {[0,1,2,3,4].map((n) => <div key={n} style={{ position: "absolute", left: 48 + n * 48, top: 174,
            width: 22, height: 22, border: "3px solid rgba(220,240,250,.72)", borderRadius: "50%" }} />)}
          {[0,1,2].map((n) => wave(280 + n * 38, 350, 70, n))}
        </> : null}
        {index === 2 ? <>
          {ring(210, 55, 110, 0)}{ring(145, 88, 142, 1)}{ring(78, 121, 176, 2)}
          <div style={{ position: "absolute", left: 4, top: 365, width: 310, borderTop: line,
            transform: "rotate(-10deg)" }} />
          <div style={{ position: "absolute", left: 10, top: 348, color: "rgba(220,244,255,.75)", fontSize: 18,
            letterSpacing: 3 }}>PANGGILAN</div>
        </> : null}
        {index === 3 ? <>
          <div style={{ position: "absolute", left: 25, top: 115, width: 0, height: 0,
            borderLeft: "145px solid transparent", borderRight: "145px solid transparent",
            borderBottom: "270px solid rgba(150,199,220,.24)" }} />
          <div style={{ position: "absolute", left: 170, top: 112, height: 275, borderLeft: "3px solid rgba(220,240,250,.65)",
            transform: "rotate(28deg)" }} />
          <div style={{ position: "absolute", left: 78, top: 310, width: 175, height: 4, background: "rgba(220,240,250,.65)",
            transform: "rotate(-25deg)" }} />
        </> : null}
        {index === 4 ? <>
          {[0,1,2,3,4].map((n) => wave(95 + n * 58, 390, 130, n + 1))}
          <div style={{ position: "absolute", left: 150, top: 70, width: 3, height: 340,
            background: "linear-gradient(180deg,transparent,rgba(210,235,250,.65),transparent)",
            transform: "rotate(38deg)" }} />
        </> : null}
        {index === 5 ? <>
          <div style={{ position: "absolute", left: 18, top: 260, width: 280, height: 120,
            border: "4px solid rgba(220,240,250,.75)", borderTop: 0, borderRadius: "0 0 48% 48%" }} />
          <div style={{ position: "absolute", left: 55, top: 200, width: 210, height: 3, background: "rgba(220,240,250,.6)" }} />
          {[0,1,2].map((n) => <div key={n} style={{ position: "absolute", left: 125 + n * 30, top: 65,
            width: 3, height: 100, background: "rgba(246,221,156,.7)", transform: `rotate(${-25 + n * 25}deg)` }} />)}
          <div style={{ position: "absolute", left: 112, top: 18, width: 90, height: 90, borderRadius: "50%",
            background: "rgba(246,221,156,.22)", border: "2px solid rgba(246,221,156,.7)" }} />
        </> : null}
      </div>
    </AbsoluteFill>
  );
};

const SceneVisual: React.FC<{ scene: Scene; index: number; title: string }> = ({ scene, index, title }) => {
  const frame = useCurrentFrame();
  const durationInFrames = scene.duration_frames;
  const progress = frame / Math.max(1, durationInFrames - 1);
  const zoom = scene.camera?.movement === "slow_push_in"
    ? interpolate(frame, [0, durationInFrames], [1, 1.13], { extrapolateRight: "clamp" })
    : scene.camera?.movement === "slow_pull_out"
      ? interpolate(frame, [0, durationInFrames], [1.13, 1], { extrapolateRight: "clamp" })
      : 1.04;
  const pan = scene.camera?.movement === "slow_pan"
    ? interpolate(frame, [0, durationInFrames], [-48, 48], { extrapolateRight: "clamp" }) : 0;
  const fade = scene.transition_out === "fade"
    ? interpolate(frame, [Math.max(0, durationInFrames - 20), durationInFrames], [0, 1], {
        extrapolateLeft: "clamp", extrapolateRight: "clamp",
      }) : 0;
  const media = scene.visual.media_path;
  const words = (scene.narration ?? "").trim().split(/\s+/).filter(Boolean);
  const chunks: string[] = [];
  for (let i = 0; i < words.length; i += 7) chunks.push(words.slice(i, i + 7).join(" "));
  const captionIndex = Math.min(chunks.length - 1, Math.floor(progress * chunks.length));
  const caption = chunks.length ? chunks[Math.max(0, captionIndex)] : "";
  const transform = `translateX(${pan}px) scale(${zoom})`;
  const pulse = 0.55 + Math.sin(frame / 18) * 0.08;
  const calm = index === 5;

  return (
    <AbsoluteFill style={{ background: "#06101e", overflow: "hidden" }}>
      {media ? (
        /\.(mp4|mov|webm|m4v)$/i.test(media)
          ? <OffthreadVideo src={staticFile(media)} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform }} />
          : <Img src={staticFile(media)} style={{ width: "100%", height: "100%", objectFit: "cover", transform }} />
      ) : (
        <AbsoluteFill style={{ overflow: "hidden", background:
          "radial-gradient(ellipse at 72% 24%, rgba(18,102,168,.55), transparent 42%), radial-gradient(ellipse at 18% 78%, rgba(37,199,217,.22), transparent 40%), linear-gradient(145deg,#06101e 0%,#0b2440 52%,#030914 100%)" }}>
          <div style={{ position: "absolute", inset: -120, transform, opacity: pulse }}>
            {[0, 1, 2, 3].map((ring) => (
              <div key={ring} style={{
                position: "absolute", width: 480 + ring * 190, height: 480 + ring * 190,
                borderRadius: "50%", border: `1px solid rgba(65,205,230,${0.28 - ring * 0.045})`,
                left: `${32 + ring * 7}%`, top: `${8 + ring * 5}%`,
                transform: `rotate(${frame * (ring % 2 ? -0.12 : 0.12)}deg)`,
              }} />
            ))}
            <div style={{ position: "absolute", left: "52%", top: "26%", width: 330, height: 330,
              borderRadius: "50%", background: "radial-gradient(circle at 35% 30%,#78e8ef 0%,#1676b7 24%,#09223d 66%,transparent 70%)",
              boxShadow: "0 0 100px rgba(37,199,217,.35)" }} />
          </div>
          <div style={{ position: "absolute", inset: 0, background:
            "linear-gradient(115deg,transparent 0%,rgba(255,255,255,.035) 48%,transparent 51%)" }} />
        </AbsoluteFill>
      )}
      <StoryMotionGraphics frame={frame} index={index} />\n      <Atmosphere frame={frame} calm={calm} />
      <AbsoluteFill style={{ padding: 86, justifyContent: "flex-end", background:
        "linear-gradient(0deg,rgba(2,7,15,.96) 0%,rgba(2,7,15,.62) 34%,transparent 76%)" }}>
        <div style={{ color: "#43d5e5", fontFamily: "Arial", fontSize: 25, letterSpacing: 7,
          fontWeight: 700, marginBottom: 22 }}>INSIGHT FILM  /  {String(index + 1).padStart(2, "0")}</div>
        {index === 0 ? <div style={{ color: "rgba(255,255,255,.72)", fontSize: 28, marginBottom: 18,
          fontFamily: "Arial", letterSpacing: 2 }}>{title.toUpperCase()}</div> : null}
        {(scene.on_screen_text ?? []).map((line, i) => (
          <div key={i} style={{ color: i === 0 ? "#ffffff" : "#e5c77e", fontSize: i === 0 ? 64 : 38,
            fontWeight: 800, lineHeight: 1.08, marginBottom: 14, fontFamily: "Arial",
            textShadow: "0 4px 24px #000" }}>{line}</div>
        ))}
        {caption ? <div style={{ color: "#ffffff", fontSize: 31, lineHeight: 1.3, fontWeight: 650,
          marginTop: 26, maxWidth: 900, textShadow: "0 3px 16px #000" }}>{caption}</div> : null}
        <div style={{ height: 4, width: "100%", marginTop: 30, background: "rgba(255,255,255,.22)" }}>
          <div style={{ height: 4, width: `${Math.max(0, Math.min(100, progress * 100))}%`, background: "#25c7d9" }} />
        </div>
        <div style={{ color: "rgba(255,255,255,.58)", fontSize: 20, marginTop: 18,
          letterSpacing: 4, fontFamily: "Arial" }}>SAINS  •  SEJARAH  •  TEKNOLOGI  •  DUNIA</div>
      </AbsoluteFill>
      {fade > 0 ? <AbsoluteFill style={{ backgroundColor: "#030914", opacity: fade }} /> : null}
    </AbsoluteFill>
  );
};

export const VideoComposition: React.FC<Props> = ({ scenes, audio, title }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  let offset = 0;
  const sequences = scenes.map((scene, index) => {
    const from = offset;
    offset += scene.duration_frames;
    return (
      <Sequence key={scene.scene_id} from={from} durationInFrames={scene.duration_frames}>
        <SceneVisual scene={scene} index={index} title={title} />
        {(scene.audio_cues ?? []).map((cue, cueIndex) => (
          <Sequence key={`${scene.scene_id}-sfx-${cueIndex}`} from={cue.start_frame}
            durationInFrames={cue.duration_frames ?? Math.max(1, scene.duration_frames - cue.start_frame)}>
            <Audio src={staticFile(cue.media_path)} volume={cue.volume} />
          </Sequence>
        ))}
      </Sequence>
    );
  });
  const narrationVolume = (f: number) => interpolate(f, [0, 12, durationInFrames - 12, durationInFrames], [0, 1, 1, 0.98], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ backgroundColor: "#030914" }}>
      {sequences}
      {audio?.narration_path ? <Audio src={staticFile(audio.narration_path)} volume={narrationVolume} /> : null}
      {audio?.music_path ? <Audio src={staticFile(audio.music_path)} volume={0.12} /> : null}
      <AbsoluteFill style={{ pointerEvents: "none", border: "2px solid rgba(37,199,217,.13)" }} />
    </AbsoluteFill>
  );
};