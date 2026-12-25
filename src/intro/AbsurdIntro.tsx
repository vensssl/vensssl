import { AbsoluteFill, Audio, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ArchiveBack, PapersFront } from "./Archive3D";
import { BEAVER, LAND, PENGUIN, PIGEON, STAMP } from "./timing";

const S = 1.1, LEFT = (1080 - 1024 * S) / 2 + 6, TOP = 330;   // where the 1024px avatar square sits
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const layer: React.CSSProperties = { position: "absolute", left: LEFT, top: TOP, width: 1024 * S, height: 1184 * S };
const o = (x: number, y: number) => `${x * S}px ${y * S}px`;
const pulse = (f: number, at: number, len: number) => (f < at ? 0 : Math.max(0, 1 - (f - at) / len));

const Hero: React.FC<{ name: string; at: number; cx: number; fromX: number; tilt: number }> = ({ name, at, cx, fromX, tilt }) => {
  const frame = useCurrentFrame(), { fps } = useVideoConfig();
  if (frame < at) return null;
  const p = spring({ frame: frame - at, fps, config: { damping: 11, stiffness: 170, mass: 0.75 } });
  const hit = pulse(frame, STAMP, 9), idle = Math.sin((frame - at) * 0.11 + cx);
  const squash = 1 + 0.16 * Math.sin(Math.min(1, (frame - at) / 9) * Math.PI) - 0.05 * hit * Math.cos((frame - STAMP) * 0.9);
  return <Img src={staticFile(`intro/${name}.png`)} style={{ ...layer, transformOrigin: o(cx, 640),
    transform: `translate(${fromX * (1 - p) * S}px, ${(430 * (1 - p) + idle * 2.5) * S}px) rotate(${tilt * (1 - p) + idle * 0.5}deg) scale(${(0.6 + 0.4 * p) / Math.sqrt(squash)}, ${(0.6 + 0.4 * p) * squash})` }} />;
};

const Chute: React.FC<{ name: string; cx: number; from: number; y: number; x: number }> = ({ name, cx, from, y, x }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [from, from + 38], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  return <Img src={staticFile(`intro/${name}.png`)} style={{ ...layer, transformOrigin: o(cx, 20),
    transform: `translate(${x}px, ${interpolate(p, [0, 1], [-900, y]) + Math.max(0, frame - from - 20) * 0.5}px) rotate(${7 * Math.sin(frame * 0.09 + cx)}deg) scale(1.25)` }} />;
};

