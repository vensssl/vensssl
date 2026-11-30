import React from "react";
import { INK, Limb, Sh, ell, poly, rr, useLook, useSW } from "./kit";

export const SKIN = "#f1c29a";
export const HAIR = "#2a2030";
export const HOODIE = "#4d6b82";
export const PANTS = "#2e3240";

export type Mouth = "flat" | "o" | "O" | "frown" | "smile" | "grit" | "tight";
export type Face = {
  gaze?: [number, number]; // pupils, -1..1
  blink?: number; // 0 open .. 1 closed
  lid?: number; // tired upper lid 0..1
  wide?: number; // 0 normal .. 1 shocked (bigger eyes, tiny pupils)
  brow?: number; // -1 angry .. 1 worried
  browL?: number; // extra raise for left brow (skeptical)
  mouth?: Mouth;
  sweat?: number; // 0..1
};

/** Eyes, brows and mouth on a head centred at (0, 0). */
const Features: React.FC<Face & { eyeY?: number; eyeX?: number; skin: string; rx?: number; ry?: number; glasses?: boolean }> = ({
  gaze = [0, 0],
  blink = 0,
  lid = 0,
  wide = 0,
  brow = 0,
  browL = 0,
  mouth = "flat",
  sweat = 0,
  eyeY = -8,
  eyeX = 42,
  skin,
  rx = 32,
  ry = 39,
  glasses,
}) => {
  const sw = useSW();
  const film = useLook() === "film";
  const erx = rx * (1 + 0.14 * wide);
  const ery = ry * (1 + 0.16 * wide) * (1 - 0.94 * blink);
  const pr = 12 - 5.5 * wide;
  return (
    <g>
      {[-1, 1].map((s) => {
        const ex = s * eyeX;
        return (
          <g key={s}>
            <Sh d={ell(ex, eyeY, erx, Math.max(2, ery))} fill="#fbf7ee" k={0.4} />
            {blink < 0.7 && (
              <g>
                <circle cx={ex + gaze[0] * erx * 0.42} cy={eyeY + gaze[1] * ery * 0.4} r={pr} fill={INK} />
                <circle cx={ex + gaze[0] * erx * 0.42 - pr * 0.35} cy={eyeY + gaze[1] * ery * 0.4 - pr * 0.4} r={pr * 0.32} fill="#fff" />
              </g>
            )}
            {lid > 0 && blink < 0.7 && (
              <path
                d={`M ${ex - erx - 4} ${eyeY - ery - 6} H ${ex + erx + 4} V ${eyeY - ery + 2 * ery * lid * 0.6} Q ${ex} ${eyeY - ery + 2 * ery * lid * 0.6 + 10} ${ex - erx - 4} ${eyeY - ery + 2 * ery * lid * 0.6} Z`}
                fill={skin}
                stroke={INK}
                strokeWidth={sw}
                strokeLinejoin="round"
              />
            )}
            {/* brow */}
            <path
              d={(() => {
                const up = (s < 0 ? 16 * browL : 0) + 8 * wide;
                const top = eyeY - ry * (1 + 0.16 * wide) - 18 - up;
                const ix = s * (eyeX - 30);
                const ox = s * (eyeX + 34);
                return `M ${ix} ${top - 16 * brow} Q ${ex} ${top - 16 - 4 * Math.abs(brow)} ${ox} ${top + 6 * brow}`;
              })()}
              stroke={INK}
              strokeWidth={13}
              strokeLinecap="round"
              fill="none"
            />
          </g>
        );
      })}
      {glasses && (
        <g fill="none" stroke={INK} strokeWidth={sw * 0.9}>
          <circle cx={-eyeX} cy={eyeY} r={rx + 12} />
          <circle cx={eyeX} cy={eyeY} r={rx + 12} />
          <path d={`M ${-eyeX + rx + 12} ${eyeY} Q 0 ${eyeY - 12} ${eyeX - rx - 12} ${eyeY}`} />
          {film && <circle cx={-eyeX - 8} cy={eyeY - 10} r={rx + 2} stroke="#fff" strokeOpacity={0.25} strokeWidth={6} strokeDasharray="20 200" />}
        </g>
      )}
      {/* nose */}
      <path d="M -4 22 Q 4 40 14 32" fill="none" stroke={INK} strokeWidth={sw * 0.8} strokeLinecap="round" />
      {/* mouth */}
      <g transform="translate(0 74)">
        {mouth === "flat" && <path d="M -22 0 Q 0 3 22 -1" stroke={INK} strokeWidth={sw} strokeLinecap="round" fill="none" />}
        {mouth === "tight" && <path d="M -14 0 H 14" stroke={INK} strokeWidth={sw} strokeLinecap="round" />}
        {mouth === "frown" && <path d="M -24 8 Q 0 -12 24 8" stroke={INK} strokeWidth={sw} strokeLinecap="round" fill="none" />}
        {mouth === "smile" && <path d="M -28 -6 Q 0 22 28 -6 Z" fill="#7a2f3a" stroke={INK} strokeWidth={sw} strokeLinejoin="round" />}
        {mouth === "o" && <Sh d={ell(0, 4, 11, 15)} fill="#4a1e28" k={0} />}
        {mouth === "O" && (
          <g>
            <Sh d={ell(0, 10, 22, 30)} fill="#3d1720" k={0} />
            <path d={ell(0, 28, 13, 8)} fill="#c4505d" />
          </g>
        )}
        {mouth === "grit" && (
          <g>
            <Sh d={rr(-30, -10, 60, 24, 10)} fill="#fff" k={0} />
            <path d="M -30 2 H 30 M -10 -10 V 14 M 10 -10 V 14" stroke={INK} strokeWidth={3} />
          </g>
        )}
      </g>
      {sweat > 0 && (
        <g opacity={sweat} transform={`translate(98 ${-46 + 26 * sweat})`}>
          <Sh d="M 0 -26 Q 16 0 12 10 A 12 12 0 1 1 -12 10 Q -16 0 0 -26 Z" fill="#bfe6ff" k={0.3} sw={5} />
        </g>
      )}
    </g>
  );
};

