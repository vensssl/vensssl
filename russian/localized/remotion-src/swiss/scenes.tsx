import React from "react";
import { Cloud, H, K, Ln, Sh, SkyWash, Smoke, Stamp, Svg, Ticks, W, clamp, ease, easeIO, ell, lerp, ramp, rnd, rr } from "../wojtek/art";
import { Bird, Castle, Chalet, Cow, Fence, Flames, GrassTufts, Hand, LieFlag, M, Mic, Pine, PoleFlag, PressCam, Rain, S, Signpost, Splashes, Suit, SwissFlag, TM, Trooper } from "./art";

type P = { t: number };
const C = TM.cuts;

const Push: React.FC<{ t: number; from: number; to: number; a?: number; b?: number; cx?: number; cy?: number; shake?: number; children: React.ReactNode }> = ({ t, from, to, a = 1, b = 1.06, cx = 540, cy = 800, shake = 0, children }) => {
  const z = lerp(a, b, easeIO(ramp(t, from, to)));
  const sx = shake * Math.sin(t * 70) * 14, sy = shake * Math.cos(t * 55) * 10;
  return <g transform={`translate(${sx} ${sy}) translate(${cx} ${cy}) scale(${z}) translate(${-cx} ${-cy})`}>{children}</g>;
};
const shakeAt = (t: number, at: number, d = 0.35) => (t >= at && t < at + d ? 1 - (t - at) / d : 0);

const Ground: React.FC<{ y: number; c?: string; c2?: string }> = ({ y, c = K.grass, c2 = K.tree }) => (
  <>
    <path d={`M -40 ${y} Q 300 ${y - 24} 560 ${y + 6} Q 820 ${y + 26} 1120 ${y - 10} L 1120 ${H + 40} L -40 ${H + 40} Z`} fill={c} opacity={0.75} filter="url(#wash)" />
    <Ln d={`M -40 ${y} Q 300 ${y - 24} 560 ${y + 6} Q 820 ${y + 26} 1120 ${y - 10}`} sw={5} />
    {[[120, y + 420], [760, y + 360], [420, y + 560], [940, y + 500]].map(([x, yy], i) => (
      <path key={i} d={`M ${x} ${yy} q 40 -18 90 0`} stroke={c2} strokeWidth={6} fill="none" opacity={0.8} />
    ))}
  </>
);

const Mountains: React.FC<{ y: number; c?: string; op?: number }> = ({ y, c = S.mtn, op = 0.9 }) => (
  <g opacity={op}>
    <Sh d={`M -60 ${y} L 140 ${y - 300} L 260 ${y - 190} L 420 ${y - 380} L 600 ${y - 160} L 760 ${y - 330} L 940 ${y - 140} L 1140 ${y - 280} L 1140 ${y} Z`} fill={c} sw={4} />
    <Sh d={`M 92 ${y - 252} L 140 ${y - 300} L 188 ${y - 252} L 160 ${y - 240} L 140 ${y - 262} L 116 ${y - 238} Z`} fill={S.snow} sw={3} op={1} />
    <Sh d={`M 364 ${y - 314} L 420 ${y - 380} L 476 ${y - 314} L 446 ${y - 300} L 420 ${y - 330} L 392 ${y - 298} Z`} fill={S.snow} sw={3} op={1} />
    <Sh d={`M 708 ${y - 274} L 760 ${y - 330} L 812 ${y - 274} L 784 ${y - 262} L 760 ${y - 288} L 734 ${y - 260} Z`} fill={S.snow} sw={3} op={1} />
  </g>
);