export const AbsurdIntro: React.FC = () => {
  const frame = useCurrentFrame();
  const drop = interpolate(frame, [3, LAND], [-1750, 0], { ...clamp, easing: Easing.in(Easing.quad) });
  const land = pulse(frame, LAND, 9), burst = pulse(frame, BEAVER, 8), hit = pulse(frame, STAMP, 11);
  const rumble = frame >= LAND + 3 && frame < BEAVER ? (frame - LAND) / 8 : 0;
  const sq = 1 - 0.17 * land * Math.cos((frame - LAND) * 0.75) + 0.12 * burst * Math.cos((frame - BEAVER) * 0.8) - 0.07 * hit * Math.cos((frame - STAMP) * 0.8);
  const shake = 26 * land ** 2 + 14 * burst ** 2 + 34 * hit ** 2 + 5 * rumble;
  const sx = (random(`x${frame}`) - 0.5) * shake, sy = (random(`y${frame}`) - 0.5) * shake;
  const push = 1 + interpolate(frame, [LAND, 96], [0, 0.035], clamp) + 0.03 * hit;
  const st = interpolate(frame, [STAMP - 6, STAMP], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const stampOn = frame >= STAMP - 6;
  const blurBack = interpolate(frame, [LAND, BEAVER], [0, 2.2], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b1530", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px) scale(${push * 1.03})`, transformOrigin: "50% 52%" }}>
        <AbsoluteFill style={{ filter: `blur(${blurBack}px) saturate(1.15)` }}><ArchiveBack /></AbsoluteFill>
        {/* light rays from behind the folder */}
        <AbsoluteFill style={{ mixBlendMode: "screen", opacity: 0.32 * interpolate(frame, [BEAVER, BEAVER + 5], [0, 1], clamp) + 0.35 * hit,
          background: `repeating-conic-gradient(from ${frame * 0.5}deg at 50% 48%, rgba(255,205,110,.75) 0deg, rgba(255,205,110,0) 7deg, rgba(255,205,110,0) 15deg, rgba(255,205,110,.75) 22deg)`,
          maskImage: "radial-gradient(circle at 50% 48%, #000 12%, transparent 58%)" }} />
        <Chute name="paraL" cx={262} from={BEAVER + 2} y={-150} x={-10} />
        <Chute name="paraR" cx={832} from={BEAVER + 9} y={-60} x={10} />
        {/* contact shadow */}
        <div style={{ position: "absolute", left: 130, top: TOP + 1022 * S, width: 830, height: 120, borderRadius: "50%", background: "radial-gradient(closest-side, rgba(10,3,0,.9), rgba(10,3,0,0))", opacity: interpolate(drop, [-1200, 0], [0, 1], clamp), transform: `scaleX(${1 + 0.15 * land})` }} />
        <Hero name="pigeon" at={PIGEON} cx={215} fromX={170} tilt={18} />
        <Hero name="penguin" at={PENGUIN} cx={800} fromX={-190} tilt={-18} />
        <Hero name="beaver" at={BEAVER} cx={490} fromX={20} tilt={-6} />
        <div style={{ ...layer, transformOrigin: o(540, 1070), transform: `translateY(${drop}px) rotate(${drop * 0.012 + rumble * 1.6 * Math.sin(frame * 2.4)}deg) scale(${1 / Math.sqrt(sq)}, ${sq})` }}>
          <Img src={staticFile("intro/folder.png")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />
          {stampOn && <Img src={staticFile("intro/stamp.png")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", transformOrigin: o(525, 795),
            opacity: interpolate(st, [0, 0.35], [0, 1], clamp), transform: `scale(${3.4 - 2.4 * st}) rotate(${-16 * (1 - st)}deg)`, filter: st < 1 ? `blur(${5 * (1 - st)}px)` : undefined }} />}
        </div>
        {/* dust ring on landing and stamp */}
        {[LAND, STAMP].map((t, j) => frame >= t && frame < t + 16 && Array.from({ length: 22 }, (_, i) => {
          const q = 1 - (1 - (frame - t) / 16) ** 2, a = j ? (i / 22) * Math.PI * 2 : Math.PI * (i / 21), r = (j ? 330 : 380) + q * (190 + 150 * random(`d${j}${i}`));
          const size = 50 + 70 * random(`z${j}${i}`);
          return <div key={`${j}${i}`} style={{ position: "absolute", left: 545 + Math.cos(a) * r - size / 2, top: (j ? TOP + 795 * S + Math.sin(a) * r * 0.62 : TOP + 1070 * S - Math.sin(a) * q * 150) - size / 2, width: size, height: size, borderRadius: "50%", background: "radial-gradient(closest-side, rgba(255,226,170,.75), rgba(255,210,140,0))", opacity: 1 - q, transform: `scale(${0.6 + q})` }} />;
        }))}
        <AbsoluteFill style={{ filter: "drop-shadow(0 14px 14px rgba(30,10,0,.35))" }}><PapersFront /></AbsoluteFill>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 52%, rgba(5,8,30,.6) 100%)" }} />
      <AbsoluteFill style={{ background: "#fff3d0", opacity: 0.5 * pulse(frame, BEAVER, 5) + 0.6 * pulse(frame, STAMP, 4) }} />
      <Audio src={staticFile("intro/intro.wav")} />
    </AbsoluteFill>
  );
};
