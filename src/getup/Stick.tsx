import React from "react";
import { lerp } from "../dayone/kit";

/** Joint set for a white stick figure. Feet on y=0, facing right, about 200px tall at scale 1. */
export type Pose = Record<"head" | "neck" | "hip" | "kL" | "fL" | "kR" | "fR" | "eL" | "hL" | "eR" | "hR", [number, number]>;

export const STAND: Pose = {
  head: [0, -182], neck: [0, -158], hip: [0, -88], kL: [-10, -44], fL: [-16, 0], kR: [10, -44], fR: [16, 0],
  eL: [-16, -122], hL: [-20, -88], eR: [16, -122], hR: [20, -88],
};
export const FALLEN: Pose = {
  head: [82, -20], neck: [54, -18], hip: [-18, -14], kL: [-60, -10], fL: [-104, -6], kR: [-58, -18], fR: [-98, -32],
  eL: [80, -6], hL: [106, -8], eR: [64, -4], hR: [92, -2],
};
export const KNEEL: Pose = {
  head: [52, -154], neck: [40, -130], hip: [10, -64], kL: [-6, -4], fL: [-50, -4], kR: [44, -48], fR: [42, 0],
  eL: [30, -96], hL: [40, -52], eR: [56, -96], hR: [48, -56],
};
export const SIT: Pose = {
  head: [10, -100], neck: [-6, -80], hip: [-10, -12], kL: [32, -52], fL: [64, 0], kR: [38, -46], fR: [72, -2],
  eL: [14, -46], hL: [38, -36], eR: [18, -42], hR: [42, -30],
};
export const VICTORY: Pose = { ...STAND, eR: [22, -190], hR: [30, -228], eL: [-24, -188], hL: [-32, -226] };

export const mix = (a: Pose, b: Pose, k: number): Pose =>
  Object.fromEntries(Object.keys(a).map((j) => [j, [lerp(a[j as keyof Pose][0], b[j as keyof Pose][0], k), lerp(a[j as keyof Pose][1], b[j as keyof Pose][1], k)]])) as Pose;

/** running in place, phase in radians */
export const run = (ph: number): Pose => {
  const bob = Math.abs(Math.sin(ph)) * 6;
  const hip: [number, number] = [4, -90 + bob];
  const neck: [number, number] = [18, -158 + bob];
  const leg = (p: number) => {
    const a = 0.65 * Math.sin(p);
    const bend = 0.25 + 0.9 * Math.max(0, -Math.cos(p));
    const k: [number, number] = [hip[0] + 46 * Math.sin(a), hip[1] + 46 * Math.cos(a)];
    return [k, [k[0] + 46 * Math.sin(a - bend), k[1] + 46 * Math.cos(a - bend)]] as [number, number][];
  };
  const arm = (p: number) => {
    const a = -0.8 * Math.sin(p);
    const e: [number, number] = [neck[0] + 34 * Math.sin(a), neck[1] + 6 + 34 * Math.cos(a)];
    return [e, [e[0] + 30 * Math.sin(a + 1.5), e[1] + 30 * Math.cos(a + 1.5)]] as [number, number][];
  };
  const [kL, fL] = leg(ph), [kR, fR] = leg(ph + Math.PI), [eL, hL] = arm(ph + Math.PI), [eR, hR] = arm(ph);
  return { head: [24, -182 + bob], neck, hip, kL, fL, kR, fR, eL, hL, eR, hR };
};

export const Stick: React.FC<{ pose: Pose; x: number; y: number; s?: number; color?: string; glow?: number; accent?: string; opacity?: number }> = ({
  pose: P, x, y, s = 1, color = "#F4F3EE", glow = 1, accent, opacity = 1,
}) => {
  const seg = (a: [number, number], b: [number, number], c = color, w = 11) => <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={c} strokeWidth={w} strokeLinecap="round" />;
  const band = (e: [number, number], h: [number, number]) => seg([lerp(e[0], h[0], 0.55), lerp(e[1], h[1], 0.55)], h, accent!, 13);
  return (
    <g transform={`translate(${x},${y}) scale(${s})`} opacity={opacity}>
      <g style={{ filter: `drop-shadow(0 0 ${6 * glow}px rgba(255,255,255,${0.55 * glow})) drop-shadow(0 0 ${22 * glow}px rgba(255,255,255,${0.25 * glow}))` }}>
        {seg(P.neck, P.hip)}
        {seg(P.hip, P.kL)}{seg(P.kL, P.fL)}{seg(P.hip, P.kR)}{seg(P.kR, P.fR)}
        {seg(P.neck, P.eL)}{seg(P.eL, P.hL)}{seg(P.neck, P.eR)}{seg(P.eR, P.hR)}
        <circle cx={P.head[0]} cy={P.head[1]} r={21} fill={color} />
      </g>
      {accent && (
        <g style={{ filter: `drop-shadow(0 0 8px ${accent})` }}>
          {band(P.eL, P.hL)}{band(P.eR, P.hR)}
          {seg([lerp(P.hip[0], P.kL[0], 0.1), lerp(P.hip[1], P.kL[1], 0.1)], [lerp(P.hip[0], P.kL[0], 0.45), lerp(P.hip[1], P.kL[1], 0.45)], accent, 15)}
          {seg([lerp(P.hip[0], P.kR[0], 0.1), lerp(P.hip[1], P.kR[1], 0.1)], [lerp(P.hip[0], P.kR[0], 0.45), lerp(P.hip[1], P.kR[1], 0.45)], accent, 15)}
        </g>
      )}
    </g>
  );
};