/** The narrator: early 20s, messy dark hair, blue-grey hoodie. Head centre at (0, 0), radius ~115. */
export const HeroHead: React.FC<Face & { bedhead?: boolean }> = (f) => (
  <g>
    <Sh d={ell(-112, 16, 20, 28)} fill={SKIN} />
    <Sh d={ell(112, 16, 20, 28)} fill={SKIN} />
    <Sh d="M -110 -20 C -114 -110 -60 -134 0 -134 C 60 -134 114 -110 110 -20 C 110 40 96 112 0 124 C -96 112 -110 40 -110 -20 Z" fill={SKIN} />
    <Features {...f} skin={SKIN} />
    {/* hair */}
    <Sh
      d={`M -122 -2 C -140 -100 -86 -164 -8 -160 C 74 -168 140 -112 124 -6 L 108 -48 L 98 -30 L 86 -74 L 62 -58 L 54 -92 L 26 -66 L 8 -98 L -16 -66 L -40 -96 L -58 -62 L -86 -82 L -94 -42 L -108 -50 Z`}
      fill={HAIR}
      light="tr"
    />
    <Sh d={f.bedhead ? "M -30 -152 L -50 -205 L -6 -158 L 20 -214 L 34 -156 Z" : "M -24 -154 L -30 -192 L 2 -158 L 22 -186 L 30 -156 Z"} fill={HAIR} />
  </g>
);

/** Hoodie torso + arms + legs, under a head at (0, 0). arm: pose of the right arm. */
export const HeroBody: React.FC<{ arm?: "down" | "phone" | "stiff"; legs?: boolean; t?: number }> = ({ arm = "down", legs = true }) => {
  const film = useLook() === "film";
  return (
    <g>
      {legs && (
        <g>
          <Limb pts={[[-48, 400], [-56, 520], [-58, 640]]} w={64} color={PANTS} />
          <Limb pts={[[48, 400], [56, 520], [58, 640]]} w={64} color={PANTS} />
          <Sh d={rr(-112, 628, 92, 44, 20)} fill="#d9d3c8" />
          <Sh d={rr(22, 628, 92, 44, 20)} fill="#d9d3c8" />
        </g>
      )}
      {/* left arm */}
      <Limb pts={arm === "stiff" ? [[-100, 170], [-150, 290], [-150, 400]] : [[-100, 170], [-138, 290], [-126, 400]]} w={50} color={HOODIE} />
      <Sh d={ell(arm === "stiff" ? -150 : -126, 418, 28, 30)} fill={SKIN} />
      <Sh d="M -100 128 C -128 138 -136 190 -132 260 L -118 420 L 118 420 L 132 260 C 136 190 128 138 100 128 Q 0 160 -100 128 Z" fill={HOODIE} />
      {/* hood + strings + pocket */}
      <Sh d="M -84 126 Q 0 196 84 126 Q 60 112 0 118 Q -60 112 -84 126 Z" fill="#3d576b" k={0.5} />
      <path d="M -22 160 V 236 M 22 160 V 230" stroke="#e8e2d6" strokeWidth={7} strokeLinecap="round" />
      <path d="M -70 330 Q 0 316 70 330 L 80 396 H -80 Z" fill="none" stroke={INK} strokeWidth={film ? 4 : 6} strokeLinejoin="round" />
      {/* right arm */}
      {arm === "phone" ? (
        <g>
          <Limb pts={[[100, 170], [150, 300], [70, 250]]} w={50} color={HOODIE} />
          <Sh d={rr(30, 170, 64, 112, 12)} fill="#1b1d26" />
          <rect x={36} y={176} width={52} height={100} rx={8} fill="#cfe6ff" />
          <Sh d={ell(70, 256, 28, 30)} fill={SKIN} />
        </g>
      ) : (
        <g>
          <Limb pts={arm === "stiff" ? [[100, 170], [150, 290], [150, 400]] : [[100, 170], [138, 290], [126, 400]]} w={50} color={HOODIE} />
          <Sh d={ell(arm === "stiff" ? 150 : 126, 418, 28, 30)} fill={SKIN} />
        </g>
      )}
    </g>
  );
};

