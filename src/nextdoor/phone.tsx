import React from "react";
import { Sh, UI, back, clamp, ease, ramp, rr, useLook } from "./kit";
import { MomHead } from "./chars";

export type Msg = { from: "them" | "me"; text: string; at: number };

const wrap = (s: string, n = 19) => {
  const out: string[] = [];
  let cur = "";
  for (const w of s.split(" ")) {
    if (cur && (cur + " " + w).length > n) {
      out.push(cur);
      cur = w;
    } else cur = cur ? cur + " " + w : w;
  }
  if (cur) out.push(cur);
  return out;
};

const CW = 25; // avg glyph width at 46px Inter
const LH = 60;

/** Phone body + messages app, in world coordinates (screen x 164..916, y 494..). */
export const Phone: React.FC<{
  t: number;
  clock: string;
  msgs: Msg[];
  typed?: { text: string; t0: number; t1: number; sendAt: number };
  keyboard?: boolean;
  dots?: [number, number];
  hl?: { word: string; at: number };
  numberMark?: number;
  glow?: number;
  /** Part 2: another thread (name + Mom avatar), another date line, a "Delivered" tag under my last bubble */
  contact?: { name: string; sub: string; mom?: boolean };
  date?: string;
  status?: { text: string; at: number };
}> = ({ t, clock, msgs, typed, keyboard, dots, hl, numberMark, glow = 1, contact, date = "Sun, Dec 1 · 2:14 AM", status }) => {
  const film = useLook() === "film";
  const barY = keyboard ? 1330 : 1800;
  const limit = barY - 30;

  // lay out the bubbles
  type B = { m: Msg; lines: string[]; w: number; h: number; p: number };
  const shown: B[] = msgs
    .filter((m) => t >= m.at)
    .map((m) => {
      const lines = wrap(m.text);
      const w = Math.max(...lines.map((l) => l.length)) * CW + 60;
      return { m, lines, w: Math.min(660, w), h: lines.length * LH + 42, p: back(ramp(t, m.at, m.at + 0.3)) };
    });
  const showDots = dots && t >= dots[0] && t < dots[1];
  let y = 940;
  const ys = shown.map((b) => {
    const yy = y;
    y += (b.h + 20) * clamp(b.p);
    return yy;
  });
  const showStatus = status && t >= status.at && shown.length > 0;
  const statusY = y - 6;
  if (showStatus) y += 44;
  const dotsY = y;
  if (showDots) y += 110;
  const shift = Math.max(0, y - limit);

  const typedText = typed && t < typed.sendAt ? typed.text.slice(0, Math.floor(typed.text.length * ramp(t, typed.t0, typed.t1))) : "";

  return (
    <g>
      {/* body */}
      <Sh d={rr(140, 470, 800, 1600, 100)} fill="#16171d" k={0.6} />
      <path d={rr(152, 482, 776, 1576, 92)} fill="none" stroke="#3a3c46" strokeWidth={4} />
      <clipPath id="scr">
        <path d={rr(166, 496, 748, 1560, 80)} />
      </clipPath>
      <g clipPath="url(#scr)">
        <rect x={166} y={496} width={748} height={1560} fill="#000" />
        <g opacity={glow}>
          {/* status bar */}
          <text x={250} y={560} fill="#fff" fontFamily={UI} fontWeight={600} fontSize={32}>
            {clock}
          </text>
          <rect x={470} y={518} width={140} height={44} rx={22} fill="#000" stroke="#1d1d22" strokeWidth={2} />
          {[0, 1, 2, 3].map((i) => (
            <rect key={i} x={716 + i * 13} y={556 - 8 - i * 6} width={9} height={8 + i * 6} rx={2} fill="#fff" />
          ))}
          <rect x={782} y={534} width={52} height={26} rx={7} fill="none" stroke="#fff" strokeWidth={3} opacity={0.8} />
          <rect x={786} y={538} width={30} height={18} rx={4} fill="#fff" />

          {/* messages, scrolled */}
          <g transform={`translate(0 ${-shift})`}>
            <text x={540} y={905} textAnchor="middle" fill="#8e8e96" fontFamily={UI} fontWeight={600} fontSize={25}>
              {date}
            </text>
            {showStatus && (
              <text x={884} y={statusY + 26} textAnchor="end" fill="#8e8e96" fontFamily={UI} fontWeight={600} fontSize={26} opacity={ramp(t, status!.at, status!.at + 0.25)}>
                {status!.text}
              </text>
            )}
            {shown.map((b, i) => {
              const me = b.m.from === "me";
              const x = me ? 890 - b.w : 190;
              const ox = me ? 890 : 190;
              const oy = ys[i] + b.h;
              return (
                <g key={i} transform={`translate(${ox} ${oy}) scale(${clamp(b.p, 0, 1.2)}) translate(${-ox} ${-oy})`} opacity={clamp(b.p * 3)}>
                  <path d={rr(x, ys[i], b.w, b.h, 36)} fill={me ? "#2f7cf6" : "#26262c"} />
                  {b.lines.map((l, j) => (
                    <text key={j} x={x + 30} y={ys[i] + 68 + j * LH} fill="#fff" fontFamily={UI} fontWeight={500} fontSize={46}>
                      {l.split(" ").map((w, k) => {
                        const on = hl && t >= hl.at && w.replace(/[^A-Za-z]/g, "") === hl.word;
                        return (
                          <tspan key={k} fill={on ? "#ff4d5e" : "#fff"} fontWeight={on ? 700 : 500}>
                            {w + " "}
                          </tspan>
                        );
                      })}
                    </text>
                  ))}
                </g>
              );
            })}
            {showDots && (
              <g transform={`translate(200 ${dotsY})`}>
                <path d={rr(0, 0, 150, 90, 45)} fill="#26262c" />
                {[0, 1, 2].map((i) => (
                  <circle key={i} cx={42 + i * 33} cy={45 - 8 * Math.max(0, Math.sin(t * 9 - i * 0.9))} r={11} fill="#8e8e96" />
                ))}
              </g>
            )}
          </g>

          {/* header (over the scrolled list) */}
          <rect x={166} y={496} width={748} height={330} fill="#0c0c10" opacity={0.96} />
          {contact?.mom ? (
            <g transform="translate(540 660)">
              <clipPath id="hav">
                <circle r={58} />
              </clipPath>
              <g clipPath="url(#hav)">
                <circle r={58} fill="#a9c6d8" />
                <g transform="translate(0 16) scale(0.33)">
                  <MomHead />
                </g>
              </g>
            </g>
          ) : (
            <>
              <circle cx={540} cy={660} r={58} fill="#6c707d" />
              <text x={540} y={676} textAnchor="middle" fill="#fff" fontFamily={UI} fontWeight={600} fontSize={42}>
                ME
              </text>
            </>
          )}
          <text x={540} y={765} textAnchor="middle" fill="#fff" fontFamily={UI} fontWeight={600} fontSize={32}>
            {contact?.name ?? "+1 (555) 214-0930"}
          </text>
          <text x={540} y={802} textAnchor="middle" fill="#8e8e96" fontFamily={UI} fontWeight={500} fontSize={24}>
            {contact?.sub ?? "My Number"}
          </text>
          {numberMark !== undefined && t >= numberMark && (
            <path
              d="M 290 784 Q 540 774 790 782"
              stroke="#ff3b4e"
              strokeWidth={8}
              strokeLinecap="round"
              fill="none"
              strokeDasharray={520}
              strokeDashoffset={520 * (1 - ease(ramp(t, numberMark, numberMark + 0.4)))}
            />
          )}
          <path d="M 166 826 H 914" stroke="#24242a" strokeWidth={2} />

          {/* input bar */}
          <path d={rr(196, barY, 600, 78, 39)} fill="none" stroke="#3a3a42" strokeWidth={3} />
          <text x={232} y={barY + 52} fill={typedText ? "#fff" : "#6a6a72"} fontFamily={UI} fontWeight={500} fontSize={36}>
            {typedText || "Text Message"}
            {typed && t >= typed.t0 && t < typed.sendAt && Math.floor(t * 3) % 2 === 0 ? "|" : ""}
          </text>
          <circle cx={850} cy={barY + 39} r={34} fill={typedText ? "#2f7cf6" : "#2a2a30"} />
          <path d={`M 850 ${barY + 56} V ${barY + 22} M 836 ${barY + 36} L 850 ${barY + 22} L 864 ${barY + 36}`} stroke="#fff" strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" fill="none" />

          {keyboard && (
            <g>
              <rect x={166} y={1440} width={748} height={620} fill="#1c1c21" />
              {["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"].map((row, r) =>
                row.split("").map((ch, i) => {
                  const kw = 64;
                  const x0 = 540 - (row.length * (kw + 10)) / 2 + i * (kw + 10);
                  const y0 = 1475 + r * 112;
                  const hot = typed && t >= typed.t0 && t < typed.t1 && typed.text[Math.floor(typed.text.length * ramp(t, typed.t0, typed.t1))]?.toUpperCase() === ch;
                  return (
                    <g key={ch}>
                      <rect x={x0} y={y0} width={kw} height={92} rx={12} fill={hot ? "#8a8a94" : "#46464e"} />
                      <text x={x0 + kw / 2} y={y0 + 60} textAnchor="middle" fill="#fff" fontFamily={UI} fontWeight={500} fontSize={36}>
                        {ch}
                      </text>
                    </g>
                  );
                }),
              )}
              <rect x={330} y={1810} width={420} height={92} rx={12} fill="#46464e" />
            </g>
          )}
        </g>
        {/* glass sheen */}
        {film && <path d="M 166 496 L 914 496 L 914 760 L 166 1300 Z" fill="#fff" opacity={0.045} />}
      </g>
    </g>
  );
};