/* ---------- 1. Hook: map — neutral Switzerland "invades" tiny Liechtenstein ---------- */
const CH = "M 130 760 L 220 680 L 320 690 L 390 640 L 510 650 L 590 610 L 710 640 L 790 620 L 850 680 L 880 690 L 900 760 L 870 820 L 800 830 L 760 890 L 690 870 L 630 930 L 550 910 L 490 970 L 410 930 L 350 950 L 290 900 L 210 910 L 140 860 Z";
const LI = "M 884 660 L 902 650 L 912 690 L 904 740 L 888 730 Z";
export const SceneHook: React.FC<P> = ({ t }) => {
  const arrow = ease(ramp(t, M.invaded, M.invaded + 0.5));
  const lens = ease(ramp(t, 0.2, 0.7));
  const halo = 1 - ramp(t, M.invaded, M.invaded + 0.3);
  const len = 420;
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={0} to={C[0]} a={1} b={1.07} cy={760} shake={shakeAt(t, M.invaded + 0.05)}>
        {/* neighbours, just paper with dotted borders */}
        <Ln d="M 900 760 L 1100 780 M 880 690 L 1100 600 M 140 860 L -40 900 M 220 680 L 160 520" sw={3} c="#b9ae96" />
        <Hand x={1000} y={700} size={40} fill="#9c917a" rot={-6}>АВСТРИЯ</Hand>
        <Hand x={120} y={560} size={40} fill="#9c917a" rot={-4}>ФРАНЦИЯ</Hand>
        <Hand x={700} y={1000} size={40} fill="#9c917a" rot={3}>ИТАЛИЯ</Hand>
        <Ln d="M 360 380 L 360 1560 M 720 380 L 720 1560 M -20 1000 L 1100 1000" sw={2} c="#e4dcc8" />
        <Sh d="M 700 600 Q 760 560 840 580 Q 880 600 820 612 Q 760 618 700 600 Z" fill={K.sky} op={0.9} sw={3} />
        <Hand x={660} y={596} size={24} fill="#5c7d99">Боденское озеро</Hand>
        <path d="M 880 612 Q 878 650 872 690 Q 866 730 880 780" stroke={K.blue} strokeWidth={6} fill="none" opacity={0.8} />
        <Sh d={CH} fill={S.swiss} op={0.85} />
        <Sh d="M 150 880 Q 200 850 250 868 Q 220 892 180 900 Q 150 900 150 880 Z" fill={K.sky} op={1} sw={3} />
        <Sh d="M 560 676 Q 600 690 620 720 Q 600 724 570 700 Z" fill={K.sky} op={1} sw={3} />
        <Sh d="M 260 740 Q 300 728 320 760 Q 296 770 268 758 Z" fill={K.sky} op={1} sw={3} />
        {[[260, 900], [340, 890], [610, 880], [690, 850], [760, 850], [420, 905], [560, 900]].map(([mx, my], i) => (
          <g key={i} transform={`translate(${mx} ${my}) scale(${0.55 + (i % 3) * 0.12})`}>
            <path d="M -40 0 L 0 -56 L 40 0 Z" fill="#f2e6e0" stroke={K.ink} strokeWidth={4} filter="url(#ink)" />
            <path d="M -14 -36 L 0 -56 L 14 -36 L 6 -32 L 0 -40 L -6 -32 Z" fill={K.white} />
          </g>
        ))}
        {([["Basel", 395, 670], ["Zurich", 600, 700], ["Bern", 335, 800], ["Geneva", 190, 860], ["Lugano", 640, 905]] as [string, number, number][]).map(([n, cx, cy]) => (
          <g key={n}>
            <circle cx={cx} cy={cy} r={8} fill={K.ink} />
            <Hand x={cx + 12} y={cy - 8} size={26} anchor="start" fill={K.white}>{n}</Hand>
          </g>
        ))}
        <SwissFlag x={500} y={790} a={130} />
        <Hand x={500} y={720} size={54} rot={-3}>ШВЕЙЦАРИЯ</Hand>
        {/* halo: neutral */}
        <g opacity={halo}>
          <ellipse cx={500} cy={590} rx={120} ry={26} fill="none" stroke={K.yellow} strokeWidth={14} filter="url(#ink)" />
          <Hand x={500} y={540} size={52} fill={K.blue} rot={-4}>нейтральна!</Hand>
        </g>
        <Sh d={LI} fill={S.lieBlue} op={1} sw={4} />
        {/* magnifier on Liechtenstein */}
        <g opacity={lens} transform={`translate(890 460) scale(${0.6 + 0.4 * lens})`}>
          <Ln d="M 0 120 L 6 200" sw={5} />
          <Sh d={ell(0, 0, 120, 120)} fill={K.white} op={1} />
          <LieFlag x={-80} y={-60} w={160} wave={Math.sin(t * 4)} />
          <Hand x={0} y={92} size={34}>ЛИХТЕНШТЕЙН</Hand>
          <Hand x={0} y={-80} size={30} fill="#8a7f68">(крошечный)</Hand>
        </g>
        {/* invasion arrow */}
        <path
          d="M 560 760 Q 760 640 870 690"
          fill="none" stroke={K.ink} strokeWidth={22} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - arrow)} filter="url(#ink)"
        />
        {arrow > 0.95 && <path d="M 840 650 L 892 694 L 828 712 Z" fill={K.ink} filter="url(#ink)" />}
        {arrow > 0 && [0, 1, 2, 3, 4].map((i) => {
          const f = clamp(((arrow * 1.2 + t * 0.15) % 1) - i * 0.12);
          const hx = 560 + (870 - 560) * f, hy = 760 - Math.sin(Math.PI * f * 0.9) * 90 - 70 * f;
          return <path key={i} transform={`translate(${hx} ${hy - 26}) scale(0.32)`} d="M -76 -20 Q 0 0 76 -20 Q 68 -34 52 -36 Q 42 -92 0 -94 Q -42 -92 -52 -36 Q -68 -34 -76 -20 Z" fill={K.olive} stroke={K.ink} strokeWidth={8} />;
        })}
        <g transform="translate(900 1640) rotate(-6)">
          <Sh d="M 0 -90 L 18 -18 L 90 0 L 18 18 L 0 90 L -18 18 L -90 0 L -18 -18 Z" fill={K.sand} op={1} sw={4} />
          <Sh d="M 0 -90 L 18 -18 L 0 0 L -18 -18 Z" fill={K.red} op={1} sw={3} />
          <Hand x={0} y={-104} size={40}>С</Hand>
        </g>
        <g transform="translate(110 1660)">
          <rect x={0} y={0} width={120} height={16} fill={K.ink} /><rect x={120} y={0} width={120} height={16} fill={K.white} stroke={K.ink} strokeWidth={4} />
          <Hand x={0} y={60} size={30} anchor="start">0</Hand><Hand x={240} y={60} size={30} anchor="end">50 км</Hand>
        </g>
        <Stamp x={540} y={1430} text="ВТОРЖЕНИЕ" t={t} at={M.invaded + 0.05} rot={-8} size={120} />
        <Stamp x={240} y={500} text="x2" t={t} at={M.once + 0.05} rot={10} size={110} />
        <Ticks x={890} y={700} r={60} t={t} on={t > M.invaded + 0.4 ? 1 : 0} />
      </Push>
    </Svg>
  );
};

