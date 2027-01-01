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

type VisualLayer = {
  media_path: string;
  role?: string;
  x?: number;
  y?: number;
  width?: number;
  height?: number;
  opacity?: number;
  z_index?: number;
  movement?: "static" | "drift" | "rise" | "sway" | "slow_push_in" | "cloud_drift" | "lightning";
  blend_mode?: "normal" | "screen" | "multiply" | "overlay" | "lighten";
};
type Scene = {
  scene_id: string;
  duration_frames: number;
  narration?: string;
  visual: {
    mode: "ai" | "asset" | "procedural";
    brief: string;
    mood?: string | null;
    weather?: string | null;
    media_path?: string | null;
    layers?: VisualLayer[];
  };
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

// Atmospheric treatment is selected from each scene's declared intent, never its list index.
const Atmosphere: React.FC<{ frame: number; calm: boolean; stormy: boolean }> = ({ frame, calm, stormy }) => {
  const phase = frame % 197;
  const lightning = stormy && phase < 4
    ? interpolate(phase, [0, 1, 3], [0.34, 0.16, 0], { extrapolateRight: "clamp" })
    : 0;
  const drift = frame * (stormy ? 0.9 : 0.28);
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      {[0, 1, 2].map((layer) => (
        <div key={layer} style={{ position: "absolute", left: "-18%", width: "136%", height: calm ? 280 : 340,
          bottom: (8 + layer * 12) + "%", opacity: calm ? 0.13 : 0.11 - layer * 0.015,
          background: "radial-gradient(ellipse at center,rgba(184,218,226,.34),rgba(86,147,166,.12) 38%,transparent 72%)",
          transform: "translate3d(" + (Math.sin(frame / (38 + layer * 17) + layer) * 42) + "px," + (Math.sin(frame / 49 + layer) * 18) + "px,0) scaleX(1.1)",
          filter: "blur(18px)" }} />
      ))}
      {stormy ? Array.from({ length: 36 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: (((i * 37 + 11) % 100) + "%"),
          top: (((i * 61 + Math.floor(drift * (1 + (i % 3) * 0.2))) % 125 - 12) + "%"),
          width: i % 5 === 0 ? 3 : 2, height: 28 + (i % 4) * 12,
          background: "linear-gradient(180deg,rgba(210,235,255,0),rgba(190,220,245,.72))",
          opacity: 0.24 + (i % 4) * 0.07, transform: "rotate(13deg)" }} />
      )) : null}
      <AbsoluteFill style={{ opacity: lightning, background: "linear-gradient(115deg,rgba(205,229,255,.7),rgba(160,202,255,.08) 55%,transparent)" }} />
      <AbsoluteFill style={{ opacity: calm ? 0.2 : 0.08, background: "radial-gradient(ellipse at 50% 110%,rgba(79,174,202,.5),transparent 55%)" }} />
    </AbsoluteFill>
  );
};