/** Fingers wrapping the phone's edges (drawn over the body). */
export const Hand: React.FC = () => (
  <g>
    {[1180, 1300, 1420, 1540].map((y, i) => (
      <Sh key={y} d={rr(904, y + i * 6, 70, 96, 40)} fill="#f1c29a" />
    ))}
    <Sh d="M 60 2000 C 80 1800 120 1660 180 1560 C 200 1540 230 1560 222 1600 C 200 1700 180 1820 200 2000 Z" fill="#f1c29a" />
  </g>
);

/** Incoming call screen for the last shot. */
export const CallScreen: React.FC<{ t: number }> = ({ t }) => {
  const pulse = 0.5 + 0.5 * Math.sin(t * 5);
  return (
    <g>
      <Sh d={rr(140, 300, 800, 1600, 100)} fill="#16171d" k={0.6} />
      <clipPath id="call">
        <path d={rr(166, 326, 748, 1548, 80)} />
      </clipPath>
      <g clipPath="url(#call)">
        <rect x={166} y={326} width={748} height={1548} fill="#2a2430" />
        <rect x={166} y={326} width={748} height={1548} fill="url(#callbg)" />
        <defs>
          <linearGradient id="callbg" x1={0} y1={0} x2={0} y2={1}>
            <stop offset="0" stopColor="#4a3a4e" />
            <stop offset="1" stopColor="#111016" />
          </linearGradient>
        </defs>
        <text x={540} y={560} textAnchor="middle" fill="#d8d0dc" fontFamily={UI} fontWeight={500} fontSize={30}>
          mobile
        </text>
        <text x={540} y={680} textAnchor="middle" fill="#fff" fontFamily={UI} fontWeight={600} fontSize={110}>
          Mom
        </text>
        <g transform="translate(540 960)">
          <circle r={190 + 18 * pulse} fill="#fff" opacity={0.08} />
          <clipPath id="av">
            <circle r={170} />
          </clipPath>
          <g clipPath="url(#av)">
            <circle r={170} fill="#a9c6d8" />
            <g transform="translate(0 40) scale(0.95)">
              <MomHead />
            </g>
          </g>
          <circle r={170} fill="none" stroke="#fff" strokeWidth={4} opacity={0.6} />
        </g>
        {[
          [330, "#ff3b30", "Decline"],
          [750, "#34c759", "Accept"],
        ].map(([x, c, l]) => (
          <g key={l as string}>
            <circle cx={x as number} cy={1560} r={88} fill={c as string} />
            <path
              d={`M ${(x as number) - 40} ${1556} q 40 -34 80 0 l -6 18 l -20 -6 l -2 -14 q -24 -8 -24 0 l -2 14 l -20 6 z`}
              fill="#fff"
              transform={l === "Decline" ? `rotate(135 ${x} 1560)` : undefined}
            />
            <text x={x as number} y={1700} textAnchor="middle" fill="#fff" fontFamily={UI} fontWeight={500} fontSize={32}>
              {l}
            </text>
          </g>
        ))}
      </g>
    </g>
  );
};