/* ---------- 2. 2007: 170 soldiers march in the rain and get lost ---------- */
const Counter: React.FC<{ t: number; at: number; to: number; x: number; y: number }> = ({ t, at, to, x, y }) => {
  if (t < at - 0.05) return null;
  const k = ease(ramp(t, at, at + 0.8));
  const pop = ease(ramp(t, at - 0.05, at + 0.1));
  return (
    <g transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * pop}) rotate(-4)`} opacity={pop}>
      <Sh d={rr(-190, -80, 380, 130, 18)} fill={K.white} op={1} />
      <text x={0} y={22} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={96} fill={K.ink}>
        ×{Math.round(to * k)}
      </text>
      <g transform="translate(-130 -14) scale(0.5)">
        <Sh d="M -76 -20 Q 0 0 76 -20 Q 68 -34 52 -36 Q 42 -92 0 -94 Q -42 -92 -52 -36 Q -68 -34 -76 -20 Z" fill={K.olive} />
      </g>
    </g>
  );
};

export const SceneMarch: React.FC<P> = ({ t }) => {
  const s0 = C[0];
  const lost = t > M.lost;
  const q = ease(ramp(t, M.lost, M.lost + 0.25));
  const pan = (t - s0) * 40;
  return (
    <Svg>
      <rect width={W} height={H} fill="#e8e9e6" />
      <SkyWash y={80} h={900} c={S.storm} />
      <Cloud x={220 - pan * 0.3} y={460} s={1.6} />
      <Cloud x={820 - pan * 0.3} y={420} s={1.3} />
      <Push t={t} from={s0} to={C[1]} a={1} b={1.06} cy={800}>
        <Mountains y={900} c="#b4bccb" />
        <Chalet x={130} y={905} s={0.4} lit />
        <Chalet x={260} y={898} s={0.33} />
        <g transform="translate(940 905) scale(0.5)">
          <Sh d="M -60 0 L -60 -160 L 60 -160 L 60 0 Z" fill="#efe3c8" sw={5} />
          <Sh d="M -30 -160 L -30 -290 L 30 -290 L 30 -160 Z" fill="#efe3c8" sw={5} />
          <Sh d="M -40 -290 L 0 -380 L 40 -290 Z" fill={K.roof} sw={5} />
          <Sh d={ell(0, -240, 16, 16)} fill={K.white} sw={4} op={1} />
          <Sh d="M -76 -150 L 0 -200 L 76 -150 Z" fill={K.roof} sw={5} />
        </g>
        <Chalet x={820} y={902} s={0.36} lit />
        <Ground y={980} c={K.grass} />
        <Fence x0={-20} x1={1100} y={960} />
        {Array.from({ length: 12 }).map((_, i) => (
          <Trooper key={`f${i}`} x={((i * 100 + pan * 0.6) % 1260) - 90} y={880} s={0.26} t={t} phase={i * 0.9} face={lost ? "lost" : "calm"} />
        ))}
        {/* back row (smaller), then front row */}
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <Trooper key={`b${i}`} x={((80 + i * 190 + pan) % 1260) - 90} y={920} s={0.45} t={t} phase={i * 1.3 + 0.5} face={lost ? "lost" : "calm"} />
        ))}
        {[0, 1, 2, 3].map((i) => (
          <Trooper key={i} x={160 + i * 250} y={1010} s={0.62} t={t} phase={i * 1.7} face={lost ? (i === 3 ? "shock" : "lost") : "calm"} map={i === 3} />
        ))}
        {/* question marks */}
        {[0, 1, 2, 3].map((i) => (
          <g key={i} opacity={q} transform={`translate(${160 + i * 250} ${620 - Math.abs(Math.sin(t * 4 + i)) * 20}) scale(${q})`}>
            <Hand x={0} y={0} size={90} fill={K.red2}>?</Hand>
          </g>
        ))}
        <Puddles />
        <GrassTufts y={1060} seed="m" />
        <Splashes t={t} y={1040} spread={800} />
        <Cow x={800} y={1660} s={0.85} t={t} umbrella flip />
        <Hand x={330} y={1560} size={44} fill="#6a6f80" rot={-4}>му?</Hand>
      </Push>
      <Rain t={t} n={130} />
      <Stamp x={800} y={470} text="2007" t={t} at={M.y2007 + 0.05} rot={8} size={100} />
      <Counter t={t} at={M.n170} to={170} x={300} y={480} />
    </Svg>
  );
};
const Puddles: React.FC = () => (
  <>
    {[[200, 1400, 140], [720, 1500, 180], [460, 1700, 120]].map(([x, y, r], i) => (
      <Sh key={i} d={ell(x, y, r, r * 0.22)} fill={S.rain} op={0.6} sw={3} />
    ))}
  </>
);

/* ---------- 3. Over the (unmarked) border: a mile in before they noticed ---------- */
export const SceneBorder: React.FC<P> = ({ t }) => {
  const s0 = C[1];
  const stop = M.noticed;
  const walking = t < stop;
  // the world scrolls left while they march, then stops
  const tw = Math.min(t, stop) - s0;
  const scroll = tw * 260;
  const miles = clamp((Math.min(t, stop) - s0) / (stop - s0 - 0.1));
  const shocked = t > stop;
  return (
    <Svg>
      <rect width={W} height={H} fill="#e8e9e6" />
      <SkyWash y={80} h={900} c={S.storm} />
      <Mountains y={900} c="#b4bccb" />
      <Castle x={980 - scroll * 0.25} y={930} s={0.62} />
      <Ground y={980} c={K.grass} />
      <g transform={`translate(${-scroll} 0)`}>
        <Fence x0={-200} x1={620} y={965} />
        <Signpost x={560} y={985} arms={[{ text: "ВАДУЦ 3 км", dir: 1, c: K.sky2 }, { text: "SCHWEIZ", dir: -1, c: "#f3c7c0" }]} />
        <Chalet x={1380} y={975} s={0.45} lit />
        <Cow x={1900} y={1450} s={0.7} t={t} />
        <Cow x={2300} y={1600} s={0.8} t={t} flip />
        {Array.from({ length: 26 }).map((_, i) => (
          <ellipse key={i} cx={-200 + i * 70} cy={1080 + (i % 2) * 34} rx={16} ry={9} fill={S.mud} opacity={0.6} />
        ))}
        {/* border stone (unmarked line in the grass) */}
        <Ln d="M 700 960 L 700 1250" sw={4} c="#8a7f68" />
        <Sh d={rr(670, 880, 60, 90, 10)} fill={K.stone} sw={4} />
        <Hand x={700} y={940} size={30}>CH|FL</Hand>
        {/* welcome sign */}
        <g transform="translate(1150 980)">
          <Ln d="M -80 0 L -80 -260 M 80 0 L 80 -260" sw={6} />
          <Sh d={rr(-190, -380, 380, 150, 10)} fill={K.white} op={1} />
          <Hand x={0} y={-320} size={44}>WILLKOMMEN IN</Hand>
          <Hand x={0} y={-262} size={52} fill={S.lieBlue}>LIECHTENSTEIN</Hand>
        </g>
        <PoleFlag x={1580} y={980} h={330} w={170} t={t} />
        {[1800, 2050, 2350].map((x, i) => <Pine key={i} x={x} y={985} s={0.9} />)}
      </g>
      <GrassTufts y={1050} seed="b" />
      <Splashes t={t} y={1040} spread={800} n={18} />
      {[0, 1, 2, 3].map((i) => (
        <Trooper key={i} x={150 + i * 240} y={1010} s={0.62} t={t} phase={i * 1.7} marching={walking} face={shocked ? "shock" : "calm"} map={i === 3} />
      ))}
      <Ticks x={510} y={700} r={330} t={t} on={shocked ? 1 : 0} />
      {/* distance sign */}
      <g transform="translate(540 500) rotate(-3)">
        <Sh d={rr(-230, -70, 460, 120, 14)} fill={K.white} op={1} />
        <text x={0} y={24} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={78} fill={K.ink}>
          {(miles * 1.5).toFixed(1).replace(".", ",")} КМ
        </text>
      </g>
      <Rain t={t} op={0.45} />
      <Stamp x={540} y={1430} text="УПС" t={t} at={stop + 0.3} rot={-8} size={120} />
    </Svg>
  );
};

/* ---------- 4. Liechtenstein's reaction: no attack helicopters, so... fine ---------- */
const Heli: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <Sh d="M -110 0 Q -110 -60 -20 -60 L 50 -60 Q 110 -50 110 0 Q 110 40 20 40 L -60 40 Q -110 40 -110 0 Z" fill={K.olive} />
    <Sh d="M 100 -10 L 230 -20 L 230 10 L 100 20 Z" fill={K.olive} />
    <Sh d={ell(-50, -14, 34, 26)} fill={K.sky2} sw={4} op={1} />
    <Ln d="M 0 -60 L 0 -86" sw={6} />
    <Ln d={`M ${-150 * Math.cos(t * 30)} -88 L ${150 * Math.cos(t * 30)} -88`} sw={7} />
    <Ln d="M -70 40 L -80 66 L 60 66 L 50 40" sw={5} />
  </g>
);
export const SceneSpokesman: React.FC<P> = ({ t }) => {
  const s0 = C[2];
  const thought = ease(ramp(t, M.attack - 0.25, M.attack + 0.05));
  const shrug = ease(ramp(t, M.said, M.said + 0.3)) * (1 - ease(ramp(t, M.attack - 0.4, M.attack - 0.1)));
  const x = t > M.helicopters + 0.6;
  const xk = ease(ramp(t, M.helicopters + 0.6, M.helicopters + 0.9));
  const sip = ease(ramp(t, s0 + 0.3, s0 + 0.7)) * (1 - ease(ramp(t, M.said - 0.2, M.said)));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={C[3]} a={1} b={1.07} cy={800}>
        {/* backdrop: big Liechtenstein flag */}
        <g opacity={0.55}><LieFlag x={40} y={380} w={1000} wave={Math.sin(t * 1.5) * 0.6} /></g>
        <Suit x={540} y={1180} s={1.05} armL={lerp(8, 70, shrug)} armR={lerp(8, 70, shrug) + (shrug ? 0 : sip * 120)} face={x ? "smirk" : "calm"} blink={t > s0 + 1.2 && t < s0 + 1.32} />
        {/* coffee mug in right hand when sipping */}
        {sip > 0.5 && (
          <g transform="translate(610 690)">
            <Sh d={rr(-24, -34, 48, 56, 8)} fill={K.white} op={1} sw={4} />
            <Ln d="M 24 -20 q 22 8 0 26" sw={4} />
          </g>
        )}
        {/* podium */}
        <Sh d="M 330 960 L 750 960 L 710 1400 L 370 1400 Z" fill={K.wood} />
        <Sh d={rr(310, 930, 460, 50, 8)} fill={K.wood2} />
        <Ln d="M 540 930 L 600 840" sw={6} />
        <Sh d={ell(606, 832, 16, 20)} fill={K.ink} inkFill />
        <Sh d="M 400 900 L 440 900 L 436 960 L 404 960 Z" fill={K.sky2} op={1} sw={4} />
        <Sh d="M 660 920 L 740 912 L 744 932 L 664 940 Z" fill={K.white} op={1} sw={3} />
        <Mic x={-20} y={900} rot={-60} c={K.red} label="ТВ1" />
        <Mic x={1100} y={880} rot={62} c={K.blue} label="FM" />
        <Mic x={-10} y={1040} rot={-75} c={K.tree} label="НОВОСТИ" />
        <g transform="translate(540 1060)">
          <Sh d={rr(-150, -40, 300, 80, 8)} fill={K.white} op={1} sw={4} />
          <Hand x={0} y={16} size={32}>ПРЕСС-СЕКРЕТАРЬ</Hand>
        </g>
        {/* thought: attack helicopters */}
        <g opacity={thought} transform={`translate(790 590) scale(${0.85 * (0.6 + 0.4 * thought)})`}>
          <Sh d={ell(-200, 150, 14, 14)} fill={K.white} op={1} sw={4} />
          <Sh d={ell(-160, 110, 22, 22)} fill={K.white} op={1} sw={4} />
          <Sh d="M -150 0 Q -170 -80 -90 -90 Q -60 -150 10 -130 Q 80 -160 120 -100 Q 190 -90 170 -10 Q 200 60 120 80 Q 60 120 -10 90 Q -90 120 -120 70 Q -180 60 -150 0 Z" fill={K.white} op={1} />
          <g transform={`translate(-30 ${-6 + Math.sin(t * 8) * 6}) scale(0.7)`}><Heli t={t} /></g>
          <g transform={`translate(70 ${-60 + Math.cos(t * 7) * 6}) scale(0.38)`}><Heli t={t + 0.3} /></g>
          {x && (
            <g stroke={K.red2} strokeWidth={22} strokeLinecap="round" filter="url(#ink)" opacity={xk}>
              <line x1={-120} y1={-90} x2={130} y2={80} />
              <line x1={130} y1={-90} x2={-120} y2={80} />
            </g>
          )}
        </g>
      </Push>
      <PressCam x={190} y={1530} s={1.1} flash={[s0 + 0.4, M.spokesman, M.attack + 0.1].reduce((m, a) => Math.max(m, t > a && t < a + 0.2 ? 1 - (t - a) / 0.2 : 0), 0)} />
      <PressCam x={880} y={1560} s={1.0} flip flash={[s0 + 1.1, M.said + 0.2, M.helicopters + 0.8].reduce((m, a) => Math.max(m, t > a && t < a + 0.2 ? 1 - (t - a) / 0.2 : 0), 0)} />
      <Stamp x={300} y={500} text="ПУСТЯКИ" t={t} at={M.helicopters + 0.75} rot={-10} size={90} color={K.red2} />
    </Svg>
  );
};

/* ---------- 5. Not the first time: rewind 2007 -> 1985 ---------- */
export const SceneRewind: React.FC<P> = ({ t }) => {
  const s0 = C[3];
  const k = easeIO(ramp(t, M.first - 0.3, M.y1985));
  const year = Math.round(lerp(2007, 1985, k));
  const flip = (t * 18) % 1;
  const rolling = t > M.first - 0.3 && t < M.y1985;
  const wob = rolling ? Math.sin(t * 60) * 4 : 0;
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      {/* VHS-ish rewind lines */}
      {rolling && Array.from({ length: 6 }).map((_, i) => (
        <rect key={i} x={0} y={((t * 900 + i * 330) % 1920)} width={W} height={10} fill={K.ink} opacity={0.08} />
      ))}
      <g transform={`translate(${wob} 0)`}>
        <Hand x={150} y={470} size={80} anchor="start" fill={K.red2}>◀◀ НАЗАД</Hand>
        {/* tear-off calendar */}
        <g transform="translate(540 790) rotate(-3)">
          <Sh d={rr(-260, -230, 520, 460, 20)} fill={K.white} op={1} />
          <Sh d={rr(-260, -230, 520, 110, 20)} fill={K.red} op={0.95} />
          <Ln d="M -160 -250 L -160 -200 M 160 -250 L 160 -200" sw={10} />
          <text x={0} y={-150} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={56} fill={K.white} letterSpacing={6}>ГОД</text>
          <text x={0} y={120} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={230} fill={K.ink}>{year}</text>
          {rolling && <path d={`M -260 ${-120 + flip * 340} L 260 ${-120 + flip * 340}`} stroke={K.ink} strokeWidth={4} opacity={0.4} />}
        </g>
      </g>
      {rolling && Array.from({ length: 6 }).map((_, i) => {
        const a = (t * 2.2 + i / 6) % 1;
        return (
          <g key={i} transform={`translate(${540 + a * (i % 2 ? 420 : -420)} ${640 - a * 300 + a * a * 500}) rotate(${a * (i % 2 ? 260 : -260)})`} opacity={1 - a}>
            <Sh d={rr(-80, -60, 160, 120, 6)} fill={K.white} op={1} sw={3} />
            <text x={0} y={18} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={50} fill={K.ink}>{2007 - Math.floor((t * 13 + i) % 22)}</text>
          </g>
        );
      })}
      <g transform="translate(850 1680)">
        <Sh d={ell(0, 0, 130, 130)} fill={K.white} op={1} />
        {Array.from({ length: 12 }).map((_, i) => <line key={i} x1={Math.cos(i * 0.5236) * 100} y1={Math.sin(i * 0.5236) * 100} x2={Math.cos(i * 0.5236) * 116} y2={Math.sin(i * 0.5236) * 116} stroke={K.ink} strokeWidth={6} />)}
        <Ln d={`M 0 0 L ${Math.sin(-t * (rolling ? 30 : 0.5)) * 90} ${-Math.cos(-t * (rolling ? 30 : 0.5)) * 90}`} sw={8} />
        <Ln d={`M 0 0 L ${Math.sin(-t * (rolling ? 4 : 0.1)) * 60} ${-Math.cos(-t * (rolling ? 4 : 0.1)) * 60}`} sw={10} />
        <circle r={10} fill={K.red} />
      </g>
      <g transform="translate(220 1680) rotate(-8)">
        <Sh d={rr(-130, -70, 260, 140, 12)} fill="#3a3530" op={1} />
        <Sh d={rr(-100, -40, 200, 60, 6)} fill={K.white} op={1} sw={3} />
        <Hand x={0} y={0} size={34}>ИСТОРИЯ</Hand>
        <Sh d={ell(-60, 44, 18, 18)} fill={K.white} op={1} sw={3} /><Sh d={ell(60, 44, 18, 18)} fill={K.white} op={1} sw={3} />
      </g>
      <Stamp x={540} y={1430} text="ОПЯТЬ?!" t={t} at={M.time} rot={-6} size={110} />
    </Svg>
  );
};

/* ---------- 6. 1985: missiles fired in a storm land in Liechtenstein, forest fire ---------- */
export const SceneStorm: React.FC<P> = ({ t }) => {
  const s0 = C[4];
  const flash = t > M.storm - 0.05 && t < M.storm + 0.25 ? 1 - (t - M.storm) / 0.3 : 0;
  const fly = ramp(t, M.fired, M.landed + 0.25);
  const boomAt = M.landed + 0.25;
  const burn = ramp(t, M.started - 0.1, M.fire + 0.4);
  // missile arc from the launcher (x 230) over the border (x 640) into the forest (x 880)
  const mx = lerp(250, 860, fly);
  const my = 760 - Math.sin(Math.PI * fly) * 420 + fly * 140;
  const ang = (Math.atan2(-Math.cos(Math.PI * fly) * 420 * Math.PI + 140, 610) * 180) / Math.PI;
  return (
    <Svg>
      <rect width={W} height={H} fill="#d6d8de" />
      <SkyWash y={60} h={1000} c={S.storm2} />
      <Push t={t} from={s0} to={C[5]} a={1} b={1.06} cy={800} shake={shakeAt(t, boomAt, 0.5)}>
        {/* lightning */}
        {flash > 0 && (
          <>
            <rect width={W} height={H} fill={K.white} opacity={flash * 0.6} />
            <path d="M 600 120 L 540 330 L 610 330 L 520 560" fill="none" stroke={K.yellow} strokeWidth={14} strokeLinejoin="round" filter="url(#ink)" />
          </>
        )}
        <Mountains y={900} c="#9aa1b3" />
        <Ground y={960} c={S.pine2} />
        {/* border line */}
        <path d="M 640 960 L 640 1300" stroke={K.ink} strokeWidth={6} strokeDasharray="20 18" />
        <Hand x={640} y={1340} size={40}>ГРАНИЦА</Hand>
        <Chalet x={990} y={968} s={0.42} lit />
        <Trooper x={420} y={968} s={0.36} t={t} marching={false} face={t > boomAt ? "shock" : "calm"} />
        <Trooper x={150} y={968} s={0.34} t={t} marching={false} face={t > boomAt ? "shock" : "calm"} />
        {t > boomAt && [0, 1, 2, 3, 4].map((i) => {
          const a = t - boomAt;
          return <Bird key={i} x={820 + i * 30 + a * (120 + i * 30)} y={760 - i * 20 - a * (160 + i * 25)} s={0.9} t={t + i} />;
        })}
        {/* Swiss side: launcher */}
        <PoleFlag x={90} y={960} h={260} w={120} t={t} swiss />
        <g transform="translate(260 950)">
          <Sh d={rr(-110, -60, 220, 60, 10)} fill={K.olive} />
          <Sh d={ell(-70, 4, 26, 26)} fill="#3b2c20" />
          <Sh d={ell(70, 4, 26, 26)} fill="#3b2c20" />
          <g transform="translate(-10 -60) rotate(-35)">
            <Sh d={rr(0, -30, 190, 60, 8)} fill={K.khaki2} />
          </g>
        </g>
        {/* Liechtenstein side: forest + flag */}
        <PoleFlag x={1010} y={960} h={250} w={110} t={t} />
        {[700, 800, 900, 760, 870].map((x, i) => (
          <Pine key={i} x={x} y={i < 3 ? 965 : 1005} s={i < 3 ? 0.9 : 1.05} burn={clamp(burn * 1.6 - i * 0.12)} t={t + i} />
        ))}
        {/* missile */}
        {[0.12, 0.24].map((d, j) => {
          const f2 = ramp(t, M.fired + d, M.landed + 0.25 + d);
          if (f2 <= 0 || f2 >= 1) return null;
          const x2 = lerp(250, 830 + j * 60, f2), y2 = 760 - Math.sin(Math.PI * f2) * (380 - j * 40) + f2 * 150;
          return (
            <g key={j} transform={`translate(${x2} ${y2}) rotate(${ang}) scale(1.2)`}>
              <Sh d="M -60 -12 L 40 -12 L 70 0 L 40 12 L -60 12 Z" fill={K.white} op={1} sw={4} />
              <Flames x={-80} y={0} s={0.22} t={t + j} />
            </g>
          );
        })}
        {fly > 0 && fly < 1 && (
          <g transform={`translate(${mx} ${my}) rotate(${ang}) scale(1.6)`}>
            <Sh d="M -60 -12 L 40 -12 L 70 0 L 40 12 L -60 12 Z" fill={K.white} op={1} sw={4} />
            <Sh d="M -60 -12 L -80 -28 L -50 -12 Z M -60 12 L -80 28 L -50 12 Z" fill={K.red} sw={3} />
            <Flames x={-80} y={0} s={0.25} t={t} />
          </g>
        )}
        {fly > 0 && Array.from({ length: 8 }).map((_, i) => {
          const f = clamp(fly - i * 0.06);
          if (f <= 0 || fly >= 1) return null;
          return <circle key={i} cx={lerp(250, 860, f)} cy={760 - Math.sin(Math.PI * f) * 420 + f * 140} r={14 + i * 3} fill={K.smoke} opacity={0.4 - i * 0.04} />;
        })}
        {t > boomAt && t < boomAt + 0.35 && (
          <g transform={`translate(840 900) scale(${0.6 + (t - boomAt) * 3})`} opacity={1 - (t - boomAt) / 0.35}>
            <path d="M 0 -150 L 40 -50 L 150 -60 L 60 10 L 120 110 L 0 50 L -120 110 L -60 10 L -150 -60 L -40 -50 Z" fill={K.yellow} stroke={K.ink} strokeWidth={6} />
          </g>
        )}
        <Smoke x={820} y={880} age={(t - boomAt) / 1.6} s={2.2} />
        {burn > 0 && [0, 1, 2, 3].map((i) => <Smoke key={i} x={780 + i * 40} y={700} age={(t * 0.5 + i * 0.25) % 1} s={1.2 + i * 0.2} />)}
        <Smoke x={900} y={860} age={(t - boomAt - 0.15) / 1.6} s={1.6} />
      </Push>
      <GrassTufts y={1050} seed="s" c={S.pine} />
      <Splashes t={t} y={1040} spread={800} n={22} />
      <Rain t={t} op={0.55} n={150} speed={1.3} />
      <Stamp x={300} y={480} text="1985" t={t} at={s0 + 0.05} rot={-8} size={100} />
      <Stamp x={730} y={500} text="УПС (ОПЯТЬ)" t={t} at={M.fire} rot={6} size={60} />
    </Svg>
  );
};

/* ---------- 7. Liechtenstein doesn't even have an army ---------- */
export const SceneNoArmy: React.FC<P> = ({ t }) => {
  const s0 = C[5];
  const tw = ((t - s0) * 260) % 1500;
  const note = ease(ramp(t, M.even - 0.2, M.even + 0.1));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <SkyWash y={80} h={900} c={K.sky2} />
      <Push t={t} from={s0} to={TM.endCardStart} a={1} b={1.06} cy={800}>
        <Mountains y={900} />
        <Castle x={190} y={930} s={0.6} />
        <Ground y={980} c={K.grass} />
        <Fence x0={640} x1={1100} y={975} />
        {[0, 1, 2].map((i) => <Bird key={i} x={((t - s0) * 90 + 600 + i * 70) % 1200} y={560 + i * 30} s={0.8} t={t + i} />)}
        {/* empty sentry box */}
        <g transform="translate(540 990) scale(0.85)">
          <Sh d="M -150 0 L -150 -420 L 150 -420 L 150 0 Z" fill={K.white} op={1} />
          {[-110, -40, 30, 100].map((x) => <rect key={x} x={x} y={-400} width={20} height={380} fill={S.lieRed} opacity={0.7} />)}
          <Sh d="M -110 0 L -110 -330 L 110 -330 L 110 0 Z" fill="#3a3530" op={0.95} />
          <Sh d="M -180 -420 L 0 -520 L 180 -420 Z" fill={S.lieBlue} />
          <g transform="translate(0 -580)">
            <Sh d={rr(-250, -50, 500, 90, 10)} fill={K.white} op={1} />
            <Hand x={0} y={20} size={42}>АРМИЯ ЛИХТЕНШТЕЙНА</Hand>
          </g>
          <g opacity={0.8}>
            <path d="M -110 -330 L -30 -330 M -110 -330 L -110 -250 M -110 -330 L -50 -270 M -94 -330 Q -100 -310 -110 -312 M -70 -330 Q -80 -296 -110 -290 M -50 -330 Q -66 -280 -110 -266" stroke={K.white} strokeWidth={3} fill="none" />
          </g>
          <Ln d="M 60 -300 L 60 -284" sw={4} c={K.white} />
          <g transform="translate(60 -262) scale(0.4)">
            <Sh d="M -76 -20 Q 0 0 76 -20 Q 68 -34 52 -36 Q 42 -92 0 -94 Q -42 -92 -52 -36 Q -68 -34 -76 -20 Z" fill="#8f8a70" />
          </g>
          <g transform="translate(-40 6)">
            <Sh d={ell(0, -26, 60, 28)} fill={K.sand2} />
            <Sh d={ell(52, -40, 26, 22)} fill={K.sand2} />
            <Sh d="M 34 -58 L 40 -76 L 50 -60 Z M 56 -60 L 66 -76 L 70 -56 Z" fill={K.sand2} sw={3} />
            <Ln d="M 44 -40 q 6 4 12 0 M 60 -40 q 6 4 12 0" sw={3} />
            <Ln d="M -56 -16 Q -90 -10 -70 -40" sw={6} />
            <Hand x={110} y={-90 - Math.sin(t * 2) * 10} size={40} fill="#7c7c7c">z</Hand>
            <Hand x={140} y={-130 - Math.sin(t * 2 + 1) * 10} size={52} fill="#7c7c7c">Z</Hand>
          </g>
          {/* note pinned on the box */}
          <g opacity={note} transform={`translate(70 -230) rotate(${6 - 6 * note}) scale(${0.8 + 0.2 * note})`}>
            <Sh d={rr(-100, -70, 200, 140, 6)} fill="#fff6b8" op={1} sw={4} />
            <circle cx={0} cy={-58} r={8} fill={K.red} />
            <Hand x={0} y={-10} size={36}>Ушла в</Hand>
            <Hand x={0} y={40} size={44} fill={K.red2}>1868-м</Hand>
          </g>
        </g>
        <PoleFlag x={880} y={990} h={300} w={150} t={t} />
        <Cow x={830} y={1660} s={0.9} t={t} flip />
        <GrassTufts y={1050} seed="n" />
        {/* tumbleweed */}
        <g transform={`translate(${-150 + tw} ${950 - Math.abs(Math.sin(t * 5)) * 40}) rotate(${t * 400})`}>
          <circle r={50} fill="none" stroke={K.wood2} strokeWidth={5} filter="url(#ink)" />
          {Array.from({ length: 6 }).map((_, i) => (
            <path key={i} d={`M ${-40 + rnd(`tw${i}`) * 20} ${-30 + i * 10} Q 0 ${-50 + i * 18} ${40 - rnd(`tv${i}`) * 20} ${-20 + i * 8}`} stroke={K.wood2} strokeWidth={4} fill="none" />
          ))}
        </g>
      </Push>
      <Stamp x={540} y={1430} text="0 СОЛДАТ" t={t} at={M.army + 0.1} rot={-8} size={110} />
    </Svg>
  );
};