const hashString = (value: string): number => {
  let hash = 2166136261;
  for (let i = 0; i < value.length; i++) {
    hash ^= value.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
};
const seededValue = (seed: number, index: number): number => {
  let value = (seed + Math.imul(index + 1, 0x9e3779b1)) >>> 0;
  value ^= value >>> 16;
  value = Math.imul(value, 0x7feb352d);
  value ^= value >>> 15;
  return (value >>> 0) / 4294967295;
};

const ProceduralVisual: React.FC<{ scene: Scene; frame: number }> = ({ scene, frame }) => {
  const seed = hashString(scene.scene_id + scene.visual.brief);
  const hue = seed % 360;
  const accentHue = (hue + 54 + (seed % 35)) % 360;
  const motif = seed % 4;
  const focalX = 24 + seededValue(seed, 1) * 52;
  const focalY = 14 + seededValue(seed, 2) * 44;
  const size = 260 + seededValue(seed, 3) * 240;
  const drift = frame * (0.18 + seededValue(seed, 4) * 0.12);
  const accent = `hsl(${accentHue} 78% 62%)`;
  const primary = `hsl(${hue} 62% 43%)`;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background:
      `radial-gradient(ellipse at ${focalX}% ${focalY}%,hsla(${hue},75%,48%,.46),transparent 48%), radial-gradient(ellipse at 18% 82%,hsla(${accentHue},72%,46%,.2),transparent 46%), linear-gradient(145deg,hsl(${hue} 38% 8%) 0%,hsl(${hue} 42% 16%) 54%,#030914 100%)` }}>
      {motif === 0 ? Array.from({ length: 3 }, (_, i) => (
        <div key={i} style={{ position: "absolute", width: size + i * 150, height: size + i * 150,
          borderRadius: "50%", border: `1px solid hsla(${accentHue},82%,75%,${0.24 - i * 0.035})`,
          left: `${focalX - 12 - i * 5}%`, top: `${focalY - 10 - i * 4}%`,
          transform: `rotate(${frame * (i % 2 ? -.12 : .12)}deg) scale(${1 + Math.sin(frame / 70 + i) * .025})` }} />
      )) : null}
      {motif === 1 ? Array.from({ length: 3 }, (_, i) => (
        <div key={i} style={{ position: "absolute", width: "145%", height: 90 + i * 46,
          left: "-24%", top: `${12 + i * 19}%`, borderRadius: "50%",
          borderTop: `2px solid hsla(${accentHue},85%,72%,.34)`,
          borderBottom: `1px solid hsla(${hue},70%,70%,.18)`,
          transform: `translate3d(${Math.sin(frame / 55 + i) * 34}px,${Math.cos(frame / 64 + i) * 16}px,0) rotate(${-18 + i * 8}deg)`,
          filter: "blur(1px)" }} />
      )) : null}
      {motif === 2 ? Array.from({ length: 6 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: "-10%", top: `${12 + i * 10}%`,
          width: "120%", height: 2, opacity: .12 + (i % 3) * .07,
          background: `linear-gradient(90deg,transparent,${accent},${primary},transparent)`,
          transform: `translate3d(${Math.sin(frame / 42 + i) * 30}px,0,0) rotate(${Math.sin(i) * 3}deg)`,
          boxShadow: `0 0 24px hsla(${accentHue},90%,65%,.4)` }} />
      )) : null}
      {motif === 3 ? <AbsoluteFill style={{ opacity: .18,
        backgroundImage: `linear-gradient(hsla(${accentHue},80%,75%,.42) 1px,transparent 1px),linear-gradient(90deg,hsla(${accentHue},80%,75%,.42) 1px,transparent 1px)`,
        backgroundSize: "94px 94px", transform: `perspective(800px) rotateX(56deg) translateY(${Math.sin(frame / 50) * 18}px) scale(1.35)`,
        transformOrigin: "center 70%" }} /> : null}
      <div style={{ position: "absolute", left: `${focalX}%`, top: `${focalY}%`,
        width: size, height: size, borderRadius: motif === 3 ? "28%" : motif === 2 ? "42% 58% 63% 37%" : "50%",
        background: `radial-gradient(circle at 32% 28%,hsla(${accentHue},88%,82%,.92),${primary} 28%,hsla(${hue},65%,18%,.96) 72%)`,
        boxShadow: `0 0 110px hsla(${accentHue},85%,62%,.32),inset -24px -30px 60px rgba(0,0,0,.42)`,
        transform: `translate3d(-50%,-50%,0) rotate(${frame * (motif % 2 ? .04 : -.035)}deg) scale(${1 + Math.sin(frame / 44) * .025})` }} />
      {Array.from({ length: 10 }, (_, i) => {
        const x = seededValue(seed, 10 + i) * 100;
        const y = seededValue(seed, 40 + i) * 100;
        const radius = 2 + seededValue(seed, 70 + i) * 7;
        return <div key={i} style={{ position: "absolute", left: `${x}%`, top: `${y}%`,
          width: radius, height: radius, borderRadius: "50%", background: accent, opacity: .18 + seededValue(seed, 90 + i) * .42,
          boxShadow: `0 0 18px ${accent}`, transform: `translate3d(0,${Math.sin(frame / 36 + i) * (8 + i % 9)}px,0)` }} />;
      })}
      <div style={{ position: "absolute", inset: 0, background:
        "linear-gradient(115deg,transparent 0%,rgba(255,255,255,.035) 48%,transparent 51%)" }} />
    </AbsoluteFill>
  );
};

const VisualLayers: React.FC<{ layers: VisualLayer[]; frame: number; duration: number }> = ({ layers, frame, duration }) => (
  <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
    {layers.map((layer, index) => {
      const phase = frame / 34 + index * 1.7;
      const drift = layer.movement === "drift" ? Math.sin(phase) * (1.6 + index * 0.45) : 0;
      const rise = layer.movement === "rise" ? Math.sin(frame / 82 + index * 1.3) * 1.8 : 0;
      const sway = layer.movement === "sway" ? Math.sin(phase) * (2.6 + index * 0.55) : 0;
      const cloudDrift = layer.movement === "cloud_drift" ? Math.sin(frame / 58 + index) * 1.25 : 0;
      const lightningPulse = layer.movement === "lightning"
        ? (frame % 91 < 3 ? interpolate(frame % 91, [0, 1, 2], [0.96, 0.42, 0.08], { extrapolateRight: "clamp" }) : 0)
        : 1;
      const progress = frame / Math.max(1, duration - 1);
      const scale = layer.movement === "slow_push_in" ? 1 + 0.1 * progress : 1;
      return (
        <Img key={`${layer.media_path}-${index}`} src={staticFile(layer.media_path)}
          style={{ position: "absolute", left: `${layer.x ?? 0}%`, top: `${layer.y ?? 0}%`,
            width: `${layer.width ?? 100}%`, height: `${layer.height ?? 100}%`,
            objectFit: "contain", opacity: (layer.opacity ?? 1) * lightningPulse, zIndex: layer.z_index ?? index + 1,
            mixBlendMode: layer.blend_mode ?? "screen",
            transform: `translate3d(${drift + sway + cloudDrift}%, ${rise}%, 0) scale(${scale})`,
            transformOrigin: "center center" }} />
      );
    })}
  </AbsoluteFill>
);