/** Mr. Hale, the neighbour: bald, grey fringe, round glasses, moustache, brown cardigan. Full figure, head at (0, 0). */
export const Neighbor: React.FC<{ walk?: number; face?: Face }> = ({ walk = 0, face = {} }) => {
  const sk = "#e2b18c";
  const a = Math.sin(walk * Math.PI * 2) * 26;
  return (
    <g>
      <Limb pts={[[-44, 400], [-46 + a * 0.4, 520], [-48 + a, 640]]} w={60} color="#4b4f5c" />
      <Limb pts={[[44, 400], [46 - a * 0.4, 520], [48 - a, 640]]} w={60} color="#4b4f5c" />
      <Sh d={rr(-96 + a, 626, 80, 40, 18)} fill="#3a2a22" />
      <Sh d={rr(16 - a, 626, 80, 40, 18)} fill="#3a2a22" />
      <Limb pts={[[-100, 170], [-136 - a * 0.5, 290], [-120 - a, 396]]} w={48} color="#8a5a3c" />
      <Sh d="M -104 126 C -134 140 -140 200 -134 270 L -124 420 L 124 420 L 134 270 C 140 200 134 140 104 126 Q 0 150 -104 126 Z" fill="#8a5a3c" />
      <path d="M 0 140 V 420" stroke={INK} strokeWidth={5} />
      {[200, 260, 320, 380].map((y) => (
        <circle key={y} cx={14} cy={y} r={6} fill="#e8d9b8" stroke={INK} strokeWidth={3} />
      ))}
      <Sh d="M -40 128 L 0 190 L 40 128 Z" fill="#e9e4da" />
      <Limb pts={[[100, 170], [136 + a * 0.5, 290], [120 + a, 396]]} w={48} color="#8a5a3c" />
      <Sh d={ell(-120 - a, 412, 26)} fill={sk} />
      <Sh d={ell(120 + a, 412, 26)} fill={sk} />
      <Sh d={ell(-108, 14, 20, 28)} fill={sk} />
      <Sh d={ell(108, 14, 20, 28)} fill={sk} />
      <Sh d="M -106 -10 C -110 -110 -60 -138 0 -138 C 60 -138 110 -110 106 -10 C 106 50 92 116 0 124 C -92 116 -106 50 -106 -10 Z" fill={sk} />
      <Features {...{ mouth: "flat", ...face }} skin={sk} rx={22} ry={24} eyeX={40} glasses />
      <Sh d="M -44 60 Q 0 40 44 60 Q 40 82 0 72 Q -40 82 -44 60 Z" fill="#cfcac2" />
      <Sh d="M -112 -2 Q -118 -60 -92 -76 Q -96 -30 -96 0 Z" fill="#cfcac2" />
      <Sh d="M 112 -2 Q 118 -60 92 -76 Q 96 -30 96 0 Z" fill="#cfcac2" />
    </g>
  );
};

