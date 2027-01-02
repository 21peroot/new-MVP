import React from "react";
import { AbsoluteFill } from "remotion";

export type CinematicCameraMotion =
  | "static" | "slow_push_in" | "slow_pull_out" | "slow_pan"
  | "truck_left" | "truck_right" | "crane_up" | "crane_down"
  | "handheld" | "orbit";

const clamp01 = (value: number) => Math.max(0, Math.min(1, value));
const smooth = (value: number) => {
  const t = clamp01(value);
  return t * t * (3 - 2 * t);
};

/** Deterministic, render-safe camera motion; no random values or wall-clock time. */
export const cinematicCameraTransform = (
  movement: string,
  frame: number,
  duration: number,
): string => {
  const p = smooth(frame / Math.max(1, duration - 1));
  const driftX = Math.sin(frame / 71) * 0.12;
  const driftY = Math.sin(frame / 89) * 0.1;
  let x = driftX;
  let y = driftY;
  let scale = 1.045;
  let rotate = 0;

  switch (movement as CinematicCameraMotion) {
    case "slow_push_in":
      scale = 1.025 + 0.105 * p;
      break;
    case "slow_pull_out":
      scale = 1.14 - 0.095 * p;
      break;
    case "slow_pan":
      scale = 1.12;
      x += -2.4 + 4.8 * p;
      break;
    case "truck_left":
      scale = 1.12;
      x += 2.8 - 5.6 * p;
      break;
    case "truck_right":
      scale = 1.12;
      x += -2.8 + 5.6 * p;
      break;
    case "crane_up":
      scale = 1.1;
      y += 2.4 - 4.8 * p;
      break;
    case "crane_down":
      scale = 1.1;
      y += -2.4 + 4.8 * p;
      break;
    case "handheld":
      scale = 1.075;
      x += Math.sin(frame / 5.8) * 0.18;
      y += Math.sin(frame / 7.1) * 0.14;
      rotate = Math.sin(frame / 9.5) * 0.12;
      break;
    case "orbit":
      scale = 1.13;
      x += Math.sin(p * Math.PI * 2) * 1.05;
      y += Math.cos(p * Math.PI * 2) * 0.42;
      rotate = Math.sin(p * Math.PI * 2) * 0.16;
      break;
    case "static":
    default:
      scale = 1.035;
      break;
  }

  return `translate3d(${x}%, ${y}%, 0) rotate(${rotate}deg) scale(${scale})`;
};

/** Subtle finishing layers add lens depth without obscuring captions or artwork. */
export const CinematicFinish: React.FC<{ frame: number; intensity?: number }> = ({
  frame,
  intensity = 1,
}) => {
  const lightDrift = Math.sin(frame / 145) * 3;
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      <div style={{
        position: "absolute", inset: 0,
        background: "radial-gradient(ellipse at 50% 42%, transparent 42%, rgba(2,7,13,.18) 76%, rgba(2,7,13,.48) 112%)",
        opacity: 0.72 * intensity,
      }} />
      <div style={{
        position: "absolute", inset: 0,
        background: `linear-gradient(112deg, transparent 24%, rgba(210,231,236,.035) 48%, transparent 70%)`,
        transform: `translateX(${lightDrift}%)`,
        opacity: 0.55 * intensity,
      }} />
      <div style={{
        position: "absolute", inset: 0,
        boxShadow: "inset 0 0 100px rgba(0,0,0,.2)",
        opacity: 0.6 * intensity,
      }} />
    </AbsoluteFill>
  );
};