const SceneVisual: React.FC<{ scene: Scene; index: number; title: string }> = ({ scene, index, title }) => {
  const frame = useCurrentFrame();
  const durationInFrames = scene.duration_frames;
  const progress = frame / Math.max(1, durationInFrames - 1);
  const movement = scene.camera?.movement ?? "static";
  const zoom = movement === "slow_push_in"
    ? interpolate(progress, [0, 1], [1.015, 1.16])
    : movement === "slow_pull_out"
      ? interpolate(progress, [0, 1], [1.16, 1.015])
      : movement === "slow_pan" ? 1.12 : interpolate(progress, [0, 1], [1.01, 1.055]);
  const pan = movement === "slow_pan" ? interpolate(progress, [0, 1], [-3.5, 3.5]) : 0;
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
  const cameraTransform = `translate3d(${pan}%, 0, 0) scale(${zoom})`;
  const pulse = 0.55 + Math.sin(frame / 18) * 0.08;
  const intent = `${scene.visual.brief} ${scene.visual.mood ?? ""} ${scene.visual.weather ?? ""}`.toLowerCase();
  const calm = /\b(calm|peaceful|serene|quiet|dawn|sunrise|tenang|damai|fajar|teduh)\b/.test(intent);
  const stormy = /\b(storm|rain|thunder|lightning|flood|tempest|badai|hujan|kilat|banjir|gelombang)\b/.test(intent);
  const hasProjectTitle = (scene.on_screen_text ?? []).some((line) => line.trim().toLowerCase() === title.trim().toLowerCase());

  return (
    <AbsoluteFill style={{ background: "#06101e", overflow: "hidden" }}>
      <AbsoluteFill style={{ overflow: "hidden", transform: cameraTransform, transformOrigin: "center center" }}>
      {media ? (
        /\.(mp4|mov|webm|m4v)$/i.test(media)
          ? <OffthreadVideo src={staticFile(media)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          : <Img src={staticFile(media)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      ) : (
        <ProceduralVisual scene={scene} frame={frame} />
      )}
      {scene.visual.layers?.length ? <VisualLayers layers={scene.visual.layers} frame={frame} duration={durationInFrames} /> : null}
      <Atmosphere frame={frame} calm={calm} stormy={stormy} />
      </AbsoluteFill>

      <AbsoluteFill style={{ padding: 86, justifyContent: "flex-end", background:
        "linear-gradient(0deg,rgba(2,7,15,.96) 0%,rgba(2,7,15,.62) 34%,transparent 76%)" }}>
        <div style={{ color: "#43d5e5", fontFamily: "Arial", fontSize: 25, letterSpacing: 7,
          fontWeight: 700, marginBottom: 22 }}>CINEMATIC STORY  /  {String(index + 1).padStart(2, "0")}</div>
        {index === 0 && !hasProjectTitle ? <div style={{ color: "rgba(255,255,255,.72)", fontSize: 28, marginBottom: 18,
          fontFamily: "Arial", letterSpacing: 2 }}>{title.toUpperCase()}</div> : null}
        {(scene.on_screen_text ?? []).map((line, i) => (
          <div key={i} style={{ color: i === 0 ? "#ffffff" : "#e5c77e", fontSize: i === 0 ? 64 : 38,
            fontWeight: 800, lineHeight: 1.08, marginBottom: 14, fontFamily: "Arial",
            textShadow: "0 4px 24px #000" }}>{line}</div>
        ))}
        {caption ? <div style={{ color: "#ffffff", fontSize: 31, lineHeight: 1.3, fontWeight: 650,
          marginTop: 26, maxWidth: 900, fontFamily: "Arial", textShadow: "0 3px 16px #000" }}>{caption}</div> : null}
        <div style={{ height: 4, width: "100%", marginTop: 30, background: "rgba(255,255,255,.22)" }}>
          <div style={{ height: 4, width: `${Math.max(0, Math.min(100, progress * 100))}%`, background: "#25c7d9" }} />
        </div>
        <div style={{ color: "rgba(255,255,255,.58)", fontSize: 20, marginTop: 18,
          letterSpacing: 4, fontFamily: "Arial" }}>VISUAL STORY  •  NARASI  •  MOTION GRAPHICS</div>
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