/** Officer: navy uniform, peaked cap, notepad. Upper body, head at (0, 0). */
export const Cop: React.FC<{ face?: Face; write?: number }> = ({ face = {}, write = 0 }) => {
  const sk = "#c68a62";
  return (
    <g>
      {/* legs + boots */}
      <Limb pts={[[-52, 450], [-56, 580], [-58, 690]]} w={66} color="#1d2a48" />
      <Limb pts={[[52, 450], [56, 580], [58, 690]]} w={66} color="#1d2a48" />
      <Sh d={rr(-118, 676, 98, 46, 20)} fill="#111318" />
      <Sh d={rr(20, 676, 98, 46, 20)} fill="#111318" />
      <Sh d="M -110 128 C -140 140 -146 200 -140 270 L -128 470 L 128 470 L 140 270 C 146 200 140 140 110 128 Q 0 154 -110 128 Z" fill="#26365a" />
      <Sh d={rr(-132, 430, 264, 40, 8)} fill="#141414" />
      <Sh d={rr(-22, 432, 44, 36, 6)} fill="#c9a66a" />
      <Sh d="M -36 128 L 0 176 L 36 128 Z" fill="#dfe4ec" />
      <path d="M 0 176 L -10 240 L 0 300 L 10 240 Z" fill="#141c30" stroke={INK} strokeWidth={4} />
      <Sh d="M 52 200 L 86 196 L 92 232 L 70 250 L 48 232 Z" fill="#e2b64a" />
      <Sh d={rr(-112, 190, 60, 18, 4)} fill="#141c30" k={0} />
      {/* notepad hands */}
      <g transform={`translate(-20 ${330 + Math.sin(write * 20) * 3})`}>
        <Sh d={rr(-70, -60, 120, 150, 8)} fill="#f4efe3" />
        {[0, 1, 2, 3].map((i) => (
          <path key={i} d={`M -54 ${-30 + i * 28} H ${-54 + 86 * Math.min(1, write * 4 - i)}`} stroke="#5a6070" strokeWidth={5} opacity={write * 4 > i ? 1 : 0} />
        ))}
      </g>
      <Limb pts={[[-104, 170], [-150, 300], [-90, 330]]} w={50} color="#26365a" />
      <Limb pts={[[104, 170], [150, 300], [40 + Math.sin(write * 20) * 8, 300]]} w={50} color="#26365a" />
      <Sh d={ell(-84, 336, 26)} fill={sk} />
      <Sh d={ell(40 + Math.sin(write * 20) * 8, 300, 24)} fill={sk} />
      <Sh d={ell(-108, 16, 20, 28)} fill={sk} />
      <Sh d={ell(108, 16, 20, 28)} fill={sk} />
      <Sh d="M -106 -20 C -110 -110 -60 -130 0 -130 C 60 -130 110 -110 106 -20 C 106 46 92 116 0 124 C -92 116 -106 46 -106 -20 Z" fill={sk} />
      <Features {...{ mouth: "tight", brow: -0.5, lid: 0.25, ...face }} skin={sk} rx={24} ry={26} />
      {/* cap */}
      <Sh d="M -122 -64 C -126 -150 -60 -176 0 -176 C 60 -176 126 -150 122 -64 Z" fill="#1d2a48" />
      <Sh d="M -128 -70 H 128 L 132 -46 H -132 Z" fill="#141c30" />
      <Sh d="M -96 -46 Q 0 -10 96 -46 Z" fill="#0d1222" k={0} />
      <Sh d={poly([[0, -150], [18, -128], [0, -100], [-18, -128]])} fill="#e2b64a" />
    </g>
  );
};

/** Mom, for the framed photo and the caller picture: warm smile, curly auburn hair. Head at (0, 0). */
export const MomHead: React.FC = () => {
  const sk = "#f0c2a0";
  const curls = Array.from({ length: 13 }, (_, i) => {
    const a = Math.PI * (0.95 + (i / 12) * 1.1);
    return [Math.cos(a) * 128, Math.sin(a) * 136 + 20];
  });
  return (
    <g>
      <Sh d="M -150 40 Q -170 200 -110 230 H 110 Q 170 200 150 40 Z" fill="#8c3b28" k={0.6} />
      <Sh d="M -110 230 Q -110 150 0 150 Q 110 150 110 230 Z" fill="#6f8f7a" />
      <Sh d="M -104 -10 C -108 -100 -58 -126 0 -126 C 58 -126 108 -100 104 -10 C 104 50 90 112 0 122 C -90 112 -104 50 -104 -10 Z" fill={sk} />
      <Features mouth="smile" gaze={[0, 0.1]} lid={0.2} brow={0.2} skin={sk} rx={22} ry={22} eyeX={40} />
      <circle cx={-62} cy={46} r={16} fill="#e88f8a" opacity={0.5} />
      <circle cx={62} cy={46} r={16} fill="#e88f8a" opacity={0.5} />
      {curls.map(([x, y], i) => (
        <Sh key={i} d={ell(x, y, 44)} fill="#8c3b28" k={0.5} />
      ))}
      <Sh d="M -100 -60 Q -40 -150 40 -120 Q 100 -110 106 -50 Q 40 -100 -100 -60 Z" fill="#8c3b28" />
    </g>
  );
};
